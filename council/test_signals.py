import datetime as dt, unittest
import engine as g, signals as c
from test_engine import DAYS, NOW, market, ready, rows

OKAY = dict(sceptic="s", earnings=dict(date="2027-01-29", source="https://x.org"))
CARD = dict(c.levels(100.0, 0.03), stop_pct=0.03)          # cap 101, stop 97, target 104.5


def bars(*b):
    return [(DAYS[i], *x) for i, x in enumerate(b)]


def desk(**special):
    s = ready("AAPL")
    s["feeds"] = dict(for_session=DAYS[0], ok=28, total=28)
    c.desk(s)
    return s


def made(review=None, flagged=(("AAPL", "dip"),), s=None):
    s = s or desk()
    return s, c.build(s, market(), list(flagged), review if review is not None else {"AAPL": OKAY}, DAYS[0])


class Card(unittest.TestCase):
    def test_worst_fill_never_risks_more_than_one_percent(self):
        for close in (3.17, 57.6, 736.27):
            for sp in (0.005, 0.03, 0.08):
                x = c.levels(close, sp)
                self.assertLessEqual(x["lose"], 1.0)
                self.assertLessEqual(x["amount"], 50)
                self.assertLess(x["stop"], x["cap"])
                self.assertLess(x["cap"], x["target"])

    def test_skips_a_price_above_the_most_to_pay(self):
        self.assertEqual(c.simulate(CARD, bars((101.01, 103, 100, 102)))["status"], "skipped")
        self.assertEqual(c.simulate(CARD, bars((101.0, 103, 100, 102)))["status"], "open")

    def test_skips_an_open_below_the_stop(self):
        self.assertEqual(c.simulate(CARD, bars((96, 99, 95, 98)))["status"], "skipped")

    def test_stop_counts_first_when_a_day_touches_both(self):
        self.assertEqual(c.simulate(CARD, bars((100, 105, 96, 100)))["why"], "stop")

    def test_gap_past_the_stop_sells_at_the_open(self):
        r = c.simulate(CARD, bars((100, 101, 99, 100), (90, 91, 89, 90)))
        self.assertEqual((r["exit"], r["why"]), (90, "gapped through the stop"))

    def test_time_is_up_on_the_sell_by_session(self):
        flat = bars(*[(100, 101, 99, 100)] * 4) + [("2027-01-05", 100, 101, 99, 100.5)]
        self.assertEqual(c.sell_by(DAYS[0]), "2027-01-05")         # skips New Year's Day and the weekend
        r = c.simulate(CARD, flat)
        self.assertEqual((r["closed"], r["why"], r["exit"]), ("2027-01-05", "time limit", 100.5))

    def test_a_late_reader_is_scored_at_the_later_price(self):
        b = bars((100, 101, 99, 100), (102, 103, 101, 102))
        self.assertEqual(c.simulate(CARD, b, late=1)["status"], "skipped")


class Make(unittest.TestCase):
    def test_earnings_inside_the_trade_blocks_it(self):
        for e in (None, dict(date="2027-01-05", source="https://x.org"), dict(date="2027-01-29", source="a hunch"), dict(date="2026-01-29", source="https://x.org")):
            _, x = made({"AAPL": dict(sceptic="s", earnings=e)})
            self.assertEqual(x[0]["role"], "blocked")
        self.assertEqual(made()[1][0]["role"], "main")

    def test_unreviewed_or_blocked_is_not_a_buy(self):
        self.assertEqual(made({})[1][0]["role"], "blocked")
        self.assertEqual(made({"AAPL": dict(OKAY, block="Fraud inquiry")})[1][0]["blocked"], "Fraud inquiry")

    def test_agents_cannot_change_price_size_or_grade(self):
        a, b = made()[1][0], made({"AAPL": dict(OKAY, amount=99, grade="Ready", cap=999, stop=1)})[1][0]
        self.assertEqual(a, b)
        self.assertEqual(a["grade"], "Practice")

    def test_two_main_cards_at_most_and_one_per_share(self):
        f = [("AAPL", "dip"), ("AAPL", "reclaim"), ("MSFT", "dip"), ("KO", "dip")]
        _, x = made({k: OKAY for k in ("AAPL", "MSFT", "KO")}, f)
        self.assertEqual([y["role"] for y in x], ["main", "main", "watch"])

    def test_locked_before_the_open_and_only_once(self):
        s = desk()
        s["shadows"] = []
        with self.assertRaises(g.Stop):
            c.make(s, {}, dt.datetime(2026, 12, 29, 9, 30, tzinfo=g.NY), market())
        c.make(s, {}, NOW, {k: v[:-4] for k, v in market().items()})
        with self.assertRaises(g.Stop):
            c.make(s, {}, NOW, market())

    def test_pauses_after_a_ten_percent_fall(self):
        s = desk()
        s["cards"]["equity"] = [100, 95, 95, 95, 95, 95, 95, 89.9]
        self.assertEqual(made(s=s)[1][0]["role"], "blocked")


class Follow(unittest.TestCase):
    def play(self, s, n, **special):
        s["sessions"] = DAYS[:n]
        return c.update(s, market(**special))

    def test_buy_hold_sell_messages(self):
        s, _ = made()
        do = lambda: [i["do"] for i in c.today(s)["items"]]
        self.assertEqual(do(), ["BUY"])
        self.play(s, 1)
        self.assertEqual(do(), ["HOLD"])
        self.play(s, 4)
        self.assertEqual(do(), ["SELL_CLOSE"])

    def test_running_twice_changes_nothing(self):
        import copy
        s, _ = made()
        self.play(s, 2)
        a = copy.deepcopy(s)
        self.assertEqual(self.play(s, 2), [])
        self.assertEqual(a, s)

    def test_catching_up_equals_going_daily(self):
        a, b = made()[0], made()[0]
        for n in (1, 2, 3, 4):
            self.play(a, n)
        self.play(b, 4)
        self.assertEqual(a["cards"], b["cards"])

    def test_missing_price_stops(self):
        s, _ = made()
        s["sessions"] = DAYS[:2]
        m = market()
        m["AAPL"] = [r for r in m["AAPL"] if r[0] != DAYS[0]]
        with self.assertRaises(g.Stop):
            c.update(s, m)

    def test_share_split_moves_every_price_together(self):
        s, _ = made()
        self.play(s, 1)
        half = market()
        half["AAPL"] = [(r[0], *(v / 2 for v in r[1:])) for r in half["AAPL"]]
        s["sessions"] = DAYS[:2]
        c.update(s, half)
        x = s["cards"]["items"][0]
        self.assertEqual(x["status"], "open")
        self.assertAlmostEqual(x["stop"], 0.5 * c.levels(100.0, x["stop_pct"])["stop"], places=2)
        self.assertLess(abs(x["pct"]), 0.01)

    def test_early_exit_needs_a_confirmed_event(self):
        s, x = made()
        self.play(s, 1)
        now = dt.datetime(2026, 12, 29, 18, tzinfo=g.NY)
        for bad in (dict(kind="hunch", reason="r", source="https://x.org"), dict(kind="halt", reason="r", source="rumour")):
            with self.assertRaises(g.Stop):
                c.exit_early(s, dict(bad, id=x[0]["id"]), now)
        c.exit_early(s, dict(id=x[0]["id"], kind="halt", reason="r", source="https://x.org"), now)
        self.assertEqual(c.today(s)["items"][0]["do"], "SELL_OPEN")
        self.play(s, 2)
        self.assertEqual(s["cards"]["items"][0]["why"], "early exit")

    def test_never_ready_without_passing_the_gate(self):
        s, _ = made()
        c.PASSED.add("dip")
        try:
            self.assertEqual(c.grade(s, "dip"), "Promising")
        finally:
            c.PASSED.clear()

    def test_a_losing_setup_is_retired(self):
        s, _ = made()
        s["cards"]["items"] = [dict(setup="dip", status="sold", role="watch", pct=-0.02 - i % 3 / 1000, closed="2027-02-%02d" % (i % 28 + 1)) for i in range(40)]
        self.assertEqual(c.grade(s, "dip"), "Retired")


if __name__ == "__main__":
    unittest.main()
