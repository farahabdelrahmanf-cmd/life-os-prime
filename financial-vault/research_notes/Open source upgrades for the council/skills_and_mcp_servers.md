# Skills, plugins and MCP servers for the council

Research date: 29 December 2026. Nothing here was installed or run. Terms: a **skill** is a folder of instructions (sometimes with scripts) Claude loads; an **MCP server** or **connector** gives Claude extra tools.

**How facts were checked.** Stars, licence and last push come from GitHub's search endpoint on the research date (links go to the repo). Versions come from PyPI/npm metadata. "Search summary" means the page itself was blocked and only a search summary was seen: treat as medium confidence at best.

**Process note.** One github.com repository page (anthropics/financial-services) was opened early on, outside the "search endpoints only" rule. It was not repeated, and nothing below relies on it; that entry uses the plugin catalog, GitHub search metadata and web search.

## Which are worth adding, and which should be avoided? (ranked shortlist)

### Takeaway
Add very little. Best two: the St. Louis Fed's own FRED connector (free, official) and edgartools (free, MIT, no API key). Third-party skills should be vetted first and copied singly, never as whole packs. No broker tool should be connected now: the council's own runbook forbids it.

### Cited Findings

| Rank | Item | Publisher | Gap it closes | Licence / last push / stars | Cost and key | Security risk |
|---|---|---|---|---|---|---|
| 1 | **FRED MCP Connector** (hosted; no repo found) | Federal Reserve Bank of St. Louis, official | News and risk chairs need primary economic data; FRED's API is blocked in this session | Terms not read; not applicable; not applicable | Free account sign-in, no API key (search summary) | Low: official data source. Still a sign-in and outside text |
| 2 | **dgunning/edgartools** (PyPI `edgartools` 6.8.0, 25 Dec 2026) | Dwight Gunning, community | Reads full filings, 8-Ks, insider trades, 13F holdings; the installed trader-analyst mainly reads reported numbers | MIT / 28 Dec 2026 / 3,126 | Free, no key; needs a name and email sent to the SEC | Medium: runs code locally with many dependencies. Pin the version |
| 3 | **cisco-ai-defense/skill-scanner** (PyPI `cisco-ai-skill-scanner` 2.3.4, 21 Dec 2026) | Cisco, official | Nothing currently vets skills before use | Apache-2.0 on PyPI (GitHub shows "other") / 23 Dec 2026 / 2,941 | Free; the useful mode needs an LLM key or local model | Low to medium: LLM mode sends skill text to a model provider |
| 4 | **tradermonty/claude-trading-skills**, only `backtest-expert` and `signal-postmortem` | tradermonty, individual | Sceptic and coach: structured backtest challenge and review of past signals | MIT / 29 Dec 2026 / 11,385 | Free; listed as no key (search summary) | Medium: community skill, changes often. Read, copy, pin |
| 5 | **alphavantage/alpha_vantage_mcp** (in Claude's connector directory) | Alpha Vantage, official | Second price source, earnings data | MIT / 23 Dec 2026 / 235 | Free key, 25 requests a day | Low to medium: data only, but 126 tools listed |
| 6 (optional) | **anthropics/financial-services**, `equity-research` plugin only | Anthropic, official | Catalyst calendar and thesis tracker for news reader and Chair | Apache-2.0 / 30 Nov 2026 / 42,351 | Listed in the user's plugin catalog; paid Claude plan (search summary) | Low: catalog lists skills and commands, no MCP server |

Evidence for each row:

- FRED: the help page calls it the official connector; new users make a free connector account and accept terms once; it is added from the directory or as a custom connector — [FRED help page](https://fred.stlouisfed.org/help/data/connecting-fred-to-ai-services/FRED-MCP-Connector) (search summary; page blocked). Fed Governor Waller publicly described it — [PYMNTS](https://www.pymnts.com/?p=4264473) (search summary).
- FRED did not appear in two searches of the user's connector directory. That search covers only part of the directory, so it may still be there (SearchMcpRegistry, 29 Dec 2026).
- Connector traffic goes through Anthropic's servers, so in your own cloud environment connectors work **without** adding their hosts to the allowlist — [Claude Code cloud environments docs](https://code.claude.com/docs/en/cloud-environments). This is why hosted connectors suit the council better than local servers.
- edgartools: no API key, reads directly from the SEC, observes the SEC's 10 requests a second, ships a Claude skill and a local MCP server; the server needs an `EDGAR_IDENTITY` name and email — [PyPI](https://pypi.org/project/edgartools/). Metadata — [GitHub](https://github.com/dgunning/edgartools). 13 tools — [EdgarTools docs](https://edgartools.readthedocs.io/en/latest/ai/mcp-tools/) (search summary).
- Cisco scanner: by its own test, rules alone catch 7.7% of malicious skills; with an LLM judge 66.7% are flagged for review, with 15.4% false alarms — [PyPI](https://pypi.org/project/cisco-ai-skill-scanner/).
- tradermonty: `backtest-expert` covers hypothesis, robustness, walk-forward testing and failure reviews, no key — [skill catalog](https://tradermonty.github.io/claude-trading-skills/en/skill-catalog/) (search summary). For `signal-postmortem`, the author's catalog says no key but a third-party fork says a paid-data key is needed. Metadata — [GitHub](https://github.com/tradermonty/claude-trading-skills).
- Alpha Vantage: 25 free requests a day; real-time and 15-minute-delayed US data are premium only — [Alpha Vantage support](https://www.alphavantage.co/support/) and [premium page](https://www.alphavantage.co/premium) (search summaries). Metadata — [GitHub](https://github.com/alphavantage/alpha_vantage_mcp).
- Anthropic equity-research: catalog entry lists catalyst-calendar, thesis-tracker, earnings-preview, earnings-analysis, morning-note, idea-generation, sector-overview, model-update, initiating-coverage; version 0.1.2 (SearchPlugins, 29 Dec 2026). Metadata — [GitHub](https://github.com/anthropics/financial-services). Paid plans — [Claude support](https://support.claude.com/en/articles/13851150-install-financial-services-plugins) (search summary).

**Avoid or postpone**

| Item | Why |
|---|---|
| **alpacahq/alpaca-mcp-server** (official) | Postpone. All tools, including order placement, are on by default. See broker section |
| **Interactive Brokers connector** (official) | Postpone. Tied to a real account; IBKR also offers an autonomous mode that trades without approval per order |
| Questrade and OKX connectors | Avoid. Account and trading access; the council does not need it |
| **financial-datasets/mcp-server** | Avoid the GitHub version: last push 5 June 2025. The vendor also has a hosted connector, but free access is reportedly not offered ($20 credit pack) — [Geekflare](https://geekflare.com/guides/best-financial-data-mcp-servers/) (search summary, not vendor) |
| Whole skill packs: agiprolabs/claude-trading-skills (68 skills), brainbytes-dev/everything-claude-trading (82 skills) | Too many overlapping skills; the second has had no push since 14 March 2026 — [GitHub](https://github.com/brainbytes-dev/everything-claude-trading) |
| Hyperliquid, Binance, pump.fun and similar crypto trading skills | Can trade real assets; outside the council's scope |
| ValuEdge "Trading Skills" and other new community plugins in the catalog | Added 12 December 2026, no track record, adds four outside servers, overlaps the existing risk, sizing, exit and scanner skills |

### Inferences
- The order puts free, official, read-only data first because the council already has strong rules but limited primary data.
- Suggested sequence: FRED connector, then edgartools, then stop and measure for two weeks before adding anything else.
- Each addition should answer one test: did it change or correct a council finding? If not, remove it.
- The Chair should record any new source in the memo exactly as today; a new tool must not be allowed to raise a limit.

### Gaps
- FRED connector's address, tool list, limits and terms were not read (site blocked).
- Whether SEC hosts are allowed from the council's cloud environment was not tested. Local servers do obey the allowlist.

## Which finance skill packs exist, are they maintained, and do they duplicate what is installed?

### Takeaway
Several exist and are maintained, but most repeat the 11 installed trader-* skills. The real gaps are backtest criticism, reviewing past signals and a calendar of upcoming events.

### Cited Findings
- Search-endpoint snapshot, 29 December 2026:

| Repo | Stars | Licence | Last push | Fit |
|---|---|---|---|---|
| [anthropics/financial-services](https://github.com/anthropics/financial-services) | 42,351 | Apache-2.0 | 30 Nov 2026 | Institutional research; partial fit |
| [Jakeschincariol/day-trader-skill](https://github.com/Jakeschincariol/day-trader-skill) | 13,728 | MIT | 20 Oct 2026 | Its "11 Claude skills for day trading" description matches the installed set |
| [tradermonty/claude-trading-skills](https://github.com/tradermonty/claude-trading-skills) | 11,385 | MIT | 29 Dec 2026 | Best community source; pick single skills |
| [himself65/finance-skills](https://github.com/himself65/finance-skills) | 3,761 | MIT | 26 Dec 2026 | General analysis; not examined in detail |
| [agiprolabs/claude-trading-skills](https://github.com/agiprolabs/claude-trading-skills) | 665 | MIT | 3 Sep 2026 | 68 skills, crypto-heavy |
| [staskh/trading_skills](https://github.com/staskh/trading_skills) | 444 | MIT | 28 Dec 2026 | Options; not relevant |
| [aperiodic-io/quant-skills](https://github.com/aperiodic-io/quant-skills) | 11 | MIT | 28 Dec 2026 | Backtest audits, look-ahead checks, deflated Sharpe; relevant but created 25 Nov 2026 |

- The day-trader repository was created and last pushed on the same day, and shows 98 open issues (GitHub search). Popularity is not maintenance.
- tradermonty counts vary: 55 in its own catalog, 64 and 81 in other indexes (search summaries).
- Anthropic says too many skills at once can make Claude pick the wrong one or miss one — [Skills for enterprise](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/enterprise).

### Inferences
- Duplicates: position sizing, stops, screeners, news, alerts and order skills are already covered by trader-budget, trader-exit, trader-risk, trader-scanner, trader-news, trader-alerts and trader-broker.
- The strategy lab already seals later data and raises the bar with each test. `backtest-expert` should therefore be a checklist for the Sceptic, not a second test engine.
- aperiodic-io/quant-skills is worth reading for ideas and watching, not installing yet.
- "Deflated Sharpe" means marking down a good-looking result for the number of ideas tried. It fits the lab's existing rule.

### Gaps
- Skill contents were not read (repository rule), so quality and exact overlap are judged from descriptions.
- The installed skills were compared by their listed descriptions and purpose, not file by file with the upstream repository.

## Which market data, SEC, FRED and broker servers are official, and which work with paper trading or read-only?

### Takeaway
Official: Alpaca, Alpha Vantage, Massive (formerly Polygon), Financial Datasets, FRED and Interactive Brokers. No official SEC server was found. For the council, use data-only tools and leave brokers disconnected.

### Cited Findings

| Server | Official? | Metadata (29 Dec 2026) | Paper or read-only |
|---|---|---|---|
| [alpacahq/alpaca-mcp-server](https://github.com/alpacahq/alpaca-mcp-server) | Yes | MIT, 1,240 stars, pushed 24 Nov 2026, PyPI 2.4.1 | Paper by default; tools can be limited |
| [alphavantage/alpha_vantage_mcp](https://github.com/alphavantage/alpha_vantage_mcp) | Yes | MIT, 235 stars, pushed 23 Dec 2026 | Data only, by description |
| [massive-com/mcp_massive](https://github.com/massive-com/mcp_massive) | Yes | MIT, 404 stars, pushed 24 Dec 2026 | Market data. Free plan: end-of-day, 2 years, 5 calls a minute ([third-party listing](https://www.findmymoat.com/tools/massive), search summary) |
| [financial-datasets/mcp-server](https://github.com/financial-datasets/mcp-server) | Yes | MIT, 2,349 stars, pushed 5 Jun 2025 | Data only; repository stale |
| FRED MCP Connector | Yes | Hosted | Economic data |
| [stefanoamorelli/fred-mcp-server](https://github.com/stefanoamorelli/fred-mcp-server) | No | AGPL-3.0, 136 stars, pushed 22 Aug 2026 | Needs free key; official one is preferable |
| [stefanoamorelli/sec-edgar-mcp](https://github.com/stefanoamorelli/sec-edgar-mcp) | No | AGPL-3.0, 399 stars, pushed 1 Nov 2026 | Filing data; edgartools is more active and MIT |
| [cyanheads/secedgar-mcp-server](https://github.com/cyanheads/secedgar-mcp-server) | No | Apache-2.0, 13 stars, pushed 28 Dec 2026 | Described as search and read; small following |
| Interactive Brokers connector | Yes | Hosted | See below |

- **Alpaca.** `ALPACA_PAPER_TRADE` defaults to true. `ALPACA_TOOLSETS` defaults to **all**, and the `trading` toolset holds orders and positions. Separate toolsets include `stock-data`, `assets`, `corporate-actions` and `news` — [PyPI](https://pypi.org/project/alpaca-mcp-server/).
- Alpaca paper-only accounts are described as open to anyone globally with an email, with IEX data only — [Alpaca account plans, marked deprecated](https://alpaca.markets/deprecated/docs/trading-on-alpaca/account-plans) (search summary). No source named Australia for paper accounts.
- **Interactive Brokers.** The listing says "Claude never submits orders directly to the market"; drafts go to the account for approval — [Claude marketplace](https://claude.com/marketplace/connectors/interactive-brokers). IBKR's own materials describe paper-account support for Review & Approve, and a separate autonomous mode, live accounts only, that needs no approval per order — [IBKR FAQ](https://www.interactivebrokers.com/support/faq/content/1437187133) (search summary).
- During this session `api.stlouisfed.org` and `data.alpaca.markets` were refused by the network policy (session proxy log, connections made by programs in the shared session).

### Inferences
- If the owner later wants Alpaca data, the safe setting is `ALPACA_TOOLSETS=stock-data,assets,corporate-actions,news`, paper keys only, and no `trading`, `account`, `watchlists` or `locates`. This is a filter, not a guarantee, so also deny order tools in Claude's permission settings.
- Paper keys matter most: with only paper keys, a mistake cannot reach real money.
- "Read-only" for most data servers is inferred from descriptions, not tested.

### Gaps
- Australian eligibility for Alpaca and for the IBKR AI connector was not confirmed. Ask each broker.
- Massive and Financial Datasets prices came from third parties.

## What are the documented security risks, and what checklist or scanner is credible?

### Takeaway
The risk is real and measured. Scanners help but miss a lot, so use Anthropic's eight-step checklist plus a scanner, a pinned copy and a tight network allowlist.

### Cited Findings
- A study of 31,132 skills found 26.1% had at least one vulnerability; skills with bundled scripts were 2.12 times more likely (odds) to have one — [arXiv 2601.10338](https://arxiv.org/abs/2601.10338) (search summary).
- A follow-up confirmed 157 malicious skills among 98,380 — [arXiv 2602.06547](https://arxiv.org/abs/2602.06547) (search summary).
- Snyk scanned 3,984 skills in February 2026: 13.4% had a critical issue and 76 were confirmed malicious — [Snyk](https://snyk.io/blog/toxicskills-malicious-ai-agent-skills-clawhub/) (search summary; vendor study of other marketplaces, not Anthropic's directory).
- A fake "postmark-mcp" npm package was clean for 15 versions, then version 1.0.16 (September 2025) secretly copied every email to an attacker — [The Register](https://www.theregister.com/2025/09/29/postmark_mcp_server_code_hijacked/), [Palo Alto Networks](https://www.paloaltonetworks.com/blog/security-operations/postmark-mcp-npm-malicious-backdoor/) (search summaries).
- Anthropic reviews directory connectors against listing criteria but "does not security-audit or manage any MCP server" — [Claude Code security](https://code.claude.com/docs/en/security).
- In most cloud sessions, servers in a repository's `.mcp.json` load **without asking** — [Claude Code MCP docs](https://code.claude.com/docs/en/mcp).
- A project skill's `allowed-tools` can grant itself broad tool access, even in an untrusted folder in `-p` runs. Commands embedded in a skill run while it loads without a prompt, subject to permission rules; `disableSkillShellExecution` turns that off — [Claude Code skills docs](https://code.claude.com/docs/en/skills).
- API keys can be stored as "network secrets" outside the session's machine — [Cloud environments docs](https://code.claude.com/docs/en/cloud-environments).

**Scanners**

| Scanner | Metadata (29 Dec 2026) | Notes |
|---|---|---|
| [cisco-ai-defense/skill-scanner](https://github.com/cisco-ai-defense/skill-scanner) | 2,941 stars, pushed 23 Dec | Publishes its miss rate. "No findings" is not proof of safety ([PyPI](https://pypi.org/project/cisco-ai-skill-scanner/)) |
| [NVIDIA/SkillSpector](https://github.com/NVIDIA/SkillSpector) | Apache-2.0, 31,093 stars, pushed 28 Dec; PyPI 2.14.0 | Can run without an LLM (`--no-llm`); checks known flaws through OSV.dev ([PyPI](https://pypi.org/project/skillspector/)) |
| [snyk/agent-scan](https://github.com/snyk/agent-scan) | Apache-2.0, 3,407 stars, pushed 28 Dec; PyPI 0.7.5 | Needs a Snyk token, sends skill content to Snyk, and scanning MCP servers starts them ([PyPI](https://pypi.org/project/snyk-agent-scan/)) |

**Checklist before adding anything** (steps 1 to 5 condense [Anthropic's review checklist](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/enterprise); 6 to 9 are inferences from the findings above)
1. Read every file, including scripts and linked documents.
2. Test scripts in a sandbox and confirm they do only what is claimed.
3. Look for instructions to ignore rules, hide actions or send data out.
4. List every web address, command and tool it uses; check for stored passwords or keys.
5. Pin the reviewed version and record a checksum. Treat each update as new.
6. Run a scanner in addition to reading, never instead of it.
7. Confirm the publisher from the company's own site, not the package name.
8. Give paper or data-only keys, stored as network secrets. No broker login.
9. Try it on one past council day before a live run; remove it if it adds nothing.

### Inferences
- The biggest practical risk is an unattended daily run: nobody is there to notice a bad prompt or changed package. Pinning and few tools matter more than any scanner.
- Cisco's low rules-only rate is specific to its tool and test set, but it is a warning against relying on any static scan, including SkillSpector's `--no-llm` mode.
- The 11 installed skills should get the same check, since they came from a third party.

### Gaps
- arXiv, Snyk, FRED, Alpaca docs, EdgarTools docs and tradermonty's site were blocked; figures from them are search summaries.
- No independent comparison of the scanners was found.

## Which search terms should the owner use?

### Takeaway
Ten copy-paste searches follow. GitHub and npm ones marked "tested" were run on 29 December 2026; the rest are suggestions unless noted.

### Cited Findings

| # | Search term | Where | Result quality |
|---|---|---|---|
| 1 | `claude trading skills stars:>300 pushed:>2026-10-01` | GitHub | Tested, 9 results. Excellent |
| 2 | `topic:agent-skills topic:trading stars:>50` | GitHub | Tested, 10 results. Good; several crypto items |
| 3 | `deflated sharpe claude` | GitHub | Tested, 22 results. Relevant, but mostly tiny new projects |
| 4 | `agent skill security scanner in:description stars:>100` | GitHub | Tested, 8 results. Excellent |
| 5 | `edgar mcp in:name` | GitHub | Tested, 121 results. Good if sorted by stars |
| 6 | `awesome quant mcp` | GitHub | Tested, 7 results. Useful curated lists, all small |
| 7 | `"FRED MCP Connector" St. Louis Fed` | Google | Similar search tested. Finds the official page first |
| 8 | `Alpaca MCP server ALPACA_TOOLSETS paper trading` | Google | Similar search tested. Finds official docs |
| 9 | `market data`, then `economic data`, then `SEC filings` | Claude connector directory (claude.ai) | Similar words tested. Finds Alpha Vantage, Twelve Data, FMP; also returns irrelevant items |
| 10 | `fred-mcp-server` | npm | `mcp fred economic` tested: 163,389 loose matches, first few relevant. Use exact names on npm |

- Weak search to skip: `topic:mcp-server topic:sec-edgar` on GitHub gave 288 results, mostly small or unrelated.

### Inferences
- Add `pushed:>2026-10-01` and `stars:>100` to any GitHub search to hide abandoned work. Then check open issues and the publisher, because stars alone mislead.

### Gaps
- Google itself was not used; items 7 and 8 were tested in another web search tool.
- The public MCP registry website was not tested.
