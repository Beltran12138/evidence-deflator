# Pre-registration · Copying famous investors: the congress ETFs' live record, and 13F clones of the managers Chinese finance media follow (2026-12-13)

Two kinds of public holdings data are widely presented as something to copy.

- **Congress trades.** Members of the US Congress must report their trades within about 45 days, and only as amount ranges. Two exchange-traded funds turn those reports into a portfolio: NANC (Democratic members) and KRUZ (Republican members). They have traded with real money since early 2023.
- **13F.** Every institution with more than $100 million in US equities files a quarterly 13F with the SEC, within 45 days of the quarter's end. Media then report "the latest holdings" of famous managers. Typical are a Chinese article on Duan Yongping's H&H International ("the Chinese Buffett") and a roundup of about twenty managers' Q3 2025 13Fs. Both were read 2026-12-13.

This file fixes, before any return series is fetched or computed, what will be compared and what each result will be taken to mean. Results go under "Results" without changing anything above that heading.

Questions:

1. **Congress ETFs.** Have NANC and KRUZ beaten the S&P 500 by more than chance allows?
2. **13F clones of famous managers.** Would copying each famous manager's 13F, on the day it is filed, have beaten the S&P 500 by more than chance allows for the best of the group? What does waiting for the filing cost compared with knowing the holdings at the quarter's end?
3. **Giant asset managers (control).** Do the 13Fs of the largest asset managers carry any view at all, or do they track the market?
4. **Options in 13F.** Does the "80% of the portfolio short AI" headline for Scion (Michael Burry) describe money at risk?

## What was looked at before writing this

All on 2026-12-13, without logging in.

- **The two articles** (pasted by the owner of this audit). They name the managers listed below and report holdings, not returns.
- **Reachability.** sec.gov, the House and Senate disclosure sites and oge.gov are unreachable from the machine running this audit: the proxy refuses .gov hosts and direct TLS connections are reset. So 13F data come from 13f.info, a free site that republishes EDGAR 13F filings and gives each filing's EDGAR accession number. Prices come from Yahoo Finance's daily chart API, as in audit 022.
- **13f.info**:
  - `robots.txt` (disallows only `/search` and `/form-d`);
  - its sitemap (9,292 manager pages);
  - Berkshire Hathaway's manager page and its Q3 2026 filing data (top lines only: AAPL 25.0%, AXP 15.2%, KO 11.3% …);
  - the manager pages listed below, for their titles only.
- **Yahoo**: one request for NANC's chart metadata. Seen: first trade date 2023-02-07 and a last price of $46.03. No return series was looked at.
- **What I knew before**: press coverage in 2024 said NANC had beaten the S&P 500 that year. I have not seen NANC's or KRUZ's full return series, nor any 13F clone's return.

## The managers (fixed now)

From the roundup article: every US-listed or 13F-filing manager it names. Two more come from the same article: Scion, for the "big short" sentence, and Appaloosa, for "hedge fund boss David".

**Active managers (Q2), 15:**

| Article's name | 13F filer used | CIK |
|---|---|---|
| 巴菲特 · Berkshire | Berkshire Hathaway Inc | 0001067983 |
| 段永平 · H&H | H&H International Investment LLC | 0001759760 |
| 史蒂文·科恩 | Point72 Asset Management L.P. | 0001603466 |
| 文艺复兴 | Renaissance Technologies LLC | 0001037389 |
| 霍华德 · 橡树 | Oaktree Capital Management LP | 0000949509 |
| 达利欧 · 桥水 | Bridgewater Associates LP | 0001350694 |
| 索罗斯 · 量子基金 | Soros Fund Management LLC | 0001029160 |
| 老虎基金 | Tiger Global Management LLC (the article does not say which Tiger; Tiger Global is the one with a current 13F) | 0001167483 |
| 李录 · 喜马拉雅 | Himalaya Capital Management LLC | 0001709323 |
| Baillie Gifford | Baillie Gifford & Co | 0001088875 |
| 高瓴 | HHLR Advisors Ltd | 0001762304 |
| 景林 | Greenwoods Asset Management Hong Kong Ltd | 0001848138 |
| 但斌 · 东方港湾 | Oriental Harbor Investment Master Fund | 0002046333 |
| 大空头 · Burry | Scion Asset Management LLC | 0001649339 |
| 大卫 · Tepper | Appaloosa LP | 0001656456 |

Named in the article but not used: 高毅 (Gaoyi), which has no 13F filer page on 13f.info.

**Giant asset managers (Q3, control), 8:**

| Article's name | 13F filer used | CIK |
|---|---|---|
| 先锋领航 | Vanguard Group Inc | 0000102909 |
| 贝莱德 | BlackRock Inc (CIK 0001364742 until it stops filing, then CIK 0002012383) | as stated |
| 景顺 | Invesco Ltd | 0000914208 |
| 摩根大通 | JPMorgan Chase & Co | 0000019617 |
| 嘉信理财 | Charles Schwab Investment Management Inc | 0000884546 |
| 富达 | FMR LLC | 0000315066 |
| 摩根士丹利 | Morgan Stanley | 0000895421 |
| 纽约梅隆 | Bank of New York Mellon Corp | 0001390777 |

## Data

- **Cut**: the close of 2026-12-11, the last trading day before this file.
- **Prices**: Yahoo daily chart, adjusted close (dividends reinvested). Tickers: NANC, KRUZ, SPY, QQQ, plus every ticker a clone holds. Weekly returns run Friday close to Friday close (or the last trading day of the week).
- **13F filings**: for each filer, every 13F-HR whose report quarter is Q4 2015 or later (filed from early 2016) up to the cut, from the filer's 13f.info page.
  - Fields: quarter, filing date, accession number, and the filing's rows (`/data/13f/<accession>`: ticker, name, class, CUSIP, value, shares, put/call).
  - **Amendments** (13F-HR/A) are not used. The first 13F-HR for a quarter is the one used, so holdings filed later under confidential treatment are missed (disclosed per filer).
  - Raw responses go to `~/dc-data/famous13f/<date>/` with an MD5 manifest, not to the repository.
- **A clone**, rebuilt at each filing:
  - Rows with a put/call flag are excluded, and so are rows without a ticker.
  - The 50 largest remaining positions by reported value are bought at the reported-value weights, renormalized.
  - Buy at the close of the first trading day after the filing date; hold until the next rebalance.
  - A ticker with no Yahoo price over the holding period is dropped, and the rest are renormalized.
  - Reported per filer: average coverage, meaning the share of the filing's long, non-option reported value that the clone actually holds.
- **Quarter-end clone**: the same holdings bought at the close of the quarter's last trading day, held to the next quarter's end. This is what knowing the holdings without the 45-day wait would have given. It is a counterfactual, not an investable strategy.
- **Clone record**: from the first rebalance to the cut. A filer with fewer than 8 quarters of 13F-HRs in the window is reported but excluded from the bar count N.

## Statistics (all questions)

- **Excess return** e_w = clone weekly return − SPY weekly return.
- **t** = mean(e) / sd(e) × √(number of weeks), using the sample sd. The annualized information ratio IR = mean(e) / sd(e) × √52.
- **The bar** for the best of N records is Evidence Deflator's `bar(N)` (`src/forecast_score.py`): one-sided 2.275% / N.
  - bar(1) = 2.00 and bar(2) = 2.28.
  - For N = 15, bar(15) = 2.96; for N = 13, 2.92.
- **Also reported**:
  - beta against SPY and the t of the intercept (CAPM alpha) from an OLS of weekly clone returns on weekly SPY returns;
  - annualized total return of the clone and of SPY over the same weeks;
  - the months a record with the observed IR would need to reach t = bar (Evidence Deflator's `months_to_clear`).

## Q1 · congress ETFs (primary)

For NANC and KRUZ each, from the first full week after 2023-02-07 to the cut: t of excess return over SPY. N = 2.

Reads, for each fund:

- t ≥ 2.28 → "beat the S&P 500 by more than picking the better of the two congress funds allows";
- 2.00 ≤ t < 2.28 → "promising against the S&P 500, not past the bar for the better of two";
- 0 < t < 2.00 → "ahead of the S&P 500 so far, by too little or for too short a time to tell from luck";
- t ≤ 0 → "has not beaten the S&P 500".

**Secondary**:

- CAPM alpha t against SPY, with the same bands.
- Descriptive: excess over QQQ. NANC's holdings lean to large technology stocks, so a lead over SPY could be sector weight rather than selection.

**Prediction, written now:** neither fund reaches 2.28 against SPY, and neither has a CAPM alpha t of 2.00 or more.

## Q2 · 13F clones of famous managers (primary)

For each of the 15 active managers: the clone's t of excess return over SPY, from its first rebalance to the cut. N = the number of the 15 with at least 8 quarters.

Reads:

- Any clone with t ≥ bar(N) → "copying [manager]'s 13F beat the S&P 500 by more than picking the best of N famous managers allows".
- None → "no clone of a famous manager's 13F beat the S&P 500 by more than picking the best of N allows".
- Also reported: how many clones have t ≥ 2.00, how many have t > 0, and the median IR.

**The wait for the filing**: for each manager, the annualized return of the filing-date clone minus that of the quarter-end clone. Reported: the median and how many are negative. This is descriptive and has no read.

**Prediction, written now:** no clone reaches bar(N), and the median IR of the active clones is between −0.3 and +0.3.

## Q3 · giant asset managers (control)

For each of the 8, the same clone. Reported: beta, the annualized tracking error (sd(e) × √52) and t.

Read: if at least 6 of the 8 have tracking error below 4% a year and |t| < 2 → "the giants' 13F changes track the market: buying or selling by these names in a 13F is not a view". Otherwise the numbers are listed without that read.

**Prediction, written now:** the read holds.

## Q4 · options in Scion's 13F (descriptive)

- **Filing**: Scion's 13F-HR for Q3 2025.
- **Reported**: the share of the filing's total reported value that sits in rows flagged PUT, and the same share for CALL.
- **The rule this is read against**: the SEC's Form 13F instructions require an option to be reported by the value of its underlying shares, not the option's price. This file quotes it from the SEC page's archived copy at web.archive.org, because sec.gov is unreachable here.
- **Read**:
  - If puts are at least 50% of reported value → "the headline share is the value of the shares underlying the puts; the filing does not show the premium paid, which is the money at risk".
  - Otherwise, the share is reported without a read.

## What this does not test

- **Whether any of these managers is skilled.** A 13F is a quarter-end snapshot of long US positions: no shorts, no cash, no non-US holdings, no trades within the quarter. A clone measures what a copier gets, not what the manager earns.
- **Congress members' own trades.** The ETFs are one implementation, with their own rules, fees and lags. Members' personal records are not read here, because the disclosure sites are unreachable.
- **Delisted stocks.** A ticker Yahoo no longer prices drops out of a clone. Coverage shows how much this matters for each clone.
- **Fees and trading costs.** Clone returns are before any costs. The ETFs' returns are after their own fees, which favours the clones.
- **Two names in the article that do not resolve to one filer.** "老虎基金" is taken as Tiger Global, and "大卫" as David Tepper. Both are disclosed above.

## Results

Written 2026-12-13 after Q1–Q4 were run on the frozen cut. Everything above this heading is unchanged since the freeze (commit `5b3711b`, MD5 `acbbb02550f27892d4dceefc97fd5fba`). Numbers: [`2026-12-13/results.json`](2026-12-13/results.json), plus [`2026-12-13/price_coverage.json`](2026-12-13/price_coverage.json) for the share of each clone's top 50 that Yahoo prices. Scripts: `tools/famous13f_fetch.py` and `tools/famous13f_audit.py`, both written after the freeze. Raw responses (2,777 files) are in `~/dc-data/famous13f/2026-12-13/raw/` with an MD5 manifest (`MANIFEST.md5`, MD5 `2855625f285191ef306ff7d634f8b870`).

### Data

- **13F filings**: 834 13F-HRs for the 23 filers, from 13f.info. Each filing's quarter, filing date and EDGAR accession number are in [`2026-12-13/filings.json`](2026-12-13/filings.json), so any of them can be checked on EDGAR.
- **Quarters with no original 13F-HR at the source.** For some quarters 13f.info lists only an amendment (a RESTATEMENT, or NEW HOLDINGS). It appears to show only the latest version of a restated quarter: FMR restated 15 quarters (2022Q1 to 2025Q1) on 2026-11-05, and only those restatements are listed. Following the frozen rule (amendments are not used), these quarters are skipped and the clone keeps the previous holdings (Deviation 2).
  - Active managers: Berkshire 2023Q3; H&H 2024Q4; Point72 2022Q4, 2024Q2, 2025Q1; Renaissance 2018Q2; Oaktree six quarters; Himalaya 2025Q4; Baillie Gifford 2022Q4; Oriental Harbor 2025Q2; Scion 2023Q4.
  - Giants: Vanguard 5, BlackRock 1, Invesco 1, JPMorgan 11, Schwab 3, FMR 16, Morgan Stanley 18, BNY Mellon 2.
- **Quarters with no filing at all**:
  - Scion filed no 13F from 2016Q4 to 2018Q3 (under the $100 million threshold) and none after 2025Q3; its clone holds the 2016Q3 holdings until 2019-02 and the 2025Q3 holdings until the cut.
  - Himalaya filed none from 2018Q4 to 2019Q3.
  - Vanguard's latest 13F-HR on 13f.info is for 2025Q4; its clone holds those holdings to the cut.
  - Oaktree's 2026Q3 13F-HR is not on 13f.info.
- **Prices**: Yahoo charts for 1,904 tickers (1,906 symbols, two pairs of which share a file name after cleaning). 500 have no prices in the window: 454 return 404 and 46 return an empty series, mostly delisted or acquired companies. Three that first failed on proxy errors were refetched and returned 404.
- **KRUZ is now GOP.** Yahoo returns 404 for KRUZ. The issuer's home page (archived copy at web.archive.org, saved with the raw data) says "As of 03.21.2025, KRUZ changed its ticker to GOP". Yahoo's GOP series starts on 2023-02-07, KRUZ's first trading day, so GOP's series is used for KRUZ (Deviation 1).
- **Coverage.** Two figures per clone, averaged over its rebalances:
  - the share of the filing's long, non-option reported value the clone holds (the pre-registered figure): 0.28 to 1.00 for the active managers, 0.32 to 0.44 for the giants. It is low where a book has many positions beyond the top 50;
  - the share of the top 50's value Yahoo prices: 0.67 (Soros) to 1.00 for the active managers, 0.98 to 1.00 for the giants. The largest gaps are Liberty Broadband (LBRDK) in Soros's clone (up to 37% of it), SINA in Himalaya's in 2017 (100% for one quarter, as its only holding), and Tribune (TRCO) and others in Oaktree's in 2016–2017.

### Q1 · congress ETFs

199 weeks, 2023-02-17 to 2026-12-11. Bar for the better of two: 2.28.

| | NANC (Democrats) | KRUZ / GOP (Republicans) |
|---|---|---|
| Annualized return | 18.0% | 13.3% |
| SPY over the same weeks | 16.9% | 16.9% |
| t of excess over SPY | **0.60** | **−0.75** |
| IR | 0.31 | −0.39 |
| Beta to SPY | 1.11 | 0.88 |
| CAPM alpha t | −0.26 | −0.26 |
| Tracking error | 4.5% | 8.0% |
| t of excess over QQQ (22.5% a year) | −1.30 | −1.31 |

- **Reads**:
  - NANC: **"ahead of the S&P 500 so far, by too little or for too short a time to tell from luck."** At its IR, reaching 2.28 would take about 669 months (56 years).
  - KRUZ: **"has not beaten the S&P 500."**
- **Secondary**: both CAPM alpha t are below zero. NANC's lead over SPY is no more than its beta of 1.11 predicts in a rising market. Both trail QQQ.
- **Prediction** (neither reaches 2.28, and neither has an alpha t of 2 or more): **held.**

### Q2 · 13F clones of famous managers

All 15 have at least 8 quarters, so N = 15 and **bar(15) = 2.96**.

| Manager | Rebalances | Weeks | Clone a year | SPY a year | t | IR | Beta | Alpha t | Top-50 coverage | Wait cost a year |
|---|---|---|---|---|---|---|---|---|---|---|
| Oaktree (Howard Marks) | 37 | 564 | 24.9% | 14.6% | **1.95** | 0.59 | 0.97 | 2.04 | 0.57 | +2.3 pp |
| H&H (Duan Yongping) | 31 | 401 | 23.4% | 13.9% | **1.80** | 0.65 | 0.96 | 1.92 | 1.00 | −3.1 pp |
| Scion (Michael Burry) | 31 | 564 | 25.5% | 14.6% | 1.16 | 0.35 | 0.69 | 1.38 | 0.81 | +4.0 pp |
| Baillie Gifford | 43 | 565 | 16.7% | 14.8% | 0.73 | 0.22 | 1.24 | −0.04 | 0.79 | +2.6 pp |
| Tiger Global | 44 | 564 | 15.1% | 14.6% | 0.51 | 0.16 | 1.26 | −0.25 | 0.90 | +0.8 pp |
| Appaloosa (David Tepper) | 43 | 551 | 14.8% | 14.1% | 0.46 | 0.14 | 1.14 | −0.06 | 0.89 | −2.3 pp |
| Renaissance | 43 | 565 | 15.4% | 14.8% | 0.28 | 0.08 | 0.95 | 0.55 | 0.28 | −3.3 pp |
| Point72 (Steven Cohen) | 41 | 564 | 14.5% | 14.6% | 0.22 | 0.07 | 1.09 | −0.39 | 0.32 | −1.3 pp |
| Himalaya (Li Lu) | 35 | 495 | 11.5% | 13.6% | 0.08 | 0.03 | 1.19 | −0.37 | 0.90 | −1.9 pp |
| Berkshire Hathaway | 43 | 564 | 12.7% | 14.6% | −0.46 | −0.14 | 1.01 | −0.54 | 0.98 | −0.0 pp |
| Oriental Harbor (Dan Bin) | 8 | 105 | −3.1% | 8.9% | −0.46 | −0.32 | 1.88 | −1.37 | 0.96 | −0.3 pp |
| Greenwoods | 23 | 290 | 0.1% | 11.4% | −0.53 | −0.22 | 1.11 | −0.64 | 1.00 | −2.0 pp |
| HHLR (Hillhouse) | 32 | 408 | 1.9% | 14.3% | −0.71 | −0.25 | 0.97 | −0.66 | 0.92 | −2.9 pp |
| Soros | 44 | 564 | 6.6% | 14.6% | −1.52 | −0.46 | 1.15 | −2.12 | 0.42 | +1.4 pp |
| Bridgewater (Ray Dalio) | 44 | 565 | 10.5% | 14.8% | −1.73 | −0.53 | 0.83 | −0.69 | 0.75 | −0.8 pp |

("Top-50 coverage" here is the pre-registered share of long, non-option value held. SPY's return differs by row because records start on different dates.)

- **Read: "no clone of a famous manager's 13F beat the S&P 500 by more than picking the best of 15 allows."** The highest t is Oaktree's 1.95.
- **Also**: 0 of 15 have t ≥ 2.00, 9 of 15 have t > 0, and the median IR is **0.07**.
- **At their IRs**, Oaktree's clone would need about 300 months (25 years) to reach 2.96, and H&H's about 251 months (21 years).
- **Scion's clone** has a tracking error of 70% a year. It held one stock in two quarters (GEO in 2022, Estée Lauder in 2025), and its largest week is +196% (2021-01-29, GameStop). Its t is therefore close to uninformative either way.
- **The wait for the filing**: median **−0.85 points a year**; 10 of 15 are negative, meaning the clone bought on the filing date did worse than the same holdings bought at the quarter's end. The spread is wide, from −3.3 to +4.0 points.
- **Prediction** (no clone reaches bar(15), and the median IR is between −0.3 and +0.3): **held.**

### Q3 · giant asset managers (control)

| Manager | t | Tracking error | Beta | Top-50 coverage |
|---|---|---|---|---|
| Schwab (CSIM) | 0.46 | 3.1% | 0.94 | 0.41 |
| JPMorgan Chase | −0.22 | 3.5% | 0.96 | 0.41 |
| BNY Mellon | 1.22 | 3.8% | 1.01 | 0.41 |
| Vanguard | 1.01 | 4.1% | 1.00 | 0.40 |
| BlackRock | 0.59 | 4.3% | 1.01 | 0.41 |
| Morgan Stanley | 0.11 | 4.8% | 1.01 | 0.36 |
| Invesco | −0.03 | 5.2% | 1.06 | 0.32 |
| FMR (Fidelity) | **2.10** | 7.6% | 1.13 | 0.44 |

- **The frozen read requires 6 of 8 with tracking error below 4% and |t| < 2. Only 3 qualify, so the read is not made**, and the numbers stand without it.
- **Prediction** (the read holds): **failed.**
- What the numbers do show:
  - Seven of the eight have |t| < 2 and beta between 0.94 and 1.06.
  - The exception is FMR, whose clone beat SPY with t = 2.10. That is below bar(8) = 2.77, the bar had the eight been searched for a winner, which this question did not do.
  - The 4% threshold was set without checking what tracking error the top-50 rule alone produces. These clones hold about 40% of each giant's book, all of it mega-caps, so some tracking error comes from the rule rather than the manager. This is an inference and is not tested here.

### Q4 · options in Scion's 13F

- **Filing**: Scion's 13F-HR for Q3 2025, filed 2025-11-03 (accession 0001649339-25-000007), 8 rows.
- **Puts**: **79.5%** of total reported value:
  - Palantir puts: $912.1 million, on 5,000,000 shares;
  - Nvidia puts: $186.6 million, on 1,000,000 shares.
- **Calls**: 15.5% (Pfizer and Halliburton).
- **What the value means.** $912.1 million over 5,000,000 shares is $182.42 a share, roughly Palantir's price at the quarter's end. The value is the underlying shares, not the options.
- **The rule.** The SEC's Form 13F FAQ, Question 44, in the archived copy at web.archive.org (snapshot 2025-12-23), says "most of the column entries for an option refer to the underlying security, rather than to the option itself". The value column is one of those entries.
- **Read: "the headline share is the value of the shares underlying the puts; the filing does not show the premium paid, which is the money at risk."**

### Deviations

1. **KRUZ's prices come from GOP.** The fund changed its ticker on 2025-03-21. The audit script maps KRUZ to GOP; the issuer's notice is quoted under Data. The frozen question names KRUZ, and the series is the same fund's.
2. **Quarters listed only as amendments are skipped.** The frozen rule uses the first 13F-HR for each quarter and no amendments. For the quarters listed under Data, 13f.info shows only an amendment, so there is no original to use, and the clone keeps the previous holdings. Taking the restatement at its filing date would have been an alternative; it was not run. It is unlikely to change any Q2 read: the highest t is 1.95 against a bar of 2.96, and the two closest clones miss one quarter (H&H) and seven (Oaktree). It could move Q3, where JPMorgan, FMR and Morgan Stanley miss 11 to 18 quarters, but Q3's read already fails on tracking error at Vanguard and BlackRock, which miss eight quarters and one.
3. **Stale holdings.** Where a filer stopped filing (Scion after 2025Q3) or the source ends early (Vanguard after 2025Q4, Oaktree after 2026Q2), the clone holds the last holdings to the cut, as the frozen rule ("hold until the next rebalance") implies. The same applies to filing gaps (Scion 2016–2019, Himalaya 2018–2019).
4. **Ticker mapping.** 13f.info attaches a current ticker to each CUSIP. A company that later took a ticker an old holding used could be priced in its place, but only if it was already trading at the time; otherwise the ticker has no price and is dropped. This was not checked row by row.
5. **Delisted companies drop out.** As the file foresaw, acquired and bankrupt companies are missing. In the largest cases (Soros, Oaktree, Himalaya) up to a third of the top 50 is unpriced in some quarters. Acquisitions usually end with a premium and bankruptcies with a loss, so the direction of the bias is not known.
6. **Local freeze only.** This file was committed locally with its MD5 recorded before any return series was fetched. It was not published before the results were computed.
