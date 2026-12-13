# Audit 025 · A paper's "90.8% arbitrage-free" comes from a metric that passes a planted 235 bp arbitrage (2026-12-13)

## Subject

*Latent Flow Matching for Arbitrage-Aware Implied Volatility Surface Generation* (Brooks, Bajalica, Liu, Ben Tahar; arXiv [2608.00616](https://arxiv.org/abs/2608.00616) v3, accepted at ICAIF '26) trains a generative model of S&P 500 implied volatility surfaces. Its abstract reports *"90.8% of surfaces satisfying all tested static no-arbitrage conditions"*, and Table 5 ranks the model above real market surfaces on that measure.

The authors published their code, processed data and checkpoints ([DusBaja/ivs-generative-benchmark](https://github.com/DusBaja/ivs-generative-benchmark), MIT). That made an exact reproduction possible. This audit asks what the 90.8% measures.

## Three inputs

| Input | Value |
|---|---|
| Knowledge cutoff | Not relevant: the model is trained on the surfaces it is scored against, and the question is the scoring function itself |
| Window | The authors' SPX surface cube (1,750 surfaces, 16 tenors from 7 to 365 days × 32 strikes at K/S 0.8 to 1.2), repository commit `0102e307`, checked 2026-11-28 |
| Attempts | Not counted. The paper reports 5 seeds; we resampled 5 seeds × 5,000 surfaces from the published checkpoints. A prediction about spreads was **pre-registered** locally on 2026-11-28 before the spread data was obtained |

Record level: none. This is a published paper's evaluation metric, not a trading record.

## Finding

**The metric behind the headline number cannot see arbitrage on this grid, and it reproduces the paper's table to the digit.** With a corrected metric, the claim that generated surfaces are cleaner than real ones reverses. Measured against real bid-ask spreads, though, the model's surfaces are mostly not exploitable, so the paper's qualitative conclusion largely survives its own number.

**1. A unit mix-up in `legacy_phi_batch` (high confidence).**

- The repository defines the grid as `m = K/S` (`src/constructor_surface_cube.py:293`). The function that computes "% arbitrage-free" (`Paper_illustration.ipynb`, cell 2, reused for the per-model table in cell 15) uses `m` as if it were log-moneyness in Black–Scholes.
- It therefore prices strikes at e^0.8 to e^1.2, that is 2.2 to 3.3 times spot. **63.0% of the grid prices hit the 1e-12 floor**, where no violation can register.
- The maturity axis is also replaced by an even grid; the real one is geometric.

**2. It reproduces the paper exactly.**

- On the authors' training cube (sha256 matching their own manifest) the function gives **76.6%**, Table 5's "Data" column.
- L-FM sampled from the published checkpoints gives 91.6 to 92.5% (paper: 90.8 ± 1.5).

**3. It passes a planted arbitrage.**

- A flat 20% surface with +3 vol points at one interior strike of the 1-year slice contains a butterfly worth **≈235 bp of spot**, guaranteed.
- The function returns 3.6e-5, below its 1e-4 threshold: **arbitrage-free**.
- The corrected metric finds the 235 bp and scores flat and smooth-skew surfaces at 0.

**4. Corrected, the ordering flips (medium-high confidence).** Prices on `m = K/S`, zero rates as in the repository, real tenor grid; a violation is the guaranteed profit in bp of spot.

| | Paper's metric | Worst violation ≤ 1 bp | ≤ 5 bp | Median worst violation |
|---|---|---|---|---|
| Real surfaces (1,750) | 76.6% | **98.3%** | 99.9% | 0.0008 bp |
| L-FM (5 seeds × 5,000) | 91.6–92.5% | **10.7–11.8%** | 95.4–95.9% | 1.76 bp |

- Almost all of L-FM's violations are butterflies (convexity); 88 to 89% of its surfaces have one above 1 bp, against 1.6% of real surfaces.
- The Durrleman condition the paper's text describes gives the same ordering.
- L-FM still clearly beats VolGAN, so the model ranking is unaffected.

**5. Against real spreads, L-FM is mostly fine (pre-registered, medium confidence).**

- Spreads: OptionsDX SPX end-of-day chains for 2017, 250 dates, median min(call, put) half-spread per grid cell.
- Prediction (2026-11-28): more than 70% of L-FM's violations are below the local half-spread, and the larger ones sit at short tenors or deep out of the money.
- Result: **95.8%** are below the half-spread, so the first half **holds**. About 76% of the larger butterflies sit at **127 to 365 days, near the money**, so the second half **fails**.
- Counting full execution cost (four legs for a butterfly), **1.73% of L-FM surfaces contain a tradable violation, against 0.00% of real ones**. About 98% of L-FM surfaces are not exploitable at 2017 spreads.

## What follows

- **The 90.8% should not be quoted.** It is the output of a function that prices options at the wrong strikes and passes a planted arbitrage.
- **The ranking claim against real data does not hold.** Real surfaces are cleaner under every corrected definition tried.
- **The practical claim mostly holds.** At 2017 spreads L-FM's surfaces carry little arbitrage anyone could trade.
- The paper text also says *"Only 51.2% of the empirical surfaces satisfy all three conditions"*, while Table 5 reports 76.6% for the same data.

## What this does not show

- **VolGAN (raw) did not reproduce.** We get 63.6 to 64.2% under the paper's metric, against its 32.1%. The checkpoint may be from another training run, or the sampling may differ.
- **The diffusion model was not tested.** Its checkpoint loads only as a full pickle, which runs arbitrary code; we did not load it.
- **One year of spreads.** 2017 was a low-volatility year, applied to a model trained on 2017 to 2023.
- **Grid points only.** Violations between grid points are not checked. Zero rates follow the repository's convention.

## Notice to the authors

[Issue #1](https://github.com/DusBaja/ivs-generative-benchmark/issues/1) was opened on 2026-11-29 with a minimal reproduction and the plan to publish in about two weeks. A follow-up comment the same day gave the spread result, which favours the paper. As of 2026-12-13 there is no reply, no new commit, and arXiv still shows v3 (2026-10-16). A reply or correction will be added here.

## Sources and code

- Code, raw outputs and the issue text: [Beltran12138/ivs-arb-audit](https://github.com/Beltran12138/ivs-arb-audit). The OptionsDX spread data is free after registration and is not redistributed.
- Checkpoints were loaded as tensors only (`weights_only=True`).
