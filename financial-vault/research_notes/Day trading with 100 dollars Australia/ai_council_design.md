# Multi-agent LLM trading councils: design, real performance, and safeguards

Research date: 2026-12-28. Evidence labels used on every finding:

- **[READ]** = I opened the source text itself (GitHub-hosted files only).
- **[SEARCH]** = seen only in a search summary/snippet. arXiv, SSRN, sec.gov, alpaca.markets, nof1.ai, owasp.org and vendor sites were blocked by this session's network settings, so **no academic paper was opened in full**. Paper numbers below are leads to check, not verified figures.
- **[CALC]** = my own arithmetic.

## 1. What do multi-agent LLM trading frameworks look like, and what do they report?

### Takeaway
The frameworks share one shape: specialist analysts, a bull/bear argument, a trader, a risk step and a portfolio manager. Their headline returns come from short, small backtests that later work suggests are inflated by data leakage. The most useful idea to copy is ai-hedge-fund's risk step, which is ordinary code rather than an LLM.

### Cited Findings
**TradingAgents**
- Roles in v0.2.0: four analysts (fundamentals, sentiment, news, technical); bullish and bearish researchers who debate; a trader; a risk-management team; and a portfolio manager who approves or rejects. Orders go to a *simulated* exchange. [READ] — [v0.2.0 README](https://github.com/TauricResearch/TradingAgents/blob/v0.2.0/README.md)
- The same README says results vary with the model, temperature, period, data quality "and other non-deterministic factors", and that it is "not intended as financial, investment, or trading advice". [READ] — [v0.2.0 README](https://github.com/TauricResearch/TradingAgents/blob/v0.2.0/README.md)
- Defaults are one debate round and one risk-discussion round, with yfinance as the data source for prices, indicators, fundamentals and news. [READ] — [v0.2.0 default_config.py](https://github.com/TauricResearch/TradingAgents/blob/v0.2.0/tradingagents/default_config.py)
- The current repo has changed into a general finance-research terminal product (a lead agent delegating to equity research, macro, quant and risk specialists), installed by `curl | sh` or npm. Tutorials describing the bull/bear pipeline refer to older versions. [READ] — [current repo](https://github.com/TauricResearch/TradingAgents)
- Reported results: AAPL +26.62% (Sharpe 8.21), GOOGL +24.36% (Sharpe 6.39), AMZN +23.21% (Sharpe 5.60), over only 1 Jan to 29 Mar 2024. [SEARCH] — [arXiv 2412.20138](https://arxiv.org/pdf/2412.20138)
- Secondary critiques say about 11 LLM calls and 20+ tool calls per prediction, no repeated runs or confidence intervals, rule-based baselines only, no ablation separating debate from extra compute, and no transaction costs modelled. I could not check these against the paper. [SEARCH] — [Consultance review](https://consultance.ai/blog/tradingagents-review-2026)

**AI Hedge Fund (virattt)**
- The July 2026 version had 19 agents: 13 famous-investor personas, four analysts (valuation, sentiment, fundamentals, technicals), a risk manager and a portfolio manager. [READ] — [v2026.7.10 README](https://github.com/virattt/ai-hedge-fund/blob/v2026.7.10/README.md)
- Its risk manager makes **no LLM call**. It computes 60-day volatility and correlation, then caps each position at roughly 5-25% of the portfolio before a 0.7x-1.1x correlation multiplier. If price data is missing, the limit is zero (fails closed). [READ] — [risk_manager.py](https://github.com/virattt/ai-hedge-fund/blob/v2026.7.10/src/agents/risk_manager.py)
- Its vision document describes the risk model as "hard limits the analysts cannot override", with one code path for backtest, paper and live. It also says much of the vision is aspirational. [READ] — [VISION.md](https://github.com/virattt/ai-hedge-fund/blob/v2026.7.10/VISION.md)
- The current app has paper-trading and backtest modes, an approval step showing the exact decision before anything trades, a kill switch, a benchmark curve, and a hash-chained ledger. It states it is for education only, "not intended for real trading or investment", and that it "does not actually make any trades". [READ] — [current README](https://github.com/virattt/ai-hedge-fund)

**FinMem and FinCon**
- FinMem is a *single* agent with three modules: profile, layered memory and decision-making. Its authors claim leading performance against other algorithmic agents. [READ, README only] — [FinMem repo](https://github.com/pipiku915/FinMem-LLM-StockTrading)
- A later leakage study tested FinMem, FinCon, TradingAgents and QuantAgent beyond the model's training cutoff. Sharpe fell 51% (QuantAgent) to 62% (FinCon); total return fell 50% (TradingAgents) to 72% (FinMem). [SEARCH] — [Profit Mirage, arXiv 2510.07920](https://arxiv.org/pdf/2510.07920)

### Inferences
- A Sharpe of 5-8 over three months on three mega-cap stocks is a warning sign, not a target.
- Celebrity-investor personas are a poor template for a small council. Most apply long-horizon valuation styles to the same data, which does not suit short-term trading.

### Gaps
- FinCon's paper and code were not opened; its manager/analyst hierarchy and self-reported results are not documented here.
- I found no independent replication of TradingAgents' returns.

## 2. What do independent or live evaluations show?

### Takeaway
There is no dependable evidence that LLM agents beat buy-and-hold after costs. Some live benchmarks are favourable over short windows, but longer, broader and larger-scale tests are mostly negative. Better general-purpose models are not reliably better traders.

### Cited Findings
**Large-scale live record**
- A 2026 paper covers two production fleets: 3,505 user-funded vaults trading real ETH for 21 days, and 500-599 agents on Hyperliquid perpetuals from June 2026. Neither showed a stable directional edge. The second fleet's P&L was about -$217K after fees and -$148K at zero fees, so it lost before costs too. [SEARCH] — [arXiv 2609.05663](https://arxiv.org/pdf/2609.05663)
- The authors found the operating layer (UI templates, sliders, leaderboards) explained far more behaviour than strategy prose. A secondary source says a simple stop-loss/take-profit set at entry beat the bots' own exits. Some of this fleet's data comes from a paper engine, and secondary sources disagree on window dates. [SEARCH] — [arXiv 2609.05663](https://arxiv.org/pdf/2609.05663); [authors' blog](https://www.dxrg.ai/blogs/continuous-record-paper)

**Long backtest with bias controls**
- FINSABER tested LLM strategies over 20 years and 100+ symbols, including delisted stocks. Reported advantages largely disappeared. The authors' slides say buy-and-hold significantly beat both LLM agents in every bias-mitigated setup (p ≤ 0.0117). [SEARCH] — [arXiv 2505.07078](https://arxiv.org/pdf/2505.07078); [slides](https://waylonli.com/files/finsaber-slides.pdf)
- The same paper reports LLM strategies were too conservative in bull markets and too weakly risk-controlled in bear markets. [SEARCH] — [arXiv 2505.07078v5](https://arxiv.org/html/2505.07078v5)

**Live or recent-data benchmarks**
- LiveTradeBench ran 21 LLMs live for 50 days. General ability (LMArena score) barely correlated with stock returns (0.054) and correlated negatively on Polymarket (-0.38). It omits transaction costs and slippage, according to secondary sources. [SEARCH] — [arXiv 2511.03628](https://arxiv.org/html/2511.03628v1); [benchmarks.finance](https://benchmarks.finance/benchmarks/livetradebench/)
- AI-Trader (live; US stocks, A-shares, crypto) found general intelligence does not automatically become trading skill, and that risk control was the differentiator. [SEARCH] — [arXiv 2512.10971](https://www.arxiv.org/pdf/2512.10971)
- **Conflict:** StockBench summaries differ by version. One says most models fail to beat buy-and-hold; a later survey says the revised version found most beat it. Its baseline returned only +0.4% with a -15.2% drawdown, and top agents had drawdowns of about -11% to -14%. [SEARCH] — [v1/v2 text](https://arxiv.org/html/2510.02209v2); [survey, arXiv 2611.40358](https://arxiv.org/pdf/2611.40358)
- StockBench's own script defaults to a four-month window (1 Mar to 30 Jun 2025) on 20 Dow stocks. [READ] — [StockBench repo](https://github.com/ChenYXxxx/stockbench)
- **Contrary evidence:** the Agent Market Arena paper says LLM agents often surpass buy-and-hold in live multi-market tests. [SEARCH] — [arXiv 2510.11695](https://arxiv.org/pdf/2510.11695)

**Alpha Arena (real money, $10,000 per model, late 2025)**
- Four of six models lost money in Season 1. Winner Qwen3 Max ended at $12,231; the worst lost more than 60%. [SEARCH] — [ForkLog](https://forklog.com/en/four-out-of-six-ai-models-suffer-losses-in-trading-tournament/)
- Organisers said early results were dominated by trading costs because agents over-traded for small gains. [SEARCH] — [iWeaver summary](https://iweaver.ai/blog/alpha-arena-ai-trading-season-1-results)
- In Season 1.5 (US tech stocks), only 6 of 32 results were profitable and the combined portfolio fell about a third. [SEARCH] — [ForkLog](https://forklog.com/en/ai-model-grok-4-2-triumphs-in-trading-tournament/amp)

**Leakage specific to LLMs**
- Even with clean point-in-time inputs, model weights may already encode what happened. Data-pipeline audits cannot detect this. [SEARCH] — [arXiv 2605.24564](https://arxiv.org/pdf/2605.24564)
- Recommended remedy in this literature: forward testing, with each decision logged before the outcome exists and model versions and costs recorded. [SEARCH] — reported from a search across [arXiv 2607.04958](https://arxiv.org/pdf/2607.04958) and [arXiv 2605.19337](https://arxiv.org/pdf/2605.19337); I could not tell which paper the wording came from.

### Inferences
- The council should be presented as a discipline, education and record-keeping tool, not a source of profit.
- LLM judgement should not be "backtested" on dates before its training cutoff. Backtest only the deterministic rules; evaluate the LLM layer forward in paper trading.
- Every scoreboard should show buy-and-hold of a broad index fund and a "do nothing/cash" line, net of fees and of AI running costs.
- Fix exits at entry and enforce them in code; do not let a model improvise them.

### Gaps
- No benchmark found covers a very small account, Australian residents, or human-approved LLM advice. All evidence is by analogy.
- Alpha Arena reports publish no significance test, and a handful of runs over weeks says little about skill.

## 3. Which roles add value, which duplicate, and does debate beat one agent plus checks?

### Takeaway
At equal compute, general LLM research finds debate often ties or loses to a single strong agent. Trading papers do report gains from multiple agents, but generally without compute-matched comparisons. A pipeline with one accountable decision point resists fake news far better than peer debate.

### Cited Findings
**General evidence against debate**
- With equal thinking-token budgets, single agents match or beat multi-agent systems on multi-hop reasoning; many reported gains come from uncounted extra compute. [SEARCH] — [arXiv 2604.02460](https://arxiv.org/abs/2604.02460)
- Across four LLMs and nine benchmarks, debate did not reliably beat chain-of-thought or self-consistency. [SEARCH] — [arXiv 2502.08788](https://arxiv.org/pdf/2502.08788)
- A review of audits says multi-agent gains shrink as the base model improves. [SEARCH] — [arXiv 2611.17610](https://arxiv.org/pdf/2611.17610)

**Trading evidence in favour**
- One simulated-market study reports debate cut maximum drawdown from 9.73% to 5.33% versus a single agent. [SEARCH] — [arXiv 2609.29701](https://arxiv.org/pdf/2609.29701)
- A crypto portfolio study reports multi-agent beating single-agent under three different models. [SEARCH] — [arXiv 2501.00826](https://arxiv.org/html/2501.00826v3)
- One ablation found the technical-analysis agent was a primary performance driver. [SEARCH] — [arXiv 2602.23330](https://arxiv.org/html/2602.23330v1)
- A 2026 survey says role and communication ablations are needed before crediting gains to coordination instead of extra compute. [SEARCH] — [arXiv 2605.19337](https://arxiv.org/html/2605.19337)

**Closest match to the planned design**
- AgenticAITA uses an analyst, a risk manager with deterministic hard gates, and an execution step. The gates rejected about 3.2% of invocations. Its random-signal comparison was still deferred, so it does not show an edge. [SEARCH] — [arXiv 2605.12532](https://arxiv.org/html/2605.12532)

**Architecture and manipulation**
- With fabricated news, a hub-style pipeline cut attack success to 9%, while peer debate stayed at 74%. [SEARCH] — [arXiv 2610.26438](https://arxiv.org/html/2610.26438)
- Another study of a four-role pipeline is summarised as finding no architecture inherently robust. [SEARCH] — [arXiv 2608.24069](https://arxiv.org/pdf/2608.24069)

**Cost**
- In one league of identical tasks, inference cost $8.25 with one model and $203.61 with another. [SEARCH] — [arXiv 2609.05663](https://arxiv.org/pdf/2609.05663)

### Inferences
Suggested council, by function (design judgement, not a tested result):

| Role | Built as | Why keep it |
|---|---|---|
| Data checker | Code | Rejects stale, missing or mismatched prices before anything else runs |
| Market and technical read | Code computes; LLM explains | The arithmetic must be reproducible |
| News and event reader | LLM, no tools or keys | Handles unstructured text; isolated because it reads untrusted content |
| Sceptic | LLM, one pass, separate context | One required counter-case captures most of the point of debate |
| Risk gate | **Code only, veto power** | Size, loss, fee and frequency limits |
| Decision writer (chair) | LLM | Produces one plain-English ticket, or "no trade" |
| Coach and journal | LLM on stored records | Post-trade review and beginner education |
| Compliance and tax record | Code plus checklist | Consistent logs and reminders |

- Merge or drop: separate sentiment and news agents; a separate fundamentals agent for intraday trades; several LLM "risk personalities"; celebrity personas; multi-round debates.
- Agents running on the same model with the same data are not independent votes. Do not display "6 of 7 agents agree" as confidence.
- Test the council against (a) one agent plus the same risk gate and (b) the rule with no LLM. Remove any role that does not improve results after its cost.
- **AI cost can exceed the account.** On $100, $0.10 of tokens per day over 250 trading days is $25, a 25% annual hurdle before brokerage. [CALC; the $0.10 is illustrative] Run the council once per day or only when a code-based screen fires.

### Gaps
- No study found compares multi-agent debate with a single agent plus deterministic checks, at matched compute, on live trading.
- I found no verified per-run dollar cost for TradingAgents.

## 4. Backtesting pitfalls

### Takeaway
A good backtest is easy to produce by accident and says little about the future, especially after trying many variants. Count every variant, hold out data, model realistic costs, and treat forward paper trading as the real test.

### Cited Findings
- Bailey, Borwein, López de Prado and Zhu show high backtest performance is easy to reach after a relatively small number of variants; under memory effects, overfitting leads to *negative* expected out-of-sample returns. [SEARCH] — [Pseudo-Mathematics and Financial Charlatanism](https://scholarworks.wmich.edu/math_pubs/40/)
- The deflated Sharpe ratio corrects for selection under multiple testing and for non-normal returns. [SEARCH] — [SSRN 2460551](https://papers.ssrn.com/abstract=2460551)
- Backtests in publications almost never declare how many trials were run. [SEARCH] — [Probability of Backtest Overfitting](https://papers.ssrn.com/abstract=2326253)
- Across 888 real algorithms on Quantopian, backtest Sharpe explained only about 1-2% of out-of-sample results, and more backtesting meant a bigger shortfall. Risk measures held up better than return measures. [SEARCH] — [CXO Advisory summary](https://www.cxoadvisory.com/big-ideas/in-sample-vs-out-of-sample-performance-of-888-trading-strategies); [Quantpedia](https://quantpedia.com/quantopians-academic-paper-about-in-vs-out-of-sample-performance-of-trading-alg/)
- Alpaca's paper simulator does **not** account for market impact, information leakage, latency slippage, queue position, price improvement, regulatory fees or dividends. It does not check order size against available liquidity, and gives random partial fills 10% of the time. [READ; archived docs, last commit April 2025] — [alpaca-docs paper-trading.md](https://github.com/alpacahq/alpaca-docs/blob/master/content/trading/paper-trading.md)
- Those docs say paper accounts default to $100k. Alpaca elsewhere advises testing with the realistic balance you would use live. [READ; archived docs] — [paper-trading.md](https://github.com/alpacahq/alpaca-docs/blob/master/content/trading/paper-trading.md); [user-protections.md](https://github.com/alpacahq/alpaca-docs/blob/master/content/trading/user-protections.md)

### Inferences
- **Luck from trying variants [CALC, standard expected-maximum approximation]:** for strategies with zero true edge, the best of 45 variants is expected to show an annualised Sharpe of about 1.0 over five years, or about 2.2 over one year. The best of 10 over one year is about 1.6.
- **Sample size [CALC]:** if the average trade makes 0.1R (R = amount risked) and results vary with a standard deviation of 1R, about 400 trades are needed for the average to sit two standard errors above zero. At 0.2R, about 100 are needed.
- **Thirty trades prove little [CALC]:** the 95% margin on a 50% win rate is about ±18 percentage points at 30 trades and ±10 at 100.
- Minimum rules: log every variant tried; choose parameters only on past data and roll forward (walk-forward); keep a final untouched period; include delisted securities or restrict claims to broad funds; act on the next available price, not the closing price that produced the signal; buy at ask and sell at bid, plus fees and currency conversion; stress costs at two times.
- Start paper trading with $100, not $100k. Otherwise position sizes, minimum orders and fee drag are unrealistic.

### Gaps
- Papers' formulas were not read directly. A build should implement the deflated Sharpe ratio from the original paper.

## 5. Promotion gates: paper to live, then scaling

### Takeaway
There is no agreed standard. Published thresholds are mostly vendor or blog rules of thumb, and commonly quoted counts of 30-50 trades test process discipline, not profitability. Gates should be fixed in advance and based on evidence, not calendar time or excitement.

### Cited Findings
- Kevin Davey's process, as summarised: walk-forward, then Monte Carlo resampling of trades to size drawdowns, then watching the strategy live without money for 6-12 months, with a stop-trading threshold set in advance. [SEARCH; secondary, duration not confirmed in his own text] — [Algo Advantage 036](https://algoadvantage.substack.com/p/036-kevin-davey-part-i-its-all-about)
- Checklist sites suggest at least 30 or at least 50 logged paper trades, worst paper drawdown within live tolerance, paper-versus-backtest divergence under 30%, and a kill switch actually tested in paper mode. [SEARCH; low-authority sources] — [Oyamori](https://oyamori.com/learning/paper-trading-vs-live-trading/); [Kvants](https://studio.kvants.ai/blog/paper-trading-to-live-trading); [Haythix](https://www.haythix.com/guides/paper-to-live-30-day-plan)
- One practitioner sets kill switches before deployment using the 95th-percentile drawdown from backtests and stress tests. [SEARCH] — [Inside Systematic](https://insidesystematic.substack.com/p/what-happens-after-a-strategy-goes)
- Why code-level limits matter: in 2012 Knight Capital's faulty router sent millions of orders over 45 minutes and lost more than $460 million. The SEC faulted its pre-trade controls, code deployment and testing. [SEARCH] — [SEC press release](https://www.sec.gov/news/press-release/2013-222); [WilmerHale](https://www.wilmerhale.com/insights/client-alerts/knight-capital-settles-rule-15c3-5-violations-with-sec-agrees-to-pay-12-million)

### Inferences
Proposed gates. **The numbers are my design defaults, not published standards:**

| Stage | Entry requirement | Size | Automatic stop |
|---|---|---|---|
| 0. Learn | User can explain spread, stop, position size and fees | None | n/a |
| 1. Rule backtest | Written rule; all variants logged; positive after 2x costs on untouched data | None | Discard on failure; no re-tuning on the holdout |
| 2. Paper, $100 balance | Stage 1 passed | Simulated | Drawdown beyond the stress-tested 95th percentile |
| 3. Smallest live size | At least 100 paper trades **and** 3 months; at least 95% of rules followed; kill switch tested; result after all costs not worse than the benchmark | Smallest permitted order | Daily loss 2%, weekly 5%, total 10%: stop and review |
| 4. Add capital | At least 100 live trades **and** 6 months; slippage within the modelled range; positive after AI and data costs | At most double per step | Drop one stage on breach |

- Passing 100 trades is consistent with luck (see section 4). Gate 3 means "safe to learn with small money", not "proven edge".
- Most strategies should fail these gates. "Keep paper trading" or "use a low-cost index fund instead" must be normal, clearly displayed outcomes.
- At $100, a 1% risk limit is $1 per trade. Fixed fees and minimum order sizes may make many trades impossible; the code should return "not viable at this size" and refuse to raise the risk.
- Scaling should come from verified performance or planned savings, never from doubling up after losses.
- Kill-switch triggers: loss limits, stale data, position mismatch with the broker, repeated order errors, too many orders per day, model or prompt version change, or user request. It should block new entries, cancel open orders, and require a manual reset after a cooling-off period.

### Gaps
- Nothing found from Robert Carver on minimum capital, and no regulator-endorsed retail gate.
- No evidence shows that any specific trade-count gate improves outcomes for beginners.

## 6. Security

### Takeaway
Assume any news item, post or filing the council reads could be false or hostile. False news is a bigger threat than hidden instructions, and human approval alone will not catch it. The model should hold no keys and have no path to the broker.

### Cited Findings
**Attacks measured in research**
- Over 10,000 decisions on 15 stocks, fabricated news succeeded 62% of the time versus 14% for instruction-style prompt injection. A named source or a "breaking news" label increased success. Recommended defences: verify provenance and gate on position size. [SEARCH] — [arXiv 2610.26438](https://arxiv.org/html/2610.26438)
- FinVault reports attack success of up to 50% on leading models with existing defences. [SEARCH] — [arXiv 2601.07853](https://arxiv.org/html/2601.07853v1)
- A 2026 study says three LLMs sold whole positions on fake headlines, including the hoax behind the 2000 Emulex crash. [SEARCH] — [arXiv 2609.19705](https://arxiv.org/pdf/2609.19705)

**Real incidents**
- 3Commas, December 2022: about 100,000 user API keys leaked and were used for unauthorised trades. Loss estimates range from about $6 million to over $27 million. [SEARCH] — [TechRadar](https://techradar.com/news/crypto-platform-3commas-confirms-major-api-breach-fbi-to-investigate); [ForkLog/HAPI](https://forklog.com/en/api-key-leaks-and-exchange-inaction-a-hapi-analysis-of-the-3commas-incident/)
- Grok/Bankr, May 2026: a Morse-code post was decoded by Grok and acted on by a connected trading bot, moving roughly $174,000-$204,000 in tokens. About 80% was reportedly returned. Analysts blamed standing spending power without limits. [SEARCH] — [Cointelegraph](https://cointelegraph.com/news/grok-bankr-wallet-free-nft-prompt-injection); [CryptoSlate](https://cryptoslate.com/how-one-trader-exploited-grok-and-morse-code-to-trick-ai-agent-into-sending-billions-of-crypto-tokens-from-a-verified-wallet/)

**OWASP guidance**
- OWASP says it is unclear whether any fool-proof prevention for prompt injection exists. It recommends least privilege, handling functions in code rather than giving them to the model, segregating untrusted content, validating output formats with deterministic code, and human approval of high-risk actions. [READ] — [LLM01:2025](https://github.com/OWASP/www-project-top-10-for-large-language-model-applications/blob/main/2_0_vulns/LLM01_PromptInjection.md)
- On excessive agency, it says to enforce authorisation in downstream systems "rather than relying on an LLM to decide if an action is allowed or not", minimise tools and permissions, and add logging and rate limits. [READ] — [LLM06:2025](https://github.com/OWASP/www-project-top-10-for-large-language-model-applications/blob/main/2_0_vulns/LLM06_ExcessiveAgency.md)

**Broker-connection controls (Alpaca as the worked example)**
- Alpaca's official MCP server defaults to paper trading, but enables **all toolsets, including trading, by default**. `ALPACA_TOOLSETS` can restrict it to, for example, `stock-data`. Setting one variable (`ALPACA_PAPER_TRADE=false`, with live keys) switches it to live. [READ] — [alpaca-mcp-server README](https://github.com/alpacahq/alpaca-mcp-server)
- Paper and live accounts use different API keys. [READ; archived docs] — [paper-trading.md](https://github.com/alpacahq/alpaca-docs/blob/master/content/trading/paper-trading.md)
- **Conflict on read-only keys:** Alpaca's credentials page describes a read-only setting; two third-party guides say none exists. Check in the dashboard. [SEARCH] — [Alpaca credentials docs](https://docs.alpaca.markets/us/docs/credential-management)

### Inferences
Minimum safeguards:
1. LLM agents get read-only data tools only. No broker keys, shell, open web fetch or messaging.
2. The agent that reads outside text returns only fixed fields (event type, ticker, source URL, time, confidence). Other agents never see the raw text.
3. A news-driven idea needs a primary source (company filing or exchange announcement) or two independent ones. Otherwise the ticket reads "no trade".
4. Agents output a structured proposal. Separate code recalculates price, size, loss and fees, and rejects anything outside limits.
5. Phase one has no order API at all: the user types the approved order into the broker's own app. This removes most key risk and suits a very small account.
6. If an API is added later: separate paper and live keys, no withdrawal or transfer permission, IP restrictions if available, keys in server-side secret storage and never in the browser, repository or prompts. Use limit orders on an allowlist of instruments, with no leverage, shorting or options.
7. Approval tickets expire, show the maximum loss in dollars and the sceptic's case, and apply to one exact order. Any change needs fresh approval.
8. Keep an append-only log of inputs, prompt and model versions, proposal, gate result, user decision and outcome.
9. Never let the council or the dashboard edit its own risk limits. Increases should take effect after a delay (for example 24 hours); reductions immediately.
10. Human approval is a weak control for a beginner who trusts the tool. The code limits must be sufficient by themselves.

### Gaps
- No documented incident found of a retail *stock* account being drained through prompt injection; confirmed cases are crypto.
- Per-role vulnerability rankings in the poisoning study could not be read.

## 7. Free or cheap market data and licensing

### Takeaway
Free data is generally adequate for a private dashboard, but almost never licensed for display to other people. Put the dashboard behind a login for one user. If any page is public, limit it to SEC filings, original commentary and the user's own percentage results.

### Cited Findings

| Source | What you get | Limits and public display |
|---|---|---|
| Alpaca Basic (free) | US stocks/ETFs; real-time IEX only (about 2.5% of volume); history since 2016; 200 calls/min | **No public display** without written consent. Paper-only accounts are entitled to IEX data only |
| Yahoo via yfinance | Broad coverage, no key, unofficial | Personal use only |
| Stooq | Free historical prices | Key through a CAPTCHA since early 2026; terms unclear |
| SEC EDGAR | US filings and company financial data; no prices | Free to access and reuse; 10 requests/second |
| Finnhub, Alpha Vantage, Twelve Data, Tiingo | Free or low-cost tiers | Reported as personal or internal use; display needs approval or a paid licence |

**Alpaca**
- A third-party research note dated 1 Dec 2026 quotes Alpaca's terms: content may not be "publicly displayed" or distributed "without Alpaca's express prior written consent", and use is "personal and non-commercial". It also quotes the plan limits in the table. [READ, but secondary: I read the note, not Alpaca's documents] — [tradekaiser research note](https://github.com/MISHHF93/tradekaiser-public/blob/main/docs/research/2026-12-01-us-stock-price-history/alpaca.md)
- The same note flags an unresolved conflict: Alpaca docs say "anyone globally" can open a paper-only account, while its Terms say the service is "intended for United States residents only". This matters to any non-US user. [READ, secondary] — [same note](https://github.com/MISHHF93/tradekaiser-public/blob/main/docs/research/2026-12-01-us-stock-price-history/alpaca.md)
- Alpaca's plan help page also says Basic may not be redistributed or displayed to third parties, and its market data agreement (updated 19 Oct 2026) defines redistribution to include display on a website. [SEARCH] — [Plans and Entitlements](https://alpacahelp1789746617.zendesk.com/hc/en-us/articles/49007931195021-Market-Data-Plans-and-Entitlements); [Market Data agreement](https://files.alpaca.markets/disclosures/library/Alpaca+-+Market+Data+-+Master+Services+Agreement.pdf)

**Yahoo**
- yfinance says it is not affiliated with or endorsed by Yahoo, is for research and educational purposes, and that the Yahoo finance API "is intended for personal use only". [READ] — [yfinance README](https://github.com/ranaroussi/yfinance)

**Stooq**
- An API key obtained through a CAPTCHA has been needed since about March 2026, and there is a daily request cap. [SEARCH] — [pandas-datareader issue 1012](https://github.com/pydata/pandas-datareader/issues/1012)
- Data belongs to Stooq or its providers, and Warsaw Stock Exchange terms may also apply. [SEARCH] — [Finance::Quote::Stooq](https://metacpan.org/pod/Finance::Quote::Stooq)

**SEC EDGAR**
- The SEC's webmaster FAQ says government-created content and EDGAR public filing content are free to access and reuse. [SEARCH] — [SEC Webmaster FAQ](https://www.sec.gov/about/webmaster-frequently-asked-questions)
- Limit of 10 requests per second in total per user, and automated clients must declare a user agent. [SEARCH] — [SEC developer resources](https://www.sec.gov/developer); [Accessing EDGAR data](https://www.sec.gov/os/accessing-edgar-data)

**Others**
- Secondary guides describe Finnhub, Alpha Vantage, Twelve Data and Tiingo entry plans as personal or internal use only, with separate approval or licensing for display. [SEARCH] — [SentiSense](https://sentisense.ai/blog/market-data-api-commercial-use/); [OHLC.io](https://ohlc.io/compare/best-stock-data-apis); [MoneyFlock](https://www.moneyflock.com/contents/articles/free-stock-api-commercial-use-licensing)

### Inferences
- An unlisted URL is not private. Require a login, and do not commit downloaded price files to a public repository.
- IEX-only prices can differ from the full market, especially in thinly traded stocks. Do not use them for intraday volume signals or to judge fill quality; use the broker's own quote on the ticket.
- Yahoo's endpoint can break without notice. The system should show "data unavailable, no trade" and never guess a price.
- Restricting the first version to daily bars on a few liquid funds reduces data cost, AI cost and trading fees together.

### Gaps
- No Australian (ASX) price-data licence terms were researched here, and no vendor terms page could be opened directly. Confirm before launch.
- Whether *derived* outputs (signals, percentage charts) count as displayed data varies by vendor and was not resolved.
