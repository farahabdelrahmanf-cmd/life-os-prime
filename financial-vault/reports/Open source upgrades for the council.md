# Fix our own code before borrowing

29 December 2026. General research, not financial, legal or tax advice.

**Build seven small things ourselves, add four free outside services or tools, and hold off on the rest.** The council's biggest gaps are not missing trading skills. It has no separate backup, only one price source, no direct feed of company filings, and no clear way to tell skill from a rising market. Most of that takes short pieces of our own code. No whole trading bot, skill pack or agent framework we found is worth installing. The strongest controlled test we read, a single-author study not yet formally reviewed, found AI trading agents had no reliable stock-picking skill ([rta-bench-1](https://arxiv.org/abs/2611.19530)). So these upgrades aim for a more dependable, more honest council, **not a profitable one.**

**How far to trust this**

- Nothing was installed or tested, and no project's code was inspected. "Worth adding" means worth a careful trial. It does not mean safe.
- **Confirm every price and free limit on the provider's own page before signing up.** Most pages were blocked, so facts marked † were seen only in search summaries.
- Licences come from listing labels. Read the actual licence file before copying or reselling.

## What to add, in order

Effort means work for Claude, plus anything you must do. All prices are in US dollars.

| # | What it is | Weakness it fixes | Cost | Licence in plain words | Effort |
|---|---|---|---|---|---|
| | **BUILD OURSELVES** | | | | |
| 1 | Dated ledger backups and one shared file lock | No separate backup; two programs can overwrite each other | $0 | Ours | Low |
| 2 | Daily list of new company filings, straight from the US regulator (SEC) | News reader relies on web searches | $0 | Public filings; check reuse terms | Low; you choose a contact email |
| 3 | Official calendars from the Federal Reserve, BEA and BLS (the US economic and labour statistics agencies) | Surprise economic announcements | $0 | Government sources; check reuse terms | Low |
| 4 | Fairer scorecard: worst fall, share of return that was just the market, and a simple trend-following rival | Cannot separate skill from a rising market | $0 | Ours | Low to medium |
| 5 | Private forecasts before the meeting, then again after it | Cannot show whether the meeting helps | $0 | Ours | Low |
| 6 | Rename the strategy lab's "sealed" test (its pass mark was fixed on 29 December) | "Sealed" oversells the test | $0 | Ours | Low |
| 7 | Backtest checklist in our own Sceptic file | No written routine for attacking a good-looking result | $0 | Ours | Low |
| | **ADD NOW** | | | | |
| 8 | [Healthchecks.io](https://healthchecks.io/pricing/), an alarm for when a job does *not* run | Silent failures | $0 for 20 jobs † | Permissive (BSD) | Low; you sign up |
| 9 | [ntfy](https://docs.ntfy.sh/publish/), phone notifications | You only learn of trouble by looking | $0 for 250 messages a day † | Permissive (Apache) | Very low; you install an app |
| 10 | [Tiingo](https://www.tiingo.com/pricing), a second price source | Everything depends on one unofficial Yahoo feed | $0 plan † | Data is for internal use only; no showing it to others † | Low; you get a key |
| 11 | A vetting routine plus [Cisco's skill scanner](https://pypi.org/project/cisco-ai-skill-scanner/) | Nothing checks a skill before use | Free tool; its better mode needs an AI key or local model | Listed as Apache; GitHub label unclear | Medium |
| | **LATER** | | | | |
| 12 | [Modal](https://modal.com/pricing), a timer that runs our code every few minutes, waking Claude only for big events | Council looks once a day | $0 expected, within $30 monthly allowance † | Commercial service | Medium |
| 13 | [bt](https://github.com/pmorissette/bt), [arch](https://github.com/bashtage/arch) and [purgedcv](https://github.com/eslazarev/purged-cross-validation), testing and statistics tools | No outside check on our sums | $0 | Permissive; keep the notices | Medium; keep separate from the live tool |
| 14 | [edgartools](https://pypi.org/project/edgartools/), which reads the text and tables inside filings | Item 2 only shows that a filing exists | $0 | Permissive (MIT) | Medium |
| 15 | [S&P 500 membership history](https://github.com/fja05680/sp500) | Our share list was chosen with hindsight | $0 | Permissive (MIT) | Medium; only half the fix |
| 16 | [lightweight-charts](https://github.com/tradingview/lightweight-charts) | Basic dashboard charts | $0 | Permissive, but TradingView credit must show | Low |
| 17 | Alpaca price data, or a paper account | Alternative to item 10; later, more realistic practice orders | $0 † | Data-sharing terms not found | Medium; **needs your approval** |
| | **AVOID** | | | | |
| – | Order-placing connectors: Alpaca's server, Interactive Brokers, crypto exchanges | – | – | – | Breaks our no-broker rule |
| – | Whole trading bots: freqtrade, lumibot, OctoBot, NautilusTrader | – | – | Mostly share-your-source licences | Too big, or crypto-focused |
| – | Whole skill packs and agent frameworks, including TradingAgents and ai-hedge-fund | – | – | Varies | Duplicate what we have |
| – | vectorbt, PyBroker, backtesting.py, mlfinlab | – | – | **Resale traps** | See the testing section |
| – | FRED connector or data feed, for now | – | – | Terms conflict | See the data section |

Items 1 and 8 can start together. After each addition, ask one question: did it correct or change a council finding? If not, remove it.

## Data: official sources first, then a second price check

**Company filings.** The SEC's per-company filing list worked in our test without a key ([sample](https://data.sec.gov/submissions/CIK0000320193.json)). The SEC limits automated requests to 10 a second and asks for a name and contact ([SEC](https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data)). A filing appears once results are out, so it cannot confirm a *future* earnings date. Only the company's own announcement can.

**Economic calendars.** The [BEA calendar](https://www.bea.gov/news/schedule/ics/online-calendar-subscription.ics) and [Federal Reserve news feed](https://www.federalreserve.gov/feeds/press_all.xml) both worked. The BLS calendar refused our script, so read its [schedule page](https://www.bls.gov/schedule/2027/01_sched_list.htm) instead.

**FRED: our notes disagree.** FRED is the St. Louis Fed's economic database.

- One researcher ranked its [official Claude connector](https://fred.stlouisfed.org/help/data/connecting-fred-to-ai-services/FRED-MCP-Connector) † first.
- Another found a [June 2024 notice](https://fred.stlouisfed.org/news/2024/06/weve-updated-our-terms-of-use-action-requested) † that bans storing data taken through its feed and using it to develop or train AI.

**Default: do not add it until someone has read the terms.** Our memos save figures, and you may resell the pattern. Take numbers from the Fed, BEA and BLS, `agents/RESEARCH.md` used to name FRED as a source; it was changed on 29 December to tell agents not to use it.

**Second price source: a judgement call.** One researcher ranked Alpaca first. I put Tiingo first for a different reason: **Alpaca is a broker, and the runbook says "Never connect a broker."** Its price data is separate from its order tools, but still needs an account there. Tiingo is not a broker, and its reported limits (50 requests an hour, 1,000 a day †) cover our 28 symbols.

Two warnings about Tiingo. One review says free access covers far fewer shares ([Stock Market Stack](https://stockmarketstack.com/tools/tiingo) †), so test one request first. Also, publish only "prices agree" or "prices disputed", never its prices. If the sources disagree, the council should not trade that share.

If you later approve Alpaca for data only, request its full-market feed. The free live feed covers one exchange, about 2.5% of trading ([Alpaca](https://docs.alpaca.markets/us/v1/docs/stock-pricing-api) †), so its highs and lows would raise false alarms. Our notes conflict on whether a practice-only account gets the full feed.

**Companies that vanished.** Testing only today's survivors flatters results. The free membership list shows who was in the index, but gives no prices for companies that later disappeared. The cheapest proper source found was Sharadar, from $9 a month for personal use ([Sharadar](https://sharadar.com/subscribe) †). Do not buy it yet. Label single-share results "survivors only, likely flattering".

## Skills: write our own checklist, copy nothing yet

**Our notes conflict here too.** One suggests copying two skills, `backtest-expert` and `signal-postmortem`, from [tradermonty/claude-trading-skills](https://github.com/tradermonty/claude-trading-skills). It is popular, MIT-licensed and was updated today. The testing notes favour our own code.

**My call is to write our own.** The lab already seals later data and raises its pass mark, and the engine already tracks trades we did not take. Only a one-page routine for the Sceptic is missing. Sources also disagree on whether `signal-postmortem` needs a paid data key. Read both skills for ideas, and copy one only if it catches something ours misses.

**Why vet at all?**

- One study found 26.1% of 31,132 skills had at least one weakness ([study](https://arxiv.org/abs/2601.10338)).
- Scanners miss a lot. By Cisco's own figures, its basic mode catches 7.7% of malicious skills. Its AI mode flags 66.7%, with 15.4% false alarms ([Cisco](https://pypi.org/project/cisco-ai-skill-scanner/)). That mode may send the skill's text to an AI provider.
- **A clean scan proves nothing on its own.**

The routine: read every file, list each web address and command it uses, freeze the version, run the scanner, then trial it on an old council day. Do this for **the 11 trader skills already installed**, which also came from outside. Nobody watches an unattended run, so a bad skill could go unnoticed.

## Agents: protect their differences and measure the meeting

Debate is not automatically useful. In one forecasting study, three copies of the same AI model gained **no benefit** from seeing each other's forecasts ([Schneider and Schramm](https://arxiv.org/abs/2512.22625)). Another used one model but gave each agent different evidence, and beat its best rival by 13% and 18% ([InfoDelphi](https://arxiv.org/abs/2607.01661)).

So our separate research beats are the right design. Item 5 has every researcher answer one shared question privately before the meeting, then again after it. We score both sets against how often such moves normally happen.

Item 4 matters just as much. In the rta-bench-1 test, the market and common share styles explained a median 78% of agents' returns. A simple trend rule beat every agent in both US periods reported, although the share list was flattered by hindsight ([study](https://arxiv.org/abs/2611.19530)).

## Testing tools: keep them outside, and watch the licences

The live tool uses only what comes with Python. Keep it that way: there is less to break or vet. The best whole-account test is replaying our own engine over past years, although the opening-range book cannot be replayed because its feed covers only 60 days. Then `bt` can check the simple books, `arch` can test whether our best idea beats luck, and `purgedcv` can check our formulas.

| Licence type | What it means if you resell | Examples |
|---|---|---|
| MIT, BSD, Apache | Generally fine; keep the notices | bt, purgedcv, edgartools |
| GPL | You may have to share your source code | lumibot, freqtrade, backtrader |
| AGPL | Same, and can apply to online use | backtesting.py |
| Commons Clause | You cannot sell something that is mainly this software | vectorbt, PyBroker |
| All rights reserved | Commercial use needs a paid licence † | mlfinlab |

**Resell the pattern, never the data.** Each customer should bring their own data keys. Get legal advice before the first sale.

## "Never sleeps" should mean the code, not the agents

Claude's scheduled runs have a one-hour minimum ([Claude docs](https://code.claude.com/docs/en/routines) †), so they cannot watch prices closely. Later, a cheap timer can check every few minutes and wake Claude only for a real event, with a daily cap. **We found no evidence that running more often earns more.**

Start with today's daily meeting. Healthchecks.io should hear from us only after prices are fresh and the ledger is saved. The free ntfy channel name works like a password †, so messages should say only "Council alert, open dashboard". Both services may need allowing in the cloud session's network settings.

## Weaknesses found in our own code

I checked these by reading the files. All 36 tests passed at the time, so they did not cover these gaps.

| Weakness | Where | Fix |
|---|---|---|
| Research commands lock the ledger; engine commands do not. Overlapping runs can lose work | `research.py`, `main`; `engine.py`, `main` | Share one lock |
| Saving avoids half-written files, but keeps no older copy | `engine.py`, `save` | Dated, private backups with a monthly restore test |
| The decision record always says every price feed is complete. It prints a fixed total instead of checking | `engine.py`, `decide` | Record the real count |
| An earnings date needs a web link, but nothing checks the page supports it | `engine.py`, `decide` | Require the company's page; have another agent confirm it |
| Early ideas face a lower pass mark. With no real edge, the chance of at least one lucky pass is about 11% after 10 ideas and 18% after 50, not 5% (my check, assuming unrelated ideas) | `research.py`, `lab` | **Fixed 29 December:** the chance of any lucky pass now adds up to under 5%, however many ideas are tried |
| The years since 2022 are sealed from our code, but Claude may have read about them | `research.py`, `SPLIT` | Rename it "later-years check"; require forward paper results |
| Forecasts are compared with a five-year average, whether markets are calm or wild | `research.py`, `forecast` | Test a volatility-adjusted comparison |
| Yahoo is retried after only two seconds, four symbols at once | `engine.py`, `_chart` | Wait longer and save finished days |

## Search terms to copy

"Tested" means run on 29 December 2026. "Similar search tested" means close wording worked in another search tool, not on that site. On GitHub, sort by stars, then check the licence and last update. Stars show popularity, not quality.

### GitHub (github.com/search)

Trading skills for Claude. **Tested:** 9 results, excellent.
```
claude trading skills stars:>300 pushed:>2026-10-01
```
Tools that check skills for danger. **Tested:** 8 results, excellent.
```
agent skill security scanner in:description stars:>100
```
Trading agents. **Tested:** 6 results, all relevant.
```
topic:trading-agents stars:>300 pushed:>2026-10-01
```
Tests of whether AI trading works. **Tested:** 4 results, good.
```
LLM trading benchmark stars:>50
```
Company filing tools. **Tested:** 120 results, best ones first.
```
topic:edgar language:python pushed:>2026-06-01
```
Past S&P 500 members. **Tested:** 5 results, best one first.
```
sp500 historical components
```
Tools that catch lucky backtests. **Tested:** 11 results, good; check licences.
```
backtest overfitting language:Python stars:>5
```
Tests that include failed companies. **Tested:** 19 results, good.
```
survivorship-free backtest
```
Paper-trading AI projects. **Tested:** 10 results, a mix of shares and crypto.
```
topic:paper-trading topic:llm pushed:>2026-09-01 stars:>50
```
Always-on agents with risk limits. **Tested:** 1 result, `Naton1/printer`. It was ten days old, so watch it only.
```
autonomous trading agent risk limits stars:>50 pushed:>2026-09-01
```
Alarms for jobs that stop. **Tested:** 6 results, good.
```
cron monitoring stars:>200 pushed:>2026-06-01
```

### Google

FRED's official connector and terms. **Similar search tested.**
```
"FRED MCP Connector" St. Louis Fed
```
Prices for vanished companies. **Similar search tested;** sources conflicted on price, so open the vendor's page.
```
survivorship bias free US stock data delisted price personal license
```
A confirmed earnings date (add the company name). **Similar search tested.**
```
"announces date" fourth quarter 2026 results conference call investor relations
```
Alpaca's free data rules. **Similar search tested.**
```
site:docs.alpaca.markets historical SIP free 15 minutes
```
Honest live results. **Not tested.**
```
"LLM trading" live results "after costs" -crypto -course
```

### arXiv (free research papers)

AI agents that "remember" past markets. **Similar search tested.**
```
LLM trading agents look-ahead bias benchmark
```
Whether group discussion improves forecasts. **Similar search tested.**
```
multi-agent deliberation forecasting Brier score
```
Lucky backtests. **Not tested.**
```
"backtest overfitting" AND "multiple testing"
```

### Claude's connector directory

Enter one at a time. **Similar words tested;** useful, with some irrelevant results.
```
market data
```
```
economic data
```
```
SEC filings
```

**Skip any result** that shows no licence, promises returns, asks for a broker login, or copies another project's description under a random account name.

## What you need to decide or supply

1. **Contact email for the SEC.** I suggest a separate project mailbox, not your personal one.
2. **Free accounts.** Healthchecks.io and Tiingo need sign-ups, and ntfy needs its phone app. Put keys in the environment's secret settings, never in chat or the public repository.
3. **A private place for backups.** The current repository is public, so the ledger cannot go there.
4. **The broker rule.** Keep it as it is, or explicitly approve Alpaca for data only. I recommend keeping it and trying Tiingo first.
5. **FRED's terms.** Read them yourself, or leave FRED out.
6. **Resale.** If it is a real plan, say so now, so every addition meets the stricter licence test.

If you approve only one step, choose items 1 and 8 together: protect the record, and find out when the council goes quiet. Every later judgement depends on that record.

Full evidence, including conflicts and gaps, is in `financial-vault/research_notes/Open source upgrades for the council/`.
