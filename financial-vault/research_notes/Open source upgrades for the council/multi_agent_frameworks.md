# Open-source multi-agent LLM trading and research frameworks

Checked 29 December 2026. Stars, licence and dates come from GitHub search metadata, read that day. "Last push" is the latest push to any branch, which can be newer than the last commit on the main branch. No outside repository's contents were opened, installed or run. "Read" means the paper's text was opened (key sections, not every page); "search summary only" means it was not.

## Which projects or designs should the council borrow, and which should it avoid?

### Takeaway
Borrow designs, not a framework. The best evidence says these systems earn market exposure rather than skill, so the most useful upgrades are better self-measurement, blind-first forecasting and a forward-only judge. No project found justifies replacing the council.

### Cited Findings

**Ranked shortlist**

| # | Borrow | Repo | Part of the council improved | Licence | Last push | Stars | Effort | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | Skill test: separate market exposure from skill, compare each pick with random same-sector stocks, add a simple trend rule as a rival | `jackson-cmd/risk-aware-trading-agents` | Coach, daily report | MIT | 2026-12-18 | 576 | Low to medium: write our own small version | Medium: 91 runs, limits stated; but single-author preprint, and the author benchmarks with his own package |
| 2 | Blind-first forecasts on one shared question, with different evidence per agent | No InfoDelphi repo found; related study `priorb-source/delib-ai-wisdom` | The meeting | InfoDelphi paper says MIT for its code; the related repo shows no licence, so do not copy it | 2025-12-30 (related repo) | 2 (related repo) | Low: prompt and ledger change | Medium: two papers, partly conflicting |
| 3 | Agents propose, frozen code judges on future data only | No repo found (arXiv 2609.27051, 2608.27734, 2611.14539) | Strategy lab, sealed test | None to rely on | n/a | n/a | Medium | Medium: preprints, three papers agree on direction |
| 4 | Bounded nightly self-review plus a list of real failures to test against | `dukesky/allpath-trading-agent` | Engine safety, Coach | MIT | 2026-12-26 | 3 | Low: use the failure list as a checklist | Low to medium: one system, one operator, weeks of data, but candid |
| 5 | Decision log that later fills in the result and a short reflection | `TauricResearch/TradingAgents` | Decisions, Coach memory | Apache-2.0 | 2026-12-23 | 127,760 | Low as a design; high as a dependency | Low for profit; the design is reasonable |
| 6 | Tested scoring and calibration code, later | `frazane/scoringrules`; reference: `Metaculus/forecasting-tools` | Forecast scoring | Apache-2.0; MIT | 2026-12-23; 2026-12-28 | 113; 96 | Low, but adds a dependency | High for the maths, little added value yet |

Sources for the table: [risk-aware-trading-agents](https://github.com/jackson-cmd/risk-aware-trading-agents), [delib-ai-wisdom](https://github.com/priorb-source/delib-ai-wisdom), [AllPath](https://github.com/dukesky/allpath-trading-agent), [TradingAgents](https://github.com/TauricResearch/TradingAgents), [scoringrules](https://github.com/frazane/scoringrules), [forecasting-tools](https://github.com/Metaculus/forecasting-tools) (all via GitHub search metadata).

**Why each made the list**
- #1: the authors advise builders to report alpha and market exposure with every return, compare with SPY, an equal-weight portfolio and a trend rule, and score each trade against random choices. They say the regression "costs nothing once the daily equity is saved" — [rta-bench-1 paper, read](https://arxiv.org/abs/2611.19530). The package is on PyPI as 0.11.1, MIT; its licensed headlines are not distributed — [PyPI](https://pypi.org/project/risk-aware-trading-agents/).
- #3: a referee the agent cannot touch, scoring only outcomes revealed after submission, admitted 5 to 11 times fewer weak factors than leaky referees. The price is time: a true factor waited about 500 trading days — [Propose, Don't Judge, read](https://arxiv.org/abs/2609.27051).
- #3: a deliberately cheating strategy with a Sharpe ratio of 35 passed both the Deflated Sharpe and backtest-overfitting tests. Raising the bar per trial therefore does not catch leaks. Honest testing rejected every LLM-discovered strategy — [Gençay 2608.27734, read](https://arxiv.org/abs/2608.27734).
- #4: AllPath is close to this council: paper broker, code-enforced limits, nightly self-review. Its operator later removed 11 of the 19 rules the agent had added by itself. The code gates rejected no proposal — [AllPath paper, read](https://arxiv.org/abs/2610.26662).
- #4: failures found in use included strategies left unmonitored in "draft" for days while pages looked normal, submitted orders shown as filled, and a broker success reply with no order id logged as a trade. The authors do not report the account's return — [AllPath paper](https://arxiv.org/abs/2610.26662).
- #5: since v0.2.4 (April 2026), TradingAgents stores each decision, then on the next run for that stock fills in the realised return, the return against SPY and a one-paragraph reflection. It replaced an older per-agent memory — search summary only of the [release notes](https://github.com/TauricResearch/TradingAgents/releases).

**Avoid, or do not install**

| Project | Licence | Last push | Stars | Why |
|---|---|---|---|---|
| `virattt/ai-hedge-fund` | MIT | 2026-12-08 | 65,316 | No independent evidence of an edge found; the council already has distinct roles |
| `pipiku915/FinMem-LLM-StockTrading` | MIT | 2024-08-18 | 978 | No push for over two years; did badly in independent tests (below) |
| `HKUDS/AI-Trader` | MIT | 2026-12-26 | 23,851 | Its headline test ran about five weeks |
| `HKUDS/Vibe-Trading` | MIT | 2026-12-29 | 44,748 | Active and broad, with broker connectors: a large system to take on. Watch it, do not merge it |
| `hsliuping/TradingAgents-CN` | Non-standard (GitHub cannot classify it) | 2026-12-02 | 33,504 | Resale risk. One secondary source says the back end and front end need commercial permission; others say Apache-2.0 |
| `ulab-uiuc/live-trade-bench` | Non-standard | 2026-02-17 | 171 | Licence unclear, looks dormant |
| `benstaf/lookaheadbench` | None shown | 2026-02-06 | 9 | No licence means no permission to reuse |
| `quantskills/skill-backtest-overfit` | GPL-3.0 | 2026-11-05 | 44 | If you distribute a product containing it, you must share that product's source under the GPL |

- Metadata: [ai-hedge-fund](https://github.com/virattt/ai-hedge-fund), [FinMem](https://github.com/pipiku915/FinMem-LLM-StockTrading), [AI-Trader](https://github.com/HKUDS/AI-Trader), [Vibe-Trading](https://github.com/HKUDS/Vibe-Trading), [TradingAgents-CN](https://github.com/hsliuping/TradingAgents-CN), [live-trade-bench](https://github.com/ulab-uiuc/live-trade-bench), [lookaheadbench](https://github.com/benstaf/lookaheadbench), [skill-backtest-overfit](https://github.com/quantskills/skill-backtest-overfit)
- Vibe-Trading's features, including broker connections and shadow accounts — [PyPI page, read in part](https://pypi.org/project/vibe-trading-ai/)
- TradingAgents-CN commercial restriction, search summary only — [AlphaSignal](https://alphasignal.ai/repo/tradingagents-cn-rebuilds-ai-stock-analysis-for-china-s-a-share-market)

**Licences in plain terms**
- MIT and Apache-2.0: you can use and resell; keep the copyright and licence text (Apache-2.0 also needs changed files marked). "Non-standard" or "none": treat as not allowed for resale until you have read the file or have written permission. Check the actual LICENSE file before copying code; only the GitHub label was checked here.

### Inferences
- The council already does several things most of the field does not: code-held limits, trial-adjusted bars, base-rate scoring, control strategies, and tracking of ideas not taken.
- **The "sealed" years since 2022 are sealed from the code, not from the model.** Claude has probably read about those markets, so its choice of idea may already reflect them. Treat a "passed the sealed test" result as a ticket to forward paper testing, never as confirmation. This is the most important design caution found.
- Suggested order: (a) report market exposure and a trend-rule rival; (b) blind-first shared forecasts; (c) relabel the sealed test and require forward evidence; (d) check the AllPath failure list against `engine.py`; (e) link each decision to its result and reflection. All can be written in our own standard-library code, avoiding licence and dependency issues.
- The council's monthly rotation book is already a close cousin of a trend rule, so (a) may need only a small addition.

### Gaps
- Could not confirm public code for InfoDelphi, the "Propose, Don't Judge" referee or Gençay's system.
- Code quality of every project is unassessed, because repository contents were off limits.
- Vibe-Trading's docs site and TradingAgents' GitHub Pages changelog were blocked by network policy.

## What do the well-known projects do that this council does not?

### Takeaway
Three real differences: automatic link-back of results to decisions, retrieval of similar past situations, and automated invention of new signals. Only the first is cheap and low-risk enough to add now.

### Cited Findings
- **TradingAgents:** analyst roles, a bull versus bear debate over set rounds with a facilitator who picks the prevailing view, then a separate risk debate. Its paper's test covered 1 January to 29 March 2024 on large technology stocks — [paper, read](https://arxiv.org/abs/2412.20138).
- **FinCon** (`The-FinAI/FinCon`, MIT, 76 stars, pushed 2026-10-08): a manager over analysts; self-critique updates "investment beliefs" that are sent only to the relevant agents, cutting chatter — [paper abstract](https://arxiv.org/abs/2407.06567); [repo metadata](https://github.com/The-FinAI/FinCon).
- **FinMem:** layered memory and trader characters — [repo metadata](https://github.com/pipiku915/FinMem-LLM-StockTrading).
- **META:** retrieves similar past market states with their outcomes and reflections. It reports better directional accuracy, but against a rival agent and random trading over short horizons — [paper, read in part](https://arxiv.org/abs/2609.28771).
- **RD-Agent with Qlib** (`microsoft/RD-Agent`, MIT, 15,985 stars, pushed 2026-12-10; `microsoft/qlib`, MIT, 51,670 stars, pushed 2026-12-09): writes hypotheses, codes them, backtests, and uses the results to pick the next direction. The authors claim up to twice the annualised return of classical factor libraries — [paper, read in part](https://arxiv.org/abs/2505.15155); [RD-Agent](https://github.com/microsoft/RD-Agent); [Qlib](https://github.com/microsoft/qlib).
- **FinRobot** (`AI4Finance-Foundation/FinRobot`, Apache-2.0, 8,662 stars, pushed 2026-12-24): a general platform for financial analysis agents — [paper](https://arxiv.org/abs/2405.14767); [repo metadata](https://github.com/AI4Finance-Foundation/FinRobot).
- **FinGPT** (`AI4Finance-Foundation/FinGPT`, MIT, 21,874 stars, pushed 2026-12-15): finance-tuned language models, not a council — [repo metadata](https://github.com/AI4Finance-Foundation/FinGPT).
- **AI-Trader:** gives agents minimal information and makes them search live — [paper](https://arxiv.org/abs/2512.10971).
- **Vibe-Trading** (created April 2026): backtesting, multi-agent runs, paper and shadow accounts, theses revisited after 1, 3 and 6 months, and a user-rules file the agent reads but never edits — [PyPI page](https://pypi.org/project/vibe-trading-ai/).

### Inferences
- Worth copying from Vibe-Trading: scheduled review of old beliefs after 1, 3 and 6 months. The council records beliefs but has no stated expiry.
- RD-Agent and Qlib are premature. They need a much wider stock dataset and developer upkeep, and faster idea generation increases false discoveries.
- Similar-situation memory is premature too: with few closed trades there is little to retrieve.

### Gaps
- No independent test was found isolating whether memory or reflection improves trading returns.

## What do independent benchmarks show about real performance?

### Takeaway
The strongest controlled tests find no reliable stock-picking skill beyond market exposure. Results showing agents beating buy-and-hold exist, but come from short windows or carry little statistical weight.

### Cited Findings

| Test | Design | Result |
|---|---|---|
| [rta-bench-1](https://arxiv.org/abs/2611.19530) (Nov 2026, read) | 91 runs, six models, 2020 crash, 2022 and 2026 US markets, news shown only after publication | No run had significant alpha; average alpha -2.3% a year (95% interval -4.7% to 0.1%). Median 78% of return explained by market and style exposure. Picks no better than random same-sector stocks |
| [KTD-Fin](https://arxiv.org/abs/2605.28359) (v3 Dec 2026, abstract and introduction) | Ten agents, Chinese CSI300, 2024 to 2026, names and dates hidden | Nine of ten had negative stock-selection alpha |
| [FINSABER](https://arxiv.org/abs/2505.07078) (KDD 2026, read) | Two decades, 100+ stocks; tests FinMem and FinAgent | Earlier advantages "deteriorate significantly"; no significant alpha (all p-values above 0.34). FinMem overtraded |
| [StockBench](https://arxiv.org/abs/2510.02209) (v2 Mar 2026, read) | Four months after model cutoffs | **Contradicts itself**: abstract says most models struggle to beat buy-and-hold; results section says most beat a 0.4% baseline. Agents lagged in the falling period |
| [AI-Trader](https://arxiv.org/abs/2512.10971) (read in part) | Live, 1 Oct to 7 Nov 2025 | Abstract: most agents had poor returns and weak risk control. In the US one model made 9.56% against 1.87% for QQQ; none beat the Chinese index |
| [Agent Market Arena](https://arxiv.org/abs/2510.11695) (read in part) | Live, about two months from Aug 2025 | Authors say agents "consistently outperform" buy-and-hold; too short to settle it |
| [LiveTradeBench](https://arxiv.org/abs/2511.03628) (abstract) | 50 live days, 21 models | High general model rankings did not mean better trading |

- In rta-bench-1, a simple trend rule made +19.0% in 2026 and +67.4% in 2020, against +12.1% and +17.2% for SPY, and beat every agent in both. The stock list is today's largest companies, so all such figures are flattered by survivorship — [paper](https://arxiv.org/abs/2611.19530).
- Two runs of the same model, differing only in random seed, ended 5.2 percentage points apart on average — [paper](https://arxiv.org/abs/2611.19530).
- **Timing leak:** one headline rule earned +32.0 basis points a trade when news was matched by date, and -6.7 when matched by publication time and traded at the next open. Agents did as well without headlines in ablations — [paper](https://arxiv.org/abs/2611.19530).
- What agents did do well was follow rules: one prompt rule on holding cash cut one model's stock holdings by 30.3 points in all six paired tests — [paper](https://arxiv.org/abs/2611.19530).
- **Training-data leak:** ordinary models lost more than 15 percentage points of alpha moving from remembered to new periods, in a small study whose author favours a competing type of model — [Look-Ahead-Bench, read in part](https://arxiv.org/abs/2601.13770). But rta-bench-1 found one model remembered 2022 without profiting from it — [paper](https://arxiv.org/abs/2611.19530).
- An audit of 91 papers found that, of 75 with trading tests, 51% deducted no costs and the median window was 12 months; only 9% reported results adjusted for multiple tests — [audit abstract](https://arxiv.org/abs/2611.18934).
- Real-money contests: Bloomberg reported in May 2026 that AI trading bots were mostly losing — search summary only, article not opened: [Bloomberg Law copy](https://news.bloomberglaw.com/banking-law/ai-bots-auditioning-for-wall-street-trading-are-mostly-losing).

### Inferences
- Use the council as a disciplined rule-follower and researcher, not as a source of market-beating instinct. Expect no edge unless forward results show one.
- The council buys at the next open, which avoids the commonest timing leak. A headline that is hours old should still be assumed priced in.

### Gaps
- No long (over one year), independent, live, after-cost test was found.
- Live leaderboards were not opened, so current standings are unknown.

## Does multi-agent debate beat one agent, and what designs work best?

### Takeaway
Debate alone is not reliably better than one model sampled several times at equal cost. It looks most useful when agents hold different evidence or are different models. Five copies of Claude reading the same material is the weak case.

### Cited Findings
- **Against:** a compute-matched audit of nine studies found multi-agent systems averaged 4.2 points worse against sampled or budget-matched baselines — [PACE abstract](https://arxiv.org/abs/2611.17610). With small models on five tasks, no debate workflow was detectably better than sampling plus voting at equal or lower cost — [abstract](https://arxiv.org/abs/2612.15580).
- **Against:** in teams of identical small models, up to 85.5% of agents adopted the majority answer, and debate used 2.1 to 3.4 times the tokens of self-correction for equal or lower accuracy — [Cost of Consensus abstract](https://arxiv.org/abs/2605.00914).
- **For:** another study at equal budget found debate 1.3% and mixture-of-agents (several drafts, then a merge) 2.7% better than voting — [abstract](https://arxiv.org/abs/2605.01566).
- **Forecasting, same model:** on 202 questions, letting three different models see each other's forecasts cut log loss about 4% (p = 0.017) when information was shared. Three copies of one model got **no benefit** — [Schneider and Schramm, read](https://arxiv.org/abs/2512.22625).
- **Forecasting, different evidence:** InfoDelphi used one model for all agents but gave each some private evidence. It beat the best baseline by 13% and 18% on error score. Making all evidence identical was the only removal that hurt significantly; removing deliberation worsened the score only slightly (0.1647 to 0.1698) — [Li et al., read](https://arxiv.org/abs/2607.01661).
- These two conflict in part: the first found no gain from distributing information. Its extra information did not improve accuracy at all, which its authors say limited that test — [Schneider and Schramm](https://arxiv.org/abs/2512.22625).

### Inferences
- The council's separate beats are the right structure, because they give each agent different evidence. Protect that: do not hand everyone the same reading before their first answer.
- **Concrete change:** each day pick one shared forecast question. Every researcher records a private probability before seeing anyone else's. After the meeting each records a second. Store the blind average, the post-meeting average and the base rate, and score all three. This measures whether the meeting adds anything.
- In the meeting, exchange cited evidence before probabilities, and do not reward agreement or concession counts.
- If a second AI provider is ever added, use it for the Sceptic. That is the cheapest route to model diversity.

### Gaps
- Most debate studies use exam-style questions and small models. None tested five frontier Claude agents on markets.

## How well calibrated are LLM forecasts, and which tools help?

### Takeaway
LLM forecasts are often overconfident and often lose to the base rate, so the council's base-rate comparison is the right test. Averaging independent forecasts is the best-supported cheap gain; automatic correction should wait for data.

### Cited Findings
- On 300 resolved market questions, all five frontier models were overconfident and only one beat the base rate. The best calibrated, Claude Opus 4.5, still had a 0.120 calibration error — [KalshiBench abstract](https://arxiv.org/abs/2512.16030).
- In InfoDelphi's tests no baseline method, single or multi-agent, beat a constant forecast at the known event rate — [paper](https://arxiv.org/abs/2607.01661).
- Averaging ten forecasts improved error from 0.1182 to 0.1140; gains fell off sharply after about five — [AIA Forecaster, read in part](https://arxiv.org/abs/2511.07678).
- **Conflict on a chair that reconciles forecasts:** AIA found one that searches to settle disagreements best (0.1125). A later forecaster, BLF, found that approach worse than a plain average in preliminary tests — [AIA](https://arxiv.org/abs/2511.07678); [BLF v5, read in part](https://arxiv.org/abs/2604.18576).
- AIA also found that asking a model to pick the single best forecast did poorly — [AIA](https://arxiv.org/abs/2511.07678).
- **Conflict on correction:** AIA gained from stretching forecasts away from 50% (0.1140 to 0.1076). InfoDelphi gained from shrinking them. BLF v5 found no clear overall gain, so older summaries of its "Platt scaling" benefit are out of date — [AIA](https://arxiv.org/abs/2511.07678); [InfoDelphi](https://arxiv.org/abs/2607.01661); [BLF v5](https://arxiv.org/abs/2604.18576).

| Tool | Use | Licence | Last push or release | Stars |
|---|---|---|---|---|
| [`frazane/scoringrules`](https://github.com/frazane/scoringrules) | Tested scoring maths | Apache-2.0 | 2026-12-23 | 113 |
| [`Metaculus/forecasting-tools`](https://github.com/Metaculus/forecasting-tools) | Forecasting bot framework; labelled experimental | MIT | 2026-12-28 | 96 |
| [`forecastingresearch/forecastbench`](https://github.com/forecastingresearch/forecastbench) | Public benchmark for LLM forecasters | MIT | 2026-12-18 | 106 |
| [`netcal`](https://pypi.org/project/netcal/) | Calibration charts and corrections | Apache-2.0 | version 1.4.0, date not checked | not checked |
| [`properscoring`](https://pypi.org/project/properscoring/) | Avoid: last release 2015 | Apache | 2015-11-12 | not checked |

### Inferences
- The existing scoring (average squared miss against a base rate) is sound. Add a plain calibration table: for forecasts of about 60%, how often did it happen? No library is needed.
- Do not auto-correct probabilities yet, since the studies disagree even on direction. Wait for a few hundred resolved forecasts, and test the correction on later ones.
- Forecasts made on the same day about linked symbols are not independent. Twenty overlapping SPY and QQQ forecasts are far fewer than twenty pieces of evidence, so judge by date groups.
- Average the numbers in code. Do not let the Chair choose a favourite forecast.

### Gaps
- No evidence found specific to short-term price-level forecasts like the council's. Published gains come from mixed event questions and may not carry over.

## Which search terms should the user copy and paste?

### Takeaway
GitHub search works best with a topic or exact paper name plus a date filter. arXiv and Google are better for evidence. Star counts did not track evidence quality.

### Cited Findings
GitHub searches run on 29 December 2026 via [GitHub search](https://github.com/search):

| # | Paste this | Where | Result quality |
|---|---|---|---|
| 1 | `topic:trading-agents stars:>300 pushed:>2026-10-01` | GitHub | Good: 6 results, all relevant, includes `LLMQuant/awesome-trading-agents` (CC0, 1,131 stars) as a directory |
| 2 | `LLM trading benchmark stars:>50` | GitHub | Good: 4 results, including `BichengWang/RL-pricing` (MIT, 335 stars), which says it re-tests published trading claims. Not assessed further |
| 3 | `backtest overfitting deflated sharpe` | GitHub | Mixed: 126 results, many tiny and new. Sort by stars and check licences |
| 4 | `forecasting bot metaculus` | GitHub | Mixed: 172 results; the two official Metaculus repos lead, the rest are mostly tiny |
| 5 | `topic:forecasting topic:llm calibration` | GitHub | Weak but interesting: 31 results, top one has 5 stars. For ideas only |
| 6 | `multi-agent debate stars:>100 pushed:>2026-06-01` | GitHub | Mixed: 7 results, includes `sjsyrek/design-council` (MIT, 187 stars), a council of Claude agents for design |
| 7 | `LLM trading agents look-ahead bias benchmark` | arXiv | Not run on arXiv itself; a similar web search found most key papers here |
| 8 | `multi-agent deliberation forecasting Brier score` | arXiv | Not run on arXiv itself; a similar web search found both deliberation papers |
| 9 | `LLM alpha discovery multiple testing deflated Sharpe 2026` | Google | Not run on Google; a near-identical web search gave strong results |
| 10 | `"LLM trading" live results "after costs" -crypto -course` | Google | Untested; aims to filter out sales pages |

- Searches that returned nothing: `prediction ledger brier agent`, `alpha mining LLM stars:>100 pushed:>2026-06-01`, `InfoDelphi`.

### Inferences
- Before using any result, check four things: licence, last push, whether costs are deducted, and whether the test falls after the model's training cutoff.

### Gaps
- arXiv's and Google's own search pages were not tested; terms 7 to 9 are based on equivalent web searches.
