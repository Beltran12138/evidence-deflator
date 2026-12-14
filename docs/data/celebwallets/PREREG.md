# Celebrity Hyperliquid wallets: pre-registration (2026-12-14)

Frozen before any portfolio history was fetched. The MD5 of this file up to the line "## Results" is recorded in `PREREG.md5`.

## Question

Media follow a handful of famous people's Hyperliquid trades. Measured from each wallet's own public record, does any of them show skill that luck cannot explain?

## Who is in (attribution rule)

A wallet is included only if the person's **own** public statement ties them to it, through one of the following:

1. **The address itself.** They posted it from their own account.
2. **A name they claim.** They publicly use an ENS name, and the ENS name resolves both ways to the address.
3. **A referral code they promote.** They posted a `app.hyperliquid.xyz/join/<CODE>` link, and Hyperliquid's `referral` info endpoint shows that address owns `<CODE>`. A code has exactly one owner on-chain.

Third-party labels (Lookonchain, Arkham, trackers, media) may suggest an address to check, but they never count as evidence.

**Fame pool.** People that crypto media have named as famous Hyperliquid traders and that I searched: James Wynn, Machi Big Brother, Andrew Tate, AguilaTrades and Flood. The pool is not exhaustive.

| Person | X account | Address | First-party evidence |
|---|---|---|---|
| Flood | @ThinkingUSD | 0xda744273f80b22412417f7cfe0503f3d721f987d | Rule 1: tweet 2121838839765635395 (2026-11-15), "Just search Flood" plus a hyperdash link to this address |
| James Wynn | @JamesWynnReal | 0x5078c2fbea2b2ad61bc840bc023e35fce56bedb6 | Rule 3: tweet 2069355742260273331 (2026-06-23) links join/WYNN; the referral endpoint shows this address owns code WYNN (902 referrals) |
| Machi Big Brother | @machibigbrother | 0x020ca66c30bec2c4fe3861a94e4db4a498a35872 | Rule 2: tweets 1850406016183308454 and 1730748533903642658 name "Machibigbrother.eth"; it resolves both ways to this address. It also owns code MACHIBIGBROTHER |

**Excluded:**

- **Andrew Tate.** He promotes join/TOPGTOPSTRIKER (tweet 1959228007345770792). The only address hint is a truncated third-party screenshot (0x78973989617d…), and it is not on the leaderboard, so code ownership cannot be checked.
- **AguilaTrades.** No first-party link was found.
- **qwatio.** He signed a message proving an address, but he is not in the fame pool and the post is deleted.

## What I already knew before fetching (disclosed)

- **Media reports:** large losses for Machi and Wynn.
- **Leaderboard account values, 2026-12-14:** Wynn about $210, Machi about $0.42, Flood about $2.97M.
- **Weekly returns:** not seen for any wallet.

## Test

- **Method.** `hl_wallet.check(address, picked_from=3)`, with the tool unchanged. Weekly returns come from pnlHistory, so deposits and withdrawals do not count.
- **Bar.** bar(3), the best of 3. This bar is lenient: these people are famous partly because of their results, so the real pool behind them is larger.
- **Verdicts.** Reported as the tool gives them: too_short, luck, clears_single, clears_board or loses. Flags are reported verbatim.

## Predictions

- **P1.** No wallet clears bar(3).
- **P2.** At least one of Wynn and Machi gets the verdict `loses` (t ≤ −2), or shows `pnl_outside_record`.
- **P3.** Flood's wallet is too short or reads as luck (record since about Nov 2026).

## Forward read

- **Date.** Re-score the same 3 addresses on **2027-03-14**, using the same tool and the same bar.
- **Disqualification.** Any address its owner later disowns is dropped, and the drop is disclosed.

## Publication

- **Repo.** Nothing goes into the repo until the user decides. These are named living people.
- **Content when published.** Only the first-party evidence and the tool's verdicts. No inference about their total wealth or other wallets.

## Results

Run 2026-12-14 with `hl_wallet.check(addr, picked_from=3)`, tool unchanged; raw portfolios are in `raw/hl/`, verdicts in `results.json`.

| Person | Record (dates) | Weeks scored | t | Verdict (bar 2.43) | Flags | All-time PnL (descriptive) |
|---|---|---|---|---|---|---|
| Flood | 2025-11-05 to 2026-12-14 | 57.6 | 0.38 | luck | none | +$2.79M |
| James Wynn | 2025-03-19 to 2026-12-14 | 52.9 | 0.11 | luck | none | −$22.09M (peak +$76.49M) |
| Machi Big Brother | 2025-05-21 to 2026-12-14 | 77.0 | −1.07 | luck | none | −$37.66M (peak +$44.84M) |

- **P1 (no wallet clears bar(3)): held.**
- **P2 (Wynn or Machi `loses` or `pnl_outside_record`): failed.** Both read `luck`.
- **P3 (Flood too short or luck): held as luck.** However, my premise was wrong. The record starts 2025-11-05, not about Nov 2026; the tweet date is not the wallet's start date.

**Why Machi's −$37.7M is not `loses` (descriptive, not pre-registered).** A weekly return is that week's PnL divided by the account value at the week's start. When money is deposited during a week and then lost, the return can far exceed 100%: Machi's worst week scores −5,201% and his best +2,676%. 28 of Machi's 77 weeks move more than 100%, and the 3 largest weeks carry 91% of the variance. So t stays near −1 even though nearly every dollar is gone. For Wynn, 18 of 53 weeks move more than 100%, and the top 3 carry 51% of the variance. No existing flag names this. `one_week_majority` covers gains only. Wynn's worst week is −325%.

**Read.** At this length, none of the three records can be told apart from luck, not even with the lenient best-of-3 bar. For Wynn and Machi, the dollar record is a large loss that the return-based t understates. This is a limit of the measure, disclosed here, and the tool was not changed.

Forward read: 2027-03-14.

### Deviations

1. **The freeze was local, not a public commit.** The MD5 of everything above "## Results" was written to `PREREG.md5` at 2026-12-14 05:49 UTC, before any portfolio was fetched, and the scoring ran minutes later. Nothing public timestamps that order, so a reader has only our word for it. Audit 026 committed its freeze first; this one did not.
2. **One sentence was corrected after the first write-up.** In the Results, "two or three weeks dominate" became the measured counts (28 of 77 weeks, and 91% of the variance from the top 3) before publication. The text above "## Results" is unchanged; its MD5 still matches.
3. **A flag was added after the results.** The result above led to a new flag in `src/hl_wallet.py` and `docs/assets/hl.js`, `loss_beyond_balance`: a scored week lost at least the balance it started with. It is display only, and no verdict rule changed. `results.json` in this folder was regenerated with that tool, so the flags read `loss_beyond_balance` for Wynn and Machi. t, weeks and verdicts are identical to the local run.
4. **ENS was resolved through a third-party API.** The resolution came from api.ensideas.com (name, forward and reverse), not from an Ethereum node.
5. **Publication.** On 2026-12-14 the user approved publishing this audit.
