#!/usr/bin/env python3
"""Paper-trading engine for the council. Standard library only. No broker, no keys, no real orders.

  engine.py init   STATE              start a new ledger (refuses to overwrite)
  engine.py settle STATE              play every finished session since the last run, at real prices
  engine.py brief  STATE              setups for the next session, each with its own track record
  engine.py decide STATE FILE.json    risk-check the council's decision and lock it in before the open
  engine.py lesson STATE FILE.json    add or update a lesson
  engine.py report STATE              scorecard in plain text

Risk limits live in LIMITS below. The council cannot change them; only the owner can.
Every fill assumes we pay COST on each side. If a bar touches both stop and target, the stop counts.
"""
import concurrent.futures as cf, datetime as dt, json, math, os, statistics as st, sys, time, urllib.request, fcntl, hashlib
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York")
START, COST = 100.0, 0.0005
LIMITS = dict(risk_per_trade=0.01, max_position=0.50, max_open=2, max_new_per_day=2, stop_min=0.005, stop_max=0.08,
              target_r_min=1.0, target_r_max=5.0, max_hold=5, day_loss=0.02, week_loss=0.05, total_loss=0.10)
STOCKS = "SPY QQQ IWM AAPL MSFT NVDA AMZN GOOGL META TSLA AMD INTC F BAC T PFE CCL SOFI PLTR KO XOM JPM WMT DIS UBER".split()
FUNDS = {"SPY", "QQQ", "IWM"}
ROTATE = "SPY QQQ IWM VEA GLD TLT".split()
UNIVERSE = list(dict.fromkeys(STOCKS + ROTATE))
BOOKS = {
    "council": "Council", "index": "Index fund (SPY)", "orb": "Opening-range breakout",
    "dip": "Dip buyer", "rotate": "Monthly rotation", "trend": "Trend follower"}
SETUPS = {"breakout": "Closed above its 20-day high", "dip": "Sharp dip inside an uptrend",
          "reclaim": "Closed back above its 20-day average"}
HOLIDAYS = set("""2026-12-25 2027-01-01 2027-01-18 2027-02-15 2027-03-26 2027-05-31 2027-06-18 2027-07-05
2027-09-06 2027-11-25 2027-12-24""".split())
CALENDAR_END = "2027-12-31"


class Stop(Exception):
    """A plain-English reason to stop. Nothing is written when this is raised."""


# ---------------------------------------------------------------- time
def next_session(day):
    d = dt.date.fromisoformat(day) + dt.timedelta(days=1)
    while d.weekday() > 4 or d.isoformat() in HOLIDAYS:
        d += dt.timedelta(days=1)
    if d.isoformat() > CALENDAR_END:
        raise Stop("the holiday calendar ends in 2027; add the next year to HOLIDAYS")
    return d.isoformat()


def last_finished(now):
    """The newest session whose close is at least 20 minutes old."""
    day = now.date()
    if now.time() < dt.time(16, 20):
        day -= dt.timedelta(days=1)
    while day.weekday() > 4 or day.isoformat() in HOLIDAYS:
        day -= dt.timedelta(days=1)
    return day.isoformat()


# ---------------------------------------------------------------- data
def _chart(sym, query):
    err = None
    for host, wait in (("query2", 3), ("query1", 10), ("query2", 25), ("query1", 0)):
        try:
            req = urllib.request.Request("https://%s.finance.yahoo.com/v8/finance/chart/%s?%s" % (host, sym, query),
                                         headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)["chart"]["result"][0]
        except Exception as e:
            err = e
            time.sleep(wait)
    raise Stop("no price data for %s (%s). Nothing was changed; try again later." % (sym, err))


def _rows(res, key):
    q, out = res["indicators"]["quote"][0], []
    for t, o, h, l, c in zip(res.get("timestamp") or [], q["open"], q["high"], q["low"], q["close"]):
        if None not in (o, h, l, c):
            out.append((key(dt.datetime.fromtimestamp(t, NY)), o, h, l, c))
    return out


def fetch_daily(syms, upto):
    divs = {}

    def one(s):
        res = _chart(s, "range=5y&interval=1d&events=div")
        for v in (res.get("events") or {}).get("dividends", {}).values():
            divs[s, dt.datetime.fromtimestamp(v["date"], NY).date().isoformat()] = v["amount"]
        rows = _rows(res, lambda d: d.date().isoformat())
        return s, [r for r in {r[0]: r for r in rows}.values() if r[0] <= upto]
    with cf.ThreadPoolExecutor(4) as ex:
        out = dict(ex.map(one, syms))
    out["_div"] = divs
    return out


def fetch_5m(syms, span):
    def one(s):
        out = {}
        for d, *p in _rows(_chart(s, "range=%s&interval=5m" % span), lambda d: d):
            m = d.hour * 60 + d.minute
            if 570 <= m < 960 and m % 5 == 0:
                out.setdefault(d.date().isoformat(), []).append((m, *p))
        return s, out
    with cf.ThreadPoolExecutor(4) as ex:
        return dict(ex.map(one, syms))


# ---------------------------------------------------------------- indicators and setups
def rsi(closes, n):
    if len(closes) <= n:
        return None
    ch = [b - a for a, b in zip(closes, closes[1:])]
    up = sum(max(x, 0) for x in ch[:n]) / n
    dn = sum(max(-x, 0) for x in ch[:n]) / n
    for x in ch[n:]:
        up, dn = (up * (n - 1) + max(x, 0)) / n, (dn * (n - 1) + max(-x, 0)) / n
    return 100.0 if dn == 0 else 100 - 100 / (1 + up / dn)


def atr_pct(rows, n=14):
    tr = [max(b[2] - b[3], abs(b[2] - a[4]), abs(b[3] - a[4])) for a, b in zip(rows[-n - 1:], rows[-n:])]
    return sum(tr) / len(tr) / rows[-1][4]


def setups_at(rows):
    """Setups on the last row, using nothing after it."""
    if len(rows) < 201:
        return []
    c = [r[4] for r in rows[-260:]]
    out = []
    if c[-1] > max(r[2] for r in rows[-21:-1]):
        out.append("breakout")
    if c[-1] > sum(c[-200:]) / 200 and rsi(c[-60:], 2) < 10:
        out.append("dip")
    if c[-2] < sum(c[-21:-1]) / 20 and c[-1] > sum(c[-20:]) / 20:
        out.append("reclaim")
    return out


def template_stop(rows):
    return min(max(1.5 * atr_pct(rows), LIMITS["stop_min"]), LIMITS["stop_max"])


# ---------------------------------------------------------------- one position, one day
def enter(price, stop_pct, target_r):
    fill = price * (1 + COST)
    return dict(entry=fill, stop=fill * (1 - stop_pct), target=fill * (1 + stop_pct * target_r), days=0)


def step(pos, bar, max_hold):
    """Play one daily bar. Returns (exit price before cost, reason) or None. The stop is checked first."""
    _, o, h, l, c = bar
    pos["days"] += 1
    if pos["days"] > 1 and o <= pos["stop"]:
        return o, "gapped through the stop"
    if pos["days"] > 1 and o >= pos["target"]:
        return o, "target"
    if l <= pos["stop"]:
        return pos["stop"], "stop"
    if h >= pos["target"]:
        return pos["target"], "target"
    if pos["days"] >= max_hold:
        return c, "time limit"
    return None


def result_r(pos, exit_price):
    return (exit_price * (1 - COST) - pos["entry"]) / (pos["entry"] - pos["stop"])


def track_record(data):
    """How each setup did historically with the standard template, after costs.
    any_day is the same trade taken on every fifth day whatever the chart: a setup is only useful if it beats that."""
    out = {k: [] for k in [*SETUPS, "any_day"]}
    for s in STOCKS:
        rows = data[s]
        for i in range(200, len(rows) - 5):
            for k in setups_at(rows[max(0, i - 259):i + 1]) + (["any_day"] if i % 5 == 0 else []):
                pos, done = enter(rows[i + 1][1], template_stop(rows[:i + 1][-30:]), 1.5), None
                for b in rows[i + 1:i + 6]:
                    done = step(pos, b, 5)
                    if done:
                        break
                out[k].append((rows[i + 1][0], result_r(pos, done[0])))
    return {k: summary(v) for k, v in out.items()}


def summary(dated):
    """Average R with a t-score by day, because trades on one day move together."""
    if not dated:
        return dict(n=0)
    r, days = [x for _, x in dated], {}
    for d, x in dated:
        days.setdefault(d, []).append(x)
    m = [st.mean(v) for v in days.values()]
    t = st.mean(m) / (st.stdev(m) / math.sqrt(len(m))) if len(m) > 2 and st.stdev(m) > 0 else None
    return dict(n=len(r), avg_r=round(st.mean(r), 3), win=round(sum(x > 0 for x in r) / len(r), 3),
                days=len(m), t=None if t is None else round(t, 2))


# ---------------------------------------------------------------- books
def equity(book, data, day):
    return book["cash"] + sum(p["qty"] * close_on(data, p["symbol"], day) for p in book["positions"])


def bar_on(data, sym, day):
    for r in reversed(data[sym]):
        if r[0] == day:
            return r
        if r[0] < day:
            break
    raise Stop("%s has no price for %s. Nothing was changed; try again later." % (sym, day))


def close_on(data, sym, day):
    return bar_on(data, sym, day)[4]


def upto(data, sym, day):
    return [r for r in data[sym] if r[0] < day]


def buy(book, sym, price, dollars, day, **extra):
    fill = price * (1 + COST)
    qty = dollars / fill
    book["cash"] -= dollars
    pos = dict(symbol=sym, qty=qty, entry=fill, opened=day, days=0, ref=price, **extra)
    book["positions"].append(pos)
    return pos


def sell(book, pos, price, day, why):
    net = pos["qty"] * price * (1 - COST)
    book["cash"] += net
    net += pos.get("div", 0)
    book["positions"].remove(pos)
    cost = pos["qty"] * pos["entry"]
    tr = dict(id="%s-%d" % (book["id"], len(book["trades"]) + 1), symbol=pos["symbol"], opened=pos["opened"], closed=day,
              entry=round(pos["entry"], 4), exit=round(price * (1 - COST), 4), size=round(cost, 2),
              pnl=round(net - cost, 4), why=why)
    if pos.get("stop"):
        tr["r"] = round(result_r(pos, price), 3)
    for k in ("setup", "reason"):
        if pos.get(k):
            tr[k] = pos[k]
    book["trades"].append(tr)
    return tr


def risk_size(eq, cash, stop_pct):
    return max(0.0, min(eq * LIMITS["risk_per_trade"] / stop_pct, eq * LIMITS["max_position"], cash))


def unsplit(pos, opened, sym, data):
    """The feed rewrites old prices after a share split. Compare the entry day's open with what we recorded and rescale."""
    k = pos["ref"] / bar_on(data, sym, opened)[1]
    if abs(k - 1) > 0.05:
        for f in ("entry", "stop", "target", "ref"):
            if pos.get(f):
                pos[f] /= k
        if "qty" in pos:
            pos["qty"] *= k


def orb_trade(day_bars):
    """First 5-minute close above the 15-minute high. Stop at the range midpoint, 2R target, out by 15:55."""
    if [b[0] for b in day_bars[:3]] != [570, 575, 580] or len(day_bars) < 40:
        return None
    hi, lo = max(b[2] for b in day_bars[:3]), min(b[3] for b in day_bars[:3])
    last = len(day_bars) - 2
    for i in range(3, min(last, 72)):
        if day_bars[i][4] > hi:
            e = day_bars[i][4]
            stop = (hi + lo) / 2
            if (e - stop) / e < 0.0005:
                return None
            tgt = e + 2 * (e - stop)
            for b in day_bars[i + 1:last + 1]:
                if b[3] <= stop:
                    return i, e, stop, min(b[1], stop), "stop", e / hi
                if b[2] >= tgt:
                    return i, e, stop, tgt, "target", e / hi
            return i, e, stop, day_bars[last][4], "out before the close", e / hi
    return None


def play_session(s, day, data, bars5):
    B = s["books"]
    for b in B.values():
        for p in b["positions"]:
            paid = p["qty"] * data.get("_div", {}).get((p["symbol"], day), 0)
            if paid:
                p["div"] = p.get("div", 0) + paid
                if b is B["index"]:      # the benchmark reinvests, as an index fund investor would
                    p["qty"] += paid / bar_on(data, p["symbol"], day)[1]
                else:
                    b["cash"] += paid
    first = not s["sessions"]
    prev = s["sessions"][-1] if s["sessions"] else None
    # index fund: buy once, hold
    if first:
        buy(B["index"], "SPY", bar_on(data, "SPY", day)[1], START, day)
    # monthly rotation
    if first or day[:7] != prev[:7]:
        rank = sorted(((r[-1][4] / r[-127][4] - 1, x) for x in ROTATE for r in [upto(data, x, day)]), reverse=True)
        pick = rank[0][1] if rank[0][0] > 0 else None
        held = B["rotate"]["positions"][0] if B["rotate"]["positions"] else None
        if held and held["symbol"] != pick:
            sell(B["rotate"], held, bar_on(data, held["symbol"], day)[1], day, "monthly switch")
            held = None
        if pick and not held:
            buy(B["rotate"], pick, bar_on(data, pick, day)[1], B["rotate"]["cash"], day,
                reason="Best 6-month return: %+.1f%%" % (rank[0][0] * 100))
    # dip buyer on SPY
    c = [r[4] for r in upto(data, "SPY", day)]
    o = bar_on(data, "SPY", day)[1]
    if B["dip"]["positions"]:
        p = B["dip"]["positions"][0]
        if c[-1] > sum(c[-5:]) / 5 or p["days"] >= 10:
            sell(B["dip"], p, o, day, "bounced" if c[-1] > sum(c[-5:]) / 5 else "time limit")
    elif c[-1] > sum(c[-200:]) / 200 and rsi(c[-60:], 2) < 10:
        buy(B["dip"], "SPY", o, B["dip"]["cash"], day)
    # trend follower: hold SPY only while its last close is above its 200-day average
    if len(c) >= 200:
        up = c[-1] > sum(c[-200:]) / 200
        if up and not B["trend"]["positions"]:
            buy(B["trend"], "SPY", o, B["trend"]["cash"], day)
        elif not up and B["trend"]["positions"]:
            sell(B["trend"], B["trend"]["positions"][0], o, day, "fell below its 200-day average")
    # opening-range breakout: the earliest trigger of the day
    hits = [(t, x) for x in STOCKS for t in [orb_trade(bars5.get(x, {}).get(day, []))] if t]
    if hits:
        (i, e, stop, out, why, _), x = min(hits, key=lambda h: (h[0][0], -h[0][5]))
        b = B["orb"]
        p = buy(b, x, e, risk_size(b["cash"], b["cash"], (e - stop) / e), day, stop=stop)
        sell(b, p, out, day, why)
    # council: fill the locked-in decision at the open, then play the day
    b, pend = B["council"], s.get("pending")
    if pend and pend["for_session"] == day:
        eq = equity(b, data, prev) if prev else START
        for od in pend["orders"]:
            dollars = risk_size(eq, b["cash"], od["stop_pct"])
            fill = enter(bar_on(data, od["symbol"], day)[1], od["stop_pct"], od["target_r"])
            buy(b, od["symbol"], bar_on(data, od["symbol"], day)[1], dollars, day, stop=fill["stop"], target=fill["target"],
                max_hold=od["max_hold"], setup=od["setup"], reason=od["why"])
    if pend and pend["for_session"] <= day:
        s["pending"] = None
    for p in list(b["positions"]):
        done = step(p, bar_on(data, p["symbol"], day), p["max_hold"])
        if done:
            sell(b, p, done[0], day, done[1])
    for k in ("index", "rotate", "dip", "trend"):
        for p in B[k]["positions"]:
            p["days"] += 1
    # every setup the screen flagged, taken or not
    for sh in s["shadows"]:
        if "r" in sh or sh["for_session"] > day:
            continue
        bar = bar_on(data, sh["symbol"], day)
        if "pos" not in sh:
            sh["pos"] = dict(enter(bar[1], sh["stop_pct"], 1.5), ref=bar[1])
        done = step(sh["pos"], bar, 5)
        if done:
            sh.update(r=round(result_r(sh["pos"], done[0]), 3), closed=day)
            del sh["pos"]
    for bk in B.values():
        bk["equity"].append(round(equity(bk, data, day), 4))
    peak = max([START] + b["equity"])
    if b["equity"][-1] <= peak * (1 - LIMITS["total_loss"]):
        b["halted"] = "Down %.0f%% from its peak on %s. Only the owner can restart it." % (LIMITS["total_loss"] * 100, day)
    s["sessions"].append(day)


# ---------------------------------------------------------------- decisions, lessons
def blocks(s):
    b = s["books"]["council"]
    e = [START] + b["equity"]
    out = [b["halted"]] if b.get("halted") else []
    if len(e) > 1 and e[-1] <= e[-2] * (1 - LIMITS["day_loss"]):
        out.append("lost 2% or more in the last session: sit out the next one")
    if e[-1] <= e[max(0, len(e) - 6)] * (1 - LIMITS["week_loss"]):
        out.append("down 5% or more over five sessions: no new trades")
    return out


def upcoming(s):
    return next_session(s["sessions"][-1]) if s["sessions"] else s["start_session"]


def decide(s, d, now):
    day = upcoming(s)
    if d.get("for_session") != day:
        raise Stop("the next session is %s, not %s" % (day, d.get("for_session")))
    if now >= dt.datetime.combine(dt.date.fromisoformat(day), dt.time(9, 30), NY):
        raise Stop("%s has already opened. Decisions must be locked in before the open." % day)
    if s.get("pending"):
        raise Stop("a decision for %s is already locked in" % day)
    for k in ("market", "news", "sceptic", "chair"):
        if not str(d.get("roles", {}).get(k, "")).strip():
            raise Stop("the %s has not given a view" % k)
    b, orders, ok = s["books"]["council"], d.get("orders", []), []
    if not orders and not d.get("no_trade_reason"):
        raise Stop("say why there is no trade")
    if orders and blocks(s):
        raise Stop("; ".join(blocks(s)))
    if len(orders) > LIMITS["max_new_per_day"] or len(orders) + len(b["positions"]) > LIMITS["max_open"]:
        raise Stop("at most %d open positions" % LIMITS["max_open"])
    seen = {p["symbol"] for p in b["positions"]}
    flagged = {(x["symbol"], x["setup"]): x["stop_pct"] for x in s["shadows"] if x["for_session"] == day}
    for od in orders:
        x = od.get("symbol")
        if x in seen:
            raise Stop("%s is already held or ordered" % x)
        if (x, od.get("setup")) not in flagged:
            raise Stop("%s / %s was not flagged by the screen for %s" % (x, od.get("setup"), day))
        sp, tr, mh = float(od["stop_pct"]), float(od["target_r"]), int(od["max_hold"])
        if not LIMITS["stop_min"] <= sp <= LIMITS["stop_max"]:
            raise Stop("%s stop distance %.1f%% is outside the limits" % (x, sp * 100))
        if sp < flagged[x, od["setup"]] - 0.0005:
            raise Stop("%s stop is tighter than its normal swings (%.1f%%). A tight stop buys a bigger position that a price jump can hurt more." % (x, flagged[x, od["setup"]] * 100))
        if not LIMITS["target_r_min"] <= tr <= LIMITS["target_r_max"] or not 1 <= mh <= LIMITS["max_hold"]:
            raise Stop("%s target or holding time is outside the limits" % x)
        if not od.get("why") or not od.get("sceptic"):
            raise Stop("%s needs a reason and the sceptic's case" % x)
        if x not in FUNDS:
            until = day
            for _ in range(mh - 1):
                until = next_session(until)
            e = od.get("earnings") or {}
            if not str(e.get("source", "")).startswith("https://") or len(str(e.get("date", ""))) != 10:
                raise Stop("%s needs its next earnings date and a link to where it was found" % x)
            if dt.date.fromisoformat(e["date"]).isoformat() <= until:
                raise Stop("%s reports earnings on %s, before the trade could end on %s" % (x, e["date"], until))
        seen.add(x)
        ok.append(dict(symbol=x, setup=od["setup"], stop_pct=sp, target_r=tr, max_hold=mh, why=od["why"], sceptic=od["sceptic"]))
        for sh in s["shadows"]:
            if sh["for_session"] == day and sh["symbol"] == x and sh["setup"] == od["setup"]:
                sh["taken"] = True
    eq = b["equity"][-1] if b["equity"] else START
    roles = {k: str(v) for k, v in d["roles"].items()}
    fd = s.get("feeds") or {}
    roles["data"] = ("%d of %d price feeds are complete to the last close. " % (fd["ok"], fd["total"]) if fd.get("for_session") == day
                     else "Price feeds were not checked for this decision. ") + "%d setups flagged." % sum(x["for_session"] == day for x in s["shadows"])
    roles["risk"] = ("Passed %d order(s). Most we can lose at the stops: $%.2f." % (
        len(ok), sum(risk_size(eq, b["cash"], o["stop_pct"]) * o["stop_pct"] for o in ok))) if ok else "Nothing to check. No money at risk in new trades."
    rec = dict(for_session=day, locked_at=now.isoformat(timespec="minutes"), at_utc=now.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), orders=ok, roles=roles,
               playbook=s["playbook"][-1]["version"], sources=d.get("sources", []))
    if not ok:
        rec["no_trade_reason"] = d["no_trade_reason"]
    s["pending"] = dict(for_session=day, orders=ok)
    s["decisions"].append(rec)
    return rec


def lesson(s, d):
    """status: idea (not enough data), supported, or rejected. 'supported' needs 30 results and t of 2 or more."""
    if d.get("status") not in ("idea", "supported", "rejected"):
        raise Stop("status must be idea, supported or rejected")
    if not d.get("text") or not d.get("evidence"):
        raise Stop("a lesson needs text and evidence")
    if d["status"] == "supported":
        got = scores(s)["setups"].get(d.get("setup"), {})
        if got.get("n", 0) < 30 or abs(got.get("t") or 0) < 2:
            raise Stop("not enough evidence to call this supported: it needs 30 forward results and a t-score of 2")
    today = dt.datetime.now(NY).date().isoformat()
    for old in s["lessons"]:
        if old["id"] == d.get("id"):
            old.setdefault("history", []).append(dict(date=old["date"], status=old["status"], evidence=old["evidence"]))
            old.update(text=d["text"], status=d["status"], evidence=d["evidence"], date=today)
            return old
    new = dict(id="L%d" % (len(s["lessons"]) + 1), date=today, text=d["text"], status=d["status"], evidence=d["evidence"])
    s["lessons"].append(new)
    return new


def scores(s):
    done = [x for x in s["shadows"] if "r" in x]
    pick = lambda f: summary([(x["for_session"], x["r"]) for x in done if f(x)])
    return dict(setups={k: pick(lambda x, k=k: x["setup"] == k) for k in SETUPS},
                taken=pick(lambda x: x.get("taken")), passed=pick(lambda x: not x.get("taken")))


# ---------------------------------------------------------------- commands
def new_state(now):
    start = next_session(last_finished(now))
    if now >= dt.datetime.combine(dt.date.fromisoformat(start), dt.time(9, 30), NY):
        start = next_session(start)
    return dict(version=1, start_session=start, sessions=[], pending=None, decisions=[], shadows=[], lessons=[],
                books={k: dict(id=k, name=v, cash=START, positions=[], trades=[], equity=[]) for k, v in BOOKS.items()},
                playbook=[dict(version=1, date=start, change="Starting rules",
                               rules=["Only trade setups the screen flagged",
                                      "Sit out when a setup has not beaten the same trade taken on any day",
                                      "No new trade in a stock that reports earnings before the time limit",
                                      "News needs a company filing or two independent sources",
                                      "Default exit: stop 1.5 average daily ranges away, target 1.5 times the risk, five days at most"])],
                limits=LIMITS, cost=COST, start=START, setups=SETUPS)


def settle(s, now):
    upto_day, day, todo = last_finished(now), upcoming(s), []
    while day <= upto_day:
        todo.append(day)
        day = next_session(day)
    if not todo:
        return []
    data = fetch_daily(UNIVERSE, upto_day)
    # Half days and unscheduled closures: trust SPY's own calendar, and stop if it disagrees with ours.
    have = {r[0] for r in data["SPY"]}
    if [d for d in todo if d not in have]:
        raise Stop("no SPY price yet for %s. Nothing was changed." % ", ".join(d for d in todo if d not in have))
    held = [(p, p["opened"], p["symbol"]) for b in s["books"].values() for p in b["positions"]]
    held += [(x["pos"], x["for_session"], x["symbol"]) for x in s["shadows"] if "pos" in x]
    for p, opened, x in held:
        unsplit(p, opened, x, data)
    for x in {h[2] for h in held}:
        r = [q for q in data[x] if q[0] >= (s["sessions"] or [todo[0]])[-1]]
        for a, b in zip(r, r[1:]):
            if not 0.6 < b[1] / a[4] < 1.6:
                raise Stop("%s jumped more than 40%% on %s: check for a share split before settling" % (x, b[0]))
    bars5 = fetch_5m(STOCKS, "5d" if len(todo) <= 3 else "60d")
    for day in todo:
        gone = [x for x in STOCKS if not bars5[x].get(day)]
        if len(gone) > 2 or "SPY" in gone:
            raise Stop("5-minute prices are missing for %s on %s. Nothing was changed; try again later." % (", ".join(gone), day))
    for day in todo:
        play_session(s, day, data, bars5)
    return todo


def brief(s, now):
    day = upcoming(s)
    if last_finished(now) >= day:
        raise Stop("run settle first")
    if next_session(last_finished(now)) != day:
        raise Stop("the session before %s has not finished yet; run this after 16:20 New York time" % day)
    data = fetch_daily(UNIVERSE, last_finished(now))
    late = [x for x in UNIVERSE if data[x][-1][0] != last_finished(now)]
    s["feeds"] = dict(for_session=day, ok=len(UNIVERSE) - len(late), total=len(UNIVERSE))
    if late:
        raise Stop("prices for %s stop before %s; try again later" % (", ".join(late), last_finished(now)))
    hist, out = track_record(data), []
    known = {(x["symbol"], x["setup"]) for x in s["shadows"] if x["for_session"] == day}
    for x in STOCKS:
        r = data[x]
        c = [q[4] for q in r]
        for k in setups_at(r):
            sp = round(template_stop(r), 4)
            out.append(dict(symbol=x, setup=k, close=round(c[-1], 2), day=round(c[-1] / c[-2] - 1, 4), month=round(c[-1] / c[-22] - 1, 4),
                            above_200d=round(c[-1] / (sum(c[-200:]) / 200) - 1, 4), rsi2=round(rsi(c[-60:], 2)), rsi14=round(rsi(c[-120:], 14)), stop_pct=sp))
            if (x, k) not in known:
                s["shadows"].append(dict(symbol=x, setup=k, for_session=day, stop_pct=sp))
    s["history"] = hist
    q = data["SPY"]
    m = [z[4] for z in q]
    return dict(for_session=day, prices_to=q[-1][0], spy=dict(close=round(m[-1], 2), day=round(m[-1] / m[-2] - 1, 4), month=round(m[-1] / m[-22] - 1, 4),
                above_200d=round(m[-1] / (sum(m[-200:]) / 200) - 1, 4)), candidates=out, track_record_5y=hist, forward=scores(s), blocked=blocks(s),
                open=s["books"]["council"]["positions"], playbook=s["playbook"][-1], lessons=s["lessons"])


def report(s):
    n = len(s["sessions"])
    out = ["%d session(s), last %s" % (n, s["sessions"][-1] if n else "none yet")]
    for b in s["books"].values():
        e = b["equity"][-1] if b["equity"] else START
        out.append("  %-24s $%7.2f  %+.2f%%  %d closed, %d open" % (b["name"], e, e / START * 100 - 100, len(b["trades"]), len(b["positions"])))
    return "\n".join(out + [json.dumps(scores(s))])


def worst_fall(values):
    peak, worst = START, 0.0
    for v in values:
        peak = max(peak, v)
        worst = min(worst, v / peak - 1)
    return round(worst, 4)


def check(s):
    """Is this ledger whole? Raises Stop with the first problem found."""
    days = s["sessions"]
    if days != sorted(set(days)):
        raise Stop("sessions are out of order or repeated")
    for k, b in s["books"].items():
        if len(b["equity"]) != len(days):
            raise Stop("%s has %d values for %d sessions" % (k, len(b["equity"]), len(days)))
        if b["cash"] < -0.01:
            raise Stop("%s has negative cash" % k)
        ids = [t["id"] for t in b["trades"]]
        if len(ids) != len(set(ids)):
            raise Stop("%s has a repeated trade" % k)
    if set(s["books"]) != set(BOOKS):
        raise Stop("the list of books has changed")
    return "%d sessions, %d trades, %d decisions" % (len(days), sum(len(b["trades"]) for b in s["books"].values()), len(s["decisions"]))


def backup(path, folder):
    """Dated copy, read back and compared before it counts."""
    s = json.load(open(path))
    note = check(s)
    os.makedirs(folder, exist_ok=True)
    out = os.path.join(folder, "state-%s.json" % (s["sessions"][-1] if s["sessions"] else "start"))
    raw = open(path, "rb").read()
    with open(out, "wb") as f:
        f.write(raw)
    if open(out, "rb").read() != raw:
        raise Stop("the backup does not match the ledger")
    return "%s (%s, sha256 %s)" % (out, note, hashlib.sha256(raw).hexdigest())


def save(path, s):
    s["updated"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="minutes")
    s["scores"] = scores(s)
    for b in s["books"].values():
        b["worst_fall"] = worst_fall(b["equity"])
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(s, f, separators=(",", ":"))
    os.replace(tmp, path)


def main(a):
    if len(a) < 2 or a[0] not in ("init", "settle", "brief", "decide", "lesson", "report", "check", "backup"):
        print(__doc__)
        return 2
    cmd, path, now = a[0], a[1], dt.datetime.now(NY)
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    lock = open(path + ".lock", "w")
    fcntl.flock(lock, fcntl.LOCK_EX)      # shared with research.py: one writer at a time
    try:
        if cmd in ("check", "backup"):
            print(check(json.load(open(path))) if cmd == "check" else backup(path, a[2]))
            return 0
        if cmd == "init":
            if os.path.exists(path):
                raise Stop("%s already exists; refusing to overwrite the ledger" % path)
            os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
            s = new_state(now)
            print("First session:", s["start_session"])
        else:
            s = json.load(open(path))
            if cmd == "settle":
                print("Settled:", ", ".join(settle(s, now)) or "nothing new")
            elif cmd == "brief":
                print(json.dumps(brief(s, now), indent=1))
            elif cmd == "decide":
                print(json.dumps(decide(s, json.load(open(a[2])), now), indent=1))
            elif cmd == "lesson":
                print(json.dumps(lesson(s, json.load(open(a[2])))))
            if cmd in ("settle", "report"):
                print(report(s))
        if cmd != "report":
            save(path, s)
        return 0
    except Stop as e:
        print("STOPPED:", e)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
