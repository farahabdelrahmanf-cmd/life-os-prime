#!/usr/bin/env python3
"""Tests the twelve ideas written down in financial-vault/plans/Twelve trading ideas.md. Standard library only.

  ideas.py explore RESULTS.json        stage 1: every idea, to the end of 2021
  ideas.py later   RESULTS.json        stage 2: ideas that passed stage 1, once only
"""
import concurrent.futures as cf, datetime as dt, json, math, os, random, statistics as st, sys
import engine as g

SPLIT, LOW, SMALL, TRIED = "2022-01-01", 0.001, 0.01, 16
SECTORS = "XLK XLF XLE XLV XLI XLP XLU XLY XLB".split()
SHARES = [x for x in g.STOCKS if x not in g.FUNDS]
NAMES = {1: "Long-term average", 2: "One-year trend", 3: "US or world, else bonds", 4: "Fund rotation", 5: "Steady risk", 6: "Four-way trend",
         7: "Dip in an uptrend", 8: "Day session only", 9: "New highs", 10: "Sector leaders", 11: "Turn of the month", 12: "Jump and drift"}
NEEDS = {1: ["SPY"], 2: ["SPY"], 3: ["SPY", "EFA", "IEF"], 4: ["SPY", "QQQ", "IWM", "EFA", "GLD", "TLT"], 5: ["SPY"], 6: ["SPY", "EFA", "TLT", "GLD"],
         7: ["SPY"], 8: ["SPY"], 9: SECTORS, 10: SECTORS, 11: ["SPY"], 12: SHARES}
WARM = 260


# ---------------------------------------------------------------- data: dividend-adjusted, on SPY's calendar
def load(sym):
    r = g._chart(sym, "period1=0&period2=%d&interval=1d&events=div" % dt.datetime.now().timestamp())
    q, adj = r["indicators"]["quote"][0], r["indicators"]["adjclose"][0]["adjclose"]
    out = {}
    for t, o, c, a, v in zip(r["timestamp"], q["open"], q["close"], adj, q["volume"]):
        if None not in (o, c, a) and c > 0 and o > 0:
            out[dt.datetime.fromtimestamp(t, g.NY).date().isoformat()] = (o * a / c, a, v or 0)
    return sym, out


def fetch():
    syms = sorted({x for v in NEEDS.values() for x in v} | {"SPY"})
    with cf.ThreadPoolExecutor(4) as ex:
        raw = dict(ex.map(load, syms))
    last = g.last_finished(dt.datetime.now(g.NY))
    return align(raw, [d for d in sorted(raw["SPY"]) if d <= last])


def align(raw, days):
    """Lists on one calendar. None before a fund exists; a missing day repeats the last close."""
    out = {}
    for s, rows in raw.items():
        prev, seq = None, []
        for d in days:
            row = rows.get(d)
            prev = row or (prev and (prev[1], prev[1], 0))
            seq.append(prev)
        out[s] = seq
    return days, out


# ---------------------------------------------------------------- rules: what to hold, decided at the close of day i
class Market:
    def __init__(self, days, data):
        self.days, self.data = days, data
        self.close = {s: [r and r[1] for r in v] for s, v in data.items()}

    def month_end(self, i):
        return i + 1 < len(self.days) and self.days[i][:7] != self.days[i + 1][:7]

    def above(self, s, i, n):
        c = self.close[s][i - n + 1:i + 1]
        return None not in c and c[-1] > sum(c) / n

    def gain(self, s, i, n, skip=0):
        a, b = self.close[s][i - n], self.close[s][i - skip]
        return b / a - 1 if a and b else -9


def best(m, names, i, n, skip=0):
    return sorted(names, key=lambda s: -m.gain(s, i, n, skip))


def r1(m, i, now): return {"SPY": 1.0} if m.above("SPY", i, 200) else {}
def r2(m, i, now): return {"SPY": 1.0} if m.gain("SPY", i, 252) > 0 else {}


def r3(m, i, now):
    x = best(m, ["SPY", "EFA"], i, 252)[0]
    return {x if m.gain(x, i, 252) > 0 else "IEF": 1.0}


def r4(m, i, now):
    x = best(m, NEEDS[4], i, 126)[0]
    return {x: 1.0} if m.gain(x, i, 126) > 0 else {}


def r5(m, i, now):
    c = m.close["SPY"][i - 20:i + 1]
    vol = st.stdev(math.log(b / a) for a, b in zip(c, c[1:])) * math.sqrt(252)
    return {"SPY": round(min(1.0, 0.12 / max(vol, 1e-9)), 1)}


def r6(m, i, now): return {s: 0.25 for s in NEEDS[6] if m.above(s, i, 200)}


def r7(m, i, now):
    c = m.close["SPY"]
    if now:
        return {} if c[i] > sum(c[i - 4:i + 1]) / 5 else now
    return {"SPY": 1.0} if m.above("SPY", i, 200) and g.rsi(c[i - 59:i + 1], 2) < 10 else {}


def r9(m, i, now):
    keep = [s for s in now if m.above(s, i, 100)]
    new = [s for s in best(m, SECTORS, i, 126) if s not in keep and None not in m.close[s][i - 249:i + 1] and m.close[s][i] >= max(m.close[s][i - 249:i + 1])]
    return {s: 0.5 for s in (keep + new)[:2]}


def r10(m, i, now): return {s: 1 / 3 for s in best(m, SECTORS, i, 252, 21)[:3]}


def r11(m, i, now):
    d = m.days
    if i + 2 < len(d) and d[i + 1][:7] != d[i + 2][:7]:
        return {"SPY": 1.0}                                    # tomorrow is the last session of the month
    return {} if d[i][:7] == d[i - 2][:7] != d[i - 3][:7] else now      # today was the third session


class Jump:
    """Idea 12 needs to remember when it bought."""
    def __init__(self): self.since = {}

    def __call__(self, m, i, now):
        self.since = {s: t for s, t in self.since.items() if i - t < 40}
        hits = []
        for s in SHARES:
            r = m.data[s][i - 50:i + 1]
            if None not in r and s not in self.since and r[-1][2] >= 2 * st.mean(x[2] for x in r[:-1]) > 0 and m.gain(s, i, 1) >= 0.04:
                hits.append((-m.gain(s, i, 1), s))
        for _, s in sorted(hits)[:2 - len(self.since)]:
            self.since[s] = i
        return {s: 0.5 for s in self.since}


RULES = {1: r1, 2: r2, 3: r3, 4: r4, 5: r5, 6: r6, 7: r7, 9: r9, 10: r10, 11: r11}
MONTHLY = {1, 2, 3, 4, 5, 6, 10}


# ---------------------------------------------------------------- one account
def account(m, idea, a, b, cost):
    """Value at each close from session a to b. Decided at one close, traded at the next open. Trades only when the plan changes."""
    if idea == 8:
        v, eq = 1.0, []
        for i in range(a, b + 1):
            o, c, _ = m.data["SPY"][i]
            v *= (1 - cost) * c / o * (1 - cost)
            eq.append(v)
        return eq, 2 * len(eq)
    rule = Jump() if idea == 12 else RULES[idea]
    cash, held, plan, eq, trades = 1.0, {}, {}, [], 0
    want = first_plan(m, rule, idea, a - 1)
    for i in range(a, b + 1):
        if want != plan:
            v = cash + sum(q * m.data[s][i][0] for s, q in held.items())
            moves = {s: want.get(s, 0) * v - held.get(s, 0) * m.data[s][i][0] for s in {*want, *held}}
            v -= cost * sum(abs(x) for x in moves.values())
            trades += sum(abs(x) > 1e-9 for x in moves.values())
            held = {s: w * v / m.data[s][i][0] for s, w in want.items()}
            cash, plan = v * (1 - sum(want.values())), want
        eq.append(cash + sum(q * m.data[s][i][1] for s, q in held.items()))
        if idea not in MONTHLY or m.month_end(i):
            want = rule(m, i, plan)
    return eq, trades


def first_plan(m, rule, idea, i):
    """Monthly rules start with the plan from the previous month end; the others start in cash."""
    if idea in MONTHLY:
        while not m.month_end(i):
            i -= 1
        return rule(m, i, {})
    return {}


def hold(m, weights, a, b, cost):
    v = (1 - cost * sum(weights.values()))
    q = {s: w * v / m.data[s][a][0] for s, w in weights.items()}
    return [v * (1 - sum(weights.values())) + sum(n * m.data[s][i][1] for s, n in q.items()) for i in range(a, b + 1)]


# ---------------------------------------------------------------- measures
def yearly(eq): return eq[-1] ** (252 / len(eq)) - 1


def fall(eq):
    top, worst = 1.0, 0.0
    for v in eq:
        top = max(top, v)
        worst = min(worst, v / top - 1)
    return worst


def steps(eq): return [math.log(b / a) for a, b in zip([1.0] + eq, eq)]


def mix(spy, w):
    """A constant share w in SPY and the rest in cash, reset daily, no cost: a deliberately easy life for the rival."""
    v, out = 1.0, []
    for x in steps(spy):
        v *= 1 + w * (math.exp(x) - 1)
        out.append(v)
    return out


def matched(spy, worst):
    """The plain SPY and cash mix with the same worst fall."""
    if worst <= fall(spy):
        return 1.0, spy
    lo, hi = 0.0, 1.0
    for _ in range(40):
        w = (lo + hi) / 2
        lo, hi = (w, hi) if fall(mix(spy, w)) > worst else (lo, w)
    return lo, mix(spy, lo)


def luck(eq, rival, n=4000, block=63):
    """How often chance alone gives a lead this big: shuffle blocks of the daily lead after removing its average."""
    d = [x - y for x, y in zip(steps(eq), steps(rival))]
    mean, rnd, k = st.mean(d), random.Random(7), len(d)
    z = [x - mean for x in d] * 2
    cum = [0.0]
    for x in z:
        cum.append(cum[-1] + x)
    m = max(1, k // block)
    hits = 0
    for _ in range(n):
        s = 0.0
        for _ in range(m):
            j = rnd.randrange(k)
            s += cum[j + block] - cum[j]
        hits += s / (m * block) >= mean
    return (hits + 1) / (n + 1)


def judge(m, idea, a, b, cost):
    eq, trades = account(m, idea, a, b, cost)
    spy = hold(m, {"SPY": 1.0}, a, b, cost)
    w, rival = matched(spy, fall(eq))
    y, ys, f, fs, yr = yearly(eq), yearly(spy), fall(eq), fall(spy), yearly(rival)
    A = y > ys
    B = f >= fs * 2 / 3 and y >= ys - 0.01 and y > yr
    out = dict(start=m.days[a], end=m.days[b], year=y, spy_year=ys, worst=f, spy_worst=fs, mix_share=w, mix_year=yr, trades_a_year=trades / len(eq) * 252,
               route="A" if A else "B" if B else None, luck=luck(eq, spy if A else rival))
    if idea == 12:
        own = [s for s in SHARES if m.data[s][a]]
        out["own_list_year"] = yearly(hold(m, {s: 1 / len(own) for s in own}, a, b, cost))
        if y <= out["own_list_year"]:
            out["route"] = None
    return {k: round(v, 4) if isinstance(v, float) else v for k, v in out.items()}


def window(m, idea, stage):
    cut = next(i for i, d in enumerate(m.days) if d >= SPLIT)
    if stage == "later":
        return cut, len(m.days) - 1
    need = ["SPY"] + ([] if idea == 12 else NEEDS[idea])
    first = max(next(i for i, r in enumerate(m.data[s]) if r) for s in need)
    if idea == 12:                                             # start once at least ten of the shares exist
        first = max(first, sorted(next(i for i, r in enumerate(m.data[s]) if r) for s in SHARES)[9])
    return first + WARM, cut - 1


def main(a):
    if len(a) != 2 or a[0] not in ("explore", "later"):
        print(__doc__)
        return 2
    stage, path = a
    res = json.load(open(path)) if os.path.exists(path) else {}
    if stage in res:
        print("STOPPED: the %s test has already been run. One try only." % stage)
        return 1
    if stage == "later" and "explore" not in res:
        print("STOPPED: run explore first")
        return 1
    m = Market(*fetch())
    ids = NAMES if stage == "explore" else [int(i) for i, r in res["explore"].items() if r["low"]["route"]]
    res[stage] = {}
    for i in ids:
        lo, hi = window(m, i, stage)
        res[stage][str(i)] = dict(name=NAMES[i], low=judge(m, i, lo, hi, LOW), small=judge(m, i, lo, hi, SMALL))
    res["bar"] = 0.05 / TRIED
    json.dump(res, open(path, "w"), indent=1)
    for i, r in res[stage].items():
        for k in ("low", "small"):
            x = r[k]
            print("%2s %-24s %-5s %s %6.2f%% v SPY %6.2f%% | fall %6.1f%% v %6.1f%% | mix %3.0f%% earns %5.2f%% | %5.1f trades/yr | luck %.4f | %s" % (
                i, r["name"], k, x["start"][:4], x["year"] * 100, x["spy_year"] * 100, x["worst"] * 100, x["spy_worst"] * 100, x["mix_share"] * 100, x["mix_year"] * 100,
                x["trades_a_year"], x["luck"], "goes through (%s)" % x["route"] if x["route"] else "failed"), "own list %.2f%%" % (x["own_list_year"] * 100) if "own_list_year" in x else "")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
