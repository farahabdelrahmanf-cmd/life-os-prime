# Backtesting, portfolio testing and guarding against overfitting

Checked 29 December 2026. Stars, licence and "last push" come from GitHub's search endpoint; release dates and dependencies from PyPI. "Last push" can be a push to any branch, so it is not strictly the last commit to the main one. No project was installed, run or code-reviewed. Star counts show popularity, not correctness.

Search links below look like `https://api.github.com/search/repositories?q=repo:OWNER/NAME`; [PyPI bt] style links are the JSON metadata pages.

## What is the ranked shortlist?

### Takeaway
Keep the live tool standard-library only. Add five small things of our own first (listed under the last-but-one heading), then use `bt`, `arch` and `purgedcv` as occasional outside checkers in a separate environment, and `fja05680/sp500` as data. No library found closes the survivorship gap alone, because the missing piece is prices for dead companies.

### Cited Findings

| Rank | Project | What it does / exact gap closed | Licence | Last push / release | Stars | Weight | Adoption |
|---|---|---|---|---|---|---|---|
| 1 | `pmorissette/bt` | Portfolio backtester. Second opinion on whole-account results: growth and worst fall for the index and monthly-rotation books | MIT | 28 Dec 2026 / 1.4.1, 10 Oct 2026 | 3,086 | bt needs ffn, pyprind, tqdm; ffn brings numpy, pandas, scipy, scikit-learn, matplotlib | Low to medium: a separate script of roughly 40 lines (estimate) |
| 2 | `bashtage/arch` | White/Hansen data-snooping test (SPA), Romano-Wolf stepwise test, block bootstraps, volatility models. Closes "is the best of all our ideas better than luck, given they overlap?" | NCSA (permissive) | 29 Dec 2026 / 9.0.0, 11 Nov 2026 | 1,756 | numpy, pandas, scipy, statsmodels | Medium: lab must first save monthly results |
| 3 | `eslazarev/purged-cross-validation` (PyPI `purgedcv`) | Deflated Sharpe, probability of backtest overfitting (PBO), purged and combinatorial splits | MIT | 26 Dec 2026 / 1.0.9, 26 Dec 2026 | 78 | numpy, pandas, scikit-learn, scipy | Low as a checker of our own formula |
| 4 | `fja05680/sp500` (data) | S&P 500 membership lists since 1996. Closes half of survivorship bias: who was in the index, not their prices | MIT | 24 Dec 2026 / no package checked | 990 | A list, no library | Low to load, hard to use fully |
| 5 (optional) | `ranaroussi/quantstats` | HTML performance report: drawdowns, monthly returns, Monte Carlo | Apache-2.0 | 2 Nov 2026 / 0.0.86, 27 Sep 2026 | 8,169 | matplotlib, numpy, pandas, scipy, seaborn, tabulate, yfinance | Low, but calculation complaints exist |
| 6 (later) | `ml4t/diagnostic` | One package with deflated Sharpe, PBO, White's Reality Check and combinatorial splits | MIT | 29 Dec 2026 / 0.2.1, 13 Nov 2026 | 65 | Heavy: 15 direct requirements, including arch, polars, pyarrow | Medium; an alternative to 2 + 3, not an addition |

- Table sources, GitHub: [bt, ffn and backtesters](https://api.github.com/search/repositories?q=repo:pmorissette/bt), [arch](https://api.github.com/search/repositories?q=repo:bashtage/arch), [purged-cross-validation](https://api.github.com/search/repositories?q=repo:eslazarev/purged-cross-validation), [sp500](https://api.github.com/search/repositories?q=repo:fja05680/sp500), [quantstats](https://api.github.com/search/repositories?q=repo:ranaroussi/quantstats), [ml4t/diagnostic](https://api.github.com/search/repositories?q=repo:ml4t/diagnostic).
- Table sources, PyPI: [bt](https://pypi.org/pypi/bt/json), [ffn](https://pypi.org/pypi/ffn/json), [arch](https://pypi.org/pypi/arch/json), [purgedcv](https://pypi.org/pypi/purgedcv/json), [quantstats](https://pypi.org/pypi/quantstats/json), [ml4t-diagnostic](https://pypi.org/pypi/ml4t-diagnostic/json).

**Notable ones to avoid or leave for now**

| Project | Why not |
|---|---|
| `kernc/backtesting.py` (9,560 stars, last push 5 Aug 2026) | **AGPL-3.0: resale warning.** Also one asset at a time, so it does not close the whole-account gap |
| `polakowo/vectorbt` (10,353, 28 Dec 2026) | **Apache 2.0 with Commons Clause: not open source in the usual sense.** You may not sell products or services that are primarily this software. 18 direct dependencies |
| `edtechre/pybroker` (3,759, 28 Dec 2026) | **Apache 2.0 with Commons Clause**; its PyPI label says "Free for non-commercial use". Avoid for anything resold |
| `mementum/backtrader` (23,989; last push Aug 2024, last release Apr 2023) | **GPL-3.0** and stale |
| `Lumiwealth/lumibot` (2,365, 29 Dec 2026) | **GPL-3.0**, very large dependency list, built to place trades |
| `cvxportfolio` | **GPLv3**; last release July 2025 |
| `hudson-and-thames/mlfinlab` (4,995, last push Oct 2023) | **All rights reserved; commercial use needs a paid licence.** Not on PyPI today. Forks may inherit the restriction |
| `esvhd/pypbo` (149, 6 Jul 2026) | **AGPL-3.0**, not on PyPI |
| `quantskills/skill-backtest-overfit` (44, 5 Nov 2026) | **GPL-3.0** |
| `nautechsystems/nautilus_trader` (32,956, 29 Dec 2026) | Excellent activity but far too much: a 189 MB package for real-time, event-driven trading. LGPL-3.0: generally usable as an unmodified library, with duties if you change or bundle it |
| `QuantConnect/Lean` (23,215, 29 Dec 2026) | Apache-2.0 engine, but its command-line tool needs Docker and membership of a paid-tier organisation |
| `fasiondog/hikyuu` (3,895, 29 Dec 2026) | 91 MB, C++ core, database clients and China-market data packages. GitHub says Apache-2.0, PyPI says MIT |
| zipline-reloaded (release 3.2.1, 25 Oct 2026) | Apache-2.0 and maintained, but about 25 direct dependencies and pandas held below 3.0 |

- Backtester sources: [backtesting.py](https://pypi.org/pypi/backtesting/json), [vectorbt licence text](https://pypi.org/pypi/vectorbt/json), [PyBroker](https://pypi.org/pypi/lib-pybroker/json), [backtrader](https://pypi.org/pypi/backtrader/json), [lumibot](https://pypi.org/pypi/lumibot/json), [cvxportfolio](https://pypi.org/pypi/cvxportfolio/json), [nautilus_trader](https://pypi.org/pypi/nautilus_trader/json), [hikyuu](https://pypi.org/pypi/hikyuu/json), [zipline-reloaded](https://pypi.org/pypi/zipline-reloaded/json). GitHub figures: [example query](https://api.github.com/search/repositories?q=repo:nautechsystems/nautilus_trader).
- mlfinlab terms were seen only in search summaries of its [indexed docs](https://docsearch.algolia.com/mcp/docs/repo/hudson-and-thames/mlfinlab) and the fork [famlafl](https://pypi.org/project/famlafl/), whose page says derived code stays "all rights reserved". An early 0.0.1 release was listed as [BSD](https://libraries.io/pypi/mlfinlab/0.0.1). GitHub reports no standard licence.
- LEAN requirements were seen in search extracts of [QuantConnect's getting-started page](https://www.quantconnect.com/docs/v2/lean-cli/key-concepts/getting-started.md) and [deployment page](https://www.quantconnect.com/docs/v2/lean-cli/backtesting/deployment.md).

### Inferences
- Licences in plain terms: MIT, BSD, NCSA and Apache-2.0 let you resell if you keep the notices. GPL can oblige you to give customers your source on the same terms if you distribute a combined product. AGPL extends that to people who use it over a network. Commons Clause blocks selling something whose value is substantially that software. This is a working guide, not legal advice.
- Smaller projects (`purgedcv`, the ml4t family) first appeared on GitHub in the last 14 months. Treat their numbers as a cross-check, not an authority.

### Gaps
- GitHub search returned no entry for `stefan-jansen/zipline-reloaded`, or for pyfolio-reloaded or empyrical-reloaded, although PyPI still links there. Stars and last push for these three are therefore unknown. They may have moved or be unindexed.

## Which backtester best fits whole-account tests with dividends, cash and costs?

### Takeaway
None fits better than the tool's own `play_session()`. Replay that over history as the primary test, and use `bt` as an independent check on the two simple portfolio books.

### Cited Findings
- Local code: `play_session()` already pays dividends, charges costs, fills at the open, checks the stop before the target, and records daily account value (`/home/user/life-os-prime/council/engine.py`, lines 288-362). It has no interest on idle cash.
- Local code: dividends stay as cash. The index book buys SPY once and never reinvests, so it slightly understates a real reinvesting index fund (same file, lines 289-300).
- Local code: the opening-range book needs 5-minute bars, fetched for at most 60 days (line 510). It cannot be replayed over years with the current feed.
- bt models commissions and transaction costs, nests strategies and securities in one tree, and rebalances on schedules — [PyPI, bt](https://pypi.org/pypi/bt/json).
- bt lists a `CouponPayingSecurity` with coupons and holding costs, but only a third-party page showed this and its example was incomplete — [Tessl](https://tessl.io/registry/tessl/pypi-bt/files/docs/specialized-securities.md).
- backtesting.py's own guide says it does not really support stock picking or multi-asset rebalancing — [Quick Start, read through a search extract](https://kernc.github.io/backtesting.py/doc/examples/Quick%20Start%20User%20Guide.html).
- Newer: `ml4t/backtest` (MIT, 60 stars, release 0.2.2 on 27 Nov 2026) is event-driven and allows fractional shares, but states that **corporate actions, taxes and currency conversion are not modelled** — [PyPI](https://pypi.org/pypi/ml4t-backtest/json).
- Newer: `QuantJourneyOrg/quantjourney-bt` (Apache-2.0, 763 stars, first PyPI release July 2026) has 13 direct dependencies and says long/short examples do not model financing by default — [PyPI](https://pypi.org/pypi/quantjourney-bt/json), [GitHub](https://api.github.com/search/repositories?q=repo:QuantJourneyOrg/quantjourney-bt).
- Newer: `zachisit/july-backtester` (MIT, 52 stars, pushed 29 Dec 2026) advertises point-in-time universes, Monte Carlo and walk-forward tests for US shares. Worth watching; its data needs were not checked — [GitHub](https://api.github.com/search/repositories?q=repo:zachisit/july-backtester).
- Newer: `manifoldbt` has a licence with a separate, custom engine part ("LicenseRef-Manifold-BT-Engine"). Avoid until read — [PyPI](https://pypi.org/pypi/manifoldbt/json).

### Inferences
- With bt, the simple route is to feed dividend-adjusted closes and include a Treasury-bill fund as the "cash" asset. That covers dividends and cash interest without special features. It is a design suggestion, not something tested.
- bt works from price tables and scheduled weights, so it is a poor match for the council's five-day trades with intraday stop and target. Use it for index and rotation only.
- The council's own past choices cannot be fairly backtested: the language model may already know what happened. Only the mechanical books and setups can be replayed. The forward paper record is the council's real test.

### Gaps
- Official bt, backtesting.py and skfolio documentation sites, `bashtage.github.io` and `www.lean.io` were blocked by the network policy. Built-in cash interest and dividend handling in bt are unconfirmed.
- LEAN's current data prices were not found.

## Which libraries cover deflated Sharpe, overfitting probability, purged splits and reality checks?

### Takeaway
`arch` for the reality-check family and `purgedcv` for deflated Sharpe and PBO. Purged cross-validation adds little now, because the lab tests fixed rules rather than training a model.

### Cited Findings

| Method | arch | purgedcv | ml4t-diagnostic | skfolio |
|---|---|---|---|---|
| Deflated Sharpe | not found | yes | yes | not checked |
| PBO | not found | yes | yes | not checked |
| Combinatorial purged splits | not found | yes | yes | yes |
| White / Hansen test | yes | not found | yes (White) | not checked |

- arch's `SPA` tests many alternatives against one benchmark and is also called the Reality Check; `StepM` returns which models beat it — [arch docs, search extract](https://arch.readthedocs.io/en/latest/multiple-comparison/generated/arch.bootstrap.SPA.html).
- purgedcv's function list names deflated and probabilistic Sharpe, PBO, purged k-fold and walk-forward — [PyPI](https://pypi.org/pypi/purgedcv/json).
- ml4t-diagnostic lists deflated Sharpe, PBO, false-discovery control and White's Reality Check — [PyPI](https://pypi.org/pypi/ml4t-diagnostic/json).
- skfolio (BSD-3-Clause, 2,842 stars, 1.18.8 on 27 Dec 2026) offers `CombinatorialPurgedCV`, but is mainly a portfolio optimiser built on scikit-learn and cvxpy — [PyPI](https://pypi.org/pypi/skfolio/json), [GitHub](https://api.github.com/search/repositories?q=repo:skfolio/skfolio). Leave until the tool chooses portfolio weights.
- The deflated Sharpe ratio corrects for picking the best of many tests and for non-normal returns (Bailey and López de Prado, 2014) — [SSRN](https://papers.ssrn.com/abstract=2460551).
- Trials that resemble each other are not independent, so the count must be adjusted — [Wikipedia](https://en.wikipedia.org/wiki/Deflated_Sharpe_ratio).
- Caution from a synthetic demonstration by a small project: deflated Sharpe, PBO and walk-forward can all be fooled when the whole sample was lucky; only independent data helps — [backtest-lab README](https://pypi.org/pypi/btlab/json). Single author, not independently checked.
- `mnemox-ai/deflated-sharpe` (Apache-2.0, 9 stars) has zero dependencies, but one release only, March 2026 — [PyPI](https://pypi.org/pypi/deflated-sharpe/json). Useful as a second reference; its shortcut signature takes only a Sharpe, trial count and observation count in the quick start.

### Inferences
- **Weakness in the current rising bar** (`/home/user/life-os-prime/council/research.py`, line 263). It asks more of idea 100 than idea 1, but earlier passes were judged at the lower bar. My calculation, assuming independent ideas with no real edge and normally distributed scores: the chance of at least one false "earned a final test" is about 11% after 10 ideas, 18% after 50 and 21% after 100, not 5%.
- The sealed final test still guards the way, so this is a leak, not a failure. Its own bar starts again at 2.0.
- Three possible fixes: decide the total number of ideas in advance (50 ideas gives a fixed bar of 3.09); re-judge all earlier passes against today's bar; or save monthly results and run SPA over the whole set.
- Deflated Sharpe is not automatically stricter than what exists. For 50 unrelated ideas the luckiest score expected by chance is about 2.28, below the lab's bar of 3.09. Its extra value is handling lopsided returns and near-duplicate ideas.
- Purging is already done in simple form: explore trades must finish before the split date, and trades do not overlap within a symbol (lines 229-239).
- `run_idea()` keeps only averages. SPA and PBO need each idea's month-by-month results, so **saving that list is the first step** for either library. Past trials can be recomputed from their stored settings, provided the price history has not been revised.

### Gaps
- "Not found" means not named in the pages read, not proven absent.
- The formulas in purgedcv, ml4t-diagnostic and deflated-sharpe were not verified against the paper.

## Which reporting libraries are maintained?

### Takeaway
All four are alive. For worst fall, yearly growth and volatility, write our own; if a polished report is wanted, ffn comes with bt and QuantStats is the richer option.

### Cited Findings

| Library | Licence | Latest release | Note |
|---|---|---|---|
| ffn | MIT | 1.4.1, 10 Oct 2026 | 2,714 stars, pushed 29 Dec 2026; required by bt |
| quantstats | Apache-2.0 | 0.0.86, 27 Sep 2026 | HTML reports; 129 open issues and pull requests |
| pyfolio-reloaded | Apache-2.0 | 0.10.3, 2 Dec 2026 | Notebook-style; needs IPython, matplotlib, scikit-learn |
| empyrical-reloaded | Apache-2.0 | 0.7.3, 16 Nov 2026 | Fixes only; new features go to ML4T Diagnostic |

- Sources: [ffn](https://pypi.org/pypi/ffn/json), [quantstats](https://pypi.org/pypi/quantstats/json), [quantstats on GitHub](https://api.github.com/search/repositories?q=repo:ranaroussi/quantstats), [pyfolio-reloaded](https://pypi.org/pypi/pyfolio-reloaded/json), [empyrical-reloaded, including its maintenance statement](https://pypi.org/pypi/empyrical-reloaded/json).
- QuantStats users have reported wrong year counts in yearly growth and different answers from two report functions — [issue list mirror](https://issues.ecosyste.ms/hosts/GitHub/repositories/ranaroussi%2Fquantstats/issues?page=1). Whether these are fixed in 0.0.86 is unknown.

### Inferences
- If QuantStats is used, compare its growth and worst-fall numbers with our own before showing them to anyone.

### Gaps
- Current status of the QuantStats issues was not confirmed.

## How do we close the volatility and survivorship gaps?

### Takeaway
The volatility gap is a few lines of our own code. Survivorship needs data, and for now the honest move is to label affected results and lean on the fund-based lab.

### Cited Findings
- Local code: `forecast()` counts how often a move of that size happened in five years, regardless of whether markets are calm or wild now (`research.py`, lines 134-139).
- Local code: `run_idea()` compares a signal with the average stretch in the same fund, not one of similar volatility (lines 231-237).
- Filtered historical simulation divides past returns by their volatility at the time, then rescales to today's. Weighted-average or GARCH volatility can be used — [Bank of England working paper](https://www.bankofengland.co.uk/-/media/boe/files/working-paper/2015/filtered-historical-simulation-value-at-risk-models-and-their-competitors.pdf), [Federal Reserve paper](https://federalreserve.gov/Pubs/feds/2001/200127/200127pap.pdf). Both were seen as search extracts, and both concern loss estimates rather than direction forecasts.
- `fja05680/sp500` holds current and historical S&P 500 lists since 1996 — [GitHub](https://api.github.com/search/repositories?q=repo:fja05680/sp500). `louissll/sp500-historical-constituents` covers daily membership with period tickers, but has 2 stars, is new, and its **CC-BY-SA-4.0 licence requires attribution and sharing adapted data on the same terms** — [GitHub](https://api.github.com/search/repositories?q=repo:louissll/sp500-historical-constituents).
- Yahoo data is commonly reported to lack most delisted companies — [R-bloggers](https://r-bloggers.com/2021/08/when-yahoo-finance-doesnt-have-de-listed-tickers-needed), [vendor guide, commercial interest](https://marketparquet.com/guides/yfinance-limitations-backtesting). No official Yahoo statement was found.

### Inferences
- Survivorship bias mainly touches the engine's 25 hand-picked shares and their five-year track record. The lab's 16 broad funds are far less exposed, although choosing today's surviving funds is still a mild bias.
- `any_day`, the engine's comparison trade, uses the same 25 shares. It offsets part of the bias, but not all.
- A membership list without dead companies' prices can give false comfort. Use it to report coverage ("prices found for X% of members on that date") and refuse a verdict when coverage is low.

### Gaps
- No free, licence-clear source of delisted share prices was verified.

## When is writing 50 lines ourselves better than a dependency?

### Takeaway
Write it when the sum is short, checkable by hand and runs every day. Borrow when the method is statistically delicate, runs rarely, and can stay outside the live tool.

### Cited Findings
- The current tool states "Standard library only. No broker, no keys, no real orders" (`engine.py`, line 2) and has its own test files (`/home/user/life-os-prime/council/test_engine.py`, `test_research.py`).

### Inferences
Line counts are estimates.

| Job | Verdict | Size |
|---|---|---|
| Worst fall, yearly growth, time under water | Write | about 15 lines |
| Volatility-adjusted base rate for forecasts and lab | Write | about 10-15 lines |
| Whole-account replay of the index, rotation and dip books, plus daily cash interest | Write, reusing `play_session()`; split books needing 5-minute data out first | about 60-80 lines |
| Fix the rising bar | Write | under 10 lines |
| Deflated Sharpe | Write with `statistics.NormalDist`; check against `purgedcv` once | about 25 lines |
| Data-snooping test over all ideas | Borrow `arch`, run monthly at most | about 30 lines of glue |
| Independent account check | Borrow `bt`, separate environment | about 40 lines |
| Combinatorial cross-validation | Skip until a model is trained | 0 |

Sketch for the volatility-adjusted base rate (untested, for the builder):

```python
# vol[i] = weighted-average daily volatility using closes up to i only
past = [(c[i+n]/c[i] - 1) * vol[-1]/vol[i] > move for i in range(60, len(c)-n)]
```

- Test it before trusting it: score old forecasts with both base rates and keep the one with the smaller average squared miss. It rescales average drift too, a small distortion at 1 to 20 days.
- Suggested order: (1) replay plus worst fall, (2) volatility-adjusted base rate, (3) bar fix and saving monthly results, (4) `bt` cross-check, (5) `arch` once there are enough ideas, (6) membership data with a coverage warning.
- Risks when borrowing: pin exact versions, install in a separate environment, and never let the checker write to the ledger.

### Gaps
- None of the proposed code was built or tested here.

## What search terms should the user try?

### Takeaway
GitHub works best with short phrases plus filters. The best tested searches are 1 to 3.

### Cited Findings
GitHub searches were run on 29 December 2026 through its [search endpoint](https://api.github.com/search/repositories?q=backtest+overfitting+language:Python+stars:%3E5). Google, arXiv and PyPI rows were not tested in those exact words on those sites.

| # | Copy and paste | Where | Result quality |
|---|---|---|---|
| 1 | `backtest overfitting language:Python stars:>5` | GitHub | Good: 11 results, mostly on topic; check licences |
| 2 | `sp500 historical components` | GitHub | Good: 5 results, best one first |
| 3 | `survivorship-free backtest` | GitHub | Good: 19 results, one maintained US project on top |
| 4 | `purged cross validation license:mit` | GitHub | Fair: 46 results, one strong, long tail of student work |
| 5 | `deflated sharpe pushed:>2026-06-01 stars:>5` | GitHub | Fair: 11 results; includes hype and one "jailbreak" repo to ignore |
| 6 | `portfolio backtesting language:Python license:mit stars:>200 pushed:>2026-06-01` | GitHub | Fair: 4 results, general finance toolkits |
| 7 | `"filtered historical simulation" forecast volatility scaling` | Google | Untested here; a similar web search found central bank papers |
| 8 | `"backtest overfitting" AND "multiple testing"` | arXiv | Untested |
| 9 | `deflated sharpe` | PyPI | Untested; open each result and check release history and licence |
| 10 | `site:quantconnect.com survivorship bias delisted data` | Google | Untested |

- Poor GitHub searches: `portfolio backtest dividends python stars:>20` and `point-in-time index constituents python` returned nothing. `white reality check data snooping` returned 7 small results, including recently created, randomly named accounts with the same descriptions as other projects.

### Inferences
- Do not install from those copycat repositories. Identical descriptions under random names are a common warning sign, though I did not inspect them.
- Adding `license:mit` or `license:apache-2.0` to a GitHub search removes most resale problems early. Still read the licence file: vectorbt and PyBroker show up as "other".

### Gaps
- Search quality on Google, arXiv and PyPI was not measured.
