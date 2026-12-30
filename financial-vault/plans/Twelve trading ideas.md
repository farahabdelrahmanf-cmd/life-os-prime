# Twelve trading ideas, written down before testing

30 December 2026. **This page was committed before any of these tests was run.** The rules and pass marks below do not change afterwards. Code: `council/ideas.py`.

## The ideas

All use end-of-day prices, decide after the close and trade at the next open. Money not invested earns nothing. "Monthly" means decided on the last session of the month.

| # | Name | Rule | Why it might work |
|---|---|---|---|
| 1 | Long-term average | Hold SPY if it is above its 200-day average, checked monthly | Big crashes mostly happen inside downtrends |
| 2 | One-year trend | Hold SPY if it rose over the past 252 sessions, checked monthly | Investors react slowly, so trends persist |
| 3 | US or world, else bonds | Monthly, hold SPY or EFA, whichever did better over 252 sessions. If that one fell, hold IEF | Follows strength, hides in bonds |
| 4 | Fund rotation | Monthly, hold the best of SPY, QQQ, IWM, EFA, GLD, TLT over 126 sessions, or cash if it fell | Leaders tend to keep leading |
| 5 | Steady risk | Monthly, SPY share = 12% / its yearly volatility over 20 sessions, at most 100%, rounded to 10% | Rough markets cluster, and are not better paid |
| 6 | Four-way trend | A quarter each in SPY, EFA, TLT and GLD, each only while above its 200-day average, checked monthly | Different assets fall at different times |
| 7 | Dip in an uptrend | Buy SPY when its 2-day RSI is under 10 and it is above its 200-day average. Sell when it closes above its 5-day average | Short-term panic overshoots |
| 8 | Day session only | Hold SPY from the open to the close each day, never overnight. Stands in for day trading, because free minute prices do not go back far enough | Avoids overnight shocks |
| 9 | New highs | Hold up to two sector funds, half each. Buy at a 250-day high, sell below the 100-day average | New highs attract more buyers |
| 10 | Sector leaders | Monthly, hold the best 3 of 9 sector funds over the past 252 sessions, leaving out the last 21 | Industry trends last |
| 11 | Turn of the month | Hold SPY from the last session of each month to the third of the next | Pay and pension money arrives then |
| 12 | Jump and drift | Buy a share after a day up 4% or more on at least twice its normal volume. Hold 40 sessions, two at most, half each | People underreact to good news. Stands in for earnings, because we lack clean past earnings dates |

## How each is judged

**Stage 1: from the start of its price history to the end of 2021.** Costs are 0.1% each way, double our normal rate. An idea goes through if either is true, compared with holding SPY over the same dates:

- **A.** It earned more a year; or
- **B.** Its worst fall was at least a third smaller, it gave up no more than 1 point a year, **and** it earned more than a plain mix of SPY and cash with the same worst fall.

Idea 12 must also beat holding all of its own shares equally. Its list is today's surviving companies, so its results are flattering whatever happens.

**Stage 2: 2022 to now, once only.** Same test on the later years. The code refuses a second try.

**Luck check.** Reshuffle the results in blocks to see how often luck alone would give this lead. We have now tried 16 ideas (4 earlier), so the bar is 0.05 / 16 = about 0.3%.

| Verdict | Needs |
|---|---|
| **Failed** | Missed stage 1 or stage 2 |
| **Paper trial** | Passed both stages, but luck is not ruled out. Pretend money only |
| **Passed** | Both stages and the luck check, and survived an agent trying to break it |

**Small-account check.** Every idea is also run at 1% each way, roughly the cheapest broker fee we have found for a $30 to $50 trade. An idea that only works at low cost is marked "needs a bigger account".

## Known weaknesses, stated in advance

- We already know how some of these did after 2022. In earlier checks a daily version of idea 1, a close cousin of idea 4 and a version of idea 7 all trailed SPY. For those, stage 2 is a repeat, not a surprise.
- Ideas 1, 7 and 11 are close to rules our lab already failed, using a different measure.
- All of these are famous. Fame usually shrinks a rule's profit.
- Tax, dividend withholding and currency conversion are left out. They would hurt the busier rules most.
