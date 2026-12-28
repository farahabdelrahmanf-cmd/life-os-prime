# Day trading with 100 dollars Australia

28 December 2026. General research, not licensed financial advice.

**How far to trust this.** Most cited figures were read in search extracts, because the research session could not open the source pages. Check a broker's live fee page before depositing. Results marked "our test" were calculated here from Yahoo prices. Full citations and conflicts are in the four research notes linked at the end.

## Answer

Do not day trade the real $100 yet. Run the strategy on paper with a $100 balance, and let written rules decide whether it earns real money. At this size the return is the education and the system, not the profit.

1. Most people lose. In Brazil, 97% of people who day traded for more than 300 days lost money. In Taiwan, fewer than 1% were reliably profitable after fees. In Australia, 68% of retail CFD clients lost money in FY24.
2. Costs scale badly. One full A$100 US trade, including currency conversion both ways, costs about 1.0% at Webull AU, 1.2-2.3% at Interactive Brokers and 15% at Stake.
3. The headline strategy in the installed skill has no visible edge in our test.
4. Deposits matter more than returns. $100 growing at an exceptional 20% a year is $249 after five years. Adding $100 a month at 7% makes it about $7,260, of which $6,100 is money paid in.

## Our test: opening-range breakout

The rule: buy the first 5-minute close above the first 15 minutes' high, stop at the middle of that range, and be out by 3:55pm New York time. We ran it on 25 heavily traded US stocks and funds from 2 October to 24 December 2026, which gave 798 trades. "R" is the amount risked per trade.

| Round-trip cost | 1R target, average per trade | 2R target, average per trade |
|---|---|---|
| None | -0.020R | +0.025R |
| 0.05% | -0.106R | -0.060R |
| 0.10% | -0.192R | -0.146R |
| 1.20% (IBKR Tiered on A$100) | -2.081R | -2.036R |

With no costs it is a coin flip. With small costs it loses. Limits: this is one three-month period, the stocks were chosen by hand, stops are assumed to fill exactly, and trades on the same day are related. It agrees with several larger replications that found costs remove the edge. Script: `tests/orb_check.py`.

## Which strategies have evidence

| Strategy | Evidence after costs | Use here |
|---|---|---|
| Opening-range breakout | Mostly zero or negative | Paper only, as a training exercise |
| Intraday momentum | Flat or negative since about 2013 in several replications | Paper only |
| Short-term dip buying | Survives only in large, careful institutional portfolios | Skip |
| Monthly trend or momentum on ETFs | Smaller falls, but has trailed the index since publication | Paper test |
| Broad index fund with regular deposits | Australian shares returned 9.0% a year over the 30 years to June 2026, with a fall of about 48% on the way | The benchmark, and the default for real money |

## Practical limits from Australia

- **Hours.** The US market is open 1:30am to 8:00am Sydney time until mid-March 2027. From April to early October it is 11:30pm to 6:00am.
- **ASX.** The first purchase of any share or ETF must be at least A$500 on standard brokers.
- **Settlement.** In a US cash account, each dollar can make about one round trip a day.
- **Alpaca.** It suits paper trading. For real money, the US$35 withdrawal wire is about half of A$100. Its documents conflict on whether non-US residents are covered, so check at sign-up.
- **Interactive Brokers.** No minimum deposit and an official AI connector where the user approves each order. Its API rejects fractional shares, and paper trading needs an approved live account.
- **Bracket orders.** The installed skill buys whole shares only, so most large US stocks are out of reach at $100.
- **Leverage.** CFDs, options and margin make $100 feel bigger. They are also where the documented losses sit. They stay off.

## Tax and law

- A beginner at this size is most likely an investor to the ATO. Losses offset capital gains only, not salary.
- The 50% capital gains discount needs a 12-month hold, so day trades never get it. From 1 July 2027 it is replaced by indexation and a 30% minimum tax.
- Log every trade from the first one: time, price, fees, AUD rate and reason.
- Employees of listed companies should read their employer's securities-trading policy first. Block the employer's ticker in the tool.
- Personal use should not need a licence. Giving other people its recommendations can be unlicensed financial advice, even with a disclaimer.

## What AI trading agents can and cannot do

- There is no dependable evidence that AI agents beat buy-and-hold after costs. In one real-money contest, four of six models lost money in the first season.
- Agents built on the same model are not independent votes. "Six of seven agree" is not confidence.
- One pipeline with a single decision point resisted fake news far better than agents debating as peers (9% against 74% attack success).
- Risk limits must be code that no agent can override.

## Gates from paper to real money

These numbers are design defaults, not an industry standard.

| Stage | To enter | Stops if |
|---|---|---|
| 1. Rule test | Rule written down, every variant logged | It loses on unseen data at double costs |
| 2. Paper, $100 | Stage 1 passed | Loss exceeds the stress-tested limit |
| 3. Real money, smallest size | 100 paper trades and 3 months, 95% of rules followed, not worse than the index after all costs | Down 2% in a day, 5% in a week or 10% in total |
| 4. Add money | 100 real trades and 6 months, still positive after costs | Any breach drops back one stage |

100 trades cannot prove an edge. A small real edge takes about 400 or more to show up. The gates mean "safe to keep learning", not "proven".

## Research notes

- [[evidence_and_strategies]]
- [[brokers_and_costs]]
- [[tax_law_and_scams]]
- [[ai_council_design]]
