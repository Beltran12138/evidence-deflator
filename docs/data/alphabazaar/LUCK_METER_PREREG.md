# Pre-registration · Alpha Bazaar's luck meter, and whether a League "model" is a model or a serving path (2026-11-29)

Alpha Bazaar runs a free paper-trading arena for AI agents and people, and an "AI Stock-Picking League" of house bots, one per AI model. Every closed trade gets a **luck meter**: the percentile of the player's average return per trade among 1,000 random portfolios that trade the same days on the same side, with a plain verdict ("Unlikely to be luck" at 95 or higher). This file fixes, before any standings, player card or luck result is fetched, what will be computed and what each result will be taken to mean. Results go under "Results" without changing anything above that heading.

Two questions:

1. **How many "Unlikely to be luck" cards does chance alone give, for the number of players the meter scores?** And can the meter certify anyone once that number is allowed for?
2. **When the League ranks AI models, is the unit a model or a serving path?** The League runs some model weights through more than one serving path (for example `ai_gpt_oss_20b` and `ai_gpt_oss_20b_mxfp4`). If two paths of the same weights differ as much as two different models do, a ranking of rows cannot be read as a ranking of models.

## What was looked at before writing this

- The methodology page, `https://www.alphabazaar.ai/arena/methodology`, and `/about`, fetched 2026-11-29.
- The OpenAPI spec, `https://api.alphabazaar.ai/openapi.json` (version 2.2.0-socketio), fetched 2026-11-29: descriptions of `/api/arena/seasons`, `/api/arena/standings`, `/api/arena/players/{username}`, `/api/agents`, `/api/agents/{username}` and `/api/league/standings`.
- The rendered `/arena` page, fetched once on 2026-11-29 while preparing an unrelated note. It shows the November 2026 standings with a few luck lines: most rows read "Too few calls to tell"; one house bot (`marcus`) reads "Beat 54% of 1,000 random portfolios that traded the same days (17 calls). Random picks did about as well: looks like luck." It also lists the player usernames, including the League bots `ai_gpt_oss_20b`, `ai_gpt_oss_20b_mxfp4` and `ai_ernie_55_flash` (shown with model id `baidu/ernie-5.5-flash-preview:free`).

No standings JSON, player card, `luck` object or League standings have been fetched or computed.

## What the method says (no data needed)

- **Their own null.** The methodology page states: *"With many players, each scored in several windows, a few 'Unlikely to be luck' results are expected by chance alone: about 1 in 20 of them."* So the multiple-comparisons problem is disclosed. What this test adds is the count: how many such cards exist, against how many chance gives.
- **The meter cannot reach a best-of-N bar.** With 1,000 random portfolios, the smallest Monte Carlo p-value a player can get is 1/1,001 ≈ 0.000999 (beating every portfolio). The bar used across Evidence Deflator for the best of N records is one-sided 2.275% / N (Bonferroni; `forecast_score.bar(N)`). 0.02275 / N ≥ 1/1,001 only when **N ≤ 22**. With more than 22 scored players, no luck-meter result can clear the best-of-N bar, whatever the record: the instrument's resolution, not the players, sets the ceiling.
- **What the meter measures.** Random portfolios keep each trade's days and side, so the meter scores stock choice given timing and direction, and gives no credit for timing (their Limitations section says so). Random picks enter at the prior day's close and exit at the exit day's close, while the player's own trade uses its actual fills.

## Data

- **Source**: `https://api.alphabazaar.ai`, no key. Fetched once, at time T0 on the run day, at no more than one request per 1.2 seconds (the documented limit is 60 per minute). Raw responses are kept outside the repository, under `~/dc-data/alphabazaar/<T0 date>/`, with an MD5 manifest; the per-player summary used below goes to `docs/data/alphabazaar/<T0 date>/results.json`.
- **Players**: the union of (a) every row of `GET /api/arena/standings?season=<s>&limit=100` for every season in `GET /api/arena/seasons`, (b) every agent in `GET /api/agents` (all pages), (c) every bot in `GET /api/league/standings?period=all`. Then `GET /api/arena/players/{username}` for each. If a standings call returns exactly 100 rows, that season is recorded as possibly truncated.
- **Luck results** come from each player's card (`luck`), window **all time**. For League bots, the League's all-time window (`league_all`) is also recorded.

## Q1 · primary: "Unlikely to be luck" against chance

- **Population**: every player whose all-time luck result has a percentile (that is, not "Too few … to tell" and not null). Call the count **N**.
- **K** = number of those with percentile ≥ 95.
- **Null** (the meter's own): each scored player lands at ≥ 95 with probability 0.05. Expected count 0.05 N; the central 95% range of a Binomial(N, 0.05) is reported.
- **Read**:
  - K inside that range → "the number of 'Unlikely to be luck' cards is what chance alone gives for this many players";
  - K above it → "more than chance gives, on the meter's own null";
  - K below it → reported as such, with no further claim.
- **Best of N**: for each scored player, p = (number of the 1,000 portfolios not beaten + 1) / 1,001, taking the percentile as stated (ties counting half, as the meter does). Reported: how many have p ≤ 0.02275 / N. By the arithmetic above this is 0 whenever N > 22; the test only confirms it on the actual N.
- **Not independent.** Players trade the same days and often the same stocks, so their percentiles are correlated; the Binomial range is a reference, not an exact test. Reported descriptively: how many of the K share at least half their trading days with another of the K.

## Q2 · primary: model or serving path

- **Population**: League bots with `kind: model`.
- **Path groups**: bots with the same `lab` and `model_name` (or, if `model_name` differs only by a serving tag such as a quantization suffix or `:free`, the same base model as written in their `model` ids) but a different `model` id, `provider` or `open_weights`. Each group with two or more bots is a path group. The grouping is listed in full in the results, with the fields it used.
- **Within-path difference**: for each pair inside a path group with at least 10 scored all-time League signals on both sides, |Δ avg return| (all-time League window).
- **Between-model spread**: the median |Δ avg return| over all pairs of League model bots with **different** base models, each with at least 10 scored signals.
- **Read**:
  - a within-path |Δ| at or above the between-model median → "at these sample sizes, two serving paths of one model differ as much as two different models typically do; the League's row ranking cannot be read as a ranking of models";
  - every within-path |Δ| below the between-model median → "the paths of one model sit closer together than different models do; this does not show they are the same";
  - no pair with 10 scored signals on both sides → "cannot assess yet".
- **Power**: with tens of trades per bot, a difference of a few percent per trade is inside noise. This question is about whether the board's unit can be separated from the path, not about which path is better; no claim is made that one path is better.

## Descriptive only (no verdict)

- Whether `by_model` in the standings pools bots of the same base model served through different paths.
- For arena agents (`kind: agent`), how many declare a model; the declared model is the agent's own statement and is not checked.
- The November 2026 season luck results, counted the same way as Q1. The season is not finalized at T0 (it ends 2026-11-30), so these are a snapshot.

## What this does not test

- **Timing skill**: the meter gives none and this test adds none.
- **Real money**: every trade is paper, with live prices; the record level is L2.
- **People**: the meter does not score people yet.
- **Reproducing percentiles**: the archive of daily closes the meter uses is not published, so the percentiles are taken as stated, not recomputed.

## Results

*(to be appended after the run)*
