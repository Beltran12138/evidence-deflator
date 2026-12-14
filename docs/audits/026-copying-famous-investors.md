# Audit 026 · Copying famous investors: neither congress ETF and none of 15 famous managers' 13F clones beats the S&P 500 by more than chance, and Burry's "80% short" is the value of the shares under his puts (2026-12-13)

## Subject

Two kinds of public holdings data are widely sold as something to copy.

- **Congress trades.** Members of the US Congress report their trades within about 45 days, as amount ranges. Two ETFs turn the reports into portfolios: NANC follows Democratic members, and KRUZ (renamed GOP in March 2025) follows Republican members. Both have traded with real money since February 2023.
- **13F filings.** Every institution with more than $100 million in US equities files its long positions with the SEC within 45 days of each quarter's end. Media report "the latest holdings" of famous managers. Two Chinese articles prompted this audit: one on Duan Yongping's H&H International, and a roundup of about twenty managers' Q3 2025 13Fs. The roundup includes the line that Michael Burry's Scion is "80% short AI".

This audit asks whether copying either kind would have beaten the S&P 500 by more than luck allows, and what the "80% short" figure measures.

## Three inputs

| Input | Value |
|---|---|
| Claim | That congress members' and famous managers' disclosed holdings are worth following; and, for Scion, that 80% of the portfolio was a bet against AI |
| Record | NANC's and GOP's daily prices, 2023-02-07 to 2026-12-11. 834 13F-HRs from 15 managers named in the roundup and 8 giant asset managers, Q4 2015 to Q3 2026, from 13f.info (which republishes EDGAR with accession numbers). Yahoo prices for 1,904 tickers |
| Attempts | Two congress funds (bar 2.28) and 15 famous managers (bar 2.96). **Pre-registered** before any return series was fetched (MD5 recorded, commit `5b3711b`): [test, results and deviations](../data/famous13f/PREREG.md) |

Record level: the ETFs are **real money**, at exchange prices anyone can recompute. The 13F clones are a **simulation** of a mechanical copying rule, and the managers were chosen because the media already call them famous. So the clones are read against the bar for the best of the group.

**How a clone works.** At each filing, the 50 largest long positions, excluding options, are bought at their reported weights. The buy is at the close of the first trading day after the filing date, and the positions are held until the next filing. This is what a reader could actually do after seeing the news.

## Finding

**No copy beat the market by more than luck allows.** NANC is slightly ahead of the S&P 500 and GOP behind it. Both trail the Nasdaq 100, and neither has any CAPM alpha. Of 15 famous managers' 13F clones, the best reaches t = 1.95 against a bar of 2.96, and the median information ratio is 0.07. Waiting for the filing cost a median 0.85 points a year. And Scion's "80% short" is the value of the 6 million shares under its puts, not the money it paid for them.

**1. Congress ETFs (pre-registered).** 199 weeks, February 2023 to December 2026.

| | NANC (Democrats) | GOP, formerly KRUZ (Republicans) |
|---|---|---|
| Return a year | 18.0% | 13.3% |
| S&P 500 (SPY), same weeks | 16.9% | 16.9% |
| Nasdaq 100 (QQQ), same weeks | 22.5% | 22.5% |
| t of excess over SPY (bar 2.28) | 0.60 | −0.75 |
| Beta to SPY | 1.11 | 0.88 |
| CAPM alpha t | −0.26 | −0.26 |

- **NANC**: ahead of the S&P 500 so far, by too little to tell from luck. Its lead is what a beta of 1.11 predicts in a rising market, and its alpha is slightly negative. At its pace, clearing the bar would take about 56 years.
- **GOP**: has not beaten the S&P 500.
- **Both** trail QQQ (t −1.30 and −1.31).

**2. 13F clones of 15 famous managers (pre-registered).** Records of 2 to 11 years, ending 2026-12-11. Bar for the best of 15: 2.96.

| Manager | Clone a year | S&P 500 a year | t | Wait cost a year |
|---|---|---|---|---|
| Oaktree (Howard Marks) | 24.9% | 14.6% | 1.95 | +2.3 pp |
| H&H (Duan Yongping) | 23.4% | 13.9% | 1.80 | −3.1 pp |
| Scion (Michael Burry) | 25.5% | 14.6% | 1.16 | +4.0 pp |
| Baillie Gifford | 16.7% | 14.8% | 0.73 | +2.6 pp |
| Tiger Global | 15.1% | 14.6% | 0.51 | +0.8 pp |
| Appaloosa (David Tepper) | 14.8% | 14.1% | 0.46 | −2.3 pp |
| Renaissance | 15.4% | 14.8% | 0.28 | −3.3 pp |
| Point72 (Steven Cohen) | 14.5% | 14.6% | 0.22 | −1.3 pp |
| Himalaya (Li Lu) | 11.5% | 13.6% | 0.08 | −1.9 pp |
| Berkshire Hathaway | 12.7% | 14.6% | −0.46 | −0.0 pp |
| Oriental Harbor (Dan Bin) | −3.1% | 8.9% | −0.46 | −0.3 pp |
| Greenwoods | 0.1% | 11.4% | −0.53 | −2.0 pp |
| HHLR (Hillhouse) | 1.9% | 14.3% | −0.71 | −2.9 pp |
| Soros | 6.6% | 14.6% | −1.52 | +1.4 pp |
| Bridgewater (Ray Dalio) | 10.5% | 14.8% | −1.73 | −0.8 pp |

- **Read: no clone clears the bar.** None reaches even t = 2. Nine of 15 are ahead of the S&P 500 and six behind, close to what luck alone would give.
- **The two closest would need decades.** At their information ratios, Oaktree's clone would take about 25 years to reach 2.96, and H&H's about 21.
- **Scion's clone barely measures anything.** Its tracking error is 70% a year: it held a single stock in two quarters, and one week in January 2021 (GameStop) added 196%.
- **Waiting costs.** "Wait cost" compares the clone bought on the filing date with the same holdings bought on the quarter's last day. In 10 of 15 the filing-date clone did worse, by a median 0.85 points a year. The spread runs from −3.3 to +4.0.
- **Prediction** (no clone clears; median IR between −0.3 and +0.3): held.

**3. Giant asset managers (control; the pre-registered read failed).**

The prediction was that at least 6 of 8 giants' clones would have tracking error below 4% a year and |t| < 2, showing that their 13F changes are not a view. **Only 3 of 8 met both**, so the read is not made.

- Schwab, JPMorgan and BNY Mellon have tracking error of 3.1% to 3.8%.
- Vanguard, BlackRock, Morgan Stanley and Invesco have 4.1% to 5.2%, with |t| below 2 and beta between 1.00 and 1.06.
- FMR (Fidelity) has 7.6% and t = 2.10.
- The 4% line did not allow for the top-50 rule itself. Each clone holds only about 40% of the book, all of it mega-caps. That is an inference, not tested.

**4. Scion's "80% short" (pre-registered).**

- **The filing.** Scion's Q3 2025 13F has 8 rows. Puts are **79.5%** of reported value: Palantir puts at $912.1 million on 5,000,000 shares, and Nvidia puts at $186.6 million on 1,000,000 shares.
- **The value is the shares, not the options.** $912.1 million over 5,000,000 shares is $182.42, exactly Palantir's closing price on 2025-09-30.
- **The SEC's rule.** The Form 13F FAQ says "most of the column entries for an option refer to the underlying security".
- **Read.** The 79.5% is the value of the shares under the puts. The premium Scion paid, which is the money at risk, is not in the filing.

## What this does not show

- **Whether any manager is skilled.** A 13F is a quarter-end snapshot of long US positions: no shorts, no cash, no non-US holdings, no trades within the quarter. A clone measures what a copier gets, not what the manager earns.
- **A strict enough bar.** The 15 managers are famous partly because of their past returns, so the real number of candidates behind them is larger than 15, and the bar used here is lenient. No clone clears even this lenient bar.
- **Congress members' own trades.** The ETFs are one implementation, with their own rules, lags and fees. The disclosure sites were unreachable from this machine.
- **Costs.** Clone returns are before fees and trading costs; the ETFs' are after their fees.
- **Delisted companies.** Acquired or bankrupt companies have no prices and drop out of the clones. For most clones Yahoo prices 86% or more of the top 50's value. The exceptions are Soros (67%), Oaktree (75%) and Scion (81%).
- **Some quarters.** For some quarters 13f.info lists only an amendment, and FMR, Morgan Stanley and JPMorgan miss 11 to 18 quarters this way. The clone keeps the previous holdings through those quarters (Deviation 2 in the PREREG).

## Sources

- Pre-registration, results and deviations: [`docs/data/famous13f/PREREG.md`](../data/famous13f/PREREG.md).
- Numbers: [`results.json`](../data/famous13f/2026-12-13/results.json), [`price_coverage.json`](../data/famous13f/2026-12-13/price_coverage.json), and the filing index with accession numbers, [`filings.json`](../data/famous13f/2026-12-13/filings.json).
- Scripts: `tools/famous13f_fetch.py` and `tools/famous13f_audit.py`.
- Data sources:
  - 13f.info (EDGAR 13F republished, with accession numbers);
  - Yahoo Finance daily charts (adjusted close);
  - the SEC Form 13F FAQ and Subversive ETFs' home page, both via web.archive.org.
- sec.gov was unreachable from this machine, which is why 13F data come from 13f.info. Any filing can be checked on EDGAR by its accession number.

Not investment advice. This audit reports what the record can and cannot support.
