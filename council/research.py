#!/usr/bin/env python3
"""The council's research desk. Standard library only.

  research.py board    STATE             open questions, recent memos, forecast scores, lab results
  research.py agenda   STATE FILE        the Chair sets one question per researcher: [{chair, lens, question, why}]
  research.py memo     STATE FILE        file a finding (see MEMO below)
  research.py meeting  STATE FILE        record the meeting (see MEETING below)
  research.py lab      STATE FILE        test one trading idea: {chair, signal, params, hold, why, stage: explore|final}
  research.py stress   STATE SYM...      how badly could a five-day trade in these go?
  research.py resolve  STATE             score every forecast that has come due

MEMO     {question_id, finding, against, confidence: low|medium|high, sources: [https links or lab ids], limits, next_question,
          forecasts?: [{symbol, side: above|below, level, by, prob}]}
MEETING  {summary, challenges: [{from, to, challenge, answer, outcome: conceded|defended|unresolved}], decisions: [..], open: [..],
          corrections?: [{chair, finding}]}   the first version stays on the record
"""
import datetime as dt, fcntl, json, math, os, statistics as st, sys, tempfile
import engine as g
from engine import NY, Stop

CHAIRS = ("market", "news", "sceptic", "risk", "coach")
LENSES = ("past", "present", "future")
LAB = "SPY QQQ IWM EFA EEM TLT GLD XLK XLF XLE XLV XLI XLP XLU XLY XLB".split()
SPLIT = "2022-01-01"      # explore only sees data before this; the rest is sealed for one final test
LAB_COST = 4 * g.COST     # a round trip at double the normal cost
RANGES = dict(
    breakout=dict(n=(5, 250)), dip=dict(n=(2, 14), level=(5, 40), trend=(0, 1)), trend=dict(n=(20, 250)),
    momentum=dict(n=(20, 250), least=(0, 0.3)), drop=dict(days=(1, 10), size=(0.02, 0.2)), month_end=dict(before=(0, 5)))


def desk(s):
    return s.setdefault("research", dict(agenda=[], memos=[], forecasts=[], meetings=[], trials=[]))


def need(d, *keys):
    for k in keys:
        if d.get(k) in (None, "", []):
            raise Stop("missing: " + k)


# ---------------------------------------------------------------- questions, memos, meetings
def agenda(s, items, today):
    r = desk(s)
    if sorted(i.get("chair", "") for i in items) != sorted(CHAIRS):
        raise Stop("set exactly one question for each of: " + ", ".join(CHAIRS))
    if {i.get("lens") for i in items} != set(LENSES):
        raise Stop("the day's questions must cover the past, the present and the future")
    if any(q["date"] == today for q in r["agenda"]):
        raise Stop("today's questions are already set")
    asked = {q["question"].strip().lower() for q in r["agenda"]}
    out = []
    for i in items:
        need(i, "question", "why")
        if i["question"].strip().lower() in asked:
            raise Stop("already asked: " + i["question"])
        out.append(dict(id="Q%d" % (len(r["agenda"]) + len(out) + 1), date=today, chair=i["chair"], lens=i["lens"],
                        question=i["question"], why=i["why"], status="open"))
    r["agenda"] += out
    return out


def memo(s, d, today, data=None, last=None):
    r = desk(s)
    q = next((q for q in r["agenda"] if q["id"] == d.get("question_id")), None)
    if not q or q["status"] != "open":
        raise Stop("no open question %s" % d.get("question_id"))
    need(d, "finding", "against", "sources", "limits", "next_question")
    if d.get("confidence") not in ("low", "medium", "high"):
        raise Stop("confidence must be low, medium or high")
    trials = {t["id"] for t in r["trials"]}
    for x in d["sources"]:
        if not str(x).startswith("https://") and x not in trials:
            raise Stop("source %s is neither an https link nor a lab result" % x)
    if d["confidence"] == "high" and len(set(d["sources"])) < 2:
        raise Stop("high confidence needs at least two sources")
    fc = [forecast(q["chair"], f, data, last, today) for f in d.get("forecasts") or []]
    for f in fc:
        f["id"] = "F%d" % (len(r["forecasts"]) + 1)
        r["forecasts"].append(f)
    m = dict(id="M%d" % (len(r["memos"]) + 1), date=today, chair=q["chair"], lens=q["lens"], question=q["question"],
             **{k: d[k] for k in ("finding", "against", "confidence", "sources", "limits", "next_question")},
             forecasts=[f["id"] for f in fc])
    r["memos"].append(m)
    q.update(status="answered", memo=m["id"])
    return m


def meeting(s, d, today):
    r = desk(s)
    todo = [q["chair"] for q in r["agenda"] if q["date"] == today and q["status"] == "open"]
    if todo or not any(q["date"] == today for q in r["agenda"]):
        raise Stop("still waiting on: " + (", ".join(todo) or "today's questions"))
    if any(m["date"] == today for m in r["meetings"]):
        raise Stop("today's meeting is already recorded")
    need(d, "summary", "challenges", "decisions")
    if {c.get("from") for c in d["challenges"]} != set(CHAIRS):
        raise Stop("every researcher must challenge a colleague")
    for c in d["challenges"]:
        need(c, "challenge", "answer")
        if c.get("to") not in CHAIRS or c["to"] == c["from"] or c.get("outcome") not in ("conceded", "defended", "unresolved"):
            raise Stop("each challenge needs a different colleague and an outcome")
    fixes = []
    for c in d.get("corrections", []):
        need(c, "finding")
        old = next((x for x in r["memos"] if x["date"] == today and x["chair"] == c.get("chair")), None)
        if not old or not any(x["to"] == c["chair"] for x in d["challenges"]):
            raise Stop("a correction needs a finding from today that a colleague challenged")
        fixes.append((old, c["finding"]))
    for old, new in fixes:
        old.update(first_finding=old["finding"], finding=new)
    m = dict(date=today, **{k: d.get(k, []) for k in ("summary", "challenges", "decisions", "open")})
    r["meetings"].append(m)
    return m


# ---------------------------------------------------------------- forecasts
def sessions_to(a, b):
    n = 0
    while a < b:
        a, n = g.next_session(a), n + 1
    if a != b:
        raise Stop("%s is not a US trading day" % b)
    return n


def forecast(chair, f, data, last, today):
    """'SYMBOL closes above/below LEVEL on DATE'. The base rate says how often a move that size happened in five years."""
    x, side, p = f.get("symbol"), f.get("side"), float(f.get("prob", -1))
    if x not in g.UNIVERSE or side not in ("above", "below") or not 0.02 <= p <= 0.98:
        raise Stop("a forecast needs a followed symbol, above or below, and a probability from 0.02 to 0.98")
    n = sessions_to(last, f["by"])
    if not 1 <= n <= 20:
        raise Stop("forecasts must come due within 20 sessions")
    c = [r[4] for r in data[x]]
    move = float(f["level"]) / c[-1] - 1
    past = [b / a - 1 > move for a, b in zip(c, c[n:])]
    base = sum(past) / len(past)
    return dict(chair=chair, made=today, symbol=x, side=side, level=float(f["level"]), by=f["by"], prob=p, ref=c[-1], ref_day=last,
                base=round(min(max(base if side == "above" else 1 - base, 0.02), 0.98), 3))


def resolve(s, data, last):
    done = []
    for f in desk(s)["forecasts"]:
        if "hit" in f or f["by"] > last:
            continue
        k = g.close_on(data, f["symbol"], f["ref_day"]) / f["ref"]          # allows for a share split
        close = g.close_on(data, f["symbol"], f["by"]) / k
        f["close"] = round(close, 2)
        f["hit"] = close > f["level"] if f["side"] == "above" else close < f["level"]
        done.append(f)
    return done


def forecast_scores(s):
    """Average squared miss: 0 is perfect, 0.25 is a coin toss. edge > 0 means better than the base rate."""
    out = {}
    for c in CHAIRS:
        mine = [f for f in desk(s)["forecasts"] if f["chair"] == c]
        fs = [f for f in mine if "hit" in f]
        out[c] = dict(n=len(fs), waiting=len(mine) - len(fs))
        if fs:
            miss = lambda k: st.mean((f[k] - f["hit"]) ** 2 for f in fs)
            out[c].update(miss=round(miss("prob"), 3), base=round(miss("base"), 3), edge=round(miss("base") - miss("prob"), 3))
    return out


# ---------------------------------------------------------------- strategy lab
def lab_data(last):
    path = os.path.join(tempfile.gettempdir(), "council-lab-%s.json" % last)
    if os.path.exists(path):
        return json.load(open(path))
    end, out = int(dt.datetime.now().timestamp()), {}
    for x in LAB:
        rows = g._rows(g._chart(x, "period1=946684800&period2=%d&interval=1d" % end), lambda d: d.date().isoformat())
        out[x] = [r for r in rows if r[0] <= last]
        if len(out[x]) < 3000:
            raise Stop("too little history for " + x)
    json.dump(out, open(path, "w"))
    return out


def rsi_all(c, n):
    out, up, dn = [None] * len(c), 0.0, 0.0
    for i in range(1, len(c)):
        ch = c[i] - c[i - 1]
        if i <= n:
            up, dn = up + max(ch, 0) / n, dn + max(-ch, 0) / n
        else:
            up, dn = (up * (n - 1) + max(ch, 0)) / n, (dn * (n - 1) + max(-ch, 0)) / n
        if i >= n:
            out[i] = 100.0 if dn == 0 else 100 - 100 / (1 + up / dn)
    return out


def signals(rows, sig, p):
    """Row numbers where the signal is on at the close. Uses nothing after that row, except the known trading calendar for month_end."""
    c, h = [r[4] for r in rows], [r[2] for r in rows]
    cum = [0.0]
    for x in c:
        cum.append(cum[-1] + x)
    ma = lambda i, n: (cum[i + 1] - cum[i + 1 - n]) / n
    n = int(p.get("n", 0))
    R = rsi_all(c, n) if sig == "dip" else None
    out = []
    for i in range(251, len(rows)):
        if sig == "breakout":
            on = c[i] > max(h[i - n:i])
        elif sig == "dip":
            on = R[i] < p["level"] and (not p["trend"] or c[i] > ma(i, 200))
        elif sig == "trend":
            on = c[i] > ma(i, n) and c[i - 1] <= ma(i - 1, n)
        elif sig == "momentum":
            on = rows[i][0][:7] != rows[i - 1][0][:7] and c[i] / c[i - n] - 1 > p["least"]
        elif sig == "drop":
            on = c[i] / c[i - int(p["days"])] - 1 <= -p["size"]
        else:
            b = int(p["before"])
            on = i + b + 1 < len(rows) and rows[i + b][0][:7] == rows[i][0][:7] != rows[i + b + 1][0][:7]
        if on:
            out.append(i)
    return out


def run_idea(data, sig, p, hold, stage):
    """Average gain over holding the same fund for a typical stretch of the same length, after double costs."""
    months, n, wins = {}, 0, 0
    for x, rows in data.items():
        inside = lambda i: (rows[i][0] >= SPLIT) if stage == "final" else (rows[i + hold][0] < SPLIT)
        gain = lambda i: rows[i + hold][4] / rows[i + 1][1] - 1          # buy next open, sell at the close `hold` sessions later
        usable = [i for i in range(251, len(rows) - hold) if inside(i)]
        if not usable:
            continue
        typical, free, ok = st.mean(gain(i) for i in usable), 0, set(usable)
        for i in signals(rows, sig, p):
            if i in ok and i >= free:
                e = gain(i) - typical - LAB_COST
                months.setdefault(rows[i + 1][0][:7], []).append(e)
                n, wins, free = n + 1, wins + (e > 0), i + hold
    m = [st.mean(v) for v in months.values()]
    if len(m) < 24:
        return dict(n=n, months=len(m), edge=None, t=None, win=None)
    return dict(n=n, months=len(m), edge=round(st.mean(m), 5), t=round(st.mean(m) / (st.stdev(m) / math.sqrt(len(m))), 2), win=round(wins / n, 3))


def pass_mark(k):
    """Signal strength the k-th idea needs. The chances of a fluke add up to at most 5% however many ideas are tried."""
    return math.ceil(100 * max(2.0, st.NormalDist().inv_cdf(1 - 0.05 / (k * (k + 1))))) / 100


def lab(s, d, data, today):
    r = desk(s)
    sig, p, hold, stage = d.get("signal"), d.get("params", {}), int(d.get("hold", 0)), d.get("stage", "explore")
    need(d, "why")
    if d.get("chair") not in CHAIRS or sig not in RANGES or set(p) != set(RANGES[sig]) or not 1 <= hold <= 60 or stage not in ("explore", "final"):
        raise Stop("allowed signals and settings: %s; hold 1 to 60" % json.dumps(RANGES))
    for k, (lo, hi) in RANGES[sig].items():
        if not lo <= p[k] <= hi:
            raise Stop("%s must be between %s and %s" % (k, lo, hi))
    key = json.dumps([sig, {k: float(v) for k, v in p.items()}, hold], sort_keys=True)
    same = [t for t in r["trials"] if t["key"] == key]
    if any(t["stage"] == stage for t in same):
        raise Stop("this exact idea has already had its %s test" % stage)
    if stage == "final" and not any(t["verdict"] == "earned a final test" for t in same):
        raise Stop("only an idea that passed the explore test may use the sealed years")
    res = run_idea(data, sig, p, hold, stage)
    tried = sum(t["stage"] == stage for t in r["trials"]) + 1
    bar = pass_mark(tried)
    good = res["t"] is not None and res["edge"] > 0 and res["t"] >= bar
    verdict = ("earned a final test" if good else "failed") if stage == "explore" else ("passed the sealed test" if good else "failed the sealed test")
    t = dict(id="T%d" % (len(r["trials"]) + 1), date=today, chair=d["chair"], signal=sig, params=p, hold=hold, stage=stage,
             why=d["why"], key=key, bar=bar, verdict=verdict, **res)
    r["trials"].append(t)
    return t


# ---------------------------------------------------------------- stress
def stress(s, syms, data):
    eq = (s["books"]["council"]["equity"] or [g.START])[-1]
    out = {}
    for x in syms:
        rows = data.get(x)
        if not rows:
            raise Stop("not a followed symbol: " + x)
        stop = g.template_stop(rows)
        size = g.risk_size(eq, eq, stop)
        gap = min((b[1] / a[4] - 1, b[0]) for a, b in zip(rows, rows[1:]))
        five = min((rows[i + 5][4] / rows[i][4] - 1, rows[i + 5][0]) for i in range(len(rows) - 5))
        touched = [min(r[3] for r in rows[i + 1:i + 6]) <= rows[i + 1][1] * (1 - stop) for i in range(len(rows) - 6)]
        out[x] = dict(stop_pct=round(stop, 4), size=round(size, 2), planned_loss=round(size * stop, 2), worst_gap=[round(gap[0], 4), gap[1]],
                      loss_in_worst_gap=round(-size * gap[0], 2), worst_five_days=[round(five[0], 4), five[1]],
                      chance_stop_hit_in_five_days=round(st.mean(touched), 3))
    if len(syms) > 1:
        ch = {x: {b[0]: b[4] / a[4] - 1 for a, b in zip(data[x][-253:], data[x][-252:])} for x in syms}
        days = sorted(set.intersection(*(set(v) for v in ch.values())))
        out["move_together"] = {a + "/" + b: round(st.correlation([ch[a][d] for d in days], [ch[b][d] for d in days]), 2)
                                for i, a in enumerate(syms) for b in syms[i + 1:]}
    return out


def board(s):
    r = desk(s)
    short = [{k: t[k] for k in ("id", "signal", "params", "hold", "stage", "n", "edge", "t", "bar", "verdict")} for t in r["trials"][-40:]]
    return dict(open_questions=[q for q in r["agenda"] if q["status"] == "open"], recent_memos=r["memos"][-15:],
                last_meeting=r["meetings"][-1:], forecast_scores=forecast_scores(s),
                waiting_forecasts=[f for f in r["forecasts"] if "hit" not in f], trials=short, lab_settings=RANGES)


def run(a):
    cmd, path = a[0], a[1]
    last = today = g.last_finished(dt.datetime.now(NY))      # a research day carries the date of the close it follows
    s = json.load(open(path))
    arg = json.load(open(a[2])) if cmd in ("agenda", "memo", "meeting", "lab") else None
    if cmd == "board":
        return board(s)
    if cmd == "stress":
        return stress(s, a[2:], g.fetch_daily([x for x in a[2:] if x in g.UNIVERSE], last))
    if cmd == "agenda":
        out = agenda(s, arg, today)
    elif cmd == "memo":
        syms = sorted({f.get("symbol") for f in arg.get("forecasts") or []} & set(g.UNIVERSE))
        out = memo(s, arg, today, g.fetch_daily(syms, last) if syms else None, last)
    elif cmd == "meeting":
        out = meeting(s, arg, today)
    elif cmd == "lab":
        out = lab(s, arg, lab_data(last), today)
    elif cmd == "resolve":
        due = sorted({f["symbol"] for f in desk(s)["forecasts"] if "hit" not in f and f["by"] <= last})
        out = resolve(s, g.fetch_daily(due, last), last) if due else []
    else:
        raise Stop("unknown command " + cmd)
    s["forecast_scores"] = forecast_scores(s)
    g.save(path, s)
    return out


def main(a):
    if len(a) < 2:
        print(__doc__)
        return 2
    with open(a[1] + ".lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)      # researchers work at the same time; one write at a time
        try:
            print(json.dumps(run(a), indent=1))
            return 0
        except Stop as e:
            print("STOPPED:", e)
            return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
