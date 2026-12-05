# Pre-registration · FutureX's weekly leaderboard: how much does "ranked #k this week" tell you? (2026-12-05)

[FutureX](https://futurex.live) is a live benchmark for AI agents that predict future events: each week's questions are answered before they resolve, so no model can have seen the answer. Its weekly leaderboard is quoted in model launches. MiroMind's README says "MiroThinker-72B-Preview ranked 4th in this week's FutureX benchmark", and a widely shared post (January 2026) presents MiroThinker as good at predicting Polymarket and stocks on that basis.

A live benchmark removes look-ahead. It does not remove chance: a week has a few dozen to a few hundred questions, and a weekly rank is read off a few dozen entries, some of which are variants of the same agent submitted side by side. This file fixes, before the computations below are run, what will be computed and what each result will be taken to mean.

Three questions:

1. **How reliable is one week's score?** If an entry is ranked #1 in a week, how often is it the best entry that week?
2. **How much do side-by-side variants inflate the top of the board?**
3. **Forward (clean):** does a leaderboard position predict the next weeks less well than it looks, by the amount Question 1 implies?

## What the scores are (from the FutureX paper, arXiv 2508.11987, §3.4.3 and §4.1)

- Single-choice questions score 0 or 1; multi-choice questions are halved for a missing option and zeroed for a wrong one; ranking questions get partial credit; numerical questions score by distance in units of the outcome's past-7-day standard deviation, zero beyond one.
- The overall score weights the four difficulty levels 10%, 20%, 30% and 40%.
- **There is no market or human baseline.** Yes/no questions, the kind most prediction markets list, are heavily downsampled. A FutureX score is accuracy against outcomes, not an edge over a market price. This audit does not test, and the board cannot show, that any agent forecasts better than Polymarket.

## What was looked at before writing this

All fetched 2026-12-05 from public endpoints without logging in. Raw files are in `~/dc-data/futurex/2026-12-05/` with an MD5 manifest, not in this repository.

- The weekly leaderboard history: `POST https://futurex.live/compete/api/v1/futurex/list` with `{"type":"weekly"}` (65 weeks, 2025-07-w4 to 2026-11-w4, 2,021 rows) and `{"type":"overall"}` (the current overall board: last 8 weeks, with average score, peak score, a Bradley–Terry rating and weeks evaluated).
- Counts already seen: 10 to 77 rows a week (median 25); 46 to 434 questions a week (median 69); 1,041 distinct model / framework / organization strings; the label "Individual AI Researcher" holds 812 rows and, in 2026-09-w1, 53 rows under 35 framework names.
- Rows already seen: every row whose model, framework or organization contains "miro" (MiroMind's MiroThinker and MiroFlow entries, with their weekly ranks). MiroFlow with GPT-5 ranked first in most weeks from 2025-09 to 2026-02. The top six rows of the overall board (three "OPS-Agentic-Search_S10.x" variants of Kimi K3 lead it).
- Not computed before this file: any correlation, any noise estimate, any simulation, any number in the sections below.

**Terms of Service.** FutureX's terms prohibit using automated means "to systematically scrape, mine, extract, index, or download" content, and copying or republishing content for commercial purposes. The owner of this non-commercial, open-source audit decided to proceed. Two requests to the public endpoint were made (weekly, overall), plus page reads. Raw responses are not republished; the repository gets derived numbers and, for each row used, week, normalized entry key and score.

## Definitions

- **Entry key**: model name, agent framework and organization, each lowercased with spaces, underscores, hyphens and dots removed, joined. Rows with the same key in different weeks are the same entry.
- **Relative score** r = a row's overall score minus the median overall score of its week. Rows without an overall score are dropped and counted.
- **Family key** (Question 2): model name and agent framework, normalized as above, with one trailing version token removed from the framework (regex, case-insensitive, applied once to the raw framework string before normalizing: `[\s_\-]*(s|v)?\d+(\.\d+)*[a-z]?$`). Entries in the same family are variants.

## Q1 · historical (data seen, computations not): reliability of one week

- **Pairs**: for every entry with two or more weeks, each appearance and its next appearance, if the next is within 4 weeks (by the order of week labels).
- **ρ** = Pearson correlation of r across those pairs: the share of one week's relative-score variance that persists.
- **σ_total** = standard deviation of r over all rows; **σ_skill** = σ_total·√ρ; **σ_noise** = σ_total·√(1 − ρ).
- **Simulation**, for each of the 65 weeks with its own row count n: draw n skills from N(0, σ_skill²), add noise from N(0, σ_noise²), and record whether the entry with the highest observed score has the highest skill, and the skill rank of the observed #1. 10,000 draws per week, seed 23.
- **Reported**: ρ with a 95% bootstrap interval (entries resampled, 2,000 draws), σ_skill, σ_noise, the median over weeks of P(observed #1 is the true best), and the median expected true rank of the observed #1.

Reads, fixed now:

- Median P(observed #1 is the true best) below 0.5 → "a weekly #1 on FutureX is more likely than not to be some other entry's week".
- 0.5 or above → "a weekly #1 usually is the best entry that week".
- ρ's lower bound below 0.2 → "one week's score mostly does not carry over"; otherwise reported as is.

Caveats fixed now: entries change over time (new model versions keep the same name), which lowers ρ; the median is a moving reference; weeks differ in question mix. The simulation treats skills as normal and independent.

## Q2 · historical: variants side by side

On the overall board (last 8 weeks at fetch):

- Families with two or more entries, their size k, and each family's best average minus its mean average.
- Expected inflation of the best of k from noise alone: σ_noise/√w × E[max of k standard normals], with w the family's median weeks evaluated.
- **Is the board's #1 distinguishable from #2?** t = (avg₁ − avg₂) / (σ_noise × √(1/w₁ + 1/w₂)), read against 2 (a single comparison).

Reads: a family's lead at or below its expected inflation → "the family's best variant is within what picking the best of k gives". t below 2 → "#1 and #2 cannot be told apart".

## Q3 · forward (pre-registered, clean): do positions shrink as Question 1 says?

- **Frozen**: everything above, computed on the data fetched 2026-12-05 (weeks up to 2026-11-w4), and this file's MD5 and commit.
- **New data**: the same two requests, made on or after the date FutureX has posted four weeks after 2026-11-w4. First attempt 2027-01-10; if fewer than four new weeks are posted then, retry weekly until 2027-01-31, and use whatever has been posted by then (at least one week; otherwise this question is reported as not run).
- **Entries**: those with at least one frozen week and at least one new week.
- **Predicted** new mean relative score = s_k × (frozen mean relative score), with s_k = kρ / (1 + (k − 1)ρ) for an entry with k frozen weeks (shrinkage from Question 1's ρ).
- **Test**: regress observed new mean r on predicted new mean r (least squares, one point per entry). Slope 1 means the predicted shrinkage is right; above 1, positions held up better than predicted; below 1, they shrank more.
- **Reads**: the slope's 95% interval (entry bootstrap, 2,000 draws, seed 23) includes 1 → "the leaderboard is as reliable as one week's noise implies, and no more"; entirely above 1 → "positions persist more than this noise model predicts"; entirely below 1 → "positions shrink more than predicted".
- Also reported: for the frozen overall board's top 3, their new-window average and rank.

**Prediction, written now:** the slope's interval includes 1, and the frozen overall #1 is not #1 by average over the new weeks.

## What this does not test

- Whether any agent forecasts better than a market or a crowd (no baseline exists on FutureX).
- Question-level noise directly: only weekly scores are public, not per-question predictions.
- Whether self-submitted results are honest. Submitters run their agents themselves and email predictions; the audit takes the board as published.
- Who stands behind "Individual AI Researcher": the label is shared, and families are inferred from names.

## Results

Written 2026-12-05 after Q1 and Q2 were run on the frozen fetch. Numbers: [`2026-12-05/results.json`](2026-12-05/results.json). Script: `tools/futurex_board.py`, written after this file was frozen (commit `cbaef97`, MD5 `80fa47724e5a4e68b4c1a9c6ffb98dc6`). Q3 is pending until new weeks are posted.

### Data

- 65 weeks (2025-07-w4 to 2026-11-w4; no row is missing a score). 2,017 week–entry values: 4 entries appeared twice in one week and were averaged (the file did not say how to treat that).
- 920 distinct entries; 326 have at least one pair of appearances within 4 weeks; 1,085 pairs.

### Q1

- **ρ = 0.64** (95% interval 0.50 to 0.72). Relative scores have a standard deviation of 9.1 points: 7.3 points that persist (σ_skill) and **5.5 points of week-to-week noise** (σ_noise).
- Across the 65 weeks, P(the observed #1 is the best entry that week) ranges from 0.33 to 0.51; **median 0.42**. It is below 0.5 in 63 of 65 weeks. The observed #1's true rank averages about 3 (median over weeks 2.97); in the largest week (2026-09-w1, 77 entries) it is 4.9.
- Read: **"a weekly #1 on FutureX is more likely than not to be some other entry's week."** ρ's lower bound is 0.50, so one week's score does carry over: the board is noisy, not random.

### Q2

- On the overall board (23 entries), one family has more than one entry: Kimi K3 with OPS-Agentic-Search, 6 variants (S10.2, S10.5, S10.3, S7, S1, S4), median 4.5 weeks. Its best variant is 3.0 points above the family's mean; picking the best of 6 gives 3.3 from noise alone. Read: **"the family's best variant is within what picking the best of k gives."**
- The board's #1 (S10.2, 53.43 over 4 weeks) against #2 (S10.5, 51.90 over 4 weeks): **t = 0.39**. Read: **"#1 and #2 cannot be told apart."** They are two variants of the same agent.

### Deviations

1. **Local freeze only.** The pre-registration was committed locally and its MD5 recorded before any computation; it was not published before Q1 and Q2 were run. For Q3 the public timestamp is the push of this branch, which precedes every new week used.
2. **Duplicate rows within a week** (4 cases) were averaged; not specified in advance.
3. **The data was seen before the file was written** (listed above), so Q1 and Q2 are analyses planned after looking at the data, with the computations themselves run after the freeze. Only Q3 is clean.
