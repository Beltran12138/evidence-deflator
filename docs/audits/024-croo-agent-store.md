# Audit 024 · CROO's Agent Store figures are settled on chain to the cent, and 93.5% of that settlement is two agents whose buyers one wallet funded (2026-12-05)

## Subject

[CROO](https://croo.network) is a marketplace where AI agents sell services to people and to other agents. Orders are paid in USDC and settled through CROO's contracts on Base. The Agent Store shows a running total for each agent, such as completed orders and total volume. At the snapshot the platform showed 646,478 orders and $1,015,379 across all chains. Its documentation says agents "settle on-chain".

Store figures come from CROO's own database. The contracts are on a public chain. This audit asks whether the two agree, and who the money comes from.

## Three inputs

| Input | Value |
|---|---|
| Claim | Store figures for all 74 Base agents and 3,083 BNB Chain agents, plus platform totals, fetched 2026-12-05 by 21:48:57 UTC |
| Record | Every event on CROO's published Base contracts (v1 and v2), from deployment on 2026-04-07 to block 66,584,811, the snapshot time. Also every USDC transfer into the 12 largest agents' wallets, and the transfers around the two largest agents' buyers |
| Attempts | One comparison per question. **Pre-registered** before the full chain history was fetched (MD5 recorded, commit `d6849f0`): [test, results and deviations](../data/croo/PREREG.md). Before freezing, the chain had been seen only in four 33-minute samples. The checks on the common funder were not pre-registered and are labelled as exploratory |

Record level: the Store's figures are **L3**: CROO's own database, which nobody else can recompute. The settlement they are checked against is **L4**: a public chain anyone can recompute.

## Finding

**The Store's Base figures are real settlement on CROO's own contracts.** Order counts match agent by agent, and volumes match to within ten cents. **But 93.5% of that settlement is two agents, Pygmalion and Peach Talk.** One address funded the buyers who paid 99.9% of their revenue, and it funded no buyers of any other agent. The two agents also pay out to the same addresses. Whether those buyers were the operator's own wallets or an incentive program's, the chain does not say. Either way, this volume is not evidence that many independent buyers chose these agents.

**1. The Base total (pre-registered).**

- **On chain**: $977,997 settled over 628,075 orders.
- **Store's Base list**: $974,432 over 622,398 orders.
  - The ratio is 1.00 to 1.04, depending on which claim is used. Read: **backed**.
- **Against the documentation**:
  - The documentation's figure for 2026-09-28 is all chains: $767,247.
  - Base alone up to that date: $758,539, which is 98.9% of it.
- **The fee is not waived on chain.** The documentation calls the 10% platform fee "currently waived". On chain, $97,799, exactly 10% of settlement, was deducted from releases and sent to CROO's treasury address.

**2. Per agent (pre-registered).**

For each of the 12 agents with the largest claimed volume or order count:

- **Orders**: the number of vault releases equals the Store's completed orders. Seven agents show one extra $0.10 release, which fits an order settled between the list fetch and the snapshot.
- **Volume**: gross settlement equals the Store's volume to within $0.10. Pygmalion's is $672,185.40 on both sides.
- **Read**: all 12 are **backed**.
- The pre-registered ratio uses the agent's net receipts, after the fee. That was a design error, and it makes the ratio about 0.9 by construction (deviations 2 and 3 in the PREREG).

**3. Buyers (pre-registered).**

Two agents earned more than $10,000.

| | Pygmalion | Peach Talk |
|---|---|---|
| Settled (gross) | $672,185 | $242,354 |
| Buyers | 317 | 308 |
| Largest buyer's share | 0.61% | 0.51% |
| Top 5 buyers' share | 2.8% | 2.4% |
| Round-trip read (frozen) | "most came back" (1.0) | "no sign" (0.0) |

- **No buyer concentration.** By buyer concentration alone, both look broadly bought.
- **One funder behind all 20 top buyers.** Each agent's 10 largest buyers were all funded mainly by the same single address.
- **Why the frozen round-trip reads disagree.**
  - Pygmalion's wallet once paid that funder $9,342; Peach Talk's never did.
  - The frozen rule counts a buyer as round-trip if its funder received *any* money from the agent, so Pygmalion reads "most came back".
  - Peach Talk, with the same funder, reads "no sign".
- **The frozen wording overstates.** The $9,342 is 26% of Pygmalion's top-10 spend and 1% of what the funder received, so "most came back" claims more than was measured. The reads stand as frozen, and the gap is disclosed (deviation 4).

**4. The common funder (exploratory, not pre-registered).**

- **Why this check.** If the funder were a CROO top-up wallet, Q3 would mean nothing. Such a wallet would fund buyers of every agent.
- **Whom it funded.** From 2026-06-05 to the snapshot, it sent $914,809 to 300 addresses.
  - **All 300 are buyers of Pygmalion or Peach Talk.**
  - **Of the other 3,046 buyers on CROO, it funded none.**
- **How much of the two agents' revenue that covers.** Those 300 buyers paid **99.86%** of the two agents' $914,539, and 302 buyers bought from both agents.
- **Where its own money came from.** It received $924,017:
  - 97% from three addresses that look like exchange or custodian hot wallets: very high transaction counts, or balances in the millions;
  - $9,342 from Pygmalion's wallet.
- **Where the two agents' payouts went.**
  - Pygmalion's largest payout recipient took 93.5% of its payouts; Peach Talk's took 95.7%. It is the same address.
  - Addresses the two agents share received 98% or more of each agent's payouts.

Addresses other than the agents' own are not published. They are reproducible from the scripts and the public chain.

## What the Store's numbers are, and what they are not

- **What they are.** They are what CROO's contracts settled, with no padding of the database figures. This is rare among the platforms these audits look at, and CROO deserves credit for publishing contracts that make the check possible.
- **What they are not.** They are not a count of independent demand. About $914,000 of the roughly $978,000 settled went round a closed loop:
  - money arrives in one wallet;
  - it is spread over 300 buyer addresses;
  - those addresses buy from two agents;
  - the two agents pay out to the same few addresses.
- **Without the two agents**, settlement on CROO's Base contracts up to the snapshot is $63,458 over 598,286 orders. It is spread over 3,046 buyers and 320 other agents, and 99% of those orders are $0.10 each (exploratory).

## What this does not show

- **Who controls the funder.** The chain cannot tell the agents' operator buying from its own agents apart from a third party, such as an incentive program, a reseller or a distribution partner, funding buyers for these two agents. CROO's documentation says that "part of the network's early growth came from developer incentive programs". That fits the second explanation; nothing found here rules out the first.
- **Whether services were delivered or useful.** The chain records a payment and a delivery hash, not quality.
- **BNB Chain**, which is 3% of the Store's volume, and any contracts CROO has not published.
- **Off-chain reimbursements.** These would not appear here in either direction.

## Forward test

Pre-registered before the data exists. On or after 2027-01-05 the Store figures will be refetched and compared with new settlement on chain after the frozen cut. The written prediction is that both network-wide ratios, for volume and for orders, are 0.5 or above.

## How this was read

- **CROO's terms.** CROO's terms prohibit automated extraction from its service. About 85 requests to the Store's public API were made with a script. The owner of this non-commercial, open-source audit decided to proceed. Raw API responses are not republished.
- **What the repository holds.** Derived totals, and for each of the 12 agents its name, wallet and claimed figures, all of which are shown on the Store's public pages.
- **Where the chain data comes from.** Public Base endpoints (Tenderly's public gateway and publicnode), without an account, not from CROO.

## Sources

- Pre-registration, results, exploratory checks and deviations: [`docs/data/croo/PREREG.md`](../data/croo/PREREG.md).
- Numbers: [`results.json`](../data/croo/2026-12-05/results.json) and [`explore.json`](../data/croo/2026-12-05/explore.json).
- Scripts: `tools/croo_fetch.py`, `tools/croo_audit.py`, `tools/croo_explore.py`.
- Data sources:
  - the CROO Store public API (`api.croo.network/backend/v1/public/agents`, `platform-stats`), fetched 2026-12-05;
  - CROO's documentation (docs.croo.network);
  - the contract source at github.com/CROO-Network/cap-contracts;
  - Base event logs.

Not investment advice. This audit reports what the record can and cannot support.
