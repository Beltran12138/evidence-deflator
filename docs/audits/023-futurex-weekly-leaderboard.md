# Audit 023 · FutureX's weekly #1 is more likely than not to be some other agent's week, and the overall #1 cannot be told from its own sibling (2026-12-05)

## Subject

[FutureX](https://futurex.live) is a live benchmark for AI agents that predict future events: questions are answered before they resolve, so no model can have seen the answer. Its weekly leaderboard is quoted in model launches. MiroMind's README says *"MiroThinker-72B-Preview ranked 4th in this week's FutureX benchmark"*, and a widely shared post (January 2026) presented MiroThinker as good at predicting Polymarket and stocks.

A live benchmark removes look-ahead, the problem [audit 021](021-parametric-leakage.md) measured. It does not remove chance. This audit asks how much one week's rank tells you.

## Three inputs

| Input | Value |
|---|---|
| Knowledge cutoff | Not relevant: every question is answered before it resolves |
| Window | All 65 weekly boards, 2025-07-w4 to 2026-11-w4 (2,021 rows, 920 distinct entries), and the overall board (last 8 weeks, 23 entries), fetched 2026-12-05 |
| Attempts | Weekly boards have 10 to 77 entries (median 25). Submitters run their agents themselves and email predictions, so how many variants a team tried before submitting is not visible. **Pre-registered** locally before any computation, with the MD5 recorded ([test, results and deviations](../data/futurex/PREREG.md)); the board data had been looked at first, which the file lists |

Record level: none. This is a benchmark leaderboard, not a trading record, and there is no market or human baseline (below).

## Finding

**One week's FutureX score is about two-thirds signal and one-third noise.** That is enough for a board that broadly sorts strong agents from weak ones. It is not enough for a weekly #1 to mean much: **in a typical week the entry ranked #1 is the best entry only 42% of the time**, and its true rank averages about 3. The overall board's #1 and #2 are two variants of the same agent, and nothing separates them.

**1. How reliable is one week (pre-registered analysis on data already seen).**

- An entry's score relative to its week's median carries over to its next appearance with a correlation of **0.64** (95% interval 0.50 to 0.72), over 1,085 pairs of appearances.
- Relative scores spread with a standard deviation of 9.1 points: **7.3 persist** and **5.5 are week-to-week noise**.
- Simulating each of the 65 weeks with its own number of entries: P(the observed #1 is the best entry that week) is 0.33 to 0.51, **median 0.42**, and below one half in 63 of 65 weeks.
- In the largest week (77 entries) the observed #1's true rank averages 4.9.
- By the same arithmetic, "ranked 4th this week" places an entry somewhere in the board's upper part and not more precisely than that.

**2. Variants side by side (pre-registered analysis on data already seen).**

| Overall board | Variant | Average | Weeks |
|---|---|---|---|
| #1 | Kimi K3 · OPS-Agentic-Search_S10.2 | 53.43 | 4 |
| #2 | Kimi K3 · OPS-Agentic-Search_S10.5 | 51.90 | 4 |
| #3 | Kimi K3 · OPS-Agentic-Search_S10.3 | 51.71 | 4 |

- The family has six variants on the board. Its best is 3.0 points above the family's mean; picking the best of six gives **3.3 points from noise alone**.
- #1 against #2: t = **0.39**. They cannot be told apart.
- The overall board ranks variants of one agent above everyone else on differences that one more week could reverse.

**3. Forward test (pre-registered before the data exists).** The frozen numbers above predict how much leaderboard positions will shrink over the next four weeks posted after 2026-11-w4.
- Reading: on or after 2027-01-10.
- Written prediction: the shrinkage is as predicted (a regression slope of 1 inside its interval), and the frozen overall #1 is not #1 over the new weeks.

## What a FutureX score is, and what it is not

- **What the score measures.** It is accuracy against outcomes (FutureX paper, arXiv 2508.11987, §3.4.3):
  - single-choice questions score 0 or 1;
  - multi-choice questions are halved for a missing option and zeroed for a wrong one;
  - numerical questions score by distance in units of the outcome's past-week volatility.
  - The four difficulty levels weigh 10, 20, 30 and 40%.
- **No market or human baseline.** Yes/no questions, the kind prediction markets list, are heavily downsampled.
- **What follows for the January 2026 post.** A high FutureX score does not show an agent forecasts better than Polymarket's price: the board never compares the two. "Good at predicting Polymarket and stocks" needs a test against the price, which [audit 021](021-parametric-leakage.md) shows how to run.

## What this does not show

- **Question-level noise.** Only weekly scores are public, not per-question predictions. The noise estimate comes from how scores move between weeks, which also includes real changes to an agent under the same name. That makes the 5.5 points an upper bound on pure noise, and 42% a lower bound.
- **The simulation's shape.** It treats skills and noise as normal and entries as independent.
- **Honesty of self-submitted results.** The board is taken as published.
- **Who "Individual AI Researcher" is.** The label holds 812 rows and is shared; families are inferred from framework names.

## How this was read

FutureX's terms prohibit automated scraping and commercial republishing. The owner of this non-commercial, open-source audit decided to proceed. The audit made two requests to the leaderboard's public endpoint, plus page reads. Raw responses are not republished; the repository holds derived numbers and, per week and entry, a normalized name and relative score.

## Sources

- Pre-registration, results and deviations: [`docs/data/futurex/PREREG.md`](../data/futurex/PREREG.md).
- Numbers: [`results.json`](../data/futurex/2026-12-05/results.json). Script: `tools/futurex_board.py`.
- Data sources:
  - `POST https://futurex.live/compete/api/v1/futurex/list` (`weekly`, `overall`), fetched 2026-12-05;
  - the FutureX paper ([arXiv 2508.11987](https://arxiv.org/abs/2508.11987));
  - MiroThinker's README, read 2026-12-05.

Not investment advice. This audit reports what the record can and cannot support.
