"""Audit 026 (docs/data/famous13f/PREREG.md): fetch 13F filings (via 13f.info, which republishes EDGAR with accession
numbers) and Yahoo daily prices.

    python tools/famous13f_fetch.py OUT_DIR filings      # manager pages + every first 13F-HR per quarter from Q4 2015
    python tools/famous13f_fetch.py OUT_DIR prices       # Yahoo charts for NANC, KRUZ, SPY, QQQ and every clone ticker

Resumable (files already on disk are not refetched). Standard library only.
"""
import json, os, re, sys, time, urllib.parse, urllib.request

UA = {"User-Agent": "Mozilla/5.0 (evidence-deflator-audit/1.0)"}
BASE = "https://13f.info"
FILERS = {  # role, 13f.info manager slug(s) in date order
    "Berkshire Hathaway": ("active", ["0001067983-berkshire-hathaway-inc"]),
    "H&H International (Duan Yongping)": ("active", ["0001759760-h-h-international-investment-llc"]),
    "Point72 (Steven Cohen)": ("active", ["0001603466-point72-asset-management-l-p"]),
    "Renaissance Technologies": ("active", ["0001037389-renaissance-technologies-llc"]),
    "Oaktree (Howard Marks)": ("active", ["0000949509-oaktree-capital-management-lp"]),
    "Bridgewater (Ray Dalio)": ("active", ["0001350694-bridgewater-associates-lp"]),
    "Soros Fund Management": ("active", ["0001029160-soros-fund-management-llc"]),
    "Tiger Global": ("active", ["0001167483-tiger-global-management-llc"]),
    "Himalaya Capital (Li Lu)": ("active", ["0001709323-himalaya-capital-management-llc"]),
    "Baillie Gifford": ("active", ["0001088875-baillie-gifford-co"]),
    "HHLR (Hillhouse)": ("active", ["0001762304-hhlr-advisors-ltd"]),
    "Greenwoods": ("active", ["0001848138-greenwoods-asset-management-hong-kong-ltd"]),
    "Oriental Harbor (Dan Bin)": ("active", ["0002046333-oriental-harbor-investment-master-fund"]),
    "Scion (Michael Burry)": ("active", ["0001649339-scion-asset-management-llc"]),
    "Appaloosa (David Tepper)": ("active", ["0001656456-appaloosa-lp"]),
    "Vanguard": ("giant", ["0000102909-vanguard-group-inc"]),
    "BlackRock": ("giant", ["0001364742-blackrock-inc", "0002012383-blackrock-inc"]),
    "Invesco": ("giant", ["0000914208-invesco-ltd"]),
    "JPMorgan Chase": ("giant", ["0000019617-jpmorgan-chase-co"]),
    "Charles Schwab Investment Management": ("giant", ["0000884546-charles-schwab-investment-management-inc"]),
    "FMR (Fidelity)": ("giant", ["0000315066-fmr-llc"]),
    "Morgan Stanley": ("giant", ["0000895421-morgan-stanley"]),
    "BNY Mellon": ("giant", ["0001390777-bank-of-new-york-mellon-corp"]),
}
FIRST_Q = (2015, 4)


def get(url, tries=6):
    last = None
    for i in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
        except Exception as e:
            last = repr(e)[:160]
            time.sleep(min(60, 3 * 2 ** i))
    raise RuntimeError(f"{url}: {last}")


def cached(path, url, pause=1.0):
    if not os.path.exists(path):
        b = get(url)
        with open(path, "wb") as f:
            f.write(b)
        time.sleep(pause)
    with open(path, "rb") as f:
        return f.read()


def manager_filings(html):
    out = []
    for r in re.findall(r"<tr.*?</tr>", html, re.S):
        c = [re.sub(r"\s+", " ", re.sub("<[^>]+>", "", x)).strip() for x in re.findall(r"<td.*?</td>", r, re.S)]
        if len(c) >= 7 and re.fullmatch(r"Q[1-4] \d{4}", c[0]):
            q, y = int(c[0][1]), int(c[0][3:])
            m, d, yy = (int(v) for v in c[5].split("/"))
            out.append({"quarter": [y, q], "form": c[4], "filed": f"{yy:04d}-{m:02d}-{d:02d}", "id": c[6]})
    return out


def filings(out):
    os.makedirs(os.path.join(out, "mgr"), exist_ok=True)
    os.makedirs(os.path.join(out, "f13"), exist_ok=True)
    index = {}
    for name, (role, slugs) in FILERS.items():
        chosen = {}
        for slug in slugs:
            html = cached(os.path.join(out, "mgr", slug + ".html"), f"{BASE}/manager/{slug}").decode("utf-8", "replace")
            for f in sorted(manager_filings(html), key=lambda f: (f["filed"], f["id"])):
                key = tuple(f["quarter"])
                if f["form"] == "13F-HR" and key >= FIRST_Q and key not in chosen:  # first 13F-HR per quarter
                    chosen[key] = dict(f, slug=slug)
        for key, f in sorted(chosen.items()):
            cached(os.path.join(out, "f13", f["id"] + ".json"), f"{BASE}/data/13f/{f['id']}")
        index[name] = {"role": role, "filings": [chosen[k] for k in sorted(chosen)]}
        print(name, len(chosen), flush=True)
    json.dump(index, open(os.path.join(out, "index.json"), "w"), indent=1)


def clone_tickers(out, top=50):
    index = json.load(open(os.path.join(out, "index.json")))
    tick = set()
    for name, v in index.items():
        for f in v["filings"]:
            rows = json.load(open(os.path.join(out, "f13", f["id"] + ".json"), encoding="utf-8"))["data"]
            longs = [r for r in rows if r[0] and not r[8]]
            longs.sort(key=lambda r: -(r[4] or 0))
            tick.update(r[0] for r in longs[:top])
    return sorted(tick)


def prices(out):
    os.makedirs(os.path.join(out, "px"), exist_ok=True)
    p1, p2 = 1446336000, 1797206400  # 2015-11-01, 2026-12-13
    syms = ["NANC", "KRUZ", "SPY", "QQQ"] + clone_tickers(out)
    for i, s in enumerate(syms):
        ys = s.replace(".", "-").replace("/", "-")
        path = os.path.join(out, "px", re.sub(r"[^A-Za-z0-9._-]", "_", s) + ".json")
        url = (f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(ys)}?period1={p1}&period2={p2}"
               "&interval=1d&events=div%2Csplit&includeAdjustedClose=true")
        if os.path.exists(path):
            continue
        try:
            b = get(url, tries=3)
        except RuntimeError as e:
            b = json.dumps({"error": str(e)}).encode()
        with open(path, "wb") as f:
            f.write(b)
        time.sleep(0.7)
        if i % 100 == 0:
            print("prices", i, "of", len(syms), flush=True)
    print("prices done", len(syms), flush=True)


if __name__ == "__main__":
    {"filings": filings, "prices": prices}[sys.argv[2]](sys.argv[1])
