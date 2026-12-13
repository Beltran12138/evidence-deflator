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
