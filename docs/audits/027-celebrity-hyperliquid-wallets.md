# Audit 027 · Famous traders' Hyperliquid wallets: three records tied to their owners by their own posts, and none can be told from luck, including two that lost $22 million and $38 million (2026-12-14)

## Subject

Crypto media follow a few famous people's trades on Hyperliquid live: James Wynn, Machi Big Brother (Jeffrey Huang), Flood and others. Every Hyperliquid trade is public, so a famous trader's record can be scored rather than taken on trust, provided the wallet really is theirs.

Most attributions come from on-chain sleuths and labelling services. A wrong label turns someone else's record into a famous person's. This audit uses only wallets the person tied to themselves, and asks what their records show.

## Three inputs

| Input | Value |
|---|---|
| Claim | That these traders' Hyperliquid records are worth following, as live coverage and copy-trading pages imply |
| Record | Each wallet's full Hyperliquid portfolio history (account value and PnL), read 2026-12-14 from Hyperliquid's public API |
| Attempts | 3 wallets, read against the bar for the best of 3 (2.43). **Pre-registered** before any portfolio was fetched, with the freeze kept locally (MD5 recorded; see Deviation 1): [test, results and deviations](../data/celebwallets/PREREG.md) |

Record level: **real money**, on a public chain, as every Hyperliquid record is.

**Who is in.** A wallet counts only if the person's own public post ties them to it, in one of three ways:

1. **They posted the address.**
2. **They publicly use an ENS name** that resolves both ways to the address.
3. **They promote a Hyperliquid referral link** (`app.hyperliquid.xyz/join/CODE`), and Hyperliquid's own `referral` endpoint shows that the address owns CODE. A code has exactly one owner.

Labels from trackers, analysts and media may suggest an address to check, but they never count as evidence.

| Person | Their post | Link to the address |
|---|---|---|
| Flood (@ThinkingUSD) | 2026-11-15: "Just search Flood", with a Hyperdash link to `0xda74…987d` | Rule 1 |
| James Wynn (@JamesWynnReal) | 2026-06-23: promotes `join/WYNN` | Rule 3: `0x5078…edb6` owns code WYNN (902 referred accounts) |
| Machi Big Brother (@machibigbrother) | 2023-12-02 and 2024-10-27: names "Machibigbrother.eth" | Rule 2: the name resolves both ways to `0x020c…5872`, which also owns code MACHIBIGBROTHER |

**Who is out.**

- **Andrew Tate.** He promotes `join/TOPGTOPSTRIKER`, but the only address on offer is a truncated third-party screenshot, so the code's owner could not be checked.
- **AguilaTrades.** No post of his own was found.

The famous names searched (Wynn, Machi, Tate, AguilaTrades and Flood) are the ones media cover most. They are not every famous trader.

## Finding

**None of the three records can be told apart from luck, not even with the lenient best-of-3 bar.** Two of them lost most of their money, and the measure understates those losses.

| | Flood | James Wynn | Machi Big Brother |
|---|---|---|---|
| Record | 2025-11-05 to 2026-12-14 | 2025-03-19 to 2026-12-14 | 2025-05-21 to 2026-12-14 |
| Weeks scored | 57.6 | 52.9 | 77.0 |
| t (bar 2.43) | 0.38 | 0.11 | −1.07 |
| Verdict | luck | luck | luck |
| All-time PnL | +$2.79 million | −$22.09 million | −$37.66 million |
| Peak PnL along the way | +$4.64 million | +$76.49 million | +$44.84 million |
| Flag | none | loss_beyond_balance | loss_beyond_balance |

- **Flood is ahead in dollars.** At his weekly Sharpe of 0.36, clearing even this lenient bar would take about 45 more years.
- **Wynn was up $76 million at the peak and is now down $22 million.** The account holds about $210.
- **Machi was up $45 million at the peak and is now down $38 million.** The account holds under $1.

**Predictions.**

- No wallet clears the bar: **held**.
- Wynn or Machi reads as `loses` (t ≤ −2): **failed**. Both read as luck.
- Flood is too short or luck: **held**, but my premise was wrong. His record starts in November 2025, a year before the post I found.

## Why losing $38 million reads as "luck"

The wallet score measures each week's return as that week's PnL divided by the account's value at the start of the week. That removes deposits and withdrawals, which is right in most cases.

It breaks when money is added during a week and then lost. The week's loss is divided by a small starting balance, so the return lands far below −100%.

- **Machi.** His worst week scores −5,201% and his best +2,676%. 28 of his 77 weeks move more than 100%, and the three largest carry 91% of the variance. With a spread that wide, even large average losses produce a t near −1.
- **Wynn.** 18 of 53 weeks move more than 100%, and his worst week is −325%.

Losing more than you held at the week's start is only possible if money came in during the week. So we added a flag for it, `loss_beyond_balance`, to the wallet check, the MCP tool and the browser page. It is display only and no verdict changes. It tells the reader to look at the dollar PnL next to t.

On the 221 scoreable wallets in our 2026-11-19 sample, 45 carry the flag, and none of those 45 reaches t = 2.

## What this does not show

- **Their whole trading.** One address is not one person. Each of them may trade from other wallets, sub-accounts or exchanges.
- **That the wallet is still theirs.** An ENS name or referral code could have changed hands after the post. The posts are dated in the table.
- **Their skill in general.** A record that cannot be told from luck is not proof of no skill. It means this record is not evidence of skill.
- **A strict enough bar.** These people are famous partly because of their results, so the real pool behind them is larger than 3. Even the lenient bar is not met.

## Forward reading

The same three addresses will be re-scored on **2027-03-14**, with the same tool and the same bar. If an owner disowns an address, it will be dropped and the drop disclosed.

## Sources

- Pre-registration, results and deviations: [`docs/data/celebwallets/PREREG.md`](../data/celebwallets/PREREG.md).
- Numbers, the posts' text and links, and each attribution check: [`results.json`](../data/celebwallets/2026-12-14/results.json).
- Script: `tools/celeb_wallets_audit.py`, run on the saved raw responses. Scoring is `src/hl_wallet.py`.
- Data sources:
  - Hyperliquid's public info API (`portfolio`, `referral`);
  - X's public embed endpoint (cdn.syndication.twimg.com) for the posts;
  - api.ensideas.com for the ENS name.

Not investment advice. This audit reports what the record can and cannot support.
