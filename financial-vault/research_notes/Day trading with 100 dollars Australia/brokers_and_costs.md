# Brokers, access and costs for an Australian resident with about A$100

**Verification status (read first).** Compiled 28 December 2026. **No source page was opened.** Fetches to interactivebrokers.com.au, docs.alpaca.markets and hellostake.com failed because the research session's network settings do not allow those hosts, so fetching was stopped. Every external fact below was **seen only in search results (page extracts or a search tool's summary of them)**. Tags:
- **[S-official]** = search extract attributed to the broker's, exchange's or regulator's own page
- **[S-secondary]** = search extract from a review site, press article, forum or other third party
- **[calc]** = my arithmetic

**Attribution caveat:** several search results summarised a set of pages without saying which page gave which figure. For the Stake, Tiger, Superhero, CMC, Pearler and CoinJar figures especially, the linked page is one of the pages in that result set, not a confirmed match for the exact number.

Source dates are given where the search result showed one; otherwise the page date is unknown. Confirm fees on the broker's live page before depositing money.

## Does Alpaca accept Australian residents, for paper and live accounts?

### Takeaway
Probably yes for live, but Alpaca naming Australia was not found. Paper use looks practical; live use is a poor fit for A$100 because of USD-only funding and a withdrawal wire fee worth about half the account.

### Cited Findings
- Alpaca says it supports residents of 195+ countries, subject to local law; Canada and sanctioned jurisdictions are excluded. If a country is not shown at sign-up, it is not supported. Australia is not named in the extracts. [S-official] — [Alpaca help centre](https://alpacahelp1789746617.zendesk.com/hc/en-us/articles/49007933037581-Who-Can-Open-an-Alpaca-Account-and-Supported-Countries)
- A third party states Alpaca accepts clients from Australia. [S-secondary] — [BrokerChooser](https://brokerchooser.com/broker-reviews/alpaca-trading-review/alpaca-trading-australia)
- An undated staff forum post says non-US individual accounts are not supported. It conflicts with the newer help page and is probably outdated. [S-secondary] — [Alpaca forum](https://forum.alpaca.markets/t/alpaca-as-a-non-us-citizen/1523)
- No minimum deposit for individual live accounts. [S-official] — [Alpaca support](https://alpaca.markets/support/alpaca-minimum-deposit)
- Funding: ACH does not work with a non-US bank account. [S-secondary, forum] — [Alpaca forum](https://forum.alpaca.markets/t/what-is-the-cheaptest-way-to-funding-account-via-transfer-wire-for-non-us/10701)
- Alpaca does not accept wires in non-USD currencies. It suggests CurrencyCloud if a bank cannot send USD, at 1.5% (capped at US$40) on incoming and outgoing transfers. [S-official] — [Alpaca support](https://alpaca.markets/support/is-alpaca-available-outside-the-us)
- Outbound international wire: US$35 in the newest fee schedule (about 17 days old when searched). [S-official] — [Alpaca fee schedule PDF](https://files.alpaca.markets/disclosures/library/BrokFeeSched.pdf); an older exhibit says US$50 — [Exhibit B](https://files.alpaca.markets/disclosures/Exhibit+B_+Other+Fees.pdf)
- Fractional orders accept either a dollar `notional` or a fractional `qty`, not both. [S-official] — [Alpaca broker API trading docs](https://docs.alpaca.markets/us/docs/brokerapi-trading)
- Fractional stop, stop-limit and limit orders were added later; some older Alpaca pages still say market/day only. [S-official] — [Alpaca changelog](https://docs.alpaca.markets/us/v1.1/changelog/support-for-fractional-usd-stop-stop-limit-lct-stop-stop-limit-limit-with-extended-hours-orders)
- Bracket plus fractional: a user thread says they cannot be combined. [S-secondary] — [Alpaca forum](https://forum.alpaca.markets/t/frustration-with-fractional-notional-order-limitations-oco-bracket-orders/16277). A 2026 blog says the docs are silent and that Alpaca sometimes rejects them, asking for a simple order. [S-secondary] — [JorgAI](https://jorgai.com/blog/alpaca-api-order-rules-automated-trading-fractional-brackets-paper-limits)
- Bracket orders cannot run in extended hours. [S-official] — [Placing Orders](https://docs.alpaca.markets/us/docs/orders-at-alpaca)
- Free Basic data plan is the default for both paper and live accounts. Real-time equities are IEX only, with 30 websocket symbols. Algo Trader Plus is US$99/month and covers all US exchanges (SIP). [S-official] — [Market Data API](https://docs.alpaca.markets/us/docs/about-market-data-api)
- Without the paid plan, querying the latest 15 minutes of SIP data returns an error, and IEX is only a fraction of volume. [S-official staff/forum] — [Alpaca forum](https://forum.alpaca.markets/t/iex-or-sip-with-a-free-account/17141)

### Inferences
- Design a bot around a simple fractional entry plus a separate stop order, not a fractional bracket. Test on paper first. If the program stops between the two orders, the position has no stop.
- At AUD/USD 0.6519, one US$35 withdrawal is about 54% of a A$100 account. [calc] Alpaca suits paper testing here, not A$100 live.
- US$99/month for full data exceeds the whole account, so signals would rest on IEX-only data.

### Gaps
- No Alpaca statement naming Australia. Check the country dropdown at sign-up or ask support@alpaca.markets.
- Paper-only eligibility for Australians was not confirmed on any page seen.
- Whether Alpaca has implemented FINRA's new intraday margin rules was not found.

## What does Interactive Brokers Australia offer?

### Takeaway
No minimum deposit and the lowest broadly sourced US cost with an official AI connector. Two catches matter: fractional orders are rejected by the TWS API, and paper/API access depends on an approved (and for the Web API, funded) live account.

### Cited Findings
- Account minimum USD 0 for individuals. [S-official] — [IBKR AU required minimums](https://www.interactivebrokers.com.au/en/accounts/required-minimums.php)
- US stocks, IBKR Pro: Tiered US$0.0005-0.0035/share, minimum US$0.35 per order; Fixed US$0.005/share, minimum US$1.00, maximum 1% of trade value. [S-official] — [IBKR AU stock commissions](https://www.interactivebrokers.com.au/en/pricing/commissions-stocks.php)
- ASX: Fixed 0.08%, minimum A$6.00, or A$6.60 with GST (one review read IBKR's page on 1 October 2026). Tiered minimum A$5 plus GST and third-party fees. [S-secondary] — [Snowball](https://www.snowball-invest.com.au/compare/interactive-brokers-review)
- Manual spot FX: 0.20 basis points, minimum US$2.00 per order; US$2.20 including GST for Australian residents. [S-official] — [IBKR AU spot currency](https://www.interactivebrokers.com.au/en/pricing/commissions-spot-currencies.php)
- Automatic FX: typically 0.03% added to the rate, with no separate commission. Taken from the global, not Australian, page. [S-official] — [IBKR spot currency](https://www.interactivebrokers.com/en/pricing/commissions-spot-currencies.php)
- Fractional shares: minimum 0.0001 share or US$1; IBKR does not offer them in simulated accounts, according to the extract. [S-official] — [IBKR fractional FAQ](https://www.interactivebrokers.com/support/faq/content/fractional-share-trading-1163260722)
- Fractional not available through the API: "Fractional trading is supported via FIX/CTCI but not via API at this time." [S-official, undated] — [IBKR FAQ](https://www.interactivebrokers.com/support/faq/content/fractional-trading-available-api-84637087). Error 10243 is "Fractional-sized order cannot be placed via API". [S-official] — [TWS error codes](https://www.interactivebrokers.com/docs/tws-api/doc/error/codes)
- Paper account prerequisite: an approved live account. [S-official] — [IBKR Campus](https://www.interactivebrokers.com/campus/trading-lessons/how-to-open-an-ibkr-paper-trading-account/)
- Trading Web API: the live account must be open, funded and IBKR Pro, even to use its paper counterpart. [S-official] — [Trading Web API](https://www.interactivebrokers.com/campus/ibkr-api-page/web-api-trading/). An older doc says no minimum funding. — [Client Portal API](https://interactivebrokers.github.io/cpwebapi/)
- US$2,000 is the standard minimum for margin or short trades. [S-official] — [IBKR margin](https://www.interactivebrokers.com/en/trading/margin-stocks.php?ex=us&hm=us&pm=1&rgt=1&rsk=0&rst=101004100808). One Australian review says A$2,000. [S-secondary] — [aubrokers](https://aubrokers.com/reviews/interactive-brokers-review/)
- AI/MCP connector: listed on IBKR's Australian site. [S-official] — [IBKR AU AI integrations](https://www.interactivebrokers.com.au/en/trading/ai-integrations.php). It was opened to any MCP tool in a 28 July 2026 release. [S-official] — [IBKR release](https://www.interactivebrokers.com/en/general/about/mediaRelations/7-28-26.php)
- In Review & Approve mode the AI drafts an instruction and the user submits it. This mode supports paper accounts; Autonomous Trading is live-only at launch. [S-official] — [IBKR FAQ](https://www.interactivebrokers.com/support/faq/content/connecting-ibkr-account-ai-platform-1437187133)
- Autonomous Trading (URL date 21 October 2026) is subject to entity, country and account eligibility. [S-official] — [IBKR release](https://www.interactivebrokers.com/en/general/about/mediaRelations/10-21-26.php)

### Inferences
- With about US$65 and no fractional orders by API, an IBKR bot could only buy whole shares priced below about US$65. The user could still place fractional orders by hand.
- A$100 is far below the margin minimum, so this is a cash account: no leverage and no short selling.
- The human-approval connector mode fits a beginner better than autonomous trading.
- Never convert A$100 manually: US$2.20 is about 3.4% each way. [calc]

### Gaps
- Whether the AI connector accepts fractional orders.
- Whether Australian retail clients can use Autonomous Trading.
- Exact Australian auto-conversion terms, and whether 10% GST applies to US-share commissions (assumed yes in the cost example).

## What other Australian brokers suit tiny accounts?

### Takeaway
Webull AU looks cheapest on paper for US shares, but its Australian API access is unconfirmed. Flat-fee brokers such as Stake and Pearler are unworkable for frequent A$100 trades.

### Cited Findings

| Broker | US shares | AUD/USD cost | ASX shares | API for Australians | Minimum US trade |
|---|---|---|---|---|---|
| Webull AU | $0 since April 2026 [S-secondary, company release](https://aapnews.aap.com.au/aapreleases/cision20260401AE24234) | about 0.50% spread [S-official](https://www.webull.com.au/help/faq/2041) | A$1 minimum fee (Oct 2025) [S-secondary, release](https://www.aap.com.au/aapreleases/cision20251019ae00820) | Third party says there is an Australian developer site; not confirmed officially [S-secondary](https://jorgai.com/blog/webull-api-2026-keys-order-rules-rate-limits) | US$1 on AU site [S-official](https://www.webull.com.au/help/faq/1421); US$5 and market-only in global API docs [S-official](https://developer.webull.com/apis/docs/trade-api/stock/) |
| moomoo AU | US$0.99/trade [S-official](https://www.moomoo.com/au/pricing) | Conflict: none, 0.3%, or 0.5-2% depending on the review [S-secondary](https://invezz.com/au/reviews/moomoo-review-australia/) | greater of A$3 or 0.03% [S-official](https://www.moomoo.com/au/pricing) | Docs table lists Moomoo AU live trading of Australian stocks [S-official](https://open.moomoo.com/api/overview); no extra API charge | US$1 or US$5, reviews conflict |
| Stake | US$3 up to US$30k [S-secondary](https://www.finder.com.au/stake) | 0.55%, minimum US$2, on moving money in or out [S-secondary](https://quantroutine.com/brokers/stake/) | A$3 up to A$30k [S-secondary](https://www.finder.com.au/stake) | None found in this research | US$10 fractional [S-secondary](https://quantroutine.com/brokers/stake/) |
| Tiger AU | US$2 minimum [S-secondary](https://www.finder.com.au/share-trading/best-online-share-trading-platforms) | not found | greater of A$3 or 0.03% [S-secondary, same source set] | Open API exists, needs a funded account [S-official](https://docs-en.itigerup.com/docs/prepare); Australian entity support not confirmed | not found |
| Superhero | $0 [S-secondary](https://www.finder.com.au/share-trading/best-online-share-trading-platforms) | about 0.60% [S-secondary, same source set] | Conflict: A$2, or A$2 ETFs/A$5 shares | None found | not found |
| CMC Invest | not established | 0.60% [S-secondary](https://quantroutine.com/brokers/pearler-vs-cmc-invest/) | $0 for one buy a day up to A$1,000, otherwise greater of A$11 or 0.10% | None found | not found |
| Pearler | US$6.50 [S-secondary](https://quantroutine.com/brokers/pearler-vs-cmc-invest/) | 0.50% | A$6.50 | None found | not found |

- Webull's AUD settlement mode applies the FX charge to every buy and every sell. [S-official] — [Webull AU FAQ](https://www.webull.com.au/help/faq/2037)
- Webull's own pricing-page extract was about two years old and still shows the greater of US$1 or 0.03% per US trade, conflicting with the 2026 release. [S-official, stale] — [Webull AU pricing](https://www.webull.com.au/pricing)
- moomoo's overview marks paper trading unavailable for Australia, but its changelog adds Australian paper *competition* accounts on 21 May 2026. [S-official] — [Overview](https://open.moomoo.com/api/overview), [Changelog](https://openapi.moomoo.com/moomoo-api-doc/en/changelog/changelog.html)

### Inferences
- "None found" means the search did not surface one; it is not proof that no API exists.
- For Webull, holding a USD balance rather than AUD settlement avoids paying FX on every trade.

### Gaps
- Webull AU: official API page, application rules and whether its sandbox works for Australian accounts.
- moomoo AU: FX cost, and API access to US shares from an Australian account.
- Superhero, CMC and Tiger rows rely on conflicting comparison sites.

## What ASX constraints apply?

### Takeaway
A$100 cannot open a normal new ASX holding: the first purchase of each stock or ETF must be at least A$500 before brokerage. No same-day exemption was found.

### Cited Findings
- First purchase of any ASX share or ETF must be at least A$500; brokerage does not count towards it; top-ups can be as low as A$20. [S-official] — [Stake](https://hellostake.com/au/blog/stake-updates/minimum-parcels)
- nabtrade and Webull AU describe the same A$500 first-purchase minimum. [S-official] — [nabtrade](https://www.nabtrade.com.au/support/faqs/placing-order/minimum-amount), [Webull AU](https://www.webull.com.au/help/faq/1602)
- Some custodial platforms accept purchases under A$500. [S-secondary] — [Walnut](https://walnutinvest.com/resources/best-share-trading-platforms-for-beginners-in-australia)
- An ASIC instrument also uses A$500 as the fallback value for a minimum parcel. [S-official] — [ASIC instrument 2023/686](https://www.legislation.gov.au/F2023L01305/asmade/2023-09-27/text/original/pdf)

### Inferences
- After a complete sell-out, re-entry should again count as a new holding needing A$500. This follows from the rule's wording and was not confirmed.
- Even with A$500, A$3 each way at Stake is 1.2% per round trip; IBKR Fixed at A$6.60 each way is 2.6%. [calc]

### Gaps
- ASX Operating Rules text was not read. **No evidence for a same-day exemption was found, but its absence is not proven.**

## What changed in US day-trading rules, and what are the cash-account limits?

### Takeaway
The claim about Notice 26-10 is supported: the US$25,000 pattern day trader rule was replaced from 4 June 2026, with broker phase-in to 20 October 2027. A small cash account is instead limited by settlement: in practice each dollar can make about one round trip per day.

### Cited Findings
- Regulatory Notice 26-10 (20 April 2026): effective 4 June 2026, phase-in ends 20 October 2027. It removes the trade-count designation and the US$25,000 minimum. [S-official] — [FINRA 26-10](https://www.finra.org/rules-guidance/notices/26-10)
- US$2,000 remains the minimum equity for trading on margin. [S-official] — [FINRA investor page](https://www.finra.org/investors/insights/intraday-margin-requirements)
- The US$2,000 requirement does not apply to cash-account transactions. [S-official] — [FINRA Rule 4210 interpretations](https://www.finra.org/rules-guidance/guidance/interps-4210-202606)
- During phase-in a broker may still apply the old day-trade count and US$25,000 minimum. [S-secondary] — [Exent](https://www.exent.ai/resources/pattern-day-trader-rule-change)
- Settlement is T+1. Buying with settled cash and selling the same day is not a violation. Buying with unsettled proceeds and selling before those proceeds settle is a good-faith violation. [S-official broker page] — [Fidelity](https://www.fidelity.com/learning-center/trading-investing/trading/avoiding-cash-trading-violations)
- Fidelity restricts an account to settled cash for 90 days on a third good-faith violation in 12 months (broker-specific). — [Fidelity](https://www.fidelity.com/learning-center/trading-investing/trading/avoiding-cash-trading-violations)
- Free-riding, meaning selling before paying for the purchase, can bring a 90-day freeze under Regulation T. [S-official] — [SEC bulletin](https://www.sec.gov/investor/alerts/cashaccounts.pdf)
- IBKR applies its own free-riding surveillance and a 90-day "Cash Up Front" restriction. [S-official] — [IBKR FAQ](https://www.interactivebrokers.com/support/faq/content/1163245617)

### Inferences
- Safe bot rule: buy only with settled USD. After using all the cash and selling, wait until the next US business day.

### Gaps
- Which Australian-available brokers have switched to the new margin rules. This matters little below US$2,000.

## Is crypto a workable alternative for A$100?

### Takeaway
It is mechanically easier (AUD funding, no US settlement rule, APIs), but common entry-tier fees are still about 1.0-1.7% per round trip. The new licensing law does not commence until April 2027.

### Cited Findings
- Independent Reserve: 0.50% entry tier, with an API. [S-official] — [fees](https://www.independentreserve.com/fees), [API](https://www.independentreserve.com/features/api)
- Kraken Pro: 0.40% maker / 0.80% taker entry tier. [S-official] — [Kraken AU Pro fees](https://www.kraken.com/au/pro/fees). Older guides quoting 0.16%/0.26% conflict.
- BTC Markets: 0.85% falling to 0.10%, according to a competitor's page about 196 days old. [S-secondary] — [Independent Reserve comparison](https://www.independentreserve.com/blog/knowledge-base/btc-markets-vs-independent-reserve)
- CoinJar: 0.1% maker/taker on AUD pairs. [S-secondary] — [Finder](https://www.finder.com.au/cryptocurrency/exchanges)
- AUSTRAC's public register of virtual asset service providers went live on 30 June 2026. [S-official] — [AUSTRAC](https://www.austrac.gov.au/news-and-media/article/virtual-asset-service-provider-register-goes-public)
- The Corporations Amendment (Digital Assets Framework) Act 2026 passed on 1 April 2026, received assent on 8 April 2026 and commences on 9 April 2027. [S-official] — [ASIC roadmap](https://www.asic.gov.au/about-asic/news-centre/news-items/asics-roadmap-for-digital-assets-law-reform-implementation)
- ASIC's no-action position was extended to 30 September 2026 for firms applying for licences. [S-official] — [ASIC](https://asic.gov.au/about-asic/news-centre/news-items/asic-extends-no-action-position-for-digital-asset-businesses-to-30-september-2026)

### Inferences
- Round trips: Independent Reserve 1.0%; Kraken Pro taker 1.6%, maker 0.8%; BTC Markets 1.7%; CoinJar 0.2%, before spread and withdrawal costs. [calc]
- Check both the AUSTRAC register and the exchange's Australian financial services licence. AUSTRAC registration is an anti-money-laundering registration, not a quality or solvency endorsement.

### Gaps
- Individual exchanges were not checked against the AUSTRAC register.
- Current licence or no-action status after 30 September 2026 for each exchange.
- API minimum order sizes, and CoinJar API access.
- A Finance Magnates headline cites a 27 November 2026 ASIC date whose meaning was not established.

## What are US market hours in Sydney time?

### Takeaway
The regular session falls overnight in Sydney all year. As of late December 2026 it is 1:30am-8:00am, Tuesday to Saturday mornings.

### Cited Findings
- US clocks went back on 1 November 2026; Sydney is now 16 hours ahead of New York. [S-secondary] — [investingLive](https://investinglive.com/news/us-clocks-fall-back-wall-street-opens-an-hour-later-for-traders-in-asia-and-europe/)
- An overnight exchange session, 9pm-4am ET, began on 6 December 2026; it takes limit orders only. [S-secondary] — [StockAnalysis](https://stockanalysis.com/news/nasdaq-nyse-arca-start-23-hour-trading/)

### Inferences
Regular session 9:30am-4:00pm ET, computed with the IANA time-zone database [calc]:

| Period | Sydney open | Sydney close |
|---|---|---|
| 1 Nov 2026 - 13 Mar 2027 | 1:30am AEDT | 8:00am AEDT |
| 14 Mar - 3 Apr 2027 | 12:30am AEDT | 7:00am AEDT |
| 4 Apr - 2 Oct 2027 | 11:30pm AEST | 6:00am AEST next day |
| 3 Oct - 6 Nov 2027 | 12:30am AEDT | 7:00am AEDT |
| from 7 Nov 2027 | 1:30am AEDT | 8:00am AEDT |

- The new overnight session is 1pm-8pm AEDT at present. It is convenient, but expect thinner trading and wider spreads (general reasoning, not sourced).

### Gaps
- Which Australian brokers give access to the overnight session.

## What does one round trip cost on A$100?

### Takeaway
About 1% at Webull, 1.2-2.3% at IBKR and 15% at Stake for deposit-buy-sell-withdraw, before spread, slippage and tax. The strategy must beat that on every trade just to break even.

### Cited Findings
- AUD/USD 0.6519 at 4pm on 24 December 2026, so A$100 = US$65.19. [S-official] — [RBA](https://www.rba.gov.au/exchange-rates-overview.html)
- Fees come from the broker sections above.

### Inferences
Assumptions [calc]: whole balance used; flat share price; FX both ways; 10% GST added to IBKR commissions; tiny regulatory and exchange pass-through fees, spread and slippage excluded.

| Broker | Trade fees, both sides | FX, both ways | Total US$ | Total A$ | **% of account** | Each further round trip if funds stay in USD |
|---|---|---|---|---|---|---|
| Webull AU (0.50% FX) | 0 | 0.65 | 0.65 | 1.00 | **1.0%** | about 0% plus spread |
| IBKR Tiered, auto FX | 0.77 | 0.04 | 0.81 | 1.24 | **1.2%** | 1.2% |
| IBKR Fixed, auto FX | 1.43 | 0.04 | 1.47 | 2.26 | **2.3%** | 2.2% |
| IBKR Tiered, manual FX | 0.77 | 4.40 | 5.17 | 7.93 | **7.9%** | 1.2% |
| moomoo AU (FX 0-0.3%) | 1.98 | 0-0.39 | 1.98-2.37 | 3.04-3.64 | **3.0-3.6%** | 3.0% |
| Stake | 6.00 | 4.00 | 10.00 | 15.34 | **15.3%** | 9.2% |
| Pearler | 13.00 | 0.65 | 13.65 | 20.94 | **20.9%** | 19.9% |

- IBKR Fixed assumes the 1%-of-trade-value cap overrides the US$1 minimum (US$0.65 per side before GST). If the minimum prevails, the total is about US$2.24, or 3.4%. Under Tiered, US$0.35 is already below 1%.
- Twenty round trips in a month at IBKR Tiered cost about 24% of the starting account; at Stake, more than the whole account.
- Practical order for a beginner: (1) Alpaca paper, if sign-up accepts Australia; (2) IBKR for a small live test with manual approval, or Webull AU if low cost matters more than an API; (3) avoid flat-fee brokers for frequent trades. Low cost does not imply that a strategy is profitable.

### Gaps
- Live fee pages were not opened. Highest-priority checks: IBKR US commission cap, GST and FX; Webull AU US pricing and FX; Alpaca country eligibility.
