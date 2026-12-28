# Australian tax, legal and consumer-protection rules for a self-built AI trading assistant (very small account)

As of 28 December 2026. General information, not tax, legal or financial advice.

**VERIFICATION STATUS - READ FIRST.** No source page was opened. The session's network blocked direct access to asic.gov.au and ato.gov.au; other sites were not attempted after that. Therefore:
- **Every cited finding below is SNIPPET-ONLY** (seen in search results or the search tool's summary of them). None is "verified by reading the source".
- **[S-gov]** = result from a regulator, government or ASX page. **[S-other]** = result from a law firm, accountant, broker or trade press.
- **[UNSOURCED]** = background knowledge with no source found. These sit in Gaps or are labelled inline; do not present them as findings.
- Open the linked page before relying on any figure, date or threshold.

## 1. Quick checklist: personal use versus offering the tool to others

### Takeaway
Using your own tool on your own money is mainly a tax, record-keeping, employer-policy and scam-avoidance matter. Letting other people receive its recommendations is where Australian financial services (AFS) licensing can be triggered.

### Cited Findings
**A. Personal use only**

| Check | Rule | Section |
|---|---|---|
| Tax status | Assume "investor" unless activity genuinely amounts to a business | 2 |
| Every sale and every crypto swap | A tax event to record | 2, 3 |
| Loss-harvesting then rebuying | Can be struck down as a wash sale | 2 |
| From 1 July 2027 | 50% CGT discount replaced by indexation plus 30% minimum tax | 2 |
| US shares | W-8BEN; declare gross dividends in AUD | 3 |
| Leverage | Avoid CFDs: 68% of retail clients lost money in FY24 | 5 |
| Employer | Read the securities-trading policy before any trade | 6 |
| Platforms | Check ASIC registers, investor alert list, AUSTRAC register | 7 |

**B. If anyone else ever gets access**

| Situation | Likely consequence | Section |
|---|---|---|
| Sharing purely factual information | No AFS licence needed for factual information | 4 |
| Tool recommends products or trades to others | Financial product advice; licence or authorisation needed if carrying on a business | 4 |
| Tool takes in the person's goals, finances or needs | Personal advice; heavier duties | 4 |
| Paid group, signals or copy trading | Direct ASIC enforcement focus | 4 |
| Performance claims | Misleading-conduct law applies even without needing a licence | 4 |

### Inferences
- An individual whose tool advises only that individual is not providing advice to another person, so the licensing regime should not be engaged. This follows from how the rules are framed (providing services to clients); no ASIC statement was found saying it expressly for self-built AI tools.
- A disclaimer such as "not financial advice" should not be relied on: the tests turn on what is communicated and what a reasonable person would expect.

### Gaps
- No ASIC guidance was found that addresses a person building a private AI trading assistant.

## 2. ATO: trader versus investor, CGT discount, wash sales and the 2026 law change

### Takeaway
A beginner with a very small account will most likely be an investor: gains are capital gains, and losses offset only capital gains. The CGT discount law did change in 2026, with effect from 1 July 2027.

### Cited Findings
**Trader or investor**
- An investor buys to earn dividends and capital growth without carrying on business activities. Whether someone is a share trader is decided by the same test as whether they are carrying on a business. [S-gov] - [ATO, Share investing versus share trading](https://www.ato.gov.au/individuals-and-families/investments-and-assets/capital-gains-tax/shares-and-similar-investments/share-investing-versus-share-trading)
- Investor losses are capital losses. They offset capital gains only, not salary or other income, and carry forward. [S-gov] - [ATO, When you can claim losses on shares and units](https://www.ato.gov.au/individuals-and-families/investments-and-assets/capital-gains-tax/shares-and-similar-investments/when-you-can-claim-losses-on-shares-and-units)
- Trader losses are revenue losses and can generally offset other income, but the non-commercial loss rules may defer them. [S-gov] - [ATO, same page](https://www.ato.gov.au/individuals-and-families/investments-and-assets/capital-gains-tax/shares-and-similar-investments/when-you-can-claim-losses-on-shares-and-units)
- Existing capital losses cannot be converted to revenue losses by changing from investor to trader. The ATO may ask for evidence that activities changed. [S-gov] - [ATO, Share investing versus share trading](https://www.ato.gov.au/individuals-and-families/investments-and-assets/capital-gains-tax/shares-and-similar-investments/share-investing-versus-share-trading)
- Taxpayer Alert TA 2009/12 targets investors who relabel themselves as traders to deduct losses. [S-gov] - [ATO TA 2009/12](https://www.ato.gov.au/law/view/document?docid=TPA%2FTA200912%2FNAT%2FATO%2F00001)

**Non-commercial loss hurdles for a genuine trader**
- Adjusted income must be under $250,000, and the business must pass at least one of four tests: assessable business income of at least $20,000; tax profit in 3 of the past 5 years; real property of at least $500,000; or other assets of at least $100,000 used in the business. [S-gov] - [ATO, Four tests](https://www.ato.gov.au/businesses-and-organisations/income-deductions-and-concessions/losses/non-commercial-losses/offset-or-defer-the-loss-individuals-or-sole-traders/four-tests); [ATO, Offset or defer](https://www.ato.gov.au/businesses-and-organisations/income-deductions-and-concessions/losses/non-commercial-losses/offset-or-defer-the-loss-individuals-or-sole-traders)

**Current CGT discount**
- Australian resident individuals who own an asset for 12 months or more get a 50% discount on the capital gain. [S-gov] - [ATO, How to calculate your CGT](https://www.ato.gov.au/individuals-and-families/investments-and-assets/capital-gains-tax/calculating-your-cgt/how-to-calculate-your-cgt)
- Shares bought and sold within 12 months do not get the discount. [S-gov] - [ATO, Personal investors guide to CGT 2025](https://www.ato.gov.au/api/public/content/0-f2a26edc-3042-4075-8780-35ef78f05f71)

**2026 law change (enacted)**
- The Treasury Laws Amendment (Tax Reform No. 1) Act 2026 is law. From 1 July 2027 the 50% discount for individuals, trusts and partnerships is replaced by cost base indexation and a 30% minimum tax on capital gains. [S-gov] - [ATO, Capital gains tax reform](https://www.ato.gov.au/individuals-and-families/investments-and-assets/capital-gains-tax/capital-gains-tax-reform); [ATO, new legislation page](https://www.ato.gov.au/about-ato/new-legislation/in-detail/individuals/tax-reform-boosting-home-ownership-reforming-negative-gearing-and-capital-gains-tax)
- It passed the Senate on 25 June 2026 and reportedly received Royal Assent on 26 June 2026. [S-other] - [Baker McKenzie](https://www.bakermckenzie.com/en/insights/australia-major-changes-to-cgt-and-negative-gearing); [KPMG](https://kpmg.com/us/en/taxnewsflash/news/2026/06/australia-capital-gains-tax-reform.html)
- Gains accrued before 1 July 2027 on assets already held keep the 50% discount. [S-gov] - [Treasury ministers' release, 28 May 2026](https://ministers.treasury.gov.au/ministers/jim-chalmers-2022/media-releases/government-introduces-first-tranche-tax-reform). For shares, the 1 July 2027 value can be set by quoted price or an ATO apportionment formula. [S-gov] - [ATO](https://www.ato.gov.au/individuals-and-families/investments-and-assets/capital-gains-tax/capital-gains-tax-reform)
- The minimum tax bites only to the extent the gain is not already taxed at 30% or more, and income-support recipients are to be exempt under a list prescribed by the Minister. [S-gov / S-other] - [Budget Paper No. 1](https://budget.gov.au/content/bp1/download/bp1_bs-4.pdf); [PwC](https://www.pwc.com.au/tax/tax-alerts/cgt-and-housing-tax-reform.html)
- Further amendments are planned. [S-other] - [KPMG, July 2026](https://kpmg.com/us/en/taxnewsflash/news/2026/07/australia-cgt-amendments-fuel-excise-reduction.html)

**Wash sales**
- TR 2008/1 is the ATO's binding ruling on when anti-avoidance law (Part IVA) applies to wash sales. The outcome depends on all the circumstances, and the tax benefit can be cancelled. [S-gov] - [TR 2008/1](https://www.ato.gov.au/law/view/document?docid=TXR/TR20081/NAT/ATO/00001)
- The ATO names shares and crypto as typical wash-sale assets, uses share-registry and crypto-exchange data to detect them, and rejects the loss. [S-gov] - [ATO, Wash sales](https://www.ato.gov.au/media-centre/wash-sales-the-ato-is-cleaning-up-dirty-laundry)

### Inferences
- With about $100 of capital, business income could still technically reach $20,000 through turnover, but the lack of scale would make trader status hard to support. Do not plan around deducting losses from salary.
- Day trades never reach 12 months, so an investor who day trades gets no discount now. Profit is taxed at the marginal rate.
- An automated strategy that sells at a loss near 30 June and immediately rebuys could look like a wash sale. Log the non-tax reason for each trade.
- A trader's profits are ordinary income, so the CGT discount would not generally apply.

### Gaps
- Australia has no fixed-day safe harbour (unlike the US 30-day rule) [UNSOURCED]; check in TR 2008/1.
- The ATO's list of business factors (repetition, volume, plan, records, capital) was not seen in the results [UNSOURCED]. Read the ATO page.
- Unclear whether the 30% minimum tax reaches gains on assets held under 12 months. This matters to small short-term traders on a low marginal rate; confirm with the ATO or a tax agent.
- No source confirmed crypto by name under the reform, although the ATO treats it as a CGT asset (section 3).
- Day counting: ATO class rulings exclude both the acquisition and disposal dates, but no general statement was seen.

## 3. ATO: crypto, foreign income, W-8BEN, FX and records

### Takeaway
Every crypto disposal, including a swap, is a CGT event, and US dividends are declared gross in Australian dollars. Automated record-keeping from the first trade matters more than anything else here.

### Cited Findings
**Crypto**
- Disposing of, exchanging or swapping crypto held as an investment is a CGT event. The personal-use exemption does not apply to investment holdings, and each crypto asset is a separate CGT asset. [S-gov] - [ATO, Crypto asset investments](https://www.ato.gov.au/api/public/content/0-c61607c3-22a0-480f-878f-70292b745da3)
- Keep receipts, dates, AUD value at the time, and wallet records. The ATO suggests exporting transaction history at least every 3 months. [S-gov] - [ATO, Keeping crypto records](https://www.ato.gov.au/individuals-and-families/investments-and-assets/crypto-asset-investments/keeping-crypto-records)

**Retention**
- Keep crypto records 5 years from the latest of: when prepared or obtained, when the transaction completes, or the year of the CGT event. [S-gov] - [ATO, Keeping crypto records](https://www.ato.gov.au/individuals-and-families/investments-and-assets/crypto-asset-investments/keeping-crypto-records)

**US shares**
- An individual's W-8BEN generally lasts until 31 December of the third year after signing, unless circumstances change. [S-gov, IRS] - [IRS instructions](https://irs.gov/instructions/iw8ben)
- Brokers state US dividend withholding is 15% with a valid form versus 30% without; one lists 0% on sale proceeds with a valid form and 30% without. [S-other] - [CommSec](https://www.commsec.com.au/campaigns_native/w8.html); [Stake](https://hellostake.com/au/support/documents-and-statements/taxes-and-forms/26011219005337)
- Declare the gross dividend. ATO example: $850 received plus $150 withheld means $1,000 declared. [S-gov] - [ATO, Guide to foreign income tax offset rules 2026](https://www.ato.gov.au/api/public/content/0-54c8ecca-9ca0-43c3-9de6-100ac2156e26)
- If total foreign tax is $1,000 or less, claim the amount paid without working out the offset limit. Convert all amounts to AUD. [S-gov] - [ATO, myTax 2026 FITO](https://www.ato.gov.au/individuals-and-families/your-tax-return/instructions-to-complete-your-tax-return/mytax-instructions/2026/tax-offsets/foreign-income-tax-offset)

**FX**
- FX gains tied to buying or selling capital assets are generally outside the forex rules when payment is due within 12 months. [S-gov] - [ATO, Common forex transactions](https://www.ato.gov.au/businesses-and-organisations/corporate-tax-measures-and-assurance/foreign-exchange-gains-and-losses/common-forex-transactions)
- A written election lets holders of qualifying foreign-currency accounts ignore certain FX gains and losses while balances stay at or under A$250,000. Keep it with tax records; do not send it to the ATO. [S-gov] - [ATO, Forex elections](https://www.ato.gov.au/businesses-and-organisations/corporate-tax-measures-and-assurance/foreign-exchange-gains-and-losses/in-detail/forex-elections)

### Inferences
- Suggested log fields for the tool: timestamp, asset, venue, side, quantity, price, fees, currency, AUD rate and source, AUD proceeds and cost base, order ID, and reason for trade. Export quarterly.
- FX movement between buying and selling a US share still affects the AUD capital gain, because cost and proceeds are both converted.
- High-frequency crypto-to-crypto trading on $100 creates a tax record burden out of proportion to any profit.

### Gaps
- Whether a broker's USD cash wallet is a "qualifying forex account" was not confirmed.
- No result covered crypto held as trading stock by someone in business, or which exchange rate the ATO accepts.
- The 15% and 0% US figures come from brokers, not the treaty or the IRS.

## 4. ASIC: financial advice, licensing, robo-advice and finfluencer rules

### Takeaway
Purely factual information needs no licence. Recommendations to others in the course of a financial services business do, whether a human or an algorithm produces them, and ASIC is actively targeting unlicensed signals, courses and copy-trading communities.

### Cited Findings
**Factual, general or personal**
- Factual information is objectively ascertainable. It can become advice if framed to favour one product over another. [S-gov] - [RG 36](https://download.asic.gov.au/media/wdnk4aja/rg36-published-8-june-2016-20220328.pdf)
- Advice is personal if the provider considered one or more of the client's objectives, financial situation or needs, or a reasonable person might expect them to have. All other financial product advice is general. [S-gov] - [ASIC, limited AFS licensees](https://www.asic.gov.au/for-finance-professionals/afs-licensees/limited-afs-licensees/what-can-limited-afs-licensees-do)
- General advice to retail clients requires a warning. Personal advice carries best-interests and appropriateness duties. [S-gov] - [RG 244](https://download.asic.gov.au/media/tkqi11il/rg244-published-13-december-2012-20211208.pdf); [ASIC, advice obligations](https://www.asic.gov.au/regulatory-resources/financial-services/financial-advice/running-a-financial-advice-business/obligations-when-giving-financial-advice)

**Licensing**
- Anyone carrying on a business of providing financial services must hold an AFS licence, be an authorised representative of a licensee, or be exempt. [S-gov] - [ASIC, Discussing financial products and services online (INFO 269)](https://www.asic.gov.au/regulatory-resources/financial-services/giving-financial-product-advice/discussing-financial-products-and-services-online)
- Unlicensed conduct carries up to 5 years' imprisonment for an individual, and fines into the millions of dollars for a corporation. [S-gov] - [ASIC finfluencer item](https://www.asic.gov.au/about-asic/news-centre/news-items/asic-cracks-down-on-unlawful-finfluencers-in-global-push-against-misconduct)

**Digital advice (RG 255)**
- Digital advice is automated advice produced by algorithms without direct human adviser involvement. General or personal advice given digitally requires a licence; factual information does not. The licensee also needs a responsible manager meeting adviser training and competence standards. [S-gov] - [RG 255](https://download.asic.gov.au/media/vbnlotqw/rg255-published-30-august-2016-20220328.pdf)
- Digital-advice licensees must keep records of algorithm changes for 7 years. [S-gov] - [REP 490](https://download.asic.gov.au/media/3994542/rep490-published-30-august-2016.pdf)

**Signals, groups and copy trading**
- ASIC has flagged unlicensed finfluencers who invite people into closed communities to copy their trades. In 2026 it issued warning notices to four finfluencers and began reviewing licensees' supervision of 15 others. [S-gov] - [ASIC finfluencer item](https://www.asic.gov.au/about-asic/news-centre/news-items/asic-cracks-down-on-unlawful-finfluencers-in-global-push-against-misconduct); [26-081MR](https://www.asic.gov.au/about-asic/news-centre/find-a-media-release/2026-releases/26-081mr-asic-continues-finfluencer-crackdown-alongside-global-regulators)
- In the Scholz case the Federal Court found that share-trading courses and seminars containing recommendations were unlicensed advice. He was later barred from running paid groups exchanging share-trade messages without a licence. [S-gov] - [22-371MR](https://www.asic.gov.au/about-asic/news-centre/find-a-media-release/2022-releases/22-371mr-federal-court-makes-findings-against-social-media-finfluencer-tyson-scholz)
- Misleading or deceptive conduct rules apply whether or not a licence is needed. [S-gov] - [INFO 269](https://www.asic.gov.au/regulatory-resources/financial-services/giving-financial-product-advice/discussing-financial-products-and-services-online)

**2026 ASIC statements on AI and trading**
- ASIC says scammers claim their bots use AI to generate passive income and unachievable returns, and it is "very unlikely that these trading bots exist". [S-gov] - [26-063MR](https://asic.gov.au/about-asic/news-centre/find-a-media-release/2026-releases/26-063mr-asic-ramps-up-action-to-protect-consumers-from-ai-powered-online-investment-scams/)
- Amended market integrity rules on testing, monitoring and governing trading algorithms take effect in 2028 and are directed at firms. [S-gov] - [26-226MR](https://asic.gov.au/about-asic/news-centre/find-a-media-release/2026-releases/26-226mr-asic-strengthens-ai-trading-safeguards-and-streamlines-market-integrity-rules)
- Consumer harm from poorly implemented AI and automated systems is reported as a 2027 ASIC enforcement priority. [S-other] - [Finance Magnates](https://www.financemagnates.com/forex/bots-dont-get-a-pass-asic-adds-ai-failures-to-2027-enforcement-list/)
- ASIC's Moneysmart says general-purpose AI tools can give inaccurate or inappropriate suggestions and should be checked against trusted independent sources. [S-gov] - [ASIC news item](https://www.asic.gov.au/about-asic/news-centre/news-items/moneysmart-publishes-tips-on-using-ai-for-financial-issues)

**Crypto platforms**
- The Corporations Amendment (Digital Assets Framework) Act 2026 received assent on 8 April 2026 and brings digital asset platforms into the AFS licence framework from 9 April 2027. [S-gov] - [ASIC roadmap](https://www.asic.gov.au/about-asic/news-centre/news-items/asics-roadmap-for-digital-assets-law-reform-implementation); [Act](https://www.legislation.gov.au/C2026A00038/asmade). Some trackers give 8 April 2027 instead, e.g. [Digital Policy Alert](https://digitalpolicyalert.org/event/44678-corporations-amendment-digital-assets-framework-act-enters-into-force).
- ASIC's no-action position for digital asset businesses ended 30 September 2026. [S-gov] - [ASIC final call](https://www.asic.gov.au/about-asic/news-centre/news-items/final-call-for-firms-to-act-before-asic-s-digital-asset-licensing-deadline)

### Inferences
- A dashboard that profiles a user's goals and then suggests trades is close to the definition of personal advice, the most heavily regulated category, if offered to someone else.
- Safer design: keep it single-user, with no public signal feed, shared login, paid group or trading on someone else's account. Placing trades for others raises dealing and other licensing issues beyond advice.
- Get advice from a financial services lawyer before any sharing, including free sharing or publishing results.

### Gaps
- Whether free, one-off sharing with a friend counts as "carrying on a business" was not found. Do not assume it is exempt.
- Whether releasing source code (not signals) is advice was not found.
- RG 36 and RG 255 texts seen are 2016 editions with later file dates; confirm they are current.

## 5. ASIC CFD rules and retail loss rates

### Takeaway
Leverage limits remain in force until 23 May 2027 and ASIC has proposed extending them to 2037. Even with those limits, 68% of retail CFD clients lost money in FY24.

### Cited Findings
**Retail leverage limits** [S-gov] - [20-254MR](https://www.asic.gov.au/about-asic/news-centre/find-a-media-release/2020-releases/20-254mr-asic-product-intervention-order-strengthens-cfd-protections)

| Underlying asset | Maximum leverage |
|---|---|
| Major currency pairs | 30:1 |
| Minor currency pairs, gold, major indices | 20:1 |
| Other commodities, minor indices | 10:1 |
| Shares and other assets | 5:1 |
| Crypto-assets | 2:1 |

- Issuers must also close out positions at 50% of initial margin, limit losses to funds in the CFD account, and not offer certain inducements. [S-gov] - [2020 instrument](https://download.asic.gov.au/media/5828629/asic-corporations-product-intervention-order-contracts-for-difference-instrument-2020-986.pdf); [CS 64](https://asic.gov.au/regulatory-resources/find-a-document/consultations/cs-64-protecting-retail-investors-proposed-extension-and-amendments-to-the-cfd-product-intervention-order)
- **Extension status:** the order expires 23 May 2027 unless remade. CS 64 (12 October 2026) proposes extension to 2037, subject to Ministerial approval; comments closed 9 November 2026. [S-gov] - [26-239MR](https://asic.gov.au/about-asic/news-centre/find-a-media-release/2026-releases/26-239mr-asic-moves-to-extend-and-strengthen-cfd-consumer-protections); [CS 64](https://asic.gov.au/regulatory-resources/find-a-document/consultations/cs-64-protecting-retail-investors-proposed-extension-and-amendments-to-the-cfd-product-intervention-order)
- **FY24 results:** 133,674 retail clients (68.42%) made a net loss totalling more than $458 million, including $73 million in fees. 57,183 (29.27%) made a net profit. For options CFDs, 85% lost. [S-gov] - [REP 828, January 2026](https://download.asic.gov.au/media/tq0he35c/rep828-published-20-january-2026.pdf)
- 5% of retail clients would have made a profit but lost because of fees. [S-gov] - [REP 828](https://download.asic.gov.au/media/tq0he35c/rep828-published-20-january-2026.pdf)
- ASIC's review secured nearly $40 million in refunds to investors. [S-gov] - [26-004MR](https://www.asic.gov.au/about-asic/news-centre/find-a-media-release/2026-releases/26-004mr-asic-secures-nearly-40-million-in-refunds-to-investors-and-drives-change-after-cfd-sector-falls-short/)

### Inferences
- Average net loss per losing client was about $3,400 ($458 million / 133,674; own arithmetic).
- At 30:1, a move of about 3.3% against a fully leveraged position equals the whole margin, and close-out at 50% comes at roughly half that move.
- An offer of far higher leverage to an Australian retail client suggests an offshore or unlicensed provider, or reclassification as a wholesale client who loses these protections.

### Gaps
- No final decision on the 2037 extension was found as of 28 December 2026.
- These are CFD figures. They do not measure loss rates for unleveraged share or crypto day trading.

## 6. Insider trading and employer securities-trading policies

### Takeaway
Insider trading applies to everyone, at any trade size. Employees of ASX-listed companies usually also face a company policy that may be stricter than the law.

### Cited Findings
- Maximum penalty for an individual is 15 years' imprisonment. Moneysmart also lists fines of up to $1.565 million or three times the profit gained or loss avoided, whichever is greater. [S-gov] - [Moneysmart, Insider trading](https://moneysmart.gov.au/investment-warnings/insider-trading)
- A former investment manager was sentenced to 6 years for insider trading and procuring others to trade. [S-gov] - [26-007MR](https://www.asic.gov.au/about-asic/news-centre/find-a-media-release/2026-releases/26-007mr-fund-manager-sentenced-to-6-years-jail-in-3-million-platinum-asset-management-insider-trading-case)
- ASX Guidance Note 27 (August 2019) expects listed entities' closed periods to cover the run from around the close of books at half and full year until a reasonable time after results. It recommends restrictions on derivatives, short-term trading and short selling, and encourages ad hoc trading bans. [S-gov/ASX] - [ASX GN 27](https://asxonline.com/static/companies/files/listings/guidance/gn27_trading_policies.pdf)

### Inferences
Questions for an employee to check before trading:
1. Does the policy cover all staff or only key management and designated staff?
2. When are the closed periods, and is pre-clearance needed?
3. Is there a minimum holding period or a ban on short-term trading, shorting or derivatives?
4. Does it cover other companies (customers, suppliers, takeover targets, competitors) and related people's accounts?
5. Do automated orders breach it if they execute in a closed period?
6. Must brokerage accounts be disclosed?

- Practical control: hard-block the employer's ticker, and any company known through work, in the tool. Never feed confidential work information into it.

### Gaps
- Policies vary by employer; only the actual document settles these questions.
- The fine figure depends on the penalty unit at the time of the offence and may be out of date. The text of s 1043A was not read.

## 7. Scam patterns, figures and how to verify a provider

### Takeaway
Investment scams made up $837.7 million of about $2.18 billion in reported 2025 scam losses. A promise of steady returns from an AI bot is itself a warning sign.

### Cited Findings
**Figures**
- Australians reported about $2.18 billion in scam losses in 2025, up 7.8% on 2024, from 481,523 reports. Investment scams accounted for $837.7 million (combined data), against $945.0 million in 2024. [S-gov] - [Targeting Scams Report 2025](https://www.nasc.gov.au/system/files/targeting-scams-report-2025.pdf); [ACCC release](https://www.accc.gov.au/media-release/continued-action-critical-to-combat-fraud-as-annual-scam-losses-exceed-2-billion)
- In Q1 2026 investment scams had the highest losses reported to Scamwatch alone, $45.5 million. Do not compare this with the combined-data figure. [S-gov] - [NASC](https://www.nasc.gov.au/news/thousands-of-scam-websites-taken-down-as-online-scams-continue-to-cost-australians)
- ASIC removed nearly 12,000 scam websites in 2025. [S-gov per search summary] - [26-063MR](https://asic.gov.au/about-asic/news-centre/find-a-media-release/2026-releases/26-063mr-asic-ramps-up-action-to-protect-consumers-from-ai-powered-online-investment-scams/)

**Warning signs**
- AI bots promising passive income or unachievable returns; fake news pages with AI-generated celebrity endorsements. [S-gov] - [26-063MR](https://asic.gov.au/about-asic/news-centre/find-a-media-release/2026-releases/26-063mr-asic-ramps-up-action-to-protect-consumers-from-ai-powered-online-investment-scams/)
- No AFS licence or a claim not to need one, pressure to decide fast, name-dropping such as NASDAQ or Bloomberg, or an online stranger raising investing. [S-gov] - [Moneysmart](https://moneysmart.gov.au/check-and-report-scams/check-before-you-invest); [Scamwatch](https://www.scamwatch.gov.au/types-of-scams/investment-scams)
- Offers through WhatsApp or Telegram; recently registered domains; unusually positive reviews. [S-gov] - [Moneysmart, scam websites](https://moneysmart.gov.au/online-safety/how-to-spot-an-investment-scam-website)
- Claims that a signal service, copy-trading service or AI tool can accurately predict currency movements. [S-gov] - [Moneysmart, Forex trading](https://moneysmart.gov.au/investment-warnings/forex-trading)

**Verification steps**
1. Search ASIC's Professional Registers. Match the licence holder's name and number to the business. A registered company is not necessarily licensed, and scammers copy real licence numbers. [S-gov] - [Moneysmart, Check before you invest](https://moneysmart.gov.au/check-and-report-scams/check-before-you-invest)
2. Search the Moneysmart investor alert list, which has listed AI trading sites as unlicensed. [S-gov] - [Investor alert list](https://moneysmart.gov.au/check-and-report-scams/investor-alert-list)
3. For crypto, search AUSTRAC's public register of virtual asset service providers and check for conditions. Providing these services unregistered is illegal; registration lasts 3 years. [S-gov] - [AUSTRAC register announcement](https://www.austrac.gov.au/news-and-media/article/virtual-asset-service-provider-register-goes-public); [AUSTRAC overview](https://www.austrac.gov.au/industry-and-business/your-industry/virtual-asset-service-providers/virtual-asset-service-providers-overview)

### Inferences
- AUSTRAC registration is an anti-money-laundering control. It does not mean the platform is safe, solvent or AFS licensed.
- Not being on the alert list does not prove a provider is legitimate.
- Contact the firm using details typed in independently, not those in an advertisement or message.
- Give a self-built tool API keys with withdrawals disabled, never share keys or remote access, and review third-party bot code before running it. (General security practice, not from a cited source.)

### Gaps
- No separate figure was found for losses specifically to AI trading-bot scams.

## 8. Free, neutral help in Australia

### Takeaway
Moneysmart is the neutral starting point. Separate free services cover debt, scams and disputes; none will pick trades.

### Cited Findings
- **Moneysmart** (run by ASIC): investing basics, warnings and checks. [S-gov] - [Moneysmart](https://moneysmart.gov.au/check-and-report-scams/check-before-you-invest)
- **National Debt Helpline**, 1800 007 007: free, confidential, independent financial counselling, weekdays 9:30am-4:30pm. [S-gov] - [Moneysmart, Financial hardship](https://moneysmart.gov.au/managing-debt/financial-hardship); [NDH](https://ndh.org.au/financial-counselling/)
- **IDCARE**, 1800 595 160: free help if identity details are exposed. [S-gov] - [Moneysmart, If you've been scammed](https://moneysmart.gov.au/check-and-report-scams/what-to-do-if-youve-been-scammed)
- **AFCA**: disputes with a financial firm, after first complaining to the firm. [S-gov] - [AFCA](https://www.afca.org.au/scams-things-to-look-out-for-and-how-to-protect-your-information)
- **If scammed:** contact the bank immediately, stop paying, report to Scamwatch, and report losses to police via ReportCyber. [S-gov] - [Scamwatch](https://www.scamwatch.gov.au/stop-check-protect/what-to-do-if-youve-been-scammed)

### Inferences
- A registered tax agent is the right person for trader-status or reform questions. The cost may exceed a $100 account, so start with the ATO's own guidance.
- AFCA generally helps only where the firm is a member, which is another reason to use licensed providers. (Membership point not confirmed in results.)

### Gaps
- One Scamwatch page said online reporting was temporarily closed with an interim email option; check current status.
- ATO Tax Help eligibility and gambling support services (relevant if trading becomes compulsive) were not researched.
