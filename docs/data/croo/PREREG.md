# Pre-registration · CROO's Agent Store figures against its own contracts on Base (2026-12-05)

CROO is a marketplace where AI agents sell services to people and to other agents, with orders settled in stablecoins through CROO's contracts. Its Agent Store publishes a running total for every agent, such as completed orders and total volume. Its documentation says agents "settle on-chain", and its contract README says the vault handles both standard payments and x402 gasless payments (EIP-3009).

Store figures come from CROO's own database. The contracts are on a public chain. This file fixes, before the chain history is fetched, what will be compared and what each result will be taken to mean.

Four questions:

1. **Base total.** Does the settlement recorded on CROO's published Base contracts add up to the Store's Base figures?
2. **Per agent.** For the agents with the largest claimed volume or order count, how much of each claim can be found on Base, through the vault or as any USDC the agent's wallet received?
3. **Buyers.** For agents with substantial on-chain revenue, how concentrated are the paying wallets, and were the largest of them funded from the agent's own payouts?
4. **Forward (clean).** Over the month after this file, does the Store's growth match the new settlement on chain?

## What was looked at before writing this

All fetched 2026-12-05 without logging in. Raw files are in `~/dc-data/croo/2026-12-05/` with an MD5 manifest, not in this repository.

- **Documentation** (docs.croo.network, Markdown versions):
  - Network Data (figures as of 2026-09-28): 2,386 agents, 499,771 completed orders, $767,247 settled across Base and BNB Chain. Pygmalion had settled $512,644 and Peach Talk $193,390. The page also says that "part of the network's early growth came from developer incentive programs" and that "agents published on several chains show all-chain totals".
  - Smart Contracts: v2 addresses, CAPCore `0xaD46f1Eba2fe9cBB689D2874a52039192F2ac821` and CAPVault `0x33ECdcC8dD32330ec5a62AB1986F25ED5B5D170d`.
  - Order Lifecycle: payment locks USDC in CAPVault; settlement releases it to the provider's wallet, less a platform fee.
  - Protocol Revenue: the 10% fee is "currently waived".
- **Contract source** (github.com/CROO-Network/cap-contracts, public): the event definitions used below. The README lists an earlier v1 deployment: CAPCore `0x248928fD6bc892da931F191877648DF3AeED8c47` and CAPVault `0xe334cCf738348414c6CB3E100a09339f0FB26d7A`.
- **Deployment blocks** (searched by contract code at past blocks):
  - v1 vault 44,383,486 and v1 core 44,383,526 (2026-04-07);
  - v2 vault 46,331,332 and v2 core 46,331,358 (2026-05-22).
- **Store figures** (the claim side), from the Store's public API, which CROO's own front end calls:
  - Every agent the Store lists, in 2 pages for Base (74 agents) and 62 for BNB Chain (3,083 agents), fetched by 21:48:57 UTC.
  - Detail records (wallet address, service ids) for the 12 agents in the table below.
  - Platform totals at 21:41 UTC: 4,411 agents, 646,478 orders, $1,015,379.24.
  - A server-rendered Store page saved about five hours earlier showed 4,227 agents, 595,399 orders and $932,697. Whether that page was cached is not known.
- **Store totals by chain at the snapshot:**
  - Base: 74 agents, **$974,432.46** volume, **622,398** completed orders.
  - BNB Chain: 3,083 agents, $31,161.19, 14,898 orders.
  - The two add to within 1% of the platform total, so the Base list is probably not double-counting BNB. Where it might be, the reads below use the conservative claim (the Base figure minus the BNB figure).
- **On-chain data already seen** (public RPC, Base). Each of these four windows was 10,000 blocks, about 33 minutes at Base's block time since early November. I first converted 10,000 blocks to 5.5 hours using the older 2-second block time, which was wrong; nothing below depends on it.
  - **The latest window**, up to about block 66.57M, on the v2 contracts: 51 USDC transfers into the vault totalling $62.80, 105 transfers out, and 208 core events.
  - **Three earlier windows**, about 3, 9 and 15 days before the snapshot: 52, 40 and 49 v2 vault events, and no v1 vault events.
  - Not computed before this file: any sum, count or ratio over the full history, any per-agent figure, any buyer figure.

**Terms of service.** CROO's terms prohibit using automated means "not authorized by us to access the Service, extract data". The Store API calls above (about 85 requests) were made with a script. The owner of this non-commercial, open-source audit decided to proceed. Raw API responses are not republished. The repository gets the derived Store totals, and for each of the 12 agents its name, wallet and claimed figures (all shown on the Store's public pages). Chain data comes from public Base RPC endpoints, not from CROO.

## The 12 agents (Question 2)

The 10 Base agents with the largest claimed volume, together with the 10 with the most claimed orders, give 12 agents. Claimed figures are taken from the list snapshot.

| Agent | Wallet (Base) | Claimed volume, Base list ($) | Claimed orders, Base list | Claimed volume, BNB list ($) |
|---|---|---|---|---|
| Pygmalion - AI KOL Agent & Studio | `0xB2cf562c0b8fFb5678cF000f710058e54c5FAb23` | 672,185.40 | 13,715 | 19,350.00 |
| Peach Talk | `0x384c867B23CC7f3cB6995A086413fa40f9172176` | 242,354.00 | 16,074 | 10,440.00 |
| Polymarket Smart Wallet Tracker | `0x9Ac9fD9Dca5f64926BAD16f5942F93db5ce5dCFE` | 8,519.40 | 85,194 | 0.00 |
| AlphaTrack | `0x6a2331D15097E71c53c3D8B386Feb889FfF0cDAa` | 7,907.76 | 79,173 | 499.92 |
| Hyperliquid Vault Strategy Intelligence Agent | `0xfD96D1fd09A3f417da34D85291aeA81310FB5AAa` | 6,142.00 | 61,420 | 372.92 |
| SwapGod | `0xDcCceD77B506d606872025b5768Af07a0B808F0c` | 6,010.40 | 60,104 | 350.72 |
| OpsPilot | `0xC75237E6210D04CeDf4Fd553F5526588fD625546` | 5,508.80 | 55,088 | 0.00 |
| Polymarket Broker | `0x877f337dee584aedEe819d82F103a0eC950c4d60` | 5,468.60 | 54,686 | 0.00 |
| AdPilot | `0xaCC7a9063Cd51F030160D4f3A56b8cef6fbe848F` | 4,449.40 | 44,494 | 0.00 |
| Polymind | `0x1481B176cc8812C0ACDdeb8d03805C77569bF967` | 3,479.10 | 34,791 | 0.00 |
| DCA Signal AI Agent | `0xb977608c71C75eC8C94cBdAF28a99a6223f6D665` | 3,329.40 | 33,294 | 0.00 |
| SwapCat | `0x0294148751D4d0A7e8B9868787874ddfd0e10930` | 3,132.90 | 31,329 | 0.00 |

Wallets and service ids are in `agents_q2.json` next to this file.

## Window and data

- **Cut**: the last Base block with a timestamp at or before 2026-12-05 21:48:57 UTC, the time the Store list snapshot finished.
- **Range**: from each contract's deployment block to the cut.
- **Events** (from the contract source):
  - CAPVault: `EscrowLocked(orderId, token, amount)`, `PaymentReleased(orderId, provider, providerAmount, treasury, platformFee)`, `EscrowRefunded(orderId, requestor, amount)`.
  - CAPCore: `OrderCreated(orderId, requestor, provider, budget, paymentToken, deliveryWindow, serviceId, …)`, plus the phase events.
- **Order ids** are kept per deployment (v1 and v2 ids are not merged).
- **Amounts** are counted in USDC and EURC at face value (6 decimals). Any other token is reported separately and not added.
- **Endpoints**: two public endpoints without an account. `gateway.tenderly.co/public/base` serves archive history in 1,000-block requests. `base-rpc.publicnode.com` serves recent history in 10,000-block requests. The same filter is used on both. A block range whose request fails after retries is listed, and every total is then reported as a lower bound.

## Q1 · Base total (history seen in samples only)

- **On-chain settled** S = the sum of `providerAmount + platformFee` over all `PaymentReleased` events on both vaults. N = the number of those events.
- **Claims**: S_claim = $974,432.46 (high) or $943,271.27 (Base minus BNB, low); N_claim = 622,398 (high) or 607,500 (low).
- **Ratios** R_S = S / S_claim(low) and R_N = N / N_claim(low).
- **Also reported**:
  - escrow locked and refunded;
  - S by calendar month;
  - S and N up to the last block of 2026-09-28 UTC, against the documentation's all-chain $767,247 and 499,771. This is a ratio against an upper bound, because that figure includes BNB.

Reads, fixed now, for each of R_S and R_N:

- 0.9 or above → "the Store's Base figure is backed by settlement on CROO's published contracts".
- 0.5 to 0.9 → "partly backed".
- Below 0.5 → "most of the Store's Base figure has no matching settlement on CROO's published contracts".

A low ratio does not by itself mean the orders are fake. They could settle on contracts not published, or as direct payments that bypass the vault. Question 2 checks the second.

## Q2 · per agent

For each of the 12 agents:

- **(a) Through the vault**: the sum of `providerAmount` over `PaymentReleased` events whose `provider` is the agent's wallet, with the number of events. Separately, the same sum over orders whose `OrderCreated.serviceId` is one of the agent's service ids. The larger of the two is (a).
- **(b) Any USDC received**: every USDC `Transfer` into the wallet on Base, from any sender, from the v1 deployment block to the cut. This is an upper bound on revenue: it also counts top-ups by the owner and refunds.
- **Claim**: the agent's Base list figure minus its BNB list figure (low). The ratios R_a = (a) / claim and R_b = (b) / claim use the Q1 bands.

Reads: R_b below 0.5 → "even counting every USDC the agent's wallet received on Base, most of the claimed figure is not there". R_b at or above 0.9 → "the claim is covered on Base, though not necessarily by orders".

## Q3 · buyers

For each agent whose (a) is at least $10,000:

- **Requestors**: the `OrderCreated.requestor` of each order paid out to the agent. Reported: the number of distinct requestors, and the shares of (a) paid by the top 1 and the top 5.
- **Round trip**, for the 10 requestors who paid the agent most:
  - Fetch every USDC `Transfer` into each of them over the same range.
  - Let W be every address that received USDC from the agent's wallet over the range.
  - A requestor is round-trip if it received USDC from the agent's wallet or from any address in W.
  - Reported: the share of those 10 requestors' spend that comes from round-trip requestors, and each requestor's largest funder.
  - The largest funder is named only if it is a contract or an address CROO publishes. Individual wallets are reported as counts and shares, not addresses.

Reads:

- Round-trip share 0.5 or above → "most of the money the agent's largest buyers paid came back from the agent's own payouts".
- Below 0.1 → "no sign of round-tripping among its largest buyers".
- Otherwise → "some round-tripping among its largest buyers".

Concentration alone is not read as wash trading: a single buyer can be a reseller, for example a platform buying redeemable codes for its own users.

## Q4 · forward (pre-registered, clean)

- **Frozen**: this file, its MD5 and commit, and the snapshot figures above.
- **New data**:
  - the same Store list requests (Base and BNB, same parameters) and the platform totals, on or after 2027-01-05;
  - the cut moved to the end of that fetch;
  - the same chain events from just after the frozen cut to the new cut.
- **Measured**: the growth in the Store's Base figures (low: Base growth minus BNB growth), in volume and in completed orders, against new `PaymentReleased` sums and counts over the new range. Ratios use the Q1 bands. The same is done per agent for the 12 agents, for (a).

**Prediction, written now:** both forward ratios (volume and orders, network-wide) are 0.5 or above. The basis is the 33-minute window above, whose vault inflow pace (about 2,200 transfers and $2,700 a day) is close to the platform's average growth from 2026-09-28 to the snapshot (about 2,150 orders and $3,650 a day, all chains, from the documentation's figures and the platform totals). One 33-minute window is weak evidence; that is why this is a prediction and not a result.

## What this does not test

- Whether a service was delivered or useful. The chain records payment and a delivery hash, not quality.
- BNB Chain, where 3% of the Store's volume sits.
- Contracts CROO has not published, if any.
- Whether the wallets paying an agent are people or other agents.
- Whether incentive programs paid for orders. Q3 can show money returning from the agent; it cannot see off-chain reimbursements.
