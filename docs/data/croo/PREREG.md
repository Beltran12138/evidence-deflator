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

## Results

Written 2026-12-13 after Q1–Q3 were run on the frozen cut. Everything above this heading is unchanged since the freeze (commit `d6849f0`, MD5 `26d51ae190716ffa1ad07ca5499e1571`). Numbers: [`2026-12-05/results.json`](2026-12-05/results.json) (Q1–Q3) and [`2026-12-05/explore.json`](2026-12-05/explore.json) (exploratory checks). Scripts: `tools/croo_fetch.py`, `tools/croo_audit.py`, `tools/croo_explore.py`, all written after the freeze. Q4 is pending until 2027-01-05.

### Data

- **Cut**: block 66,584,811, the last block at or before 2026-12-05 21:48:57 UTC.
- **Coverage**: every request succeeded after retries. No block range is missing, so none of the totals below is a lower bound.
  - Contract events: 11,776 requests.
  - USDC into the 12 agent wallets: 11,776 requests.
  - USDC out of the two Q3 agents' wallets, and into their 20 largest buyers: 11,776 requests each.
- **Tokens**: every order was paid in USDC; no other token appears.

### Q1 · Base total

- **On chain**: S = **$977,997.06** settled over N = **628,075** orders.
  - The v1 contracts carry $5.07 over 380 orders; everything else is on v2.
- **Against the low claim**: **R_S = 1.037** and **R_N = 1.034**. Against the high claim: 1.004 and 1.009.
- **Read**, for both R_S and R_N: **"the Store's Base figure is backed by settlement on CROO's published contracts."**
- **Escrow**:
  - Orders created: 632,263.
  - Locked: $980,713.80.
  - Refunded: $2,712.53.
  - Platform fees in `PaymentReleased`: **$97,799.20, which is 10.0% of S**. The documentation calls the 10% fee "currently waived". On chain it is deducted from every release and sent to the treasury address.
- **Up to the last block of 2026-09-28** (51,925,326): $758,539 over 494,153 orders, **0.989** of the documentation's all-chain $767,247 and 499,771.
- **By month**:

| Month | Settled ($) | Orders |
|---|---|---|
| 2026-04 | 0.07 | 355 |
| 2026-05 | 631 | 214 |
| 2026-06 | 103,043 | 66,454 |
| 2026-07 | 343,224 | 227,807 |
| 2026-08 | 194,712 | 124,220 |
| 2026-09 | 125,049 | 80,604 |
| 2026-10 | 111,426 | 65,272 |
| 2026-11 | 83,354 | 53,779 |
| 2026-12 (to the cut) | 16,558 | 9,370 |

### Q2 · per agent

- **Orders**: for all 12 agents, the count of vault releases equals the Store's completed orders. Seven agents have one more release than the Store list shows; each extra release is worth $0.10, which fits an order settled between the list fetch and the cut.
- **Volume**: providerAmount plus fee (gross) equals the agent's Base-list volume to within $0.10. For Pygmalion this is $672,185.40 on both sides, and for Peach Talk $242,354.00.
- **(a) is net of the 10% fee, by the frozen definition.** R_a is therefore about 0.90 for every agent the BNB list does not reduce, and 0.93 to 0.96 for the five it does.
- **Reads**:
  - R_a: **"backed" for all 12**. For Polymarket Broker, R_a = 4,921.74 / 5,468.60, which is exactly 0.9. The script printed "partly backed" because floating-point arithmetic gave 0.8999999999999999. The frozen rule (0.9 or above) is applied here (Deviation 3).
  - R_b: "backed" for all 12, from 0.900 to 1.218.
    - The Hyperliquid Vault agent received $1,499.80 outside the vault, which is why its R_b is 1.218.
    - Peach Talk received $300 outside the vault.
    - The other ten received nothing outside the vault.

| Agent | Base list volume ($) | Vault gross ($) | Store orders | Vault releases | R_a | R_b |
|---|---|---|---|---|---|---|
| Pygmalion - AI KOL Agent & Studio | 672,185.40 | 672,185.40 | 13,715 | 13,715 | 0.927 | 0.927 |
| Peach Talk | 242,354.00 | 242,354.00 | 16,074 | 16,074 | 0.941 | 0.942 |
| Polymarket Smart Wallet Tracker | 8,519.40 | 8,519.50 | 85,194 | 85,195 | 0.900 | 0.900 |
| AlphaTrack | 7,907.76 | 7,907.86 | 79,173 | 79,174 | 0.961 | 0.961 |
| Hyperliquid Vault Strategy Intelligence Agent | 6,142.00 | 6,142.10 | 61,420 | 61,421 | 0.958 | 1.218 |
| SwapGod | 6,010.40 | 6,010.50 | 60,104 | 60,105 | 0.956 | 0.956 |
| OpsPilot | 5,508.80 | 5,508.90 | 55,088 | 55,089 | 0.900 | 0.900 |
| Polymarket Broker | 5,468.60 | 5,468.60 | 54,686 | 54,686 | 0.900 | 0.900 |
| AdPilot | 4,449.40 | 4,449.50 | 44,494 | 44,495 | 0.900 | 0.900 |
| Polymind | 3,479.10 | 3,479.10 | 34,791 | 34,791 | 0.900 | 0.900 |
| DCA Signal AI Agent | 3,329.40 | 3,329.40 | 33,294 | 33,294 | 0.900 | 0.900 |
| SwapCat | 3,132.90 | 3,133.00 | 31,329 | 31,330 | 0.900 | 0.900 |

### Q3 · buyers

Two agents have (a) of $10,000 or more: Pygmalion and Peach Talk.

| | Pygmalion | Peach Talk |
|---|---|---|
| Distinct requestors | 317 | 308 |
| Top-1 share of spend | 0.61% | 0.51% |
| Top-5 share of spend | 2.82% | 2.41% |
| Top-10 spend | $36,120 | $11,128 |
| Addresses the agent's wallet paid (W) | 8 | 7 |
| Round-trip share | **1.0** | **0.0** |
| Read (frozen wording) | "most of the money the agent's largest buyers paid came back from the agent's own payouts" | "no sign of round-tripping among its largest buyers" |
| Largest funder of each top-10 requestor | the same EOA for all 10 | the same EOA for all 10 |

- **The same funder for all 20.** The largest funder of every one of the 20 requestors is a single externally owned address. It is not a contract and not an address CROO publishes. Following the frozen rule, it is not named.
- **Why the two agents read differently.** Pygmalion's wallet paid that funder once, $9,342, so the funder is in Pygmalion's W, and every one of Pygmalion's top 10 counts as round-trip. Peach Talk's wallet never paid it, so the same funder gives Peach Talk 0.0.
- **The wording overstates what was measured.** The frozen rule asks only whether a buyer received any USDC from the agent's wallet or from W, not how much. What was measured is that the largest buyers' funder once received $9,342 from the agent: 26% of the top-10 spend, and 1.0% of everything that funder received. "Most of the money came back" says more than that. The read is kept as frozen and this gap is disclosed (Deviation 4).

### Exploratory checks (not pre-registered)

Run after Q3, to test one explanation that would make Q3 harmless: that the common funder is a CROO top-up wallet. The Store's front end has top-up and custodial-withdrawal endpoints, and such a wallet would fund buyers of every agent. The checks first covered the latest four weeks (blocks 55,000,000 to the cut), then the whole v2 range (block 46,331,332 to the cut). The full-range figures are:

- **Whom the funder paid.**
  - It sent **$914,808.90** in 29,319 non-zero USDC transfers to **300 addresses**, from 2026-06-05 to 2026-12-05.
  - **Every one of the 300 is a requestor of Pygmalion, Peach Talk or both.**
  - Of the other 3,046 requestors on CROO, it funded **none**.
  - A CROO-wide top-up wallet is therefore ruled out for this address.
  - Not counted: 6,915 zero-value transfers recorded as "from" the funder. These are typical of address-poisoning spam, which does not need the sender's key.
- **How much of the two agents' revenue those buyers paid.**
  - Pygmalion and Peach Talk have 323 requestors between them, and the funder funded 300 of them.
  - Those 300 paid **99.86%** of the two agents' settled $914,539: 99.82% for Pygmalion and 99.97% for Peach Talk.
  - The two agents are **93.5%** of all settlement on CROO's Base contracts.
  - 302 requestors bought from both agents.
- **Where the funder's money came from.** It received $924,017 in non-zero USDC:
  - $697,012 in 59 transfers from an EOA with nonce 2,705,333 and no USDC balance;
  - $191,916 in 18 transfers from an EOA with nonce about 122,000 holding about $1.9 million in USDC;
  - $25,746 in 3 transfers from a 209-byte contract holding about $10 million in USDC;
  - $9,342 in 1 transfer from Pygmalion's wallet;
  - plus 120 dust transfers totalling under one cent.
  - The three large senders look like exchange or custodian hot wallets. They are not identified.
  - The funder's own nonce (about 29,900) is close to its number of USDC payments, so it appears to do little else.
- **Where the two agents' payouts went.**
  - Pygmalion's wallet paid out $602,834 to 8 addresses. The largest recipient took 93.5%.
  - Peach Talk's wallet paid out $217,940 to 7 addresses. The largest recipient took 95.7%.
  - **The largest recipient is the same address for both.** Recipients shared by the two agents took 98.4% of Pygmalion's payouts and 99.9% of Peach Talk's.

What this shows and does not show:

- **It shows** that, on chain, one address funded almost all the buyers of the two agents that make up 93.5% of CROO's Base settlement, and that the two agents pay out to the same addresses.
- **It does not show** who controls the funder. Two explanations fit equally:
  - the agents' operator buying from its own agents;
  - a third party, such as an incentive program, a reseller or a distribution partner, funding buyers for these two agents only.
- The chain cannot tell these apart. The documentation's own note that "part of the network's early growth came from developer incentive programs" is consistent with the second.

### Deviations

1. **The low claim is too low.** The pre-registration subtracted each agent's BNB-list figure in case the Base list counted both chains. The vault gross matches the Base list exactly, including for Pygmalion, whose BNB-list figure is $19,350. So the Base list appears to be Base-only, and the "high" claim is the right comparison. Ratios are reported against both, and every read is the same either way.
2. **(a) is net, the claim is gross.** The frozen definition of (a) uses providerAmount, which is net of the 10% fee, while the Store's volume is gross. This was a design error: it caps R_a at about 0.9. The gross figure (`a_gross_by_wallet`) was added to the script after the freeze and is reported next to it. The reads use (a) as frozen.
3. **Floating point.** Polymarket Broker's R_a is exactly 0.9 but computed as 0.8999999999999999, and the script's band label says "partly backed". The frozen rule (0.9 or above) is applied, giving "backed"; `results.json` is left as the script wrote it.
4. **Q3's round-trip rule ignores amounts.** As written, one transfer of any size from the agent to a buyer's funder counts the buyer as round-trip. The frozen wording for 0.5 or above ("most of the money … came back") claims an amount the rule never measured. The read is kept and the amounts are reported next to it.
5. **Exploratory checks.** The funder checks above were not pre-registered. They were designed after Q3 was known, to test an alternative explanation, and they are reported as exploratory. They name no address other than the agents' own.
6. **Local freeze only.** This file was committed locally and its MD5 recorded before the full chain fetch, but it was not published before Q1–Q3 were run. For Q4 the public timestamp is the push of this branch, which precedes every new block used.
7. **Before the freeze, Q2 and Q3 had not been computed, and Q1 had been seen only in samples** (listed above).
