#!/usr/bin/env python3
"""Buy and sell cards. Pure code: agents can block a card, never create one, resize it or raise its grade.

  signals.py make   STATE REVIEW.json   build the cards for the next session (after `engine.py brief`, before the open)
  signals.py update STATE               play every settled session (after `engine.py settle`)
  signals.py exit   STATE FILE.json     sell early at the next open, for a confirmed event only
  signals.py today  STATE               what to do now, in plain English
  signals.py verify                     replay 2025 onwards day by day and compare with the backtest

REVIEW  {SYMBOL: {sceptic: best argument against, earnings: {date, source}, block?: reason}}   every flagged symbol needs one
EXIT    {id, kind: halt|takeover|delisting|earnings_moved, reason, source: https link}

Prices on a card are fixed before the open and never move, except to follow a share split.
A card is bought at the open only if the open is at or below "most to pay". The size assumes that worst price.
"""
import datetime as dt, fcntl, json, math, sys
import engine as g
from engine import COST, LIMITS, NY, START, Stop

HOLD, TARGET_R, ROOM = 5, 1.5, 1 / 3     # sessions held, target in stop distances, how far above the close we will still buy
PASSED = set()                           # setups that passed 20 years and the later-years check. Changed by the owner, in code.
KINDS = ("halt", "takeover", "delisting", "earnings_moved")
WHY = {"breakout": "It just closed at its highest price in 20 days. The bet is that the strength lasts a few more days.",
       "dip": "It fell sharply but is still above its long-term average. The bet is a quick bounce.",
       "reclaim": "It climbed back above its average price of the last 20 days. The bet is that the recovery continues."}


def desk(s):
    return s.setdefault("cards", dict(start=s["sessions"][-1] if s["sessions"] else None, last=s["sessions"][-1] if s["sessions"] else "",
                                      made_for=None, items=[], equity=[]))


# ---------------------------------------------------------------- one card
def levels(close, stop_pct, eq=START):
    cap, stop, target = (round(close * x, 2) for x in (1 + stop_pct * ROOM, 1 - stop_pct, 1 + stop_pct * TARGET_R))
    lose = 1 - stop * (1 - COST) / (cap * (1 + COST))
    amount = math.floor(min(eq * LIMITS["risk_per_trade"] / lose, eq * LIMITS["max_position"]) * 100) / 100
    return dict(ref=close, stop_pct=round(stop_pct, 4), cap=cap, stop=stop, target=target, amount=amount,
                lose=round(amount * lose, 2), gain=round(amount * (target * (1 - COST) / (close * (1 + COST)) - 1), 2))


def simulate(card, bars, late=0):
    """Follow one card through the bars so far. late=1 means the reader bought one session late, by the same rules."""
    if len(bars) <= late:
        return dict(status="waiting")
    o = bars[late][1]
    if o > card["cap"]:
        return dict(status="skipped", closed=bars[late][0], why="It opened at $%.2f, above the most to pay" % o)
    if o <= card["stop"]:
        return dict(status="skipped", closed=bars[late][0], why="It opened at $%.2f, already below the stop" % o)
    if card.get("exit_day") == bars[late][0]:
        return dict(status="skipped", closed=bars[late][0], why="Cancelled before the open")
    pos = dict(entry=o * (1 + COST), stop=card["stop"], target=card["target"], days=0)
    for b in bars[late:]:
        done = (b[1], "early exit") if card.get("exit_day") == b[0] else g.step(pos, b, HOLD - late)
        if done:
            pct = done[0] * (1 - COST) / pos["entry"] - 1
            return dict(status="sold", opened=bars[late][0], closed=b[0], entry=round(pos["entry"], 4), exit=round(done[0], 4), why=done[1],
                        pct=round(pct, 5), r=round(pct / card["stop_pct"], 3), pnl=round(card["amount"] * pct, 4))
    pct = bars[-1][4] * (1 - COST) / pos["entry"] - 1
    return dict(status="open", opened=bars[late][0], entry=round(pos["entry"], 4), days=pos["days"], now=round(bars[-1][4], 2),
                pct=round(pct, 5), pnl=round(card["amount"] * pct, 4))


def sell_by(day):
    for _ in range(HOLD - 1):
        day = g.next_session(day)
    return day


# ---------------------------------------------------------------- history, using the same code
def history(data):
    out = {k: [] for k in [*g.SETUPS, "any_day"]}
    skipped = dict.fromkeys(out, 0)
    for x in g.STOCKS:
        rows = data[x]
        for i in range(200, len(rows) - HOLD):
            kinds = g.setups_at(rows[max(0, i - 259):i + 1]) + (["any_day"] if i % 5 == 0 else [])
            if kinds:
                res = simulate(levels(rows[i][4], g.template_stop(rows[:i + 1][-30:])), rows[i + 1:i + 1 + HOLD])
            for k in kinds:
                if res["status"] == "sold":
                    out[k].append((rows[i + 1][0], res["pct"] * 100))
                else:
                    skipped[k] += 1
    done = {}
    for k, v in out.items():
        q = g.summary(v)
        done[k] = dict(n=q["n"], skipped=skipped[k], **({"avg": q["avg_r"], "win": q["win"], "t": q["t"]} if q["n"] else {}))
    return done


# ---------------------------------------------------------------- grade and safety limits
def results(items, setup=None):
    v = [(c["closed"], c["pct"] * 100) for c in items if c["status"] == "sold" and setup in (None, c["setup"])]
    q = g.summary(v)
    return dict(n=q["n"], **({"avg": q["avg_r"], "win": q["win"], "t": q["t"]} if q["n"] else {}))


def gate(s):
    c = desk(s)
    if not c["equity"]:
        return False
    idx = [START] + s["books"]["index"]["equity"]
    n = len(c["equity"])
    main = [x for x in c["items"] if x["role"] == "main" and x["status"] == "sold"]
    long_enough = (dt.date.fromisoformat(c["last"]) - dt.date.fromisoformat(c["start"])).days >= 90
    return (long_enough and results(c["items"])["n"] >= 100 and len(main) >= 30 and g.worst_fall(c["equity"]) > -LIMITS["total_loss"]
            and c["equity"][-1] / START >= idx[-1] / idx[-1 - n])


def grade(s, setup):
    q = results(desk(s)["items"], setup)
    if q["n"] >= 30 and (q["t"] or 0) <= -2:
        return "Retired"
    return "Practice" if setup not in PASSED else "Ready" if gate(s) else "Promising"


def paused(s):
    e = [START] + desk(s)["equity"]
    if e[-1] <= max(e) * (1 - LIMITS["total_loss"]):
        return "The cards are down 10% or more from their best point. New buys stop until the owner restarts them."
    if len(e) > 1 and e[-1] <= e[-2] * (1 - LIMITS["day_loss"]):
        return "The cards lost 2% or more last session, so they sit out the next one."
    if e[-1] <= e[max(0, len(e) - 6)] * (1 - LIMITS["week_loss"]):
        return "The cards are down 5% or more over five sessions, so there are no new buys."


# ---------------------------------------------------------------- make
def objection(sym, rv, day):
    """Why this card may not be bought, or None."""
    if not rv:
        return "Nobody reviewed it"
    if rv.get("block"):
        return str(rv["block"])
    if not str(rv.get("sceptic", "")).strip():
        return "The Sceptic has not given the case against"
    if sym not in g.FUNDS:
        e = rv.get("earnings") or {}
        try:
            when = dt.date.fromisoformat(str(e.get("date"))).isoformat()
        except ValueError:
            return "Its next company results date is not confirmed"
        if not str(e.get("source", "")).startswith("https://") or when < day:
            return "Its next company results date is not confirmed"
        if when <= sell_by(day):
            return "It reports company results on %s, before the trade could end" % when


def build(s, data, flagged, review, day):
    """Cards for one session from data that ends the session before it."""
    c, hist, new = desk(s), s.get("card_history") or {}, {}
    edge = lambda k: hist.get(k, {}).get("avg", 0) - hist.get("any_day", {}).get("avg", 0)
    held = {x["symbol"] for x in c["items"] if x["status"] == "open"}
    slots = LIMITS["max_open"] - sum(x["role"] == "main" and x["status"] == "open" for x in c["items"])
    eq, stop_all = (c["equity"] or [START])[-1], paused(s)
    for sym, setup in sorted(flagged, key=lambda f: (-edge(f[1]), f[0], f[1])):
        if sym in new:
            continue                       # one card per share: the setup with the better record wins
        rows, rv = data[sym], review.get(sym) or {}
        gr = grade(s, setup)
        no = ("Already following a card for it" if sym in held else "This setup has stopped working" if gr == "Retired"
              else objection(sym, rv, day) or stop_all)
        role = "blocked" if no else "main" if slots > 0 else "watch"
        slots -= role == "main"
        new[sym] = dict(id="%s-%s" % (day, sym), symbol=sym, setup=setup, for_session=day, sell_by=sell_by(day), role=role, blocked=no, grade=gr,
                        why_buy=WHY[setup], against=str(rv.get("sceptic", "")), earnings=rv.get("earnings"), made_from=rows[-1][0],
                        status="waiting", **levels(rows[-1][4], g.template_stop(rows[-30:]), eq))
    c["items"] += new.values()
    c["made_for"] = day
    return list(new.values())


def make(s, review, now, data=None):
    c, day = desk(s), g.upcoming(s)
    if now >= dt.datetime.combine(dt.date.fromisoformat(day), dt.time(9, 30), NY):
        raise Stop("%s has already opened. Cards must be made before the open." % day)
    if c["made_for"] == day:
        raise Stop("the cards for %s are already locked in" % day)
    if s["sessions"] and c["last"] != s["sessions"][-1]:
        raise Stop("run signals.py update first")
    if (s.get("feeds") or {}).get("for_session") != day:
        raise Stop("run engine.py brief first")
    upto = g.last_finished(now)
    if g.next_session(upto) != day:
        raise Stop("the session before %s has not finished yet" % day)
    data = data or g.fetch_daily(g.STOCKS, upto)
    flagged = [(x["symbol"], x["setup"]) for x in s["shadows"] if x["for_session"] == day]
    for x, k in flagged:
        if data[x][-1][0] != upto or k not in g.setups_at(data[x]):
            raise Stop("prices for %s changed since the brief; run it again" % x)
    s["card_history"] = history(data)
    return build(s, data, flagged, review, day)


# ---------------------------------------------------------------- update
def rescale(card, data):
    """Follow a share split: the feed rewrites old prices, so compare the close the card was built from."""
    k = g.close_on(data, card["symbol"], card["made_from"]) / card["ref"]
    if abs(k - 1) > 0.05:
        for f in ("ref", "cap", "stop", "target", "entry", "now"):
            if card.get(f):
                card[f] = round(card[f] * k, 4)


def update(s, data=None):
    c = desk(s)
    todo = [d for d in s["sessions"] if d > c["last"]]
    live = lambda: [x for x in c["items"] if x["status"] in ("waiting", "open") or "late" not in x]
    if not todo:
        return []
    data = data or g.fetch_daily(sorted({x["symbol"] for x in live()}), todo[-1])
    for x in live():
        rescale(x, data)
    for day in todo:
        for x in live():
            if x["for_session"] > day:
                continue
            bars = [r for r in data[x["symbol"]] if x["for_session"] <= r[0] <= day]
            want = [d for d in s["sessions"] if x["for_session"] <= d <= day]
            if [b[0] for b in bars] != want:
                raise Stop("%s is missing a price between %s and %s. Nothing was changed; try again later." % (x["symbol"], x["for_session"], day))
            if x["status"] in ("waiting", "open"):
                x.update(simulate(x, bars))
            slow = simulate(x, bars, late=1)
            if slow["status"] in ("sold", "skipped"):
                x["late"] = slow.get("pct")      # None: it could no longer be bought
        main = [x for x in c["items"] if x["role"] == "main"]
        c["equity"].append(round(START + sum(x.get("pnl", 0) for x in main), 4))
        c["last"] = day
        c["start"] = c["start"] or day
    return todo


def exit_early(s, d, now):
    day = g.upcoming(s)
    if now >= dt.datetime.combine(dt.date.fromisoformat(day), dt.time(9, 30), NY):
        raise Stop("%s has already opened" % day)
    x = next((x for x in desk(s)["items"] if x["id"] == d.get("id")), None)
    if not x or x["status"] not in ("open", "waiting"):
        raise Stop("there is no live card with that id")
    if d.get("kind") not in KINDS or not d.get("reason") or not str(d.get("source", "")).startswith("https://"):
        raise Stop("an early exit needs a confirmed event (%s), a reason and a link" % ", ".join(KINDS))
    x.update(exit_day=day, exit_reason=d["reason"], exit_source=d["source"])
    return x


# ---------------------------------------------------------------- what to do now
def today(s):
    """The instruction for each card, for the next session. The page adds 'too late' once that session has opened."""
    c, day = desk(s), g.upcoming(s)
    out = []
    for x in c["items"]:
        if x["role"] != "main":
            continue
        if x["status"] == "waiting" and x["for_session"] == day:
            do = "CANCEL" if x.get("exit_day") == day else "BUY"
        elif x["status"] == "open":
            do = "SELL_OPEN" if x.get("exit_day") == day else "SELL_CLOSE" if x["sell_by"] == day else "HOLD"
        elif x.get("closed") and x["closed"] == c["last"]:
            do = "SOLD" if x["status"] == "sold" else "SKIPPED"
        else:
            continue
        out.append(dict(id=x["id"], do=do))
    return dict(for_session=day, made=c["made_for"] == day, items=out, paused=paused(s))


def scoreboard(s):
    items = desk(s)["items"]
    late = [(x["closed"], x["late"] * 100) for x in items if x["status"] == "sold" and x.get("late") is not None]
    q = g.summary(late)
    return dict({r: results([x for x in items if x["role"] == r]) for r in ("main", "watch", "blocked")}, all=results(items),
                late=dict(n=q["n"], **({"avg": q["avg_r"], "win": q["win"]} if q["n"] else {})))


def store(path, s):
    s["today"], s["card_scores"] = today(s), scoreboard(s)
    g.save(path, s)


# ---------------------------------------------------------------- the phase 3 check
def verify(data, first="2025-01-01"):
    """Live path, one day at a time with the future cut off, against the backtest on the same cards."""
    days = [r[0] for r in data["SPY"] if r[0] >= first]
    s = g.new_state(dt.datetime.combine(dt.date.fromisoformat(days[0]), dt.time(18), NY))
    s["cards"] = dict(start=days[0], last=days[0], made_for=None, items=[], equity=[])
    s["sessions"] = [days[0]]
    index = {x: {r[0]: i for i, r in enumerate(data[x])} for x in g.STOCKS}
    real_next, g.next_session = g.next_session, lambda d: days[min(days.index(d) + 1, len(days) - 1)]     # past holidays come from the data
    try:
        for prev, day in zip(days, days[1:]):
            cut = {x: data[x][max(0, index[x][prev] - 299):index[x][prev] + 1] for x in g.STOCKS}
            flagged = [(x, k) for x in g.STOCKS for k in g.setups_at(cut[x])]
            build(s, cut, flagged, {x: dict(sceptic="replay", block="replay" if x not in g.FUNDS else None) for x in g.STOCKS}, day)
            s["sessions"].append(day)
            seen = {x: data[x][max(0, index[x][day] - 299):index[x][day] + 1] for x in g.STOCKS}
            update(s, seen)
    finally:
        g.next_session = real_next
    same = diff = 0
    for x in s["cards"]["items"]:
        rows, i = data[x["symbol"]], index[x["symbol"]][x["made_from"]]
        if i + HOLD >= len(rows):
            continue
        want = simulate(levels(rows[i][4], g.template_stop(rows[:i + 1][-30:])), rows[i + 1:i + 1 + HOLD])
        keys = ("status", "opened", "closed", "entry", "exit", "why", "pct")
        ok = all(want.get(k) == x.get(k) for k in keys)
        same, diff = same + ok, diff + (not ok)
    return dict(sessions=len(days) - 1, cards=same + diff, same=same, different=diff, state=s)


def main(a):
    if not a or a[0] not in ("make", "update", "exit", "today", "verify") or (len(a) < 2 and a[0] != "verify"):
        print(__doc__)
        return 2
    now = dt.datetime.now(NY)
    try:
        if a[0] == "verify":
            data = g.fetch_daily(g.STOCKS, g.last_finished(now))
            v = verify(data)
            v.pop("state")
            print(json.dumps(v), json.dumps(history(data), indent=1))
            return int(v["different"] > 0)
        lock = open(a[1] + ".lock", "w")
        fcntl.flock(lock, fcntl.LOCK_EX)
        s = json.load(open(a[1]))
        if a[0] == "make":
            print(json.dumps(make(s, json.load(open(a[2])), now), indent=1))
        elif a[0] == "update":
            print("Updated:", ", ".join(update(s)) or "nothing new")
        elif a[0] == "exit":
            print(json.dumps(exit_early(s, json.load(open(a[2])), now), indent=1))
        print(json.dumps(today(s)))
        if a[0] != "today":
            store(a[1], s)
        return 0
    except Stop as e:
        print("STOPPED:", e)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
