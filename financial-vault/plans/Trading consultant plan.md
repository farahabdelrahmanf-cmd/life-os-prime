# Trading consultant: build plan

29 December 2026. Status: **going ahead with the recommended defaults (short swings, practice signals). Phase 0 and most of phase 1 are built.** General research, not licensed financial advice.

## The goal

A consultant that tells you, in plain English: **buy this, at this price, this much; sell it at this price or on this date.** It watches the trade, tells you when to get out, and keeps an honest score.

What it cannot be is a promise of profit. None of the rules we have tested so far has a proven edge, and the best controlled study we read found AI trading agents pick no better than chance. So the plan has two jobs:

1. Build the full consultant, working on pretend money first.
2. Hunt properly for a rule that earns its place, and only then let a signal say "real money".

**If no rule passes, the consultant will say so.** That result would save you money.

## What you will see

Each signal is one card, on the dashboard and as a phone alert:

| Line | Example (made up) |
|---|---|
| Action | **BUY** ABC at the next open |
| Most to pay | $50.50. Above that, skip it |
| Amount | $24 of your $100, so even the worst allowed price risks about $1 |
| Sell if it falls to | $48.50 (you lose $1 or less, unless it jumps past) |
| Sell if it rises to | $52.25 (you make about $1.07) |
| Sell no matter what | By the close on Friday 9 January |
| Why | One sentence, no jargon |
| Best argument against | One sentence from the Sceptic |
| Track record | 41 past signals, 49% won, average result after costs |
| Grade | **Practice** |

You then get one of four follow-ups: **HOLD**, **SELL NOW: target reached**, **SELL NOW: stop reached**, or **SELL NOW: time is up**. A fifth, **EXIT EARLY**, is allowed only for a confirmed event such as a trading halt or takeover, never a hunch.

**Grades.** Code sets the grade. No agent can change it.

| Grade | Meaning | Real money? |
|---|---|---|
| Practice | No proven edge. For learning | No |
| Promising | Passed 20 years of history and the later-years check | No |
| Ready | Also passed the paper gate below | Your choice, trade by trade |
| Retired | Stopped working | No |

## The big design choice: how fast to trade

| | A. Short swings (**recommended**) | B. True day trading | C. Both live from day one |
|---|---|---|---|
| Holding time | 1 to 10 days | Minutes to hours | Mixed |
| When you act | Before you go to bed | Between 1:30am and 8am Sydney | Both |
| Win rate needed to break even* | About 53% | About 90% | n/a |
| Our evidence | Unproven, close to zero | Lost money in our 798-trade test and on December prices | n/a |
| Data needed | Free | Live prices, up to US$99 a month | Paid |

*Assumes a target 1.5 times the stop, about 1.0% round-trip cost on A$100 (the cheapest Australian broker we found), a 3% stop for swings and a 0.8% stop for day trades. With no costs, both need 40%.

**Recommendation: A, with B kept running on paper as a rival.** The costs alone make day trading $100 close to unwinnable, and it happens while you sleep. If B ever beats A on paper after costs, we switch. That is decided by results, not by taste.

## How it decides

1. **Code finds candidates.** Fixed rules scan the followed stocks and funds after each US close.
2. **Code checks the record.** History, live signals, costs, earnings date, price agreement between two sources.
3. **Agents look for reasons not to.** News, the Sceptic and Risk can block a signal. They cannot create one, raise its grade or increase its size.
4. **Code sets size and exits** before you see the card. At most 1% of the account at risk per trade.
5. **Code watches the exits.** A sell alert never waits for an AI.

This matters: rules can be tested over 20 years, AI opinions cannot.

## Build phases

Each phase ends with a check you can see. I stop and report if it fails.

### Phase 0: teach you every tool (built)
- A **Learn** page beside the dashboard: eight short lessons with practice orders, hold-or-sell practice, a size calculator, a cost calculator and a glossary. Progress is saved.
- Rule for every later phase: **nothing new ships without its own lesson**, and each tool you must use is explained step by step at the moment you need it, not before.
- Fewer tools: Claude handles backups and tries phone alerts first. Outside services are added only if that proves unreliable.
- **Done when:** you finish all eight lessons and can explain a signal card in your own words.

### Phase 1: make the record trustworthy
- One shared lock for `engine.py` and `research.py`, dated private backups, and a tested restore.
- Record how many price feeds were really complete, instead of a fixed number.
- Slower retries on Yahoo, and saved copies of finished days.
- Replay whole accounts over history: yearly return, worst fall, share that was just the market. Add a simple trend-following rival. (Built. Cash earns nothing, as at most brokers on $100. The replayed index fund matches Yahoo's dividend-adjusted return within 0.1 of a point over four years.) Still to do: saved copies of finished days.
- **Done when:** a restored backup matches exactly, and the replay reproduces the index fund's known return.

### Phase 2: find a rule worth following (done 30 December 2026: none of twelve passed)
- Results: [[Twelve trading ideas]].
- Write down **at most 12 ideas before testing any**, each with a reason it should work. Starting list: 200-day trend, monthly fund momentum, dips in an uptrend, drift after earnings, new highs, volatility-sized holding, and the day-trading rules as rivals.
- Test each on data to 2021, at double costs and at real broker costs on $100. Winners get one check on the years since 2022.
- Label anything tested only on today's surviving companies as flattering.
- Have a separate agent try to break any winner before it is graded.
- **Already used up:** the replay showed how the 200-day trend rule did after 2022 (12.3% a year against 19.7%, worst fall 10.7% against 18.8%). It fails the test below on that period, so its later-years check cannot be called unseen.
- **Done when:** every idea has a verdict. Passing means it beats the index fund after costs, or falls at least a third less while giving up no more than 1% a year.

### Phase 3: the signal cards (built 30 December 2026, ahead of phase 2)
- New `council/signals.py`: creates cards, tracks them, and issues hold and sell messages. Pure code, fully tested.
- Tests cover gaps past the stop, stop and target on the same day, share splits, holidays, missing prices, duplicate alerts and a late reader.
- Score every signal at the price you could really have got, **including reacting late**, not the perfect price.
- **Done when:** replaying 2025 and 2026 day by day gives the same signals and exits as the backtest, with no peeking ahead. **Passed:** 2,547 cards over 498 sessions, all identical. A separately written version matched on 5,425 cards. About 1.3% of cards lost more than the planned $1 because the price jumped past the stop.
- Because phase 2 is not finished, every card is graded Practice.

### Phase 4: the consultant dashboard (mostly built with phase 3)
- Top of page: **what to do today**, in one line. Often that will be "nothing".
- Then open trades with distance to stop and target, latest signals, and the honest score against the index fund.
- "I took this" and "I skipped it" buttons, so your own results are tracked separately from the tool's.
- The agents, research and history move below.
- **Done when:** you can say what to do within ten seconds, on your phone.

### Phase 5: alerts and always-on watching
- Phone alerts and a "the council went quiet" alarm, using Claude first. Fall back to ntfy and Healthchecks.io if alerts do not reach your phone every time in a week of tests.
- A small timer checks open trades every few minutes in US hours. It wakes the agents only for a real event, with a daily cap.
- Kill switch: pause new signals, or close everything. If the switch cannot be read, it pauses.
- Alerts carry no balances or account details.
- **Done when:** a planted price move reaches your phone, a planted fake headline does not cause a trade, and a stopped timer raises the alarm.

### Phase 6: paper proof
- Runs untouched. Any rule change restarts the count.
- **Gate:** at least 3 months, 100 finished signals of which at least 30 were taken, no worse than the index fund after real costs, and never down more than 10%.

### Phase 7: real money, only if the gate is passed and you say so
- You place every order yourself. The tool never holds broker keys.
- Smallest size first. Automatic stop at 2% down in a day, 5% in a week or 10% in total.
- First confirm that your chosen broker accepts stop orders on part-shares. If not, the exits need redesigning, because you will be asleep.

## Timing

Phases 1 to 4 are roughly an hour or two of my working time, spread over a few sessions so you can check each one. Phase 5 also waits on your sign-ups. **Phase 6 cannot be hurried: the earliest real-money date is about April 2027.** With only two trades open at once, 30 taken trades could take longer than three months.

## What could go wrong

| Risk | What we do |
|---|---|
| No rule passes | The tool says "nothing beats the index fund". We review on 30 April 2027 and stop adding ideas |
| A lucky backtest | Ideas written down first, a rising pass mark, a later-years check, then live paper results |
| Yahoo's free feed breaks or is wrong | A second source; signals are blocked when they disagree |
| You act late on an alert | Every card has a "most to pay"; scores assume a delay |
| You start overriding it | Your trades are scored separately, so you will see whether it helps |
| It becomes advice to others | Keep signals to yourself. Sharing or selling them can require a financial services licence in Australia |
| A workplace trading policy | Check it before any real trade; blocked tickers go in the code |
| Usage cost | Code does the watching; five-agent research drops to two days a week if findings repeat |

## What I need from you

1. **Do the eight lessons.** About 25 minutes.
2. **Say so if you disagree** with short swings or practice signals. Both are going ahead as recommended.
3. **For phase 5 only:** possibly free accounts for a second price source and a timer service, each with a walkthrough. Keys go in the environment's secure settings, never in chat.
4. **The most real money you could lose without it hurting.** Phase 7 only.

## Changes from what I said earlier

- The paper gate was 100 taken trades. At about ten trades a month that would take most of a year, so it is now 100 finished signals with at least 30 taken. Every signal is scored the same way, taken or not. This is slightly weaker evidence, and it still would not prove an edge.
- The "sealed" years are renamed "later-years check", because the AI may already have read about those markets.
