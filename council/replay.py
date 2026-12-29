#!/usr/bin/env python3
"""Replay the simple books over the last few years, using the same code that runs the live paper accounts.

  replay.py

The council and the opening-range book are left out: past AI decisions do not exist and 5-minute prices go back only 60 days.
Idle cash earns nothing, as it would at most brokers on a US$100 account.
"""
import datetime as dt, statistics as st
import engine as g


def replay(data, days):
    s = g.new_state(dt.datetime.combine(dt.date.fromisoformat(days[0]), dt.time(18), g.NY))
    for d in days:
        g.play_session(s, d, data, {})
    return s


def stats(eq, bench):
    r, b = ([y / x - 1 for x, y in zip([g.START] + e, e)] for e in (eq, bench))
    var = st.pvariance(b)
    beta = sum((x - st.mean(r)) * (y - st.mean(b)) for x, y in zip(r, b)) / len(r) / var if var else 0
    return dict(year=(eq[-1] / g.START) ** (252 / len(eq)) - 1, worst=g.worst_fall(eq), beta=beta)


def main():
    last = g.last_finished(dt.datetime.now(g.NY))
    data = g.fetch_daily(g.UNIVERSE, last)
    days = [r[0] for r in data["SPY"]][252:]
    s = replay(data, days)
    print("%s to %s, %d sessions" % (days[0], days[-1], len(days)))
    for k in ("index", "trend", "dip", "rotate"):
        b = s["books"][k]
        x = stats(b["equity"], s["books"]["index"]["equity"])
        print("%-18s %+6.2f%% a year  worst fall %6.1f%%  market exposure %.2f  %d trades" % (b["name"], x["year"] * 100, x["worst"] * 100, x["beta"], len(b["trades"])))
    res = g._chart("SPY", "range=5y&interval=1d&events=div")
    adj = {dt.datetime.fromtimestamp(t, g.NY).date().isoformat(): v for t, v in zip(res["timestamp"], res["indicators"]["adjclose"][0]["adjclose"])}
    i = [r[0] for r in data["SPY"]].index(days[0])
    first = data["SPY"][i]
    known = adj[days[-1]] / adj[days[0]] * first[4] / first[1] - 1
    print("Check: index book %+.2f%%, Yahoo's own dividend-adjusted return %+.2f%%" % (s["books"]["index"]["equity"][-1] - 100, known * 100))


if __name__ == "__main__":
    main()
