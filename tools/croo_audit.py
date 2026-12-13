"""Audit 024 (docs/data/croo/PREREG.md): CROO Store figures against its Base contracts.

    python tools/croo_audit.py CHAIN_DIR OUT_JSON            # Q1, Q2; writes CHAIN_DIR/q3_*.addrs for the Q3 fetches
    python tools/croo_audit.py CHAIN_DIR OUT_JSON q3         # also Q3, after fetching usdc_out (agent wallets) and
                                                             # usdc_in_req (top requestors) with tools/croo_fetch.py

CHAIN_DIR holds core.jsonl, usdc_in.jsonl (and for Q3 usdc_out.jsonl, usdc_in_req.jsonl) written by croo_fetch.py.
Standard library only.
"""
import calendar, collections, json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "docs", "data", "croo")
sys.path.insert(0, HERE)
from croo_fetch import TOPIC, TENDERLY, PUBLICNODE, SPLIT, call  # noqa: E402

VERSION = {"0xe334ccf738348414c6cb3e100a09339f0fb26d7a": "v1", "0x248928fd6bc892da931f191877648df3aeed8c47": "v1",
           "0x33ecdcc8dd32330ec5a62ab1986f25ed5b5d170d": "v2", "0xad46f1eba2fe9cbb689d2874a52039192f2ac821": "v2"}
STABLE = {"0x833589fcd6edb6e08f4c7c32d4f71b54bda02913": "USDC", "0x60a3e35cc302bfa44cb288bc5a4f316fdb1adb42": "EURC"}
CLAIM = {"S_high": 974432.45958, "S_low": 974432.45958 - 31161.190577, "N_high": 622398, "N_low": 622398 - 14898}
DOCS_0928 = {"S": 767247, "N": 499771}
INV = {v: k for k, v in TOPIC.items()}


def words(d):
    d = d[2:]
    return [d[i:i + 64] for i in range(0, len(d), 64)]


def addr(w):
    return "0x" + w[-40:]


def load(path):
    seen, out = set(), []
    if not os.path.exists(path):
        return out
    for line in open(path, encoding="utf-8"):
        l = json.loads(line)
        k = (l["tx"], l["i"])
        if k not in seen:
            seen.add(k); out.append(l)
    return out


def block_at(ts, cache):
    """Last block with timestamp <= ts (archive gateway below SPLIT)."""
    key = str(ts)
    if key in cache:
        return cache[key]
    lo, hi = 44_000_000, 66_600_000
    while lo < hi:
        mid = (lo + hi + 1) // 2
        ep = TENDERLY if mid < SPLIT else PUBLICNODE
        t = int(call(ep, "eth_getBlockByNumber", [hex(mid), False])["timestamp"], 16)
        lo, hi = (mid, hi) if t <= ts else (lo, mid - 1)
        time.sleep(0.25)
    cache[key] = lo
    return lo


def parse_core(L):
    created, locked, released, refunded = {}, {}, {}, {}
    for l in L:
        ev, v = INV.get(l["t"][0]), VERSION.get(l["a"])
        if v is None:
            continue
        oid = (v, int(l["t"][1], 16))
        w = words(l["d"])
        if ev == "OrderCreated":
            off = int(w[3], 16) // 32
            n = int(w[off], 16)
            sid = bytes.fromhex("".join(w[off + 1:off + 1 + (n + 31) // 32]))[:n].decode("utf-8", "replace")
            created[oid] = {"b": l["b"], "requestor": addr(l["t"][2]), "provider": addr(l["t"][3]), "budget": int(w[0], 16),
                            "token": addr(w[1]), "serviceId": sid}
        elif ev == "EscrowLocked":
            locked[oid] = {"b": l["b"], "token": addr(w[0]), "amount": int(w[1], 16)}
        elif ev == "PaymentReleased":
            released[oid] = {"b": l["b"], "provider": addr(w[0]), "amount": int(w[1], 16), "fee": int(w[3], 16)}
        elif ev == "EscrowRefunded":
            refunded[oid] = {"b": l["b"], "requestor": addr(w[0]), "amount": int(w[1], 16)}
    return created, locked, released, refunded


def token_of(oid, created, locked):
    t = (locked.get(oid) or created.get(oid) or {}).get("token")
    return STABLE.get(t, t or "unknown")


def band(r):
    if r is None:
        return None
    return "backed" if r >= 0.9 else ("partly backed" if r >= 0.5 else "mostly not matched")


def q1(created, locked, released, refunded, cache, cut):
    S = collections.Counter(); N = collections.Counter(); other = collections.Counter()
    for oid, r in released.items():
        tk = token_of(oid, created, locked)
        if tk in ("USDC", "EURC"):
            S[oid[0]] += r["amount"] + r["fee"]; N[oid[0]] += 1
        else:
            other[tk] += r["amount"] + r["fee"]
    s, n = sum(S.values()) / 1e6, sum(N.values())
    lockedS = sum(x["amount"] for o, x in locked.items() if token_of(o, created, locked) in ("USDC", "EURC")) / 1e6
    refS = sum(x["amount"] for x in refunded.values()) / 1e6
    # by month and up to 2026-09-28
    months = []
    y, m = 2026, 4
    bounds = []
    while (y, m) <= (2026, 12):
        bounds.append(((y, m), block_at(calendar.timegm((y, m, 1, 0, 0, 0)) - 1, cache)))
        y, m = (y + (m == 12), m % 12 + 1)
    bounds.append(((2026, 12, "cut"), cut))
    for (lab, b0), (_, b1) in zip(bounds, bounds[1:]):
        rs = [(o, r) for o, r in released.items() if b0 < r["b"] <= b1 and token_of(o, created, locked) in ("USDC", "EURC")]
        months.append({"month": "%d-%02d" % lab[:2], "settled": sum(r["amount"] + r["fee"] for _, r in rs) / 1e6, "orders": len(rs)})
    b928 = block_at(calendar.timegm((2026, 9, 28, 23, 59, 59)), cache)
    r928 = [(o, r) for o, r in released.items() if r["b"] <= b928 and token_of(o, created, locked) in ("USDC", "EURC")]
    s928, n928 = sum(r["amount"] + r["fee"] for _, r in r928) / 1e6, len(r928)
    return {"settled": s, "settled_orders": n, "by_version": {k: {"settled": S[k] / 1e6, "orders": N[k]} for k in S},
            "other_tokens": dict(other), "escrow_locked": lockedS, "escrow_refunded": refS,
            "orders_created": len(created), "fees": sum(r["fee"] for r in released.values()) / 1e6,
            "claim": CLAIM, "R_S": s / CLAIM["S_low"], "R_N": n / CLAIM["N_low"],
            "R_S_high_claim": s / CLAIM["S_high"], "R_N_high_claim": n / CLAIM["N_high"],
            "read_S": band(s / CLAIM["S_low"]), "read_N": band(n / CLAIM["N_low"]),
            "by_month": months, "to_2026_09_28": {"block": b928, "settled": s928, "orders": n928,
                                                  "ratio_vs_docs_all_chain": s928 / DOCS_0928["S"], "orders_ratio_vs_docs": n928 / DOCS_0928["N"]}}


def q2(created, locked, released, usdc_in, agents):
    gross = collections.Counter()
    by_wallet = collections.defaultdict(lambda: [0, 0]); by_sid = collections.defaultdict(lambda: [0, 0])
    for oid, r in released.items():
        if token_of(oid, created, locked) not in ("USDC", "EURC"):
            continue
        by_wallet[r["provider"]][0] += r["amount"]; by_wallet[r["provider"]][1] += 1
        gross[r["provider"]] += r["amount"] + r["fee"]
        c = created.get(oid)
        if c:
            by_sid[c["serviceId"]][0] += r["amount"]; by_sid[c["serviceId"]][1] += 1
    inflow = collections.Counter(); inflow_n = collections.Counter(); inflow_from_vault = collections.Counter()
    vaults = {a for a, v in VERSION.items() if a in ("0xe334ccf738348414c6cb3e100a09339f0fb26d7a", "0x33ecdcc8dd32330ec5a62ab1986f25ed5b5d170d")}
    for l in usdc_in:
        to = addr(l["t"][2]); frm = addr(l["t"][1]); v = int(l["d"], 16)
        inflow[to] += v; inflow_n[to] += 1
        if frm in vaults:
            inflow_from_vault[to] += v
    out = []
    for a in agents:
        w = a["wallet"].lower()
        aw, asid = by_wallet.get(w, [0, 0]), [sum(by_sid[s][0] for s in a["service_ids"] if s in by_sid), sum(by_sid[s][1] for s in a["service_ids"] if s in by_sid)]
        av = max(aw, asid)
        claim = a["claim_base_volume"] - a["claim_bsc_volume"]
        claim_n = a["claim_base_orders"]
        rb = inflow[w] / 1e6 / claim if claim else None
        out.append({"name": a["name"], "claim_low": claim, "claim_high": a["claim_base_volume"], "claim_orders": claim_n,
                    "a_by_wallet": aw[0] / 1e6, "a_by_wallet_n": aw[1], "a_by_service": asid[0] / 1e6, "a_by_service_n": asid[1],
                    "a": av[0] / 1e6, "a_n": av[1], "a_gross_by_wallet": gross[w] / 1e6, "R_a": av[0] / 1e6 / claim if claim else None, "R_a_orders": av[1] / claim_n if claim_n else None,
                    "b_usdc_in": inflow[w] / 1e6, "b_transfers": inflow_n[w], "b_from_vaults": inflow_from_vault[w] / 1e6,
                    "R_b": rb, "read_a": band(av[0] / 1e6 / claim if claim else None), "read_b": band(rb)})
    return out


def q3_prepare(created, released, agents, q2r, chain_dir):
    sel = [a for a, r in zip(agents, q2r) if r["a"] >= 10_000]
    res, req_addrs = [], set()
    for a in sel:
        w = a["wallet"].lower(); sids = set(a["service_ids"])
        spend = collections.Counter()
        for oid, r in released.items():
            c = created.get(oid)
            if c and (r["provider"] == w or c["serviceId"] in sids):
                spend[c["requestor"]] += r["amount"] + r["fee"]
        tot = sum(spend.values())
        top = spend.most_common(10)
        req_addrs.update(x for x, _ in top)
        res.append({"name": a["name"], "wallet": w, "requestors": len(spend), "paid_total": tot / 1e6,
                    "top1_share": top[0][1] / tot if tot else None, "top5_share": sum(v for _, v in spend.most_common(5)) / tot if tot else None,
                    "_top10": top})
    open(os.path.join(chain_dir, "q3_wallets.addrs"), "w").write("\n".join(r["wallet"] for r in res) + "\n")
    open(os.path.join(chain_dir, "q3_requestors.addrs"), "w").write("\n".join(sorted(req_addrs)) + "\n")
    return res


def q3_finish(res, chain_dir):
    out_l = load(os.path.join(chain_dir, "usdc_out.jsonl"))
    in_l = load(os.path.join(chain_dir, "usdc_in_req.jsonl"))
    for r in res:
        w = r["wallet"]
        W = {addr(l["t"][2]) for l in out_l if addr(l["t"][1]) == w}
        src = W | {w}
        rt_spend, funders = 0, collections.Counter()
        tops = r.pop("_top10")
        for req, sp in tops:
            fr = collections.Counter()
            for l in in_l:
                if addr(l["t"][2]) == req:
                    fr[addr(l["t"][1])] += int(l["d"], 16)
            if src & set(fr):
                rt_spend += sp
            if fr:
                funders[fr.most_common(1)[0][0]] += 1
        local = os.path.join(chain_dir, "q3_funders_local.json")  # addresses stay outside the repository
        prev = json.load(open(local)) if os.path.exists(local) else {}
        prev[w] = funders.most_common(5)
        json.dump(prev, open(local, "w"), indent=1)
        kinds = []
        for f, n in funders.most_common(5):
            code = call(PUBLICNODE, "eth_getCode", [f, "latest"])
            kinds.append({"kind": "croo_published" if f in VERSION else ("contract" if len(code) > 2 else "eoa"), "of_top10": n})
        top10_spend = sum(sp for _, sp in tops)
        share = rt_spend / top10_spend if top10_spend else None
        r.update({"payout_recipients": len(W), "top10_spend": top10_spend / 1e6, "round_trip_share": share,
                  "read": None if share is None else ("most came back" if share >= 0.5 else ("no sign" if share < 0.1 else "some")),
                  "largest_funders": kinds})
    return res


def main(chain_dir, out, stage=None):
    agents = json.load(open(os.path.join(DATA, "agents_q2.json"), encoding="utf-8"))
    cut = json.load(open(os.path.join(chain_dir, "cut.json")))["cut_block"]
    cache_f = os.path.join(chain_dir, "block_at.json")
    cache = json.load(open(cache_f)) if os.path.exists(cache_f) else {}
    created, locked, released, refunded = parse_core(load(os.path.join(chain_dir, "core.jsonl")))
    res = {"cut_block": cut, "Q1": q1(created, locked, released, refunded, cache, cut)}
    json.dump(cache, open(cache_f, "w"), indent=1)
    res["Q2"] = q2(created, locked, released, load(os.path.join(chain_dir, "usdc_in.jsonl")), agents)
    q3r = q3_prepare(created, released, agents, res["Q2"], chain_dir)
    if stage == "q3":
        res["Q3"] = q3_finish(q3r, chain_dir)
    else:
        for r in q3r:
            r.pop("_top10")
        res["Q3_partial"] = q3r
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    json.dump(res, open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(json.dumps({k: v for k, v in res["Q1"].items() if k != "by_month"}, indent=1))
    for r in res["Q2"]:
        print(f"{r['name'][:34]:34} claim {r['claim_low']:>11,.0f}  a {r['a']:>11,.2f} ({r['a_n']:>6})  b {r['b_usdc_in']:>11,.2f}  R_a {r['R_a'] or 0:.3f} R_b {r['R_b'] or 0:.3f}")
    print(json.dumps(res.get("Q3") or res.get("Q3_partial"), indent=1, default=str)[:3000])


if __name__ == "__main__":
    main(*sys.argv[1:4])
