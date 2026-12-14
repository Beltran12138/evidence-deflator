"""Audit 027: famous people's Hyperliquid wallets, attributed only by their own statements.

Reads the saved raw data (tweets from X's syndication endpoint, Hyperliquid `referral` and
`portfolio` responses, the ENS lookup) and writes results.json. Scoring is hl_wallet.check,
unchanged, with picked_from=3 (docs/data/celebwallets/PREREG.md).

    python tools/celeb_wallets_audit.py --raw DIR --out docs/data/celebwallets/2026-12-14/results.json
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import hl_wallet as H  # noqa: E402

WALLETS = [
    {"person": "Flood", "x": "ThinkingUSD", "address": "0xda744273f80b22412417f7cfe0503f3d721f987d",
     "rule": "1: posted the address", "tweets": ["2121838839765635395"]},
    {"person": "James Wynn", "x": "JamesWynnReal", "address": "0x5078c2fbea2b2ad61bc840bc023e35fce56bedb6",
     "rule": "3: promotes referral code WYNN, which this address owns", "tweets": ["2069355742260273331"], "code": "WYNN"},
    {"person": "Machi Big Brother", "x": "machibigbrother", "address": "0x020ca66c30bec2c4fe3861a94e4db4a498a35872",
     "rule": "2: names Machibigbrother.eth, which resolves both ways to this address",
     "tweets": ["1850406016183308454", "1730748533903642658"], "ens": "machibigbrother.eth"},
]
PICKED_FROM = 3


def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = {"picked_from": PICKED_FROM, "bar": round(H.bar(PICKED_FROM), 2), "wallets": []}
    for w in WALLETS:
        addr = w["address"]
        ev = {"tweets": []}
        for tid in w["tweets"]:
            t = load(os.path.join(a.raw, "x", f"tw_{tid}.json"))
            assert t["user"]["screen_name"].lower() == w["x"].lower(), tid
            urls = [u.get("expanded_url") for u in t.get("entities", {}).get("urls", [])]
            ev["tweets"].append({"id": tid, "created_at": t["created_at"], "text": t["text"], "urls": urls})
        if "code" in w:
            ref = load(os.path.join(a.raw, "hl", f"ref_{addr}.json"))
            assert ref["referrerState"]["data"]["code"] == w["code"]
            assert any(w["code"] in (u or "") for t in ev["tweets"] for u in t["urls"])
            ev["referral_code_owned"] = w["code"]
        if "ens" in w:
            ens = load(os.path.join(a.raw, "hl", "ens_machi.json"))
            assert ens["address"].lower() == addr and ens["name"] == w["ens"]
            assert any(w["ens"] in t["text"].lower() for t in ev["tweets"])
            ev["ens"] = w["ens"]
        if w["rule"].startswith("1"):
            assert any(addr in (u or "").lower() for t in ev["tweets"] for u in t["urls"])
        pf = load(os.path.join(a.raw, "hl", f"portfolio_{addr}.json"))
        r = H.check(addr, picked_from=PICKED_FROM, pf=pf)
        rets, _, _, counted = H.weekly_returns(pf)
        pnl = [float(v) for _, v in pf["allTime"]["pnlHistory"]]
        m = sum(x for x, _ in rets) / len(rets)
        var = sorted(((x - m) ** 2 for x, _ in rets), reverse=True)
        desc = {  # descriptive, not pre-registered
            "all_time_pnl_usd": round(pnl[-1] - pnl[0], 2), "peak_pnl_usd": round(max(pnl), 2),
            "weeks_beyond_100pct": sum(abs(x) > 1 for x, _ in rets), "worst_week": round(min(x for x, _ in rets), 4),
            "best_week": round(max(x for x, _ in rets), 4), "top3_variance_share": round(sum(var[:3]) / sum(var), 3),
        }
        out["wallets"].append({**{k: w[k] for k in ("person", "x", "address", "rule")}, "evidence": ev,
                               "check": r, "descriptive": desc})
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    for w in out["wallets"]:
        c = w["check"]
        print(w["person"], c["verdict"], c["t"], c["weeks"], c["flags"], w["descriptive"]["all_time_pnl_usd"])


if __name__ == "__main__":
    main()
