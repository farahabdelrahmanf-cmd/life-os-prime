import datetime as dt, random, statistics, unittest
import engine as g, research as r
from test_engine import NOW, rows

DAY = "2026-12-28"


def state():
    return g.new_state(NOW)


def items():
    return [dict(chair=c, lens=l, question="What about %s?" % c, why="w") for c, l in
            zip(r.CHAIRS, ("past", "present", "past", "future", "present"))]


def note(q, **k):
    return dict(dict(question_id=q, finding="f", against="a", confidence="low", sources=["https://x.org"], limits="l", next_question="n"), **k)


def walk(seed, n=6000, planted=False):
    """Random prices from 2004; planted=True adds a real rise in the five days after any 5% three-day fall."""
    rnd, d, p, c, out, push = random.Random(seed), dt.date(2004, 1, 5), 100.0, [], [], 0
    while len(out) < n:
        if d.weekday() < 5:
            o = p
            p *= 1 + rnd.gauss(0.0002, 0.012) + (0.008 if push > 0 else 0)
            push -= 1
            c.append(p)
            if planted and len(c) > 3 and c[-1] / c[-4] - 1 <= -0.05:
                push = 5
            out.append((d.isoformat(), o, max(o, p) * 1.002, min(o, p) * 0.998, p))
        d += dt.timedelta(days=1)
    return out


class Desk(unittest.TestCase):
    def test_a_full_day(self):
        s = state()
        with self.assertRaises(g.Stop):
            r.agenda(s, items()[:4], DAY)
        qs = r.agenda(s, items(), DAY)
        with self.assertRaises(g.Stop):
            r.agenda(s, items(), "2026-12-29")
        mt = dict(summary="s", decisions=["d"], challenges=[{"from": a, "to": b, "challenge": "c", "answer": "a", "outcome": "defended"}
                                                            for a, b in zip(r.CHAIRS, r.CHAIRS[1:] + r.CHAIRS[:1])])
        with self.assertRaises(g.Stop):
            r.meeting(s, mt, DAY)
        for q in qs:
            r.memo(s, note(q["id"]), DAY)
        with self.assertRaises(g.Stop):
            r.meeting(s, dict(mt, challenges=mt["challenges"][:4]), DAY)
        with self.assertRaises(g.Stop):
            r.meeting(s, dict(mt, corrections=[dict(chair="nobody", finding="new")]), DAY)
        r.meeting(s, dict(mt, corrections=[dict(chair="risk", finding="new")]), DAY)
        self.assertEqual(len(s["research"]["meetings"]), 1)
        m = next(x for x in s["research"]["memos"] if x["chair"] == "risk")
        self.assertEqual((m["finding"], m["first_finding"]), ("new", "f"))

    def test_memos_need_sources_and_a_counter_case(self):
        s = state()
        q = r.agenda(s, items(), DAY)[0]["id"]
        for bad in (dict(sources=[]), dict(sources=["my memory"]), dict(sources=["T9"]), dict(against=""), dict(confidence="high"), dict(confidence="sure")):
            with self.assertRaises(g.Stop):
                r.memo(s, note(q, **bad), DAY)


class Forecasts(unittest.TestCase):
    def test_scored_against_the_base_rate(self):
        s, data = state(), {"SPY": rows([])}
        f = r.forecast("market", dict(symbol="SPY", side="above", level=101, by="2026-12-30", prob=0.9), data, DAY, DAY)
        self.assertEqual(f["base"], 0.02)
        r.desk(s)["forecasts"].append(f)
        self.assertEqual(r.resolve(s, data, "2026-12-29"), [])
        data["SPY"] += [("2026-12-29", 100, 100, 100, 100), ("2026-12-30", 102, 102, 102, 102)]
        self.assertTrue(r.resolve(s, data, "2026-12-30")[0]["hit"])
        self.assertGreater(r.forecast_scores(s)["market"]["edge"], 0.9)

    def test_refuses_holidays_and_far_dates(self):
        for by in ("2027-01-01", "2027-06-01", DAY):
            with self.assertRaises(g.Stop):
                r.forecast("risk", dict(symbol="SPY", side="above", level=101, by=by, prob=0.5), {"SPY": rows([])}, DAY, DAY)


class Lab(unittest.TestCase):
    idea = dict(chair="market", signal="drop", params=dict(days=3, size=0.05), hold=5, why="w")

    def test_finds_a_planted_edge_and_then_tests_it_once(self):
        s, data = state(), {str(i): walk(i, planted=True) for i in range(6)}
        self.assertEqual(r.lab(s, self.idea, data, DAY)["verdict"], "earned a final test")
        self.assertEqual(r.lab(s, dict(self.idea, stage="final"), data, DAY)["verdict"], "passed the sealed test")
        with self.assertRaises(g.Stop):
            r.lab(s, dict(self.idea, stage="final"), data, DAY)

    def test_random_prices_do_not_pass(self):
        s, data = state(), {str(i): walk(100 + i) for i in range(6)}
        got = [r.lab(s, dict(self.idea, hold=h), data, DAY)["verdict"] for h in (2, 3, 5, 8, 13)]
        self.assertEqual(set(got), {"failed"})
        with self.assertRaises(g.Stop):
            r.lab(s, dict(self.idea, stage="final"), data, DAY)

    def test_explore_never_sees_the_sealed_years(self):
        a = {"x": walk(3)}
        b = {"x": [x if x[0] < r.SPLIT else (x[0], 1, 1, 1, 1) for x in a["x"]]}
        p = self.idea["params"]
        self.assertEqual(r.run_idea(a, "drop", p, 5, "explore"), r.run_idea(b, "drop", p, 5, "explore"))

    def test_signals_ignore_the_future(self):
        w = walk(5, 900)
        for sig, p in (("breakout", dict(n=20)), ("dip", dict(n=2, level=10, trend=1)), ("trend", dict(n=50)),
                       ("momentum", dict(n=120, least=0)), ("drop", dict(days=3, size=.03))):
            self.assertEqual([i for i in r.signals(w, sig, p) if i < 600], r.signals(w[:600], sig, p))

    def test_flukes_stay_under_five_percent_however_many_ideas(self):
        slip = [1 - statistics.NormalDist().cdf(r.pass_mark(k)) for k in range(1, 2001)]
        self.assertLess(sum(slip), 0.05)

    def test_the_bar_rises_with_every_idea(self):
        s, data = state(), {"x": walk(1)}
        bars = [r.lab(s, dict(self.idea, hold=h), data, DAY)["bar"] for h in range(1, 9)]
        self.assertGreater(bars[-1], bars[0])


if __name__ == "__main__":
    unittest.main()
