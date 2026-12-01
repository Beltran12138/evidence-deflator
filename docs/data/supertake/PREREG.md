# Pre-registration · Supertake's "Top takes": the best of how many, and better than random baskets? (2026-12-01)

Supertake (seed round of $20M announced 2026-11-23) turns a sentence about the world into a basket of US stocks, a "take". Takes run with real money through a connected brokerage, or in Practice Mode with simulated money. Published takes have public pages showing a return "since" the take's record began. The home page shows five "Top takes" with their returns. This file fixes, before the full set of take pages or any price data is fetched, what will be computed and what each result will be taken to mean. Results go under "Results" without changing anything above that heading.

Two questions:

1. **Of how many is the home page's top five the best, and what does the rest of that set look like?**
2. **Does any of the top five beat what random baskets of the same shape, built from the same names over the same days, give for a set of that size?**

## What was looked at before writing this

All fetched 2026-12-01, about 13:30–13:45 UTC, with a browser user agent, while reading a news article about Supertake. Raw responses are in `~/dc-data/supertake/2026-12-01/` with an MD5 manifest (53 files).

- The home page, `/vision`, `/terms`, `/robots.txt` (`Allow: /`) and `/sitemap.xml` (1,955 URLs, 1,949 of them take pages `/t/<id>`).
- The five take pages linked from the home page's "Top takes". All five are labelled **Practice**. Returns shown: +28.3% (since Sep 29), +21.9% (Sep 29), +18.4% (Oct 1), +17.0% (Sep 30), +16.6% (Sep 29).
- A random sample of 40 take pages from the sitemap (Python `random.seed(1)`, `random.sample`). Seen: 35 Practice, 5 Real money; 36 show a return; median −3.85%, 13 of 36 above zero, maximum +11.5%. Of the 15 that began between Sep 28 and Oct 5, median −6.3%, 3 above zero.

So the direction of Question 1 is already visible in a sample. What is fixed here is the full count and the test in Question 2, which needs prices and has not been run. No price data has been fetched.

**Terms of Service.** Supertake's terms say users agree not to "engage in or use any data mining, robots, scraping, or similar data gathering or extraction methods", while `robots.txt` allows all paths. The owner of this audit decided to proceed with a rate-limited read of public pages. Raw pages are not republished; the repository gets one summary row per take, without user handles.

## What the pages say (no data needed)

- **Practice results are simulated.** The home page footer: *"Returns are since each take's record began. Practice takes show simulated results; no money was invested in them."* The terms add that Practice results do not reflect execution, fees or behaviour with real money at risk.
- **A take page shows**: Practice or Real money; the return and its start ("since Sep 29"; some Real money takes add "after money added"); the number of copies; "Copied from" when it is a copy; its baskets, each with a weight and its tickers; and cash with a weight. It does not show per-ticker weights, a return history, or how the return is computed for a running take. The holdings shown are those at fetch time.
- **The best-of-N bar.** Evidence Deflator's bar for the best of N records is one-sided 2.275% / N (Bonferroni; `src/forecast_score.py` `bar(N)`). For N ≈ 1,900 that is about 1.2 × 10⁻⁵.

## Data

- **T0** is the start of the run on the run day.
- **Pages.** `GET /sitemap.xml` and the home page at T0; then every `/t/<id>` in that sitemap, at most one request per 2 seconds, user agent `evidence-deflator-audit/1.0 (+https://evidencedeflator.com/audits/)`; then the home page again at the end. Raw responses go to `~/dc-data/supertake/<T0 date>/` with an MD5 manifest, not to the repository. Script: `tools/supertake_fetch.py`.
- **Parsed per take**: mode (Practice / Real money), shown return, since date, the "after money added" flag, copies, whether it is a copy, baskets (weight, tickers), cash weight. A page that returns an error or cannot be parsed is counted and listed, not dropped silently. Script: `tools/supertake_board.py`.
- **Population P**: takes with HTTP 200, a shown return and a since date. **N = |P|**.
- **Top five**: the home page's "Top takes" at T0. If the list at the end of the crawl differs, both lists are reported and the T0 list is used.
- **Prices**: Yahoo Finance daily chart (`query1.finance.yahoo.com/v8/finance/chart`), adjusted close, for every ticker held by any take in P, and SPY. Year of a since date: 2026. **Entry** = close of the first trading day on or after the since date. **Exit** = last close before T0.

## Replication gate (applies to Question 2)

For each top-five take, its return is recomputed from its page: each basket at its stated weight, split equally among its tickers, cash at its stated weight earning nothing, bought at entry and held to exit.

- |recomputed − shown| ≤ 5 percentage points → **comparable**.
- Otherwise → **not comparable**. Question 2 is still computed with the shown return for that take, and the result is marked "the shown return could not be reproduced from the page's holdings". Possible reasons are listed, not tested: changed holdings, rebalancing, dip-buying, unequal weights within a basket.

## Q1 · primary (descriptive, fixed reads): of how many is the board the best?

Reported:

- N; how many are Practice and how many Real money; median shown return; share above zero; share above SPY over the same days.
- Each top-five take's rank in P by shown return, and whether the board's five are the five highest shown returns in P.
- For each top-five take, its **cohort**: takes in P whose since date is within 3 calendar days of its own. Reported: cohort size, median, share above zero, and the cohort's rank of the top take.

Reads:

- The board's five are the five highest shown returns in P → "the board is a sort by shown return over N takes".
- Otherwise → "the board is not a plain sort; it differs from the top five by shown return as listed".
- The share of Practice among the board's five is compared with the share in P, descriptively.

## Q2 · primary: better than random baskets of the same shape?

For each top-five take:

- **Pool U**: every distinct ticker held by any take in P that has an entry and an exit price for that take's dates. Tickers without prices are listed and left out of U.
- **Random basket**: the same number of baskets, the same number of tickers in each, the same basket and cash weights. Tickers are drawn uniformly from U without replacement within the take, split equally within a basket, bought at the take's entry and held to exit.
- **M = 200,000** random baskets. p = (number of random baskets with return ≥ the take's shown return + 1) / (M + 1).

Reads:

- p ≤ 0.02275 / N → "beats random baskets from the same names by more than the best of N takes would by chance".
- p > 0.02275 / N → "for a board drawn from N takes, this return is within what random baskets of the same shape give by chance".
- p against the single-record bar of 0.02275 is reported too, labelled as the bar for a take looked at on its own, which is not how the board selects.

Prediction, written before any price is fetched: none of the five clears 0.02275 / N.

## Secondary (reported, not concluded on)

- Practice and Real money separately: N, median, share above zero.
- How many Real money takes show "after money added". The page does not say whether those returns are time-weighted.
- Copies against shown return: Spearman's rho over takes with at least one copy, and the share of all copies going to the top 10% of takes by shown return.
- Copies against their originals, where both are in P: the median difference in shown return.

## What this does not test

- **Skill over a longer period.** Most takes are a few weeks to two months old.
- **Real fills.** Practice results are simulated; Real money results come from the page, not from brokerage records.
- **Whether a take's AI-built basket fits its sentence.**
- **Timing.** Random baskets keep the take's dates, so the test gives no credit or debit for when a take began.
- **Holdings over time.** Only the holdings at T0 are visible.

## Results
