# Running, watching and recording the council around the clock

Checked 29 December 2026. **Method limits:** direct opening of provider sites (GitHub Docs, Cloudflare, Fly.io, Railway, Modal, Healthchecks.io, ntfy, Langfuse) was blocked by the network policy. Service facts below come from web searches restricted to the official domains, read as search summaries and excerpts, not full pages. Prices are "as shown in search on 29 Dec 2026", not a publication date; re-check each on its pricing page before signing up. Stars, licences and last-push dates are live GitHub search metadata; versions are live PyPI/npm metadata. "Last push" may be to any branch. No repository contents were read and nothing was installed or tested.
AUD figures use 1 USD = about 1.55 AUD (mid-December reference: [exchangerate.guru](https://exchangerate.guru/usd/aud/); another source averaged 1.51 in early December: [Pound Sterling Live](https://www.poundsterlinglive.com/data/currencies/usd-pairs/USDAUD-exchange-rate/history/2026)), before GST and card fees.

## 0. Ranked shortlist (synthesis)

### Takeaway
Do not adopt a whole trading bot. Keep the council's own engine and add a small timer, a dead-man alarm, phone alerts and one event-triggered Claude run. Expected hosting cost is US$0 a month, against US$4 to 5 for a server.

### Cited Findings

| Rank | Add | Gap closed | Licence | Last push / release | Stars | Monthly cost | Difficulty for the owner | Main risk |
|---|---|---|---|---|---|---|---|---|
| 1 | **Modal** (service; client `modal-labs/modal-client`) | Runs the Python watcher every few minutes | Client Apache-2.0; the platform is a commercial hosted service | 28 Dec 2026; v1.7.1, 16 Dec 2026 | 547 | $0 expected (US$30 included compute) | Medium: one account, one short file, one deploy command | Vendor lock-in; free allowance can change |
| 2 | **Claude Code routine API trigger** (service already in use) | Wakes agents only on a big move or news | Commercial service | n/a | n/a | No separate fee found; uses the Claude plan's allowance | Low to medium | False alarms burn plan usage; hard caps |
| 3 | **Healthchecks.io** (`healthchecks/healthchecks`) | Tells the owner when the watcher or daily meeting did NOT run | BSD-3-Clause | 28 Dec 2026 | 10,673 | $0 (20 jobs) | Low | Only detects silence, not wrong answers |
| 4 | **ntfy** (`binwiederhier/ntfy`) | Phone alerts | Apache-2.0 per GitHub metadata | 29 Dec 2026 | 36,416 | $0 (250 messages/day) | Very low | Free topic name is effectively the password: never send balances or secrets |
| 5 | **TradingView lightweight-charts** (`tradingview/lightweight-charts`) | Proper price/equity charts on the dashboard | Apache-2.0 plus attribution notice | 18 Dec 2026; v5.4.0, 9 Dec 2026 | 18,546 | $0 | Low (Claude does the work) | TradingView credit must be visible |
| 6, later | **Alpaca paper account + `alpacahq/alpaca-py`** | Independent practice-broker fills, reconciliation, remote cancel/close-all | Apache-2.0 | 29 Dec 2026; v0.45.0, 5 Nov 2026 | 1,661 | $0 | Medium | Simulated fills; live access from Australia unconfirmed |

Repository sources: [GitHub search API, modal-client](https://api.github.com/search/repositories?q=repo:modal-labs/modal-client), [healthchecks](https://api.github.com/search/repositories?q=repo:healthchecks/healthchecks), [ntfy](https://api.github.com/search/repositories?q=repo:binwiederhier/ntfy), [lightweight-charts](https://api.github.com/search/repositories?q=repo:tradingview/lightweight-charts), [alpaca-py](https://api.github.com/search/repositories?q=repo:alpacahq/alpaca-py). Versions: [modal on PyPI](https://pypi.org/pypi/modal/json), [alpaca-py on PyPI](https://pypi.org/pypi/alpaca-py/json), [lightweight-charts on npm](https://registry.npmjs.org/lightweight-charts). Service facts are cited in the sections below.

**Built in-house, no new product:** SQLite plus verified copies for the ledger, and a pause/flatten kill switch.

**Avoid now (overkill or wrong fit)**

| Tool | Why not | Licence | Last push | Stars |
|---|---|---|---|---|
| `freqtrade/freqtrade` | Crypto-oriented; borrow the ideas only | GPL-3.0 (restrictive) | 29 Dec 2026 | 58,518 |
| `Drakkar-Software/OctoBot` | Crypto only | GPL-3.0 (restrictive) | 22 Dec 2026 | 7,090 |
| `hummingbot/hummingbot` | Crypto high-frequency tool | Apache-2.0 | 24 Dec 2026 | 21,921 |
| `nautechsystems/nautilus_trader` | Best reliability design, but professional-grade complexity | LGPL-3.0 (moderately restrictive) | 29 Dec 2026 | 32,956 |
| `Lumiwealth/lumibot` | Closest functional fit, but GPL and a second engine to maintain | GPL-3.0 (restrictive) | 29 Dec 2026 | 2,365 |
| `langfuse/langfuse` self-hosted | Needs Postgres, ClickHouse, Redis and object storage | MIT core plus commercial parts | 29 Dec 2026 | 39,178 |
| `Arize-ai/phoenix` | Simpler than Langfuse, still another always-on server | Elastic 2.0 (cannot be offered as a hosted service) | 29 Dec 2026 | 12,863 |
| `louislam/uptime-kuma` | Good, but needs its own always-on server | MIT | 29 Dec 2026 | 96,051 |
| `benbjohnson/litestream` | Useful only once there is a continuously running server and database | Apache-2.0 | 28 Dec 2026 | 14,893 |

Source: [GitHub search API](https://api.github.com/search/repositories?q=repo:freqtrade/freqtrade+repo:hummingbot/hummingbot+repo:nautechsystems/nautilus_trader+repo:Drakkar-Software/OctoBot+repo:Lumiwealth/lumibot+repo:langfuse/langfuse+repo:Arize-ai/phoenix+repo:louislam/uptime-kuma+repo:benbjohnson/litestream), queried 29 Dec 2026. GitHub shows no standard licence for Langfuse or Phoenix; those entries come from [Langfuse](https://langfuse.com/resources/engineering/open-source-llm-observability) and [Phoenix's licence page](https://arize.com/docs/phoenix/self-hosting/license).

**Watch, do not adopt yet: `Naton1/printer`.** Its description is almost exactly the owner's wish: a self-hosted runtime for long-lived trading agents with memory, risk limits, background monitoring, records of every run and order, a dashboard, and paper stock trading. Apache-2.0, 104 stars, but **created 19 December 2026, ten days before this check** ([GitHub search API](https://api.github.com/search/repositories?q=repo:Naton1/printer)). Those are the author's claims; code was not inspected.

### Inferences
- Suggested flow: Modal timer runs plain Python; it checks prices and the pause flag; it pings Healthchecks.io; on a genuine trigger it sends ntfy and fires the Claude routine; the routine reads the ledger and decides within existing limits.
- Suggested order: Healthchecks.io and ntfy on today's daily meeting first (smallest change, immediate value), then the Modal watcher, then event wake-ups, then charts. Add the practice broker only after the watcher has run cleanly for about a month (a judgement, not a sourced threshold).
- "Never sleeps" should mean the code never misses a check. It should not mean agents run constantly.
- A US$5/month server would cost US$60 a year, 60% of the US$100 pretend account. More frequent operation gives no evidence of higher returns.

### Gaps
- No product here was tested. The free-tier estimate assumes a small watcher with no paid data feed.

## 1. Cheapest dependable way to run a watcher every few minutes in US market hours

### Takeaway
Modal is the best first choice: Python, New York time and expected US$0. A US$4 to 5 server is the best fallback. GitHub Actions is acceptable for daily jobs, not for a watcher that must be punctual.

### Cited Findings

| Option | Price shown 29 Dec 2026 | Limits that matter | Verdict |
|---|---|---|---|
| **Modal** | $0 Starter, US$30 compute included | 5 deployed scheduled jobs | First choice |
| **DigitalOcean 512 MB server** | US$4 (A$6.20); weekly backup +20% = US$4.80 (A$7.44) | Owner must patch and secure it | Best fallback |
| **Railway Hobby** | US$5 minimum (A$7.75), includes US$5 usage | 5-minute minimum | Simple paid alternative |
| **Fly.io 256 MB** | US$2.19 (A$3.39) in Ashburn; US$5 monthly usage free with a card | Sydney price not found | Cheap, more technical |
| **Cloudflare Workers** | $0; paid from US$5 (A$7.75) | Free cron runs get 10 ms CPU | Good for a tiny ping; poor fit for the existing engine |
| **GitHub Actions** | Public repos free; private includes US$12 compute | 5-minute minimum; late or dropped runs | Backup only |
| **Hetzner** | Reported EUR 5.49 to 5.99 for CX23, unconfirmed | Large 2026 price rises | No longer the obvious bargain |

- **Modal:** Starter has no monthly fee, includes US$30 of compute a month and lists 5 deployed cron jobs. A workspace budget can limit spend. — [Modal pricing](https://modal.com/pricing)
- Modal's CPU rate is about US$0.0000131 per physical core-second. — [Modal pricing](https://modal.com/pricing). The smallest container request is 0.125 core and 128 MiB. — [Modal resources](https://modal.com/docs/guide/resources)
- Modal schedules accept a timezone such as `America/New_York`. — [Modal Cron](https://modal.com/docs/reference/modal.Cron). Code exceptions are not retried unless retries are configured. — [Modal functions](https://modal.com/docs/guide/functions)
- Modal Volumes list 1 TiB a month free, then US$0.09 per GiB. — [Modal Volumes](https://modal.com/docs/guide/volumes)
- **GitHub Actions:** schedules can be delayed at busy times, especially on the hour, and some queued jobs can be dropped. Public-repository schedules are disabled after 60 days without activity. An IANA timezone can be set. — [GitHub events reference](https://docs.github.com/actions/using-workflows/events-that-trigger-workflows)
- GitHub's shortest interval is 5 minutes. — [GitHub workflow syntax](https://docs.github.com/en/enterprise-server@3.21/actions/reference/workflows-and-actions/workflow-syntax)
- One user reported 8 to 14 hour delays and a dropped day; this is anecdotal. — [GitHub community discussion](https://github.com/orgs/community/discussions/201738) (search result set; exact thread attribution should be rechecked), similar complaints in [discussion 185355](https://github.com/orgs/community/discussions/185355)
- GitHub's current docs give Free accounts US$12 of included compute and free standard runners on public repositories. — [GitHub Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions). This conflicts with the pricing page still showing 2,000 minutes. — [GitHub pricing](https://github.com/pricing)
- **Cloudflare:** Free allows 5 cron triggers and 100,000 requests a day, with 10 ms CPU per cron run. Paid allows 30 seconds of CPU for intervals under an hour. — [Workers limits](https://developers.cloudflare.com/workers/platform/limits/). Paid starts at US$5 a month. — [Workers pricing](https://developers.cloudflare.com/workers/platform/pricing/)
- **Railway:** Hobby is US$5 a month including US$5 usage. — [Railway plans](https://docs.railway.com/pricing/plans). Cron requires Hobby and runs no more than every 5 minutes. — [Railway cron](https://railway.com/features/cron-jobs)
- **Fly.io:** a 256 MB shared machine is US$2.19 a month at the base-region rate. The free plan gives US$5 usage a month once a card is added. — [Fly pricing](https://fly.io/pricing/)
- **DigitalOcean:** the 512 MiB plan is US$4 a month. — [DigitalOcean pricing](https://www.digitalocean.com/pricing/droplets). Weekly backups add 20%. — [Backup pricing](https://docs.digitalocean.com/products/backups/details/pricing/). A comparison site checked 3 Nov 2026 lists that price in Sydney. — [Valebyte](https://valebyte.com/en/vps/australia/)
- **Hetzner:** new prices applied from 15 June 2026. — [Hetzner](https://docs.hetzner.com/general/infrastructure-and-availability/price-adjustment/). One blog puts CX23 at EUR 5.49, up 84%, and said it was unavailable when checked. — [Bitdoze](https://www.bitdoze.com/hetzner-cloud-cost-optimized-plans/)
- **Claude scheduled runs cannot be the watcher:** cloud schedules have a one-hour minimum. — [Claude Code routines](https://code.claude.com/docs/en/routines)
- **They can be the response:** a routine has a URL that external code can call to start a session, with up to 65,536 characters of context. — [Routine fire API](https://platform.claude.com/docs/en/api/claude-code/routines-fire)
- Runs use the normal Claude allowance. API fires share a cap of 30 an hour per routine and 100 an hour per account. — [Claude Code routines](https://code.claude.com/docs/en/routines)
- The launch post gave daily caps of 5 for Pro and 15 for Max. Current documentation did not repeat them, so today's caps are unclear. — [Launch post](https://claude.com/resources/articles/introducing-routines-in-claude-code)

### Inferences
- Load: 6.5 hours at 5-minute intervals is about 78 checks a day, or about 1,640 a month.
- Modal: at 20 seconds and even one full core, 1,640 checks use about US$0.43 of CPU at the quoted rate. Memory is extra; its price was not found. The US$30 allowance leaves ample room.
- GitHub private repo: if every check were billed as one minute at the community-reported US$0.006 rate, it would cost about US$9.84, close to the US$12 allowance. Both rounding and rate are unverified.
- Schedule the whole weekday window in New York time, then let code check holidays and early closes. The current engine's hand-written calendar ends 31 December 2027.
- Region matters little at 5-minute intervals. Do not pay extra for Sydney hosting.
- Cap agent wake-ups in code, for example 3 a day plus a cooldown per stock. Treat news text sent to the agent as untrusted data.
- The council's current public repository must not hold the ledger or keys. Keep keys in the host's secret store.

### Gaps
- Whether Modal needs a card for CPU-only use was not established. No independent Modal schedule-reliability record was found.
- GitHub billing currency, rounding and the 60-day rule for private repositories need checking on the live page.
- The two Claude docs differ on whether the routine call needs a beta header.
- The council uses unauthenticated Yahoo chart addresses. Permission and reliability for frequent polling were not checked.

## 2. Trading bots: reusable reliability patterns, US stocks and Australian access

### Takeaway
Copy five ideas, not a codebase: simulation mode, persistent state, broker reconciliation, graded kill switch and unknown-order handling. Alpaca paper is the easy later step; IBKR paper is available but awkward to keep unattended.

### Cited Findings

| Project | US stocks via Alpaca / IBKR | Pattern worth borrowing | Licence effect if resold |
|---|---|---|---|
| lumibot | Both | Same strategy for test, paper and live | GPL: distributing software built on its code generally means sharing source under GPL |
| nautilus_trader | IBKR yes; Alpaca not confirmed | Reconciliation, unknown-order handling, halted/reducing states | LGPL: use as a library is easier; changes to it must be shared if distributed |
| freqtrade | No evidence found | Dry run, loss-triggered pauses, Telegram stop/exit | GPL, as above |
| hummingbot | No broker connector found | No unique need established | Apache: permissive |
| OctoBot | No, crypto only | No unique need established | GPL, as above |

- lumibot claims backtest, paper and live trading on 12 brokers. — [lumibot GitHub listing](https://github.com/Lumiwealth/lumibot). Its Alpaca page says paper is the default. — [lumibot Alpaca docs](https://lumibot.lumiwealth.com/brokers.alpaca.html). Its broker list is [here](https://lumibot.lumiwealth.com/brokers.html).
- lumibot declares 65 dependencies and nautilus_trader 20, including optional ones. — [lumibot PyPI](https://pypi.org/pypi/lumibot/json), [nautilus PyPI](https://pypi.org/pypi/nautilus_trader/json)
- NautilusTrader reconciles order, fill and position reports, avoiding double-counted fills. If an outcome is unknown, it keeps the order pending until checked. — [Nautilus reconciliation](https://nautilustrader.io/docs/latest/concepts/execution/reconciliation/)
- Its HALTED state blocks everything except cancels; REDUCING only permits orders that shrink a position. — [Nautilus risk docs](https://docs.nautilustrader.io/api_reference/risk.html). HALTED can also block protective stops. — [Nautilus execution docs](https://nautilustrader.io/docs/latest/concepts/execution/)
- NautilusTrader supports IBKR. — [Nautilus IBKR](https://nautilustrader.io/docs/latest/integrations/interactive_brokers/)
- Freqtrade's dry run simulates orders without posting them. — [Freqtrade configuration](https://www.freqtrade.io/en/stable/configuration/). It can pause after repeated stop-losses or excess drawdown. — [Freqtrade plugins](https://www.freqtrade.io/en/stable/plugins/)
- Freqtrade separates "stop opening trades" from "exit now". — [Freqtrade Telegram](https://www.freqtrade.io/en/stable/telegram-usage/)
- OctoBot says it trades crypto only. — [OctoBot pricing FAQ](https://www.octobot.cloud/pricing). Hummingbot describes itself as a high-frequency crypto tool. — [Hummingbot](https://github.com/hummingbot/hummingbot)

**Alpaca from Australia**
- **Paper: yes on Alpaca's published rule.** Anyone globally can create a paper-only account with an email address. — [Alpaca paper trading](https://docs.alpaca.markets/us/docs/paper-trading)
- **Live: unconfirmed.** Alpaca says availability depends on country. — [Alpaca non-US accounts](https://alpaca.markets/learn/live-trading-account-non-us). Its [country page](https://alpaca.markets/support/countries-alpaca-is-available) did not expose a readable list. Pearler offering US stocks to Australians through Alpaca is a partner arrangement, not proof of direct access. — [Alpaca on Pearler](https://alpaca.markets/blog/how-pearler-is-building-the-investing-platform-for-the-next-generation-of-australians/)
- Free data covers the IEX exchange only, with 30 live symbols and 200 historical calls a minute. The full-feed plan is US$99 (A$153) a month. — [Alpaca market data](https://docs.alpaca.markets/us/docs/about-market-data-api)
- Paper trading ignores market impact, latency slippage, queue position, regulatory fees and dividends. It randomly gives partial fills about 10% of the time and can overfill beyond quoted liquidity. — [Alpaca paper trading](https://docs.alpaca.markets/us/docs/paper-trading)
- Alpaca provides a close-all-positions call that can cancel orders first. Each position reports its own success or error. — [Alpaca close all](https://docs.alpaca.markets/us/reference/deleteallopenpositions-1)
- Alpaca also has an official MIT-licensed tool for Claude (`alpacahq/alpaca-mcp-server`, 1,240 stars, last push 24 Nov 2026). — [GitHub search API](https://api.github.com/search/repositories?q=repo:alpacahq/alpaca-mcp-server)

**IBKR from Australia**
- **Paper: yes, but tied to a client account.** The Australian help page says a regular account must be approved and funded first. — [IBKR Australia](https://www.interactivebrokers.com.au/en/software/advisors/topics/papertrader.htm). A free trial exists, but IBKR says trials do not support its APIs. — [IBKR Web API access](https://www.interactivebrokers.com/docs/web-api/trading/getting-started/trading-access-for-individuals)
- IBKR's general FAQ lists no minimum deposit, but Australian margin accounts need AUD 2,000. — [IBKR minimum deposit](https://www.interactivebrokers.com/support/faq/content/minimum-deposit-open-account-interactive-32659392)
- Its gateway can restart itself for a week, then needs a person to sign in on Sunday. Screenless operation is not supported. — [IB Gateway FAQ](https://www.interactivebrokers.com/support/faq/content/ib-gateway-41571362), [IBKR API download page](https://www.interactivebrokers.com/docs/tws-api/doc/download-tws)
- Permissive connector if ever needed: `ib-api-reloaded/ib_async`, BSD-2-Clause, 1,852 stars, last push 28 Dec 2026. — [GitHub search API](https://api.github.com/search/repositories?q=repo:ib-api-reloaded/ib_async)

### Inferences
- The council's 28 unique symbols fit Alpaca's 30-symbol free live limit, with only two spare.
- **Kill switch for this project:** (1) PAUSE: no new positions and no agent wake-ups, exits still managed; (2) FLATTEN: cancel orders, close positions, verify zero; (3) hard stop: disable the Modal app and revoke the paper key. Missing or unreadable switch state should mean PAUSE. Do not use a blanket halt that disables protective exits.
- **Reconcile before every order:** compare broker cash, positions and open orders with the ledger; any mismatch pauses and alerts. Never resend after a timeout until the first order's fate is known.
- Keep "paper" and "live" separate through different keys and a hard-coded paper address; an agent instruction alone is not a control.
- The current runbook bars broker connections, so a practice account needs an explicit owner-approved rule change.
- Studying public behaviour is low risk; copying GPL code into something sold is not. Private use or merely hosting GPL software differs from distributing it. Get legal advice before resale.

### Gaps
- lumibot reconciliation and restart behaviour could not be verified from its docs.
- No official source confirmed whether an Australian can open a direct live Alpaca account; ask support.
- IBKR pages conflict slightly on whether paper accounts appear before funding.
- A unique client order label is a standard duplicate-prevention idea, but Alpaca's exact rules were not verified.

## 3. Alerts and uptime

### Takeaway
Use Healthchecks.io for "the machine went quiet" and ntfy for "something happened". Both free tiers are far larger than needed. Telegram is the backup choice.

### Cited Findings
- **Healthchecks.io:** free plan covers 20 jobs with 100 log entries each. Business is US$20 (A$31) a month for 100 jobs. — [Pricing](https://healthchecks.io/pricing/)
- It accepts cron schedules with a timezone and a grace period before alerting. — [Configuration docs](https://healthchecks.io/docs/configuring_checks/). It lists ntfy among its integrations. — [Healthchecks.io](https://healthchecks.io/)
- **ntfy:** the hosted free service lists 250 messages a day and 5 emails a day. — [ntfy publishing docs](https://docs.ntfy.sh/publish/). Without a paid reservation, the topic name works like a password. — [ntfy docs](https://ntfy.sh/docs/publish/)
- ntfy's homepage shows Supporter at US$5 (A$7.75) a month, discounted from US$6. — [ntfy](https://ntfy.sh/)
- **Telegram:** normal bot messaging is free. Keep to about one message a second per chat. — [Telegram bot FAQ](https://core.telegram.org/bots/faq)
- **Uptime Kuma:** MIT, 96,051 stars, last push 29 Dec 2026. — [GitHub search API](https://api.github.com/search/repositories?q=repo:louislam/uptime-kuma)

### Inferences
- Use separate checks for the watcher, daily meeting and backup. Ping success only after prices are fresh and the ledger is saved, not merely when code starts.
- For a 5-minute watcher, a 15-minute grace period avoids most noise while catching three missed checks.
- Putting Uptime Kuma on the same server as the watcher means one failure silences both.
- Use a long random ntfy topic. Send "Council alert, open dashboard", not amounts, positions or keys.
- Three urgency levels suffice: routine summary silently, big move normally, broken system or kill switch urgently. US hours are overnight in Sydney, so reserve sound for the last.

### Gaps
- ntfy limits are from docs of uncertain age. Phone delivery delay and iPhone behaviour were not tested.

## 4. Recording what agents did and cost

### Takeaway
Not worth a separate monitoring platform now. Save a small record per agent run in the council's database. Reconsider Langfuse's free cloud plan when there are too many runs to inspect by hand.

### Cited Findings
- The Claude Agent SDK returns token and cost data. Subagents are included in the total, and the dollar figure is an estimate, not a bill. — [Agent SDK cost tracking](https://code.claude.com/docs/en/agent-sdk/cost-tracking)
- It can export metrics and logs through OpenTelemetry. Detailed traces are beta and need another setting. — [Agent SDK observability](https://code.claude.com/docs/en/agent-sdk/observability)
- Prompt and content capture is off by default. — [Agent SDK observability](https://code.claude.com/docs/en/agent-sdk/observability)
- **Langfuse cloud:** free Hobby has 50,000 units a month, 30 days of access and 2 users. Core is US$29 (A$45) a month with 90 days. — [Langfuse pricing](https://langfuse.com/pricing)
- **Langfuse self-hosted:** the core is MIT, but it needs Postgres, ClickHouse, Redis or Valkey, and object storage. — [Langfuse self-hosting](https://langfuse.com/resources/engineering/how-to-self-host-langfuse)
- **Phoenix:** one container with SQLite by default. — [Phoenix PyPI](https://pypi.org/project/arize-phoenix/). Elastic License 2.0 allows free internal use but not selling Phoenix itself as a hosted service. — [Phoenix licence](https://arize.com/docs/phoenix/self-hosting/license)

### Inferences
- Record: run ID, trigger, start/end, model, agent role, sources, decision, refused limits, token count, estimated cost, code version and result. Store a short reason, not private hidden reasoning.
- The council currently runs in Claude Code sessions, not its own Agent SDK program. Subscription usage may not map to a separate cash charge, so label SDK dollars as estimates.
- A daily run plus three wake-ups is small enough for a plain dashboard table.
- Thirty-day retention makes free Langfuse unsuitable as the permanent audit record.

### Gaps
- A direct Phoenix or Langfuse integration with this exact cloud-session setup was not verified.

## 5. Ledger safety

### Takeaway
For today's single daily writer, keep JSON and add a dated, tested backup. When the watcher starts writing too, move to one SQLite file with an append-only events table and daily verified copies. Litestream comes only if there is an always-on server.

### Cited Findings
- SQLite's `VACUUM INTO` creates a consistent snapshot of a live database. An interrupted copy may be incomplete, so verify it. — [SQLite VACUUM](https://sqlite.org/lang_vacuum.html). SQLite also lists safe backup methods and corruption risks. — [SQLite corruption guide](https://www.sqlite.org/howtocorrupt.html)
- Litestream continuously copies SQLite changes to object storage without application changes. — [Fly on Litestream](https://fly.io/blog/all-in-on-sqlite-litestream/). It can restore to an earlier point in time. — [Litestream restore](https://litestream.io/reference/restore/)
- Modal describes Volumes as best for write-once, read-many files. — [Modal Volumes](https://modal.com/docs/guide/volumes)
- `superfly/litefs` is archived; do not start with it. — [GitHub search API](https://api.github.com/search/repositories?q=repo:superfly/litefs)

### Inferences
- `council/engine.py` already replaces its JSON file atomically, which avoids a half-written file. It has no version check, so two overlapping writers could overwrite each other.
- **Smallest safe split:** the watcher writes only its own alert/event files. The daily council remains the sole ledger writer. This postpones a database migration.
- Do not put a frequently edited SQLite file on a Modal Volume without testing; its write-once design is a poor match.
- Simple backup: after every settlement, save a dated copy plus fingerprint to a second provider, keep 30 daily and 12 monthly, and perform a restore check monthly.
- A hash chain (each entry carries the previous entry's fingerprint) makes edits visible. It is not a backup, and whoever controls the whole file can rebuild it unless a daily fingerprint is stored elsewhere. It needs only Python's standard library.
- Git is a good, readable daily history in a **private** repository, but a poor live database. Never commit the ledger to the current public one.
- Resending an entry must not double-count it: give each trade event a unique ID.

### Gaps
- No exact Litestream data-loss guarantee was found; its examples use a one-second sync setting. — [Litestream systemd guide](https://litestream.io/guides/systemd/)
- A second-provider storage price was not researched, as the ledger is tiny.

## 6. Charts for the dashboard

### Takeaway
Use lightweight-charts for price candles and marked entries, exits and stops. Keep its TradingView logo visible. Do not rebuild the entire dashboard.

### Cited Findings

| Library | Licence | Latest release | Stars | Best use |
|---|---|---|---|---|
| lightweight-charts | Apache-2.0 plus TradingView notice | 5.4.0, 9 Dec 2026 | 18,546 | Candles and trade markers |
| uPlot | MIT | 1.6.32, 14 Mar 2025 | 10,778 | Small, plain time-series lines |
| Chart.js | MIT | 4.6.4, 24 Dec 2026 | 67,933 | General charts |
| Apache ECharts | Apache-2.0 | 6.1.0, 19 May 2026 | 68,090 | Complex dashboards |
| ApexCharts | Custom licence | 8.10.2, 26 Dec 2026 | 15,214 | Avoid until terms are reviewed for resale |

- Release and licence data: npm registry for [lightweight-charts](https://registry.npmjs.org/lightweight-charts), [uPlot](https://registry.npmjs.org/uplot), [Chart.js](https://registry.npmjs.org/chart.js), [ECharts](https://registry.npmjs.org/echarts), [ApexCharts](https://registry.npmjs.org/apexcharts). Stars: [GitHub search API](https://api.github.com/search/repositories?q=repo:leeoniya/uPlot+repo:chartjs/Chart.js+repo:apache/echarts+repo:apexcharts/apexcharts.js).
- lightweight-charts requires TradingView to be named as creator, with its notice and a link in a visible public place. The built-in `attributionLogo` option satisfies the link requirement. — [Package README](https://unpkg.com/lightweight-charts@5.0.7/README.md) (version 5.0.7)

### Inferences
- The library supplies drawing code, not market data or data rights. Data display rights must be checked before resale.
- If TradingView branding is unwanted, Chart.js or uPlot is the simpler licensing choice.

### Gaps
- The version 5.4.0 NOTICE file was not opened; confirm its wording before release.
- **Live-dashboard link unresolved:** the private page is currently updated by a Claude session. No supported way for a Modal watcher to write directly to it was established. Until proven, use ntfy for instant alerts and update the page on event-driven Claude runs, or plan a separate login-protected page.

## 7. Search terms to copy

### Takeaway
GitHub search works best with one or two words plus a star and date filter. Long natural-language searches returned nothing.

### Cited Findings
All GitHub terms were tested through the [GitHub repository search API](https://api.github.com/search/repositories) on 29 Dec 2026. Google terms were **not** tested in Google.

| # | Where | Copy this | Test result |
|---|---|---|---|
| 1 | GitHub | `autonomous trading agent risk limits stars:>50 pushed:>2026-09-01` | Excellent: 1 result, `Naton1/printer` |
| 2 | GitHub | `topic:paper-trading topic:llm pushed:>2026-09-01 stars:>50` | Good: 10 results; mix of stocks and crypto |
| 3 | GitHub | `topic:interactive-brokers language:python pushed:>2026-09-01 stars:>50` | Very good: 14 results, including lumibot and ib_async |
| 4 | GitHub | `cron monitoring stars:>200 pushed:>2026-06-01` | Good: 6 results; Healthchecks and `bdd/runitor`, some unrelated |
| 5 | GitHub | `sqlite replication stars:>200 pushed:>2026-06-01` | Very good: 8 results; Litestream present, most others overkill |
| 6 | GitHub | `claude code opentelemetry stars:>20 pushed:>2026-09-01` | Good: 18 results, mostly young projects |
| 7 | GitHub | `topic:uptime-monitor stars:>500 pushed:>2026-09-01` | Good: 10 results; check for AGPL |
| 8 | GitHub | `trading kill switch in:name,description,readme alpaca pushed:>2026-09-01 stars:>20` | Mixed: 52 results; useful but noisy |
| 9 | Google | `site:docs.alpaca.markets paper trading limitations` | Not tested in Google |
| 10 | Google | `site:code.claude.com routines API trigger limits` | Not tested in Google |

### Inferences
- Check licence, creation date and last push before reading a repository's claims. Stars show attention, not trading profit or safety.

### Gaps
- Tested failures: `alpaca paper trading bot in:description language:python pushed:>2026-09-01 stars:>50`, `append-only hash chain audit log agent stars:>20 pushed:>2026-06-01`, and `trading journal dashboard lightweight-charts stars:>50 pushed:>2026-06-01` all returned zero.
