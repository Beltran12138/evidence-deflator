"""Audit 024 (docs/data/croo/PREREG.md): fetch CROO contract events and USDC transfers on Base.

    python tools/croo_fetch.py OUT_DIR cut JOB [FROM_BLOCK]
        cut  : last block (int) or a UTC timestamp like 2026-12-05T21:48:57 (resolved to the last block at or before it)
        JOB  : core | usdc_in | usdc_out | usdc_in_addrs=<file with one address per line>

Public endpoints, no account: Tenderly's public gateway (archive, 1,000-block requests) below
SPLIT, publicnode (recent, 10,000-block requests) from SPLIT on. Resumable: finished chunks are
recorded in OUT_DIR/JOB.done. Standard library only.
"""
import calendar, json, os, sys, time, urllib.error, urllib.request

TENDERLY = "https://gateway.tenderly.co/public/base"
PUBLICNODE = "https://base-rpc.publicnode.com"
SPLIT = 55_000_000
UA = {"Content-Type": "application/json", "User-Agent": "evidence-deflator-audit/1.0"}

USDC = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"
CONTRACTS = {"vault_v1": "0xe334cCf738348414c6CB3E100a09339f0FB26d7A", "core_v1": "0x248928fD6bc892da931F191877648DF3AeED8c47",
             "vault_v2": "0x33ECdcC8dD32330ec5a62AB1986F25ED5B5D170d", "core_v2": "0xaD46f1Eba2fe9cBB689D2874a52039192F2ac821"}
START = 44_383_486  # v1 vault deployment block

# ---- keccak-256 (pure Python), for event topics ----
RC = [0x0000000000000001, 0x0000000000008082, 0x800000000000808A, 0x8000000080008000, 0x000000000000808B, 0x0000000080000001,
      0x8000000080008081, 0x8000000000008009, 0x000000000000008A, 0x0000000000000088, 0x0000000080008009, 0x000000008000000A,
      0x000000008000808B, 0x800000000000008B, 0x8000000000008089, 0x8000000000008003, 0x8000000000008002, 0x8000000000000080,
      0x000000000000800A, 0x800000008000000A, 0x8000000080008081, 0x8000000000008080, 0x0000000080000001, 0x8000000080008008]
ROT = [[0, 36, 3, 41, 18], [1, 44, 10, 45, 2], [62, 6, 43, 15, 61], [28, 55, 25, 21, 56], [27, 20, 39, 8, 14]]
M = (1 << 64) - 1


def _f(A):
    for rc in RC:
        C = [A[x][0] ^ A[x][1] ^ A[x][2] ^ A[x][3] ^ A[x][4] for x in range(5)]
        D = [C[(x - 1) % 5] ^ (((C[(x + 1) % 5] << 1) | (C[(x + 1) % 5] >> 63)) & M) for x in range(5)]
        A = [[A[x][y] ^ D[x] for y in range(5)] for x in range(5)]
        B = [[0] * 5 for _ in range(5)]
        for x in range(5):
            for y in range(5):
                r = ROT[x][y]
                B[y][(2 * x + 3 * y) % 5] = ((A[x][y] << r) | (A[x][y] >> (64 - r))) & M if r else A[x][y]
        A = [[B[x][y] ^ ((~B[(x + 1) % 5][y]) & B[(x + 2) % 5][y]) for y in range(5)] for x in range(5)]
        A[0][0] ^= rc
    return A


def keccak256(b):
    rate = 136
    b = bytearray(b) + b"\x01"
    while len(b) % rate:
        b += b"\x00"
    b[-1] |= 0x80
    A = [[0] * 5 for _ in range(5)]
    for i in range(0, len(b), rate):
        blk = b[i:i + rate]
        for j in range(rate // 8):
            x, y = j % 5, j // 5
            A[x][y] ^= int.from_bytes(blk[8 * j:8 * j + 8], "little")
        A = _f(A)
    out = b"".join(A[j % 5][j // 5].to_bytes(8, "little") for j in range(4))
    return "0x" + out.hex()


SIGS = {
    "Transfer": "Transfer(address,address,uint256)",
    "OrderCreated": "OrderCreated(uint256,address,address,uint256,address,uint256,string,bool,bool,bytes)",
    "EscrowLocked": "EscrowLocked(uint256,address,uint256)",
    "PaymentReleased": "PaymentReleased(uint256,address,uint256,address,uint256)",
    "EscrowRefunded": "EscrowRefunded(uint256,address,uint256)",
}
TOPIC = {k: keccak256(v.encode()) for k, v in SIGS.items()}
assert TOPIC["Transfer"] == "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"


def pad(a):
    return "0x" + "0" * 24 + a[2:].lower()


def call(ep, method, params, tries=8):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
    last = None
    for i in range(tries):
        try:
            x = json.load(urllib.request.urlopen(urllib.request.Request(ep, data=body, headers=UA), timeout=90))
            if "result" in x:
                return x["result"]
            last = str(x.get("error"))[:200]
        except urllib.error.HTTPError as e:
            last = f"HTTP{e.code} {e.read()[:160]!r}"
        except Exception as e:
            last = repr(e)[:160]
        time.sleep(min(60, 3 * 2 ** i))
    raise RuntimeError(f"{method} failed: {last}")


def resolve_cut(cut):
    if cut.isdigit():
        return int(cut)
    t = calendar.timegm(time.strptime(cut, "%Y-%m-%dT%H:%M:%S"))
    hi = int(call(PUBLICNODE, "eth_blockNumber", []), 16)
    lo = SPLIT
    while lo < hi:  # last block with timestamp <= t
        mid = (lo + hi + 1) // 2
        ts = int(call(PUBLICNODE, "eth_getBlockByNumber", [hex(mid), False])["timestamp"], 16)
        if ts <= t:
            lo = mid
        else:
            hi = mid - 1
        time.sleep(0.2)
    return lo


def chunks(a, b):
    x = a
    while x <= b:
        step = 1000 if x < SPLIT else 10_000
        y = min(b, x + step - 1, SPLIT - 1) if x < SPLIT else min(b, x + step - 1)
        yield x, y, (TENDERLY if x < SPLIT else PUBLICNODE)
        x = y + 1


def main(out, cut, job, frm=None):
    os.makedirs(out, exist_ok=True)
    b = resolve_cut(cut)
    meta = os.path.join(out, "cut.json")
    if not os.path.exists(meta):
        json.dump({"cut_arg": cut, "cut_block": b, "topics": TOPIC}, open(meta, "w"), indent=1)
    if job == "core":
        flt = {"address": list(CONTRACTS.values()),
               "topics": [[TOPIC["OrderCreated"], TOPIC["EscrowLocked"], TOPIC["PaymentReleased"], TOPIC["EscrowRefunded"]]]}
    elif job.startswith("usdc_"):
        name, _, fn = job.partition("=")
        addrs = [l.strip() for l in open(fn or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", "data", "croo", "agents_q2.addrs")) if l.strip()]
        pos = 2 if name.startswith("usdc_in") else 1
        topics = [TOPIC["Transfer"], None, None]
        topics[pos] = [pad(a) for a in addrs]
        flt = {"address": USDC, "topics": topics[:pos + 1]}
        job = name
    else:
        raise SystemExit("unknown job")
    done_f = os.path.join(out, job + ".done")
    done = set(open(done_f).read().split()) if os.path.exists(done_f) else set()
    start = int(frm) if frm else START
    n = 0
    with open(os.path.join(out, job + ".jsonl"), "a", encoding="utf-8") as fo, open(done_f, "a") as fd:
        for x, y, ep in chunks(start, b):
            if str(x) in done:
                continue
            logs = call(ep, "eth_getLogs", [dict(flt, fromBlock=hex(x), toBlock=hex(y))])
            for l in logs:
                fo.write(json.dumps({"b": int(l["blockNumber"], 16), "tx": l["transactionHash"], "i": int(l["logIndex"], 16),
                                     "a": l["address"].lower(), "t": l["topics"], "d": l["data"]}) + "\n")
            fo.flush()
            fd.write(f"{x}\n"); fd.flush()
            n += 1
            if n % 200 == 0:
                print(job, "at", y, "of", b, flush=True)
            time.sleep(0.25 if ep == TENDERLY else 0.5)
    print(job, "complete to", b, flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:5])
