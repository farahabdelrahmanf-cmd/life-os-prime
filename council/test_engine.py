import copy, datetime as dt, unittest
import engine as g

NOW = dt.datetime(2026, 12, 28, 18, 0, tzinfo=g.NY)
DAYS = ["2026-12-29", "2026-12-30", "2026-12-31", "2027-01-04"]


def rows(last, n=260, base=100.0):
    d, out = dt.date(2026, 12, 28), []
    while len(out) < n:
        if d.weekday() < 5:
            out.append((d.isoformat(), base, base + 1, base - 1, base))
        d -= dt.timedelta(days=1)
    return out[::-1] + last


def market(**special):
    flat = [(d, 100, 101, 99, 100) for d in DAYS]
    return {x: rows(special.get(x, flat)) for x in g.UNIVERSE}


def ready(symbol="AAPL"):
    s = g.new_state(NOW)
    s["shadows"].append(dict(symbol=symbol, setup="dip", for_session=DAYS[0], stop_pct=0.02))
    return s


def order(**k):
    od = dict(symbol="AAPL", setup="dip", stop_pct=0.02, target_r=1.5, max_hold=2, why="w", sceptic="s",
              earnings=dict(date="2027-01-29", source="https://x.org"))
    od.update(k)
    return dict(for_session=DAYS[0], orders=[od], roles=dict(market="m", news="n", sceptic="s", chair="c"))


class Calendar(unittest.TestCase):
    def test_skips_holiday_and_weekend(self):
        self.assertEqual(g.next_session("2026-12-31"), "2027-01-04")
        self.assertEqual(g.next_session("2026-12-24"), "2026-12-28")

    def test_session_counts_only_after_close(self):
        self.assertEqual(g.last_finished(NOW), "2026-12-28")
        self.assertEqual(g.last_finished(NOW.replace(hour=15)), "2026-12-24")


class OneDay(unittest.TestCase):
    def test_both_touched_counts_as_stop(self):
        p = g.enter(100, 0.02, 1)
        self.assertEqual(g.step(p, ("d", 100, 110, 90, 105), 5)[1], "stop")

    def test_gap_fills_at_the_open_not_the_stop(self):
        p = g.enter(100, 0.02, 1)
        self.assertIsNone(g.step(p, ("d", 100, 101, 99, 100), 5))
        px, why = g.step(p, ("d", 90, 91, 89, 90), 5)
        self.assertEqual(px, 90)
        self.assertLess(g.result_r(p, px), -4)

    def test_flat_trade_loses_the_costs(self):
        p = g.enter(100, 0.02, 1)
        px, why = g.step(p, ("d", 100, 101, 99, 100), 1)
        self.assertEqual(why, "time limit")
        self.assertAlmostEqual(g.result_r(p, px), -0.05, places=3)


class Gate(unittest.TestCase):
    def refuse(self, d, s=None, now=NOW):
        s = s or ready()
        before = len(s["decisions"])
        with self.assertRaises(g.Stop):
            g.decide(s, d, now)
        self.assertEqual(len(s["decisions"]), before)

    def test_locks_a_good_decision_once(self):
        s = ready()
        g.decide(s, order(), NOW)
        self.assertTrue(s["shadows"][0]["taken"])
        self.refuse(order(), s)

    def test_refuses_after_the_open(self):
        self.refuse(order(), now=dt.datetime(2026, 12, 29, 9, 30, tzinfo=g.NY))

    def test_refuses_outside_limits(self):
        for bad in (dict(stop_pct=0.2), dict(stop_pct=0.001), dict(target_r=0.5), dict(max_hold=20), dict(symbol="GME"), dict(sceptic="")):
            self.refuse(order(**bad))

    def test_refuses_without_every_role(self):
        d = order()
        del d["roles"]["sceptic"]
        self.refuse(d)

    def test_loss_limits_block_new_trades(self):
        for eq in ([97.9], [99, 98, 97, 96, 95, 94]):
            s = ready()
            s["books"]["council"]["equity"] = eq
            self.refuse(order(), s)

    def test_size_never_exceeds_limits(self):
        self.assertAlmostEqual(g.risk_size(100, 100, 0.04), 25)
        self.assertEqual(g.risk_size(100, 100, 0.005), 50)
        self.assertEqual(g.risk_size(100, 10, 0.02), 10)


class Play(unittest.TestCase):
    def test_stopped_trade_loses_about_one_percent(self):
        s = ready()
        g.decide(s, order(), NOW)
        g.play_session(s, DAYS[0], market(AAPL=[(d, 100, 100, 97, 97) for d in DAYS]), {})
        b = s["books"]["council"]
        self.assertEqual(b["trades"][0]["why"], "stop")
        self.assertAlmostEqual(b["equity"][-1], 99.0, delta=0.05)
        self.assertLess(s["shadows"][0]["r"], -1)
        self.assertIsNone(s["pending"])

    def test_money_adds_up_in_every_book(self):
        s = ready()
        g.decide(s, order(max_hold=2), NOW)
        m = market()
        for d in DAYS:
            g.play_session(s, d, m, {})
        for b in s["books"].values():
            self.assertAlmostEqual(b["cash"] + sum(p["qty"] * 100 for p in b["positions"]), b["equity"][-1], places=3)
            if not b["positions"]:
                self.assertAlmostEqual(100 + sum(t["pnl"] for t in b["trades"]), b["cash"], places=2)
        self.assertEqual(len(s["books"]["index"]["trades"]), 0)
        self.assertEqual({len(b["equity"]) for b in s["books"].values()}, {4})

    def test_total_loss_halts_the_council(self):
        s = ready()
        s["books"]["council"]["cash"] = 89
        g.play_session(s, DAYS[0], market(), {})
        self.assertTrue(g.blocks(s)[0].startswith("Down 10%"))

    def test_missing_price_stops(self):
        m = market()
        m["SPY"] = m["SPY"][:-4]
        with self.assertRaises(g.Stop):
            g.play_session(ready(), DAYS[0], m, {})

    def test_orb_takes_the_break_and_exits(self):
        bars = [(570 + 5 * i, 100, 101, 99, 100) for i in range(78)]
        self.assertIsNone(g.orb_trade(bars))
        bars[10] = (620, 100, 102, 100, 101.5)
        bars[12] = (630, 101, 105, 101, 104.8)
        i, e, stop, out, why, _ = g.orb_trade(bars)
        self.assertEqual((i, e, stop, why), (10, 101.5, 100, "stop"))


class Fresh(unittest.TestCase):
    def test_brief_waits_for_the_close(self):
        s = g.new_state(NOW.replace(hour=15))
        self.assertEqual(s["start_session"], DAYS[0])
        with self.assertRaises(g.Stop):
            g.brief(s, NOW.replace(hour=15))


class Foundations(unittest.TestCase):
    def test_trend_book_holds_only_above_the_average(self):
        s, m = ready(), market()
        g.play_session(s, DAYS[0], m, {})
        self.assertEqual(s["books"]["trend"]["positions"], [])
        up = [(r[0], *(v * (1 + i / 1000) for v in r[1:])) for i, r in enumerate(m["SPY"])]
        s = ready()
        g.play_session(s, DAYS[0], dict(m, SPY=up), {})
        self.assertEqual(len(s["books"]["trend"]["positions"]), 1)

    def test_feed_count_is_never_made_up(self):
        s = ready()
        self.assertIn("not checked", g.decide(s, order(), NOW)["roles"]["data"])
        s = ready()
        s["feeds"] = dict(for_session=DAYS[0], ok=27, total=28)
        self.assertIn("27 of 28", g.decide(s, order(), NOW)["roles"]["data"])

    def test_backup_restores_exactly_and_refuses_a_broken_ledger(self):
        import json, os, tempfile
        with tempfile.TemporaryDirectory() as d:
            p, s = os.path.join(d, "state.json"), ready()
            g.play_session(s, DAYS[0], market(), {})
            g.save(p, s)
            out = g.backup(p, os.path.join(d, "b")).split(" ")[0]
            self.assertEqual(open(out).read(), open(p).read())
            s["books"]["dip"]["equity"].pop()
            json.dump(s, open(p, "w"))
            with self.assertRaises(g.Stop):
                g.backup(p, os.path.join(d, "b"))

    def test_worst_fall(self):
        self.assertEqual(g.worst_fall([110, 99, 120, 108]), -0.1)


class ResearchFixes(unittest.TestCase):
    """Holes the Risk manager found on 29 December."""

    def test_refuses_unknown_or_near_earnings(self):
        for e in (None, dict(date="2027-01-29"), dict(date="", source="https://x.org"), dict(date=DAYS[1], source="https://x.org")):
            with self.assertRaises(g.Stop):
                g.decide(ready(), order(earnings=e), NOW)
        g.decide(ready(), order(earnings=dict(date=g.next_session(DAYS[1]), source="https://x.org")), NOW)

    def test_refuses_a_stop_tighter_than_normal_swings(self):
        with self.assertRaises(g.Stop):
            g.decide(ready(), order(stop_pct=0.006), NOW)


class Audit(unittest.TestCase):
    """Faults the Sceptic found before the first session."""

    def test_split_changes_nothing(self):
        s, m = ready(), market()
        g.decide(s, order(max_hold=5), NOW)
        g.play_session(s, DAYS[0], m, {})
        before = s["books"]["council"]["equity"][-1]
        m["AAPL"] = [(r[0], *(v / 2 for v in r[1:])) for r in m["AAPL"]]
        for p in s["books"]["council"]["positions"]:
            g.unsplit(p, p["opened"], "AAPL", m)
        g.unsplit(s["shadows"][0]["pos"], DAYS[0], "AAPL", m)
        g.play_session(s, DAYS[1], m, {})
        self.assertAlmostEqual(s["books"]["council"]["equity"][-1], before, places=3)
        self.assertNotIn("r", s["shadows"][0])

    def test_dividend_is_paid_only_when_held_overnight(self):
        s, m = ready(), market()
        m["_div"] = {("SPY", DAYS[0]): 2, ("SPY", DAYS[1]): 1}
        g.play_session(s, DAYS[0], m, {})
        a, qty = s["books"]["index"]["equity"][-1], s["books"]["index"]["positions"][0]["qty"]
        g.play_session(s, DAYS[1], m, {})
        self.assertAlmostEqual(s["books"]["index"]["equity"][-1] - a, qty, places=3)      # $1 a share, reinvested
        self.assertLess(a, 100)

    def test_gap_over_target_fills_at_the_open(self):
        p = g.enter(100, 0.05, 1.5)
        g.step(p, ("d", 100, 101, 99, 100), 5)
        self.assertEqual(g.step(p, ("d", 110, 111, 94, 95), 5), (110, "target"))

    def test_orb_gap_through_stop_fills_at_the_open(self):
        bars = [(570 + 5 * i, 100, 101, 99, 100) for i in range(78)]
        bars[10] = (620, 100, 102, 100, 101.5)
        bars[11] = (625, 95, 96, 94, 95)
        self.assertEqual(g.orb_trade(bars)[3], 95)

    def test_missing_intraday_feed_stops(self):
        s, keep = ready(), (g.fetch_daily, g.fetch_5m)
        g.fetch_daily, g.fetch_5m = (lambda a, b: market()), (lambda a, b: {x: {} for x in g.STOCKS})
        try:
            with self.assertRaises(g.Stop):
                g.settle(s, dt.datetime(2026, 12, 29, 18, tzinfo=g.NY))
            self.assertEqual(s["sessions"], [])
        finally:
            g.fetch_daily, g.fetch_5m = keep


class Learning(unittest.TestCase):
    def test_supported_needs_evidence(self):
        s = ready()
        d = dict(text="Dips work", status="supported", setup="dip", evidence="3 wins")
        with self.assertRaises(g.Stop):
            g.lesson(s, d)
        s["shadows"] = [dict(symbol="A", setup="dip", for_session="2026-%02d-%02d" % (1 + i // 28, 1 + i % 28), stop_pct=.02, r=0.5 + (i % 3) / 10)
                        for i in range(40)]
        self.assertEqual(g.lesson(s, d)["status"], "supported")

    def test_update_keeps_history(self):
        s = ready()
        g.lesson(s, dict(text="t", status="idea", evidence="e1"))
        g.lesson(s, dict(id="L1", text="t", status="rejected", evidence="e2"))
        self.assertEqual((len(s["lessons"]), s["lessons"][0]["history"][0]["evidence"]), (1, "e1"))

    def test_setups_ignore_the_future(self):
        r = rows([])
        a = g.setups_at(r)
        self.assertEqual(a, g.setups_at(copy.deepcopy(r)))


if __name__ == "__main__":
    unittest.main()
