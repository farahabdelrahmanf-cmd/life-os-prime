import datetime as dt, math, random, unittest
import ideas as t


def fake(n=900, seed=1, drift=0.0003, flat=False):
    rnd, d, days = random.Random(seed), dt.date(2015, 1, 1), []
    while len(days) < n:
        if d.weekday() < 5:
            days.append(d.isoformat())
        d += dt.timedelta(days=1)
    raw = {}
    for s in {x for v in t.NEEDS.values() for x in v}:
        p, rows = 100.0, {}
        for x in days:
            o = p * (1 if flat else math.exp(rnd.gauss(0, 0.004)))
            p = o * (1 if flat else math.exp(rnd.gauss(drift, 0.012)))
            rows[x] = (o, p, rnd.choice([1, 1, 1, 5]))
        raw[s] = rows
    return t.Market(*t.align(raw, days))


class Ideas(unittest.TestCase):
    def test_no_rule_can_see_the_future(self):
        """Scramble every price after day 700: values up to day 700 must not move."""
        m, n = fake(), fake()
        for s in n.data:
            for i in range(701, 900):
                n.data[s][i] = tuple(v * 3 if i % 2 else v / 3 for v in m.data[s][i])
        n = t.Market(n.days, n.data)
        for k in t.NAMES:
            self.assertEqual(t.account(m, k, 300, 899, 0.001)[0][:401], t.account(n, k, 300, 899, 0.001)[0][:401], k)

    def test_flat_prices_lose_exactly_the_costs(self):
        m = fake(flat=True)
        for k in t.NAMES:
            eq, trades = t.account(m, k, 300, 899, 0.0)
            self.assertAlmostEqual(eq[-1], 1.0, places=9)
            self.assertLess(t.account(m, k, 300, 899, 0.01)[0][-1], 1.0 + 1e-9)
        self.assertAlmostEqual(t.account(m, 8, 300, 899, 0.001)[0][-1], 0.999 ** 1200, places=9)

    def test_always_in_equals_holding(self):
        m = fake()
        t.RULES[99] = lambda m, i, now: {"SPY": 1.0}
        t.MONTHLY.add(99)
        try:
            a = t.account(m, 99, 300, 899, 0.001)[0]
        finally:
            del t.RULES[99]
            t.MONTHLY.discard(99)
        for x, y in zip(a, t.hold(m, {"SPY": 1.0}, 300, 899, 0.001)):
            self.assertAlmostEqual(x, y, places=9)

    def test_turn_of_month_holds_four_sessions(self):
        m = fake()
        now, inside = {}, []
        for i in range(300, 899):
            now = t.r11(m, i, now)
            if now:
                inside.append(m.days[i + 1])
        may = [d for d in inside if "2016-05-25" <= d <= "2016-06-10"]
        self.assertEqual(may, ["2016-05-31", "2016-06-01", "2016-06-02", "2016-06-03"])

    def test_jump_sells_after_forty_sessions_and_holds_two(self):
        m, j, now, held = fake(), t.Jump(), {}, []
        for i in range(300, 899):
            now = j(m, i, now)
            self.assertLessEqual(len(now), 2)
            held += [i - x for x in j.since.values()]
        self.assertEqual(max(held), 39)

    def test_matched_mix_has_the_same_worst_fall(self):
        m = fake()
        spy = t.hold(m, {"SPY": 1.0}, 300, 899, 0)
        w, r = t.matched(spy, t.fall(spy) / 2)
        self.assertAlmostEqual(t.fall(r), t.fall(spy) / 2, places=6)
        self.assertTrue(0 < w < 1)

    def test_luck_check_is_fair(self):
        """With no real edge, about one in ten should look better than 10%."""
        low = 0
        for s in range(60):
            r = random.Random(s)
            v, eq = 1.0, []
            for _ in range(2000):
                v *= math.exp(r.gauss(0, 0.01))
                eq.append(v)
            low += t.luck(eq, [1.0] * 2000, n=300) < 0.1
        self.assertTrue(1 <= low <= 14, low)


if __name__ == "__main__":
    unittest.main()
