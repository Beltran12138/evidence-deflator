"""Audit 026 (docs/data/famous13f/PREREG.md): congress ETFs, 13F clones of famous managers, giant managers, Scion's options.

    python tools/famous13f_audit.py RAW_DIR OUT_JSON

RAW_DIR is what tools/famous13f_fetch.py wrote (index.json, f13/, px/). Standard library only.
"""
import bisect, datetime as dt, json, math, os, re, statistics, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
from forecast_score import bar  # noqa: E402

CUT = "2026-12-11"
TOP = 50
MIN_Q = 8
ALIAS = {"KRUZ": "GOP"}  # KRUZ changed its ticker to GOP on 2025-03-21 (issuer notice); Yahoo keeps the history under GOP


def load_px(raw, sym):
    p = os.path.join(raw, "px", re.sub(r"[^A-Za-z0-9._-]", "_", sym) + ".json")
    if not os.path.exists(p):
        return None
    try:
        r = json.load(open(p, encoding="utf-8"))["chart"]["result"][0]
        off = r["meta"].get("gmtoffset", -18000)
        adj = r["indicators"]["adjclose"][0]["adjclose"]
    except Exception:
        return None
    out = {}
    for ts, a in zip(r.get("timestamp") or [], adj):
        if a:
            d = dt.datetime.utcfromtimestamp(ts + off).strftime("%Y-%m-%d")
            if d <= CUT:
                out[d] = a
    return out or None


class Px:
    def __init__(self, raw):
        self.raw, self.cache = raw, {}
        spy = load_px(raw, "SPY")
        self.days = sorted(spy)
        self.cache["SPY"] = spy

    def get(self, s):
        if s not in self.cache:
            self.cache[s] = load_px(self.raw, s)
        return self.cache[s]

    def first_after(self, d):  # first trading day strictly after d
        i = bisect.bisect_right(self.days, d)
        return self.days[i] if i < len(self.days) else None

    def last_on_or_before(self, d):
        i = bisect.bisect_right(self.days, d)
        return self.days[i - 1] if i else None

    def series(self, s, days):  # forward-filled closes on `days`; None before the first close
        p = self.get(s)
        if not p:
            return None
        out, last = [], None
        for d in days:
            last = p.get(d, last)
            out.append(last)
        return out


def week_ends(days):
    out = []
    for i, d in enumerate(days):
        nxt = days[i + 1] if i + 1 < len(days) else None
        if nxt is None or dt.date.fromisoformat(nxt).isocalendar()[:2] != dt.date.fromisoformat(d).isocalendar()[:2]:
            out.append(d)
    return out


def nav_from_periods(px, periods):
    """periods: [(start_day, end_day, {ticker: weight})], buy at start close, hold to end close. Returns {day: nav}."""
    nav, level = {}, 1.0
    for start, end, w in periods:
        i0, i1 = px.days.index(start), px.days.index(end)
        days = px.days[i0:i1 + 1]
        held = {}
        for s, wt in w.items():
            ser = px.series(s, days)
            if ser and ser[0]:
                held[s] = (wt, ser)
        tot = sum(wt for wt, _ in held.values())
        if not held:
            for d in days:
                nav[d] = level
            continue
        for k, d in enumerate(days):
            v = sum(wt / tot * ser[k] / ser[0] for wt, ser in held.values())
            nav[d] = level * v
        level = nav[days[-1]]
    return nav


def weekly(nav, wk):
    pts = [d for d in wk if d in nav]
    return pts, [nav[b] / nav[a] - 1 for a, b in zip(pts, pts[1:])]


def stats(r, b):
    n = len(r)
    e = [x - y for x, y in zip(r, b)]
    me, se = statistics.mean(e), statistics.stdev(e)
    t = me / se * math.sqrt(n)
    ir = me / se * math.sqrt(52)
    mb = statistics.mean(b)
    vb = sum((y - mb) ** 2 for y in b)
    beta = sum((x - statistics.mean(r)) * (y - mb) for x, y in zip(r, b)) / vb
    alpha = statistics.mean(r) - beta * mb
    res = [x - alpha - beta * y for x, y in zip(r, b)]
    s2 = sum(z * z for z in res) / (n - 2)
    se_a = math.sqrt(s2 * (1 / n + mb * mb / vb))
    ann = lambda xs: math.prod(1 + x for x in xs) ** (52 / len(xs)) - 1
    return {"weeks": n, "t": t, "ir": ir, "tracking_error": se * math.sqrt(52), "beta": beta, "alpha_t": alpha / se_a,
            "alpha_ann": alpha * 52, "ann_return": ann(r), "ann_spy": ann(b)}


def filing_rows(raw, fid):
    return json.load(open(os.path.join(raw, "f13", fid + ".json"), encoding="utf-8"))["data"]


def clone_weights(rows):
    longs = [r for r in rows if not r[8]]
    tot_long = sum(r[4] or 0 for r in longs)
    tick = sorted((r for r in longs if r[0]), key=lambda r: -(r[4] or 0))[:TOP]
    w = {}
    for r in tick:
        w[r[0]] = w.get(r[0], 0) + (r[4] or 0)
    return w, tot_long


def run_clone(px, raw, filings, mode):
    periods, cov = [], []
    starts = []
    for f in filings:
        w, tot = clone_weights(filing_rows(raw, f["id"]))
        if mode == "filing":
            s = px.first_after(f["filed"])
        else:
            y, q = f["quarter"]
            qe = dt.date(y, 3 * q, [31, 30, 30, 31][q - 1]).isoformat()
            s = px.last_on_or_before(qe)
        if s:
            starts.append((s, w, tot))
    starts.sort(key=lambda x: x[0])
    for k, (s, w, tot) in enumerate(starts):
        e = starts[k + 1][0] if k + 1 < len(starts) else CUT
        if e > CUT or s >= CUT:
            e = px.last_on_or_before(CUT)
        if s >= e:
            continue
        priced = {t: v for t, v in w.items() if (px.series(t, [s]) or [None])[0]}
        cov.append(sum(priced.values()) / tot if tot else 0)
        periods.append((s, e, priced))
    return nav_from_periods(px, periods), (statistics.mean(cov) if cov else None), len(periods)


def main(raw, out):
    px = Px(raw)
    wk = week_ends(px.days)
    spy_nav = {d: v for d, v in zip(px.days, px.series("SPY", px.days))}
    res = {"cut": CUT, "q1": {}, "q2": {}, "q3": {}}

    # Q1
    for s in ("NANC", "KRUZ"):
        p = px.get(ALIAS.get(s, s))
        first = min(p)
        wk_s = [d for d in wk if d > first]
        start_wk = next(d for d in wk_s if dt.date.fromisoformat(d).isocalendar()[:2] > dt.date.fromisoformat(first).isocalendar()[:2])
        pts = [d for d in wk if d >= start_wk]
        r = [p[b] / p[a] - 1 for a, b in zip(pts, pts[1:]) if a in p and b in p]
        b = [spy_nav[b_] / spy_nav[a] - 1 for a, b_ in zip(pts, pts[1:]) if a in p and b_ in p]
        qqq = px.get("QQQ")
        q = [qqq[b_] / qqq[a] - 1 for a, b_ in zip(pts, pts[1:]) if a in p and b_ in p]
        st = stats(r, b)
        st["vs_qqq"] = {k: v for k, v in stats(r, q).items() if k in ("t", "ir", "ann_return", "ann_spy")}
        st["vs_qqq"]["ann_qqq"] = st["vs_qqq"].pop("ann_spy")
        st["from"], st["to"] = pts[0], pts[-1]
        st["bar"] = bar(2)
        st["months_to_clear"] = (bar(2) / st["ir"]) ** 2 * 12 if st["ir"] > 0 else None
        t = st["t"]
        st["read"] = ("beat" if t >= bar(2) else "promising" if t >= 2 else "too short to tell" if t > 0 else "not beaten")
        res["q1"][s] = st

    # Q2, Q3
    index = json.load(open(os.path.join(raw, "index.json")))
    for name, v in index.items():
        fl = v["filings"]
        if not fl:
            res["q2" if v["role"] == "active" else "q3"][name] = {"filings": 0}
            continue
        nav, cov, nper = run_clone(px, raw, fl, "filing")
        pts, r = weekly(nav, wk)
        b = [spy_nav[y] / spy_nav[x] - 1 for x, y in zip(pts, pts[1:])]
        st = stats(r, b) if len(r) > 10 else {}
        navq, _, _ = run_clone(px, raw, fl, "quarter")
        ptq, rq = weekly(navq, wk)
        annq = math.prod(1 + x for x in rq) ** (52 / len(rq)) - 1 if rq else None
        st.update({"filings": len(fl), "periods": nper, "first_filed": fl[0]["filed"], "last_filed": fl[-1]["filed"],
                   "coverage": cov, "ann_return_quarter_end_clone": annq,
                   "wait_cost": (st.get("ann_return") - annq) if (annq is not None and "ann_return" in st) else None})
        res["q2" if v["role"] == "active" else "q3"][name] = st

    elig = [k for k, v in res["q2"].items() if v.get("filings", 0) >= MIN_Q and "t" in v]
    N = len(elig)
    b_n = bar(N)
    for k, v in res["q2"].items():
        if "ir" in v and v["ir"] > 0:
            v["months_to_clear"] = (b_n / v["ir"]) ** 2 * 12
    clear = [k for k in elig if res["q2"][k]["t"] >= b_n]
    res["q2_summary"] = {"N": N, "bar": b_n, "eligible": elig, "clear": clear,
                         "t_ge_2": sum(1 for k in elig if res["q2"][k]["t"] >= 2),
                         "t_gt_0": sum(1 for k in elig if res["q2"][k]["t"] > 0),
                         "median_ir": statistics.median(res["q2"][k]["ir"] for k in elig),
                         "wait_cost_median": statistics.median(res["q2"][k]["wait_cost"] for k in elig if res["q2"][k]["wait_cost"] is not None),
                         "wait_cost_negative": sum(1 for k in elig if (res["q2"][k]["wait_cost"] or 0) < 0),
                         "read": "clears" if clear else "none clears"}
    g = [v for v in res["q3"].values() if "t" in v]
    ok = sum(1 for v in g if v["tracking_error"] < 0.04 and abs(v["t"]) < 2)
    res["q3_summary"] = {"giants": len(g), "te_below_4pct_and_abs_t_below_2": ok, "read_holds": ok >= 6}

    # Q4: Scion Q3 2025
    sc = next((f for f in index["Scion (Michael Burry)"]["filings"] if f["quarter"] == [2025, 3]), None)
    if sc:
        rows = filing_rows(raw, sc["id"])
        tot = sum(r[4] or 0 for r in rows)
        put = sum(r[4] or 0 for r in rows if (r[8] or "").upper() == "PUT")
        call = sum(r[4] or 0 for r in rows if (r[8] or "").upper() == "CALL")
        res["q4"] = {"filing": sc, "rows": len(rows), "put_share": put / tot, "call_share": call / tot,
                     "put_rows": [[r[0], r[4], r[6]] for r in rows if (r[8] or "").upper() == "PUT"],
                     "read": "headline share is underlying value" if put / tot >= 0.5 else None}
    json.dump(res, open(out, "w"), indent=1)
    print(json.dumps({"q1": {k: {x: v[x] for x in ("t", "ir", "alpha_t", "read")} for k, v in res["q1"].items()},
                      "q2_summary": res["q2_summary"], "q3_summary": res["q3_summary"],
                      "q4": {k: res.get("q4", {}).get(k) for k in ("put_share", "call_share", "read")}}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
