# Data sources and data libraries for the council

All checks made 29 December 2026 unless stated. **How each claim was checked:**
- **[tested]** = I made a small public request or read package/repo metadata myself.
- **[read]** = I opened the page.
- **[search extract]** = I saw only a search engine's extract of the page, because the site is blocked from this session. Treat as "probably right, confirm before relying on it". All prices and free limits below are in this group.

Nothing was installed, run or signed up for.

## Ranked shortlist: what is worth adding?

### Takeaway
Add four free things first: Alpaca's free historical data as the second price source, SEC EDGAR for filings and past earnings, the official government calendars, and a free S&P 500 membership history. Pay for only one thing, and only if long backtests start to matter: Sharadar Prices, from US$9 a month, which includes delisted companies.

### Cited Findings

| Rank | Source and package | Gap it closes | Free limits / price | Key? | Licence and data terms | Last activity | Main problem |
|---|---|---|---|---|---|---|---|
| 1 | **Alpaca Market Data**, `alpacahq/alpaca-py` (PyPI `alpaca-py`; plain HTTPS also works) | No second price source | US$0; 200 calls a minute; consolidated history if the end time is at least 15 minutes old. Paid plan US$99/month, not needed | Yes, free paper account | Code Apache-2.0. Data redistribution terms not confirmed: assume personal use only | Pushed 2026-12-29; v0.45.0, 2026-11-05 | Must ask for the `sip` feed; IEX is only a small slice of trading |
| 2 | **SEC EDGAR**, direct JSON, or `dgunning/edgartools` (PyPI `edgartools`) | News agent sees only search summaries; no primary filings | US$0; 10 requests a second | No key, but SEC wants a name and contact on requests | Library MIT. SEC says information is free to download; formal reuse terms not on the page read | Pushed 2026-12-28; v6.8.0, 2026-12-25 | Shows what was filed, not future earnings dates |
| 3 | **Official calendars**: BEA `.ics`, Federal Reserve calendar/RSS, BLS schedule | Unscheduled macro surprises | US$0 | No | Government sources; no reuse terms checked | BEA file runs through December 2027 | BLS refuses automated access from here |
| 4 | **Index membership**: `fja05680/sp500` (or `louissll/sp500-historical-constituents`) | Hand-picked list, survivorship bias (half the fix) | US$0 | No | MIT (second one CC-BY-SA-4.0) | Pushed 2026-12-24 (second: 2026-12-17) | Membership only, no prices; volunteer accuracy |
| 5 | **Sharadar Prices** (paid, optional) | Delisted companies' prices (the other half) | US$9/month for 5 years, US$19 for 10, US$39 for all; free sample is the 30 Dow stocks | Yes | Personal use only; commercial goes through Nasdaq Data Link | Not applicable | US$108 a year, more than the whole US$100 account |
| Spare | **Tiingo**, `hydrosquall/tiingo-python` (PyPI `tiingo`) | Tie-breaker when Yahoo and Alpaca disagree | US$0; 50 an hour, 1,000 a day, 500 symbols a month. Power US$30/month | Yes, free | Code MIT. Data "internal use": no displaying or sharing with another person | Repo 2025-12-14; v0.16.1, 2025-04-05 | Slow-moving client library; the web API is simple enough without it |

Sources for the table:
- Alpaca: 15-minute rule on free accounts — [Alpaca Market Data FAQ](https://docs.alpaca.markets/us/docs/market-data-faq) [search extract]; 200 calls a minute and US$99 — [AI Fin Hub](https://aifinhub.io/articles/alpaca-api-rate-limits-2026/) [search extract, third party]; package version and licence — [PyPI](https://pypi.org/pypi/alpaca-py/json) [tested].
- SEC limit of 10 requests a second, and the request for a company name and contact — [SEC](https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data) [read].
- edgartools version, licence, Python 3.11 or later — [PyPI](https://pypi.org/pypi/edgartools/json) [tested]; 3,126 stars, 42 open issues — [GitHub](https://github.com/dgunning/edgartools) [tested, search metadata].
- BEA calendar file, 43 KB, valid — [BEA](https://www.bea.gov/news/schedule/ics/online-calendar-subscription.ics) [tested].
- `fja05680/sp500`: 990 stars, MIT, no open issues — [GitHub](https://github.com/fja05680/sp500) [tested, search metadata]. `louissll`: only 2 stars — [GitHub](https://github.com/louissll/sp500-historical-constituents) [tested, search metadata].
- Sharadar prices and personal-use rule — [Sharadar plans](https://sharadar.com/subscribe) [search extract].
- Tiingo limits, prices and "may not display or share" — [Tiingo pricing](https://www.tiingo.com/pricing) [search extract]; version — [PyPI](https://pypi.org/pypi/tiingo/json) [tested].

### Inferences
- **Reselling:** resell the pattern (code, rules, prompts), never the data. Each buyer should bring their own free keys. No free price source found here clearly allows showing its data to customers.
- **Suggested order:** 2 and 3 need no price account, so start there. Then 1. Item 4 is a file. Buy 5 only for one month, to answer a specific backtest question.
- **Plain web requests may beat adding libraries.** The engine's price fetch already uses only Python's built-in tools. `edgartools` brings 17 core dependencies ([PyPI](https://pypi.org/pypi/edgartools/json)), so start with direct SEC JSON and add the library only when reading filing contents becomes useful.

### Gaps
- Alpaca's rules on redistributing or displaying data were not found.
- Every price needs a human look at the vendor's page before paying. None could be opened from here.

## What is the best second price source for cross-checking daily US bars?

### Takeaway
Alpaca's free historical data, requested with the consolidated (`sip`) feed after the close. Tiingo is the tie-breaker. Stooq, often recommended, no longer works for automated use.

### Cited Findings
- **Alpaca:** free accounts can get consolidated history if the request's end time is at least 15 minutes old; asking for newer data returns "subscription does not permit querying recent SIP data" — [Alpaca FAQ](https://docs.alpaca.markets/us/docs/market-data-faq) [search extract].
- The free live feed is IEX only — [Alpaca docs](https://docs.alpaca.markets/us/docs/about-market-data-api) [search extract]. Alpaca puts IEX at about 2.5% of market volume — [Alpaca stock pricing docs](https://docs.alpaca.markets/us/v1/docs/stock-pricing-api) [search extract].
- **Conflict:** Alpaca's paper trading page says anyone globally can open a paper-only account, but that such accounts are entitled only to IEX data — [Alpaca paper trading](https://docs.alpaca.markets/us/docs/paper-trading) [search extract]. Its forum says the free plan, including historical consolidated data, is open to paper or live account holders — [Alpaca forum](https://forum.alpaca.markets/t/iex-or-sip-with-a-free-account/17141) [search extract]. One test request on the user's own key settles it.
- Forum staff advise always naming the feed, because the default may not be what you expect — [Alpaca forum](https://forum.alpaca.markets/t/iex-or-sip-with-a-free-account/17141) [search extract].
- **Tiingo:** several sources say the free plan has 30+ years of daily prices — [Massive comparison](https://massive.com/compare/massive-vs-tiingo) [search extract, competitor]; one review says free is limited to three years of the Dow 30 — [Stock Market Stack](https://stockmarketstack.com/tools/tiingo) [search extract]. Probably a mix-up with fundamentals, but unresolved.
- **Stooq:** returned a JavaScript browser check instead of the CSV — [Stooq](https://stooq.com/q/d/l/?s=aapl.us&i=d) [tested]. I did not try to get round it. Since March 2026 it reportedly needs a key obtained through a captcha — [pandas-datareader issue 1012](https://github.com/pydata/pandas-datareader/issues/1012) [search extract].
- **Others, free tiers** [all search extracts, third party]:

| Provider | Free limit | Why not first choice |
|---|---|---|
| Massive (was Polygon) | 5 calls a minute, 2 years of daily data — [Stash Gamma, Dec 2026](https://www.stashgamma.com/stock-market-api-comparison) | Slow and short history |
| Alpha Vantage | 25 calls a day, latest 100 daily points — [Shibui](https://shibui.finance/guide-financial-data-api) | Too few calls |
| EODHD | 20 calls a day, 1 year; paid from US$19.99/month — [Algo Data Index](https://algodataindex.com/pricing/eodhd-pricing-explained/) | Too few calls |
| Finnhub | 60 calls a minute, personal use; historical bars reportedly paid only — [Shibui](https://shibui.finance/guide-financial-data-api) | No free daily history |

- Twelve Data's current limits were not confirmed; its package is current (v1.4.0, 2026-04-27, MIT) — [PyPI](https://pypi.org/pypi/twelvedata/json) [tested].

### Inferences
- **How to use it:** after the close, compare Yahoo and Alpaca open, high, low and close for each followed symbol. If any differ by more than a small set tolerance, mark that symbol "price disputed", block new trades in it, and ask Tiingo to break the tie. Compare like with like on split adjustment.
- Never cross-check with IEX bars. Highs and lows from a small slice of trading will differ from Yahoo's for innocent reasons and produce false alarms.
- Two sources agreeing catches feed errors. It does not prove either is right, since both may trace back to the same consolidated tape.
- This check covers `fetch_daily` first. Alpaca history could also back up `fetch_5m`.

### Gaps
- `data.alpaca.markets` and `api.tiingo.com` are blocked by this session's network settings [tested]. Both hosts must be allowed before the council can use them here. `paper-api.alpaca.markets` is reachable according to the brief, but it is the trading address, not the price address.
- No side-by-side Yahoo/Alpaca comparison was possible without a key.

## What is the cheapest honest way to remove survivorship bias?

### Takeaway
You need two things: who was in the index on each past date, and prices for companies that later vanished. The first is free. The cheapest proper source found for the second is Sharadar at US$9 to US$39 a month, personal use only.

### Cited Findings
- **Membership, free:** `fja05680/sp500`, described as current and historical S&P 500 lists since 1996 — [GitHub topic page](https://github.com/topics/sp500) [search extract]. No independent accuracy check found.
- **Cross-check for membership:** `riazarbi/sp500-scraper` gathers S&P 500 history from various sources; 42 stars, pushed 2026-12-28, no licence shown — [GitHub](https://github.com/riazarbi/sp500-scraper) [tested, search metadata]. No licence means no clear permission to reuse.
- **Sharadar:** 21,000 stocks and 10,000 funds, listed and delisted, back to December 1997 — [Sharadar prices](https://sharadar.com/prices) [search extract]. Its S&P 500 table has every addition and removal with dates — [Sharadar S&P 500 docs](https://sharadar.com/docs/sp500) [search extract]. Pages disagree on whether the US$9 Prices plan includes that table; the bundle at US$29/month does — [Sharadar plans](https://sharadar.com/subscribe) [search extract].
- Sharadar's personal licence reportedly excludes companies and client work, and one source says monthly users must delete data within 30 days of cancelling — [Stock Market Stack](https://stockmarketstack.com/tools/sharadar) [search extract]. Sharadar's own site says annual plans, or monthly plans after twelve payments, may keep downloads — [Sharadar](https://sharadar.com/) [search extract].
- **Norgate Data:** delisted stocks and past index members need the Platinum plan, US$346.50 for 6 months or US$630 for 12; Windows desktop software — [Stock Market Stack](https://stockmarketstack.com/tools/norgate-data) [search extract]. Poor fit: cost, and the council runs on Linux.
- **EODHD:** offers delisted symbols by API — [EODHD](https://eodhd.com/financial-apis/delisted-stock-companies-data-2) [search extract]; reportedly not on the free plan — [Frontier Ledger](https://frontierledger.ai/strategy-backtesting-evaluation/survivorship-bias-free-equity-universes-data-vendors-compared) [search extract].
- **Alpaca for delisted stocks, evidence conflicts:** one developer found 12 of 13 post-2016 delistings had bars — [GitHub pull request](https://github.com/mctils12-arch/voltradeai/pull/1523) [search extract]; another measured 1 of 66 — [AlphaDash](https://alphadashpro.com/research/alpaca-survivorship-limitation/) [search extract]. Do not claim a bias-free test from it.
- **Alpha Vantage:** a list of delisted tickers for any date after 2010-01-01 — [Alpha Vantage docs](https://alphavantage.co/documentation) [search extract]. Free-key access unconfirmed.

### Inferences
- **The free, honest option is to stop testing single stocks over history.** Test on broad funds such as SPY, or label every single-stock result "survivors only, likely flattering".
- Buying a month of Sharadar makes sense only when a specific strategy has already passed on index funds.
- `rootSunc/USEquity` (Apache-2.0) advertises a bias-free database, but has 2 stars ([GitHub](https://github.com/rootSunc/USEquity) [tested, search metadata]). Watch it; do not depend on it.

### Gaps
- Whether Sharadar's entry plan includes S&P 500 membership.
- No independent accuracy audit of any free membership file.

## What is reliable for earnings dates and economic release calendars?

### Takeaway
For economic releases, use the issuing agencies directly. For earnings, only the company's own announcement confirms a date; free calendars are leads, not proof. Avoid building on the FRED API: its terms ban storing the data.

### Cited Findings
- **Economic calendars:** BEA's calendar file works without a key and lists events through 22 December 2027, with times — [BEA](https://www.bea.gov/news/schedule/ics/online-calendar-subscription.ics) [tested].
- The Federal Reserve press release feed and event calendar file both work without a key — [Fed RSS](https://www.federalreserve.gov/feeds/press_all.xml), [Fed calendar](https://www.federalreserve.gov/json/calendar.json) [tested]. The calendar file is not a documented service as far as I know, so it could change.
- BLS publishes a 2027 schedule: jobs report Friday 8 January 2027 and CPI Wednesday 13 January 2027, both 8:30 am Eastern — [BLS January 2027](https://www.bls.gov/schedule/2027/01_sched_list.htm) [search extract]. Its calendar file returned "Access Denied" to a script — [BLS](https://www.bls.gov/schedule/news_release/bls.ics) [tested]. Its web address can be added to an ordinary calendar app.
- **FRED terms:** a June 2024 notice bans using the API to store, cache or archive FRED content, and bans use in developing or training software or AI — [FRED notice](https://fred.stlouisfed.org/news/2024/06/weve-updated-our-terms-of-use-action-requested) [search extract]. Commercial use needs prior written consent — [FRED legal](https://fred.stlouisfed.org/legal) [search extract]. No later change found.
- FRED downloads also failed twice from here with a connection error, and `api.stlouisfed.org` is blocked — [FRED](https://fred.stlouisfed.org/graph/fredgraph.csv?id=CPIAUCSL) [tested].
- **Earnings, confirmed:** companies announce dates themselves. AT&T announced on 30 November 2026 a call for 27 January 2027 — [AT&T](https://about.att.com/story/2026/q4-earnings-reminder.html) [search extract].
- **Earnings, past:** an 8-K filing with Item 2.02 marks reported results. Apple's last five were 2 Nov, 30 Jul, 30 Apr and 29 Jan 2026, and 30 Oct 2025 — [SEC submissions data](https://data.sec.gov/submissions/CIK0000320193.json) [tested].
- **Earnings, estimated:** Alpha Vantage lists expected earnings for the next 3, 6 or 12 months — [Alpha Vantage docs](https://alphavantage.co/documentation) [search extract]. Data firms separate "confirmed" from "unconfirmed", where unconfirmed can mean estimated — [Wall Street Horizon](https://wallstreethorizon.com/earnings-calendar) [search extract].
- Nasdaq's earnings calendar address is blocked here, and I found no official documentation for automated use [tested].

### Inferences
- **Rule for the news chair:** find a likely date in any calendar, then confirm it on the company's investor relations page. Save that page's link. No company link means "unconfirmed", so no single-stock trade.
- **Sanity check at no cost:** use past Item 2.02 dates to predict the next window. If a supplied date is far from it, question the date.
- SEC data cannot confirm a future date by itself. Item 2.02 appears when results come out, which is too late.
- **RESEARCH.md names FRED as a primary source.** Reading a FRED page and linking to it is a different act from storing API data, but the memos do store figures. Safer: take numbers from BEA, BLS or the Fed. The terms are a legal question I cannot settle.

### Gaps
- No measured accuracy figures for free earnings calendars.
- Whether BLS blocks all scripts or just this session's address.

## What are the best primary-source news and filings tools?

### Takeaway
SEC EDGAR covers the filings that matter, free and without a key. Alpaca's news feed could add readable articles under the same account. GDELT is only a broad noise detector.

### Cited Findings
- **Works now, no key:** per-company filing lists with item codes — [data.sec.gov](https://data.sec.gov/submissions/CIK0000320193.json) [tested]; full-text search returned 237 matching 8-Ks for 20 to 28 December 2026 — [EDGAR full-text search](https://efts.sec.gov/LATEST/search-index?q=%22results%20of%20operations%22&forms=8-K&startdt=2026-12-20&enddt=2026-12-28) [tested]. That search address is not a documented service as far as I know.
- **Refused:** the live "latest filings" feed on www.sec.gov returned 403 "Undeclared Automated Tool" twice, with a generic name and no contact — [SEC feed](https://www.sec.gov/cgi-bin/browse-edgar?action=getcurrent&type=8-K&count=5&output=atom) [tested]. SEC wants a name and contact.
- **edgartools:** reads 8-K items and the attached earnings press release tables, has full-text search, and keeps to SEC's speed limit; requires a contact email — [PyPI page](https://pypi.org/project/edgartools/) [tested, from package metadata].
- **Alternatives:** `sec-edgar-downloader` v5.1.0 (MIT) only downloads files — [PyPI](https://pypi.org/pypi/sec-edgar-downloader/json) [tested]. `sec-api` v1.0.36 is a client for a separate vendor's service — [PyPI](https://pypi.org/pypi/sec-api/json) [tested]; not needed when SEC itself is free. `stefanoamorelli/sec-edgar-mcp` (399 stars) is AGPL-3.0 — [GitHub](https://github.com/stefanoamorelli/sec-edgar-mcp) [tested, search metadata], a poor fit for resale.
- **Alpaca news:** articles from Benzinga back to 2015, with optional full text — [Alpaca docs](https://docs.alpaca.markets/us/docs/historical-news-data) [search extract]. Free at its 2022 launch, with a warning that pricing could change — [Alpaca blog](https://alpaca.markets/blog/introducing-news-api-for-real-time-fiancial-news) [search extract]. Current free access unconfirmed.
- **GDELT:** no key; about one request every 5 seconds — [Apify listing](https://apify.com/automation-lab/gdelt-global-news-search-scraper) [search extract, third party]; rolling three-month window — [Jentic](https://jentic.com/apis/api.gdeltproject.org/gdelt.md) [search extract]. Client `alex9smith/gdelt-doc-api` (PyPI `gdeltdoc`), MIT, v2.0.0 released 2026-12-28 — [PyPI](https://pypi.org/pypi/gdeltdoc/json) [tested]. Blocked from this session [tested].
- **Feeds:** `feedparser` v6.0.14 (2026-07-30, BSD-2-Clause) reads RSS from the Fed, SEC and companies — [PyPI](https://pypi.org/pypi/feedparser/json) [tested].
- **Symbol lists:** Nasdaq's official daily files work without a key, for currently listed names — [Nasdaq Trader](https://www.nasdaqtrader.com/dynamic/symdir/nasdaqlisted.txt) [tested].

### Inferences
- **Biggest fix for the least work:** each day, read each followed company's SEC filing list and give the news chair any new 8-K with its link and item codes. That replaces search summaries with primary evidence.
- **The user must decide** whether to put a contact address on SEC requests. SEC asks for one. A dedicated project mailbox avoids exposing a personal one.
- GDELT finds headlines, not verified facts. It should never confirm a claim.

### Gaps
- GDELT's commercial terms were not found.
- Alpaca news on the free plan needs one test with the user's key.

## Is OpenBB useful here, and what about yfinance?

### Takeaway
OpenBB is not worth adding now: it is a large connector to other people's data, not a data source. yfinance would not fix the Yahoo problem, because it reads the same unofficial feed.

### Cited Findings
- **OpenBB licence changed in 2026.** Version 4 and earlier are AGPL-3.0; version 5 is Apache-2.0 — [OpenBB licence FAQ](https://docs.openbb.co/odp/python/faqs/license) [search extract]; confirmed by package metadata: 4.4.5 AGPL-3.0-only, 5.0.0 (2026-09-29) Apache-2.0 — [PyPI](https://pypi.org/pypi/openbb/json) [tested].
- **Trap:** the separate `openbb-yfinance` 2.1.0 add-on is still AGPL-3.0-only, and now lives in another person's repo — [PyPI](https://pypi.org/pypi/openbb-yfinance/json) [tested]. That matters for resale.
- OpenBB now appears in GitHub search as `openbq-org/OpenBB`: 77,146 stars, pushed 2026-11-29, 152 open issues — [GitHub](https://github.com/openbq-org/OpenBB) [tested, search metadata]. OpenBB's site says a new nonprofit, OpenBQ, now looks after it — [OpenBB](https://openbb.co/company/open?type=hub) [search extract].
- **yfinance:** v1.9.0 (2026-12-17), Apache-2.0 — [PyPI](https://pypi.org/pypi/yfinance/json) [tested]; 26,293 stars, 140 open issues — [GitHub](https://github.com/ranaroussi/yfinance) [tested, search metadata]. Its page says the Yahoo API is "intended for personal use only" and points to Yahoo's terms for rights over the data — [PyPI page](https://pypi.org/project/yfinance/) [read].
- **Yahoo blocks bursts.** Users report repeated "Too Many Requests" errors — [yfinance issue 2422](https://github.com/ranaroussi/yfinance/issues/2422) [search extract]. I hit the same error on my second request, seconds after one success — [Yahoo](https://query1.finance.yahoo.com/v8/finance/chart/AAPL?range=5d&interval=1d) [tested].

### Inferences
- `_chart` makes up to three tries, two seconds apart, across two Yahoo addresses. Under a block that is probably too quick, and four symbols are fetched at once. Suggested fixes: wait longer between tries, fetch one or two at a time, and keep a local copy of finished days so five years of history is not downloaded daily.
- The current engine labels its requests "Mozilla/5.0", like a browser. This and the personal-use wording are fine reasons to make Yahoo replaceable before any resale.
- **Trading calendar helper, if needed:** `pandas_market_calendars` v5.7.3, MIT, 2026-12-25 ([PyPI](https://pypi.org/pypi/pandas_market_calendars/json) [tested]) could check market holidays and early closes. Low priority.

### Gaps
- Yahoo's own terms were not opened. This rests on yfinance's description.

## What should the user search for?

### Takeaway
GitHub search is good for filings and calendars, and weak for delisted data, where vendors matter more than free code. Short searches work better than sentences.

### Cited Findings
GitHub terms were tested through its [repository search](https://github.com/search), sorted by stars, on 29 December 2026.

| # | Copy and paste | Where | Result quality |
|---|---|---|---|
| 1 | `topic:edgar language:python pushed:>2026-06-01` | GitHub | **Good.** 120 results; edgartools first, sec-edgar-downloader second |
| 2 | `sec edgar 8-K python stars:>30 pushed:>2026-06-01` | GitHub | **Good and narrow.** 2 results, both relevant |
| 3 | `sp500 constituents in:name,description pushed:>2026-01-01` | GitHub | **Good.** 31 results; several real membership files, mostly few stars |
| 4 | `point-in-time constituents in:name,description` | GitHub | **Fair.** 22 results; relevant but tiny projects |
| 5 | `topic:market-data language:python stars:>100 pushed:>2026-09-01` | GitHub | **Fair.** 37 results; popular, but many crypto or China-only |
| 6 | `topic:earnings-calendar pushed:>2026-01-01` | GitHub | **Weak.** 14 results, mostly bots and apps |
| 7 | `survivorship bias free US stock data delisted price personal license` | Google | Similar search found vendors but conflicting prices; open the vendor's own page |
| 8 | `"announces date" fourth quarter 2026 results conference call investor relations` | Google | Similar search worked for AT&T; add the company name |
| 9 | `site:docs.alpaca.markets historical SIP free 15 minutes` | Google | Similar search found the official FAQ |
| 10 | `edgar`, `market calendar`, `fred` (one at a time) | PyPI | Not tested; check release date and licence on each page |

Avoid `topic:survivorship-bias` (100 results, mostly unrelated) and `delisted stocks data in:name,description stars:>1` (2 results).

### Inferences
- Stars show popularity, not accuracy. For data projects, check the licence, the last update, and where the data came from.

### Gaps
- Google terms 7 to 9 were tried in similar wording on this session's search tool, not on Google itself.
- One slip to record: I opened the `rootSunc/USEquity` project page in a page reader, outside the search-only rule for other repositories. Nothing from that page is used above; only its search metadata is.
