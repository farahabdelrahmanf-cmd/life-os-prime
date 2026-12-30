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

# Results, 30 December 2026

**None of the twelve passed.** One goes on as a paper trial, one was broken, ten failed. At small-account fees none is worth using. Holding the index fund is still the one to beat.

| # | Name | To 2021, a year (SPY) | Worst fall | 2022 on, a year (SPY) | Verdict | In short |
|---|---|---|---|---|---|---|
| 1 | Long-term average | 10.5% (10.7%) | -23.1% | 3.2% (10.6%) | **Failed** | Fell far less than the fund before 2022, then earned 3% a year against 11%. |
| 2 | One-year trend | 10.8% (10.7%) | -33.7% | 10.2% (10.6%) | **Failed** | The nearest miss. It roughly matched the fund with smaller falls, but not by enough after 2022. |
| 3 | US or world, else bonds | 10.3% (11.1%) | -33.7% | 5.7% (10.6%) | **Failed** | Strong before 2022, then earned about half as much as the fund. |
| 4 | Fund rotation | 5.4% (10.8%) | -46.1% | Not reached | **Failed** | Earned half as much as the fund and fell nearly as far. |
| 5 | Steady risk | 8.5% (10.7%) | -33.4% | Not reached | **Failed** | A smoother ride, but it gave up too much return. |
| 6 | Four-way trend | 6.5% (10.8%) | -11.4% | Not reached | **Failed** | The smallest falls of all, but it earned 4 points a year less. |
| 7 | Dip in an uptrend | 3.3% (10.7%) | -15.5% | Not reached | **Failed** | Earned 3% a year. At small-account fees it lost nearly everything. |
| 8 | Day session only | -39.5% (10.7%) | -100.0% | Not reached | **Failed** | Lost nearly everything, even at low costs. This is the stand-in for day trading. |
| 9 | New highs | 1.2% (7.6%) | -34.6% | Not reached | **Failed** | Earned 1% a year. |
| 10 | Sector leaders | 8.2% (7.6%) | -46.0% | 13.3% (10.6%) | **Paper trial** | Beat the fund in both periods, but luck could explain it. Before 2022, simply holding all nine sectors did better. It loses to the fund at small-account fees. |
| 11 | Turn of the month | 1.1% (10.7%) | -31.6% | Not reached | **Failed** | Earned 1% a year. |
| 12 | Jump and drift | 31.3% (10.7%) | -57.0% | 36.3% (10.6%) | **Broken** | Looked superb only because our share list is full of today's winners. On well-known companies of 1993 it earned 3.5% a year, and holding them earned 10.7%. |

SPY's own worst fall to 2021 was 55%. Costs here are 0.1% each way. Full figures, including 1% each way: `council/ideas_results.json`.

## How the last two were checked

A separate agent rewrote both rules from this page and matched every figure, so neither result is a coding error.

- **Jump and drift is broken.** The rule is only as good as the share list, and ours was chosen today. On 22 members of the 1993 Dow it made 3.5% a year with a 74% fall. After 2022, removing Intel, AMD and Tesla cuts 36% to 5.5%. The agent also found some evidence in its favour after 2022, so it may be worth another look if we ever get a share list as it stood at the time.
- **Sector leaders is weak.** It beat only 60% of random three-sector picks before 2022, and only 17 of 75 similar versions beat SPY afterwards. The trial has not started. It earned one because those were the rules written down beforehand, not because we expect it to work.

## What this changes

1. Every buy card stays graded **Practice**.
2. Our own card history uses the same hand-picked share list, so it is flattering too.
3. The later-years check is now used up for these ideas. Trying small variations would be fooling ourselves.
4. Day trading stays off the table: trading twice a day lost nearly everything even at low costs.
