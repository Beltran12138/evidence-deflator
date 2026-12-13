"""Audit 024, exploratory (not pre-registered; see "Exploratory checks" in docs/data/croo/PREREG.md).

    python tools/croo_explore.py CHAIN_DIR EXPLORE_DIR OUT_JSON

Run after croo_audit.py ... q3. Takes the largest funder of the Q3 agents' top buyers (from CHAIN_DIR/q3_funders_local.json)
and, from EXPLORE_DIR/usdc_out.jsonl and usdc_in.jsonl (croo_fetch.py usdc_out=/usdc_in= on that one address, from the v2
vault deployment block 46,331,332 to the cut), asks whom it paid and who paid it. Also: where the two agents' payouts went,
and how many buyers they share. Addresses other than the agents' own (published by CROO) are not written to OUT_JSON.
Standard library only.
"""
import collections, json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from croo_fetch import PUBLICNODE, USDC, call  # noqa: E402
from croo_audit import addr, load, parse_core  # noqa: E402

PYG = "0xb2cf562c0b8ffb5678cf000f710058e54c5fab23"
PEA = "0x384c867b23cc7f3cb6995a086413fa40f9172176"
PP = {PYG, PEA}


def transfers(path):
    seen = set()
    for l in load(path):
        k = (l["tx"], l["i"])
        if k not in seen:
            seen.add(k)
            yield l["b"], addr(l["t"][1]), addr(l["t"][2]), int(l["d"], 16)


def profile(a):
    code = call(PUBLICNODE, "eth_getCode", [a, "latest"]); time.sleep(1)
    nonce = int(call(PUBLICNODE, "eth_getTransactionCount", [a, "latest"]), 16); time.sleep(1)
    bal = int(call(PUBLICNODE, "eth_call", [{"to": USDC, "data": "0x70a08231" + "0" * 24 + a[2:]}, "latest"]), 16); time.sleep(1)
    return {"kind": "contract" if len(code) > 2 else "eoa", "code_bytes": (len(code) - 2) // 2, "nonce": nonce, "usdc_balance_now": round(bal / 1e6)}


def main(chain_dir, explore_dir, out):
    created, locked, released, refunded = parse_core(load(os.path.join(chain_dir, "core.jsonl")))
    funders = json.load(open(os.path.join(chain_dir, "q3_funders_local.json")))
    F = {v[0][0] for v in funders.values()}
    assert len(F) == 1, "the two agents' top buyers do not share one largest funder"
    F = F.pop()

    prov_of = collections.defaultdict(set)  # requestor -> providers it paid (settled orders)
    paid = collections.Counter()  # (requestor, provider) -> gross
    for oid, r in released.items():
        c = created.get(oid)
        if c:
            prov_of[c["requestor"]].add(r["provider"])
            paid[(c["requestor"], r["provider"])] += r["amount"] + r["fee"]
    pp_req = {q for q, s in prov_of.items() if s & PP}
    other_req = set(prov_of) - pp_req

    out_t = [t for t in transfers(os.path.join(explore_dir, "usdc_out.jsonl")) if t[3] > 0]
    in_t = [t for t in transfers(os.path.join(explore_dir, "usdc_in.jsonl")) if t[3] > 0]
    zero_out = sum(1 for t in transfers(os.path.join(explore_dir, "usdc_out.jsonl")) if t[3] == 0)
    recips = collections.Counter()
    for b, f, t, a in out_t:
        recips[t] += a
    kind = lambda t: "agent_buyer_pygmalion_or_peach_only" if prov_of.get(t, set()) and prov_of[t] <= PP else (
        "buyer_of_other_agents" if prov_of.get(t) else "not_a_buyer")
    by_kind = collections.defaultdict(lambda: {"recipients": 0, "usd": 0.0})
    for t, a in recips.items():
        by_kind[kind(t)]["recipients"] += 1
        by_kind[kind(t)]["usd"] += a / 1e6

    funded = set(recips)
    per_agent = {}
    for p, name in ((PYG, "Pygmalion"), (PEA, "Peach Talk")):
        tot = sum(v for (q, pr), v in paid.items() if pr == p)
        ff = sum(v for (q, pr), v in paid.items() if pr == p and q in funded)
        nreq = sum(1 for (q, pr) in paid if pr == p)
        per_agent[name] = {"settled_gross": tot / 1e6, "buyers": nreq, "buyers_funded_by_F": sum(1 for (q, pr) in paid if pr == p and q in funded),
                           "share_paid_by_F_funded_buyers": ff / tot}
    pp_total = sum(v for (q, pr), v in paid.items() if pr in PP)
    net_total = sum(r["amount"] + r["fee"] for r in released.values())

    srcs = collections.Counter()
    srcn = collections.Counter()
    for b, f, t, a in in_t:
        srcs[f] += a
        srcn[f] += 1
    sources = []
    dust = [f for f in srcs if srcs[f] < 1e6]  # under $1 in total: dust, typical of address-poisoning spam
    if dust:
        sources.append({"who": "dust senders (under $1 each in total)", "senders": len(dust),
                        "usd": round(sum(srcs[f] for f in dust) / 1e6, 4), "transfers": sum(srcn[f] for f in dust)})
    for f in dust:
        del srcs[f]
    for f, a in srcs.most_common():
        e = {"usd": round(a / 1e6, 2), "transfers": srcn[f]}
        if f in PP:
            e["who"] = "Pygmalion's wallet"
        elif a >= 20_000e6:
            e.update(profile(f))
        else:
            e["who"] = "other"
        sources.append(e)

    # Where the two agents' payouts went (CHAIN_DIR/usdc_out.jsonl holds USDC out of the Q3 agent wallets).
    pay = {p: collections.Counter() for p in PP}
    for b, f, t, a in transfers(os.path.join(chain_dir, "usdc_out.jsonl")):
        if f in PP:
            pay[f][t] += a
    shared = set(pay[PYG]) & set(pay[PEA])
    payouts = {}
    for p, name in ((PYG, "Pygmalion"), (PEA, "Peach Talk")):
        tot = sum(pay[p].values())
        top, top_a = pay[p].most_common(1)[0]
        payouts[name] = {"paid_out": tot / 1e6, "recipients": len(pay[p]), "largest_recipient_share": top_a / tot,
                         "share_to_recipients_shared_with_other_agent": sum(pay[p][x] for x in shared) / tot,
                         "paid_to_F": pay[p][F] / 1e6}
    top_pyg, top_pea = pay[PYG].most_common(1)[0][0], pay[PEA].most_common(1)[0][0]

    res = {
        "range": "v2 vault deployment (block 46,331,332) to the cut (66,584,811)",
        "F": {"identified_as": "largest funder of all 10 top buyers of each Q3 agent", **profile(F),
              "paid_out_usd": sum(a for *_, a in out_t) / 1e6, "paid_out_transfers": len(out_t), "recipients": len(recips),
              "zero_value_transfers_excluded": zero_out,
              "recipients_by_kind": dict(by_kind), "received_usd": sum(a for *_, a in in_t) / 1e6, "received_transfers": len(in_t),
              "first_block_out": min(b for b, *_ in out_t), "last_block_out": max(b for b, *_ in out_t)},
        "buyers": {"pygmalion_or_peach": len(pp_req), "pygmalion_or_peach_funded_by_F": len(pp_req & funded),
                   "other_agents": len(other_req), "other_agents_funded_by_F": len(other_req & funded),
                   "shared_between_pygmalion_and_peach": sum(1 for q in pp_req if prov_of[q] >= PP)},
        "per_agent": per_agent,
        "pygmalion_plus_peach_share_of_network_settled": pp_total / net_total,
        "pygmalion_plus_peach_settled_share_paid_by_F_funded_buyers": sum(v for (q, pr), v in paid.items() if pr in PP and q in funded) / pp_total,
        "sources_of_F": sources,
        "payouts": payouts,
        "largest_payout_recipient_is_the_same_address": top_pyg == top_pea,
    }
    json.dump(res, open(out, "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:4])
