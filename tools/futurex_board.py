"""Audit 023 (docs/data/futurex/PREREG.md): how reliable is one FutureX week?

    python tools/futurex_board.py RAW_DIR OUT_JSON            # Q1 and Q2 on the frozen fetch
    python tools/futurex_board.py RAW_DIR OUT_JSON NEW_DIR    # also Q3 against a later fetch

RAW_DIR holds api_weekly.json and api_overall.json as returned by
POST https://futurex.live/compete/api/v1/futurex/list with {"type": "weekly"|"overall"}.
Standard library only.
"""
import json, math, os, random, re, statistics, sys

SEED = 23
SIM = 10_000
BOOT = 2_000
MAX_GAP = 4
VER = re.compile(r"[\s_\-]*(s|v)?\d+(\.\d+)*[a-z]?$", re.I)


def norm(s):
    return re.sub(r"[\s_\-.]", "", (s or "").lower())


def entry_key(r):
    return "|".join(norm(r.get(k)) for k in ("modelName", "agentFramework", "organization"))


def family_key(r):
    return norm(r.get("modelName")) + "|" + norm(VER.sub("", r.get("agentFramework") or "", count=1))


def load(raw):
    W = json.load(open(os.path.join(raw, "api_weekly.json"), encoding="utf-8"))["data"]
    O = json.load(open(os.path.join(raw, "api_overall.json"), encoding="utf-8"))["data"]
    return W, O


def relative_rows(W):
    """One value per (week, entry): mean relative score; also returns dropped count."""
    weeks = sorted(w["time"] for w in W)
    idx = {t: i for i, t in enumerate(weeks)}
    rows, dropped = {}, 0
    for w in W:
        sc = [r["overallScore"] for r in w["list"] if r.get("overallScore") is not None]
        dropped += sum(1 for r in w["list"] if r.get("overallScore") is None)
        if not sc:
            continue
        med = statistics.median(sc)
        per = {}
        for r in w["list"]:
            if r.get("overallScore") is None:
                continue
            per.setdefault(entry_key(r), []).append(r["overallScore"] - med)
        for k, v in per.items():
            rows[(w["time"], k)] = statistics.fmean(v)
    return weeks, idx, rows, dropped


def pairs_of(idx, rows, keys=None):
    by = {}
    for (t, k), r in rows.items():
        by.setdefault(k, []).append((idx[t], r))
    out = {}
    for k, v in by.items():
        if keys is not None and k not in keys:
            continue
        v.sort()
        p = [(a[1], b[1]) for a, b in zip(v, v[1:]) if b[0] - a[0] <= MAX_GAP]
        if p:
            out[k] = p
    return out


def pearson(p):
    x, y = [a for a, _ in p], [b for _, b in p]
    mx, my = statistics.fmean(x), statistics.fmean(y)
    sxy = sum((a - mx) * (b - my) for a, b in p)
    sx = math.sqrt(sum((a - mx) ** 2 for a in x)); sy = math.sqrt(sum((b - my) ** 2 for b in y))
    return sxy / (sx * sy)


def q1(W):
    weeks, idx, rows, dropped = relative_rows(W)
    P = pairs_of(idx, rows)
    allp = [x for v in P.values() for x in v]
    rho = pearson(allp)
    rng = random.Random(SEED)
    ks = list(P)
    boot = []
    for _ in range(BOOT):
        s = [x for k in (rng.choice(ks) for _ in ks) for x in P[k]]
        boot.append(pearson(s))
    boot.sort()
    lo, hi = boot[int(0.025 * BOOT)], boot[int(0.975 * BOOT) - 1]
    sd_tot = statistics.pstdev(list(rows.values()))
    s_skill, s_noise = sd_tot * math.sqrt(max(rho, 0)), sd_tot * math.sqrt(max(1 - rho, 0))
    per_week = []
    for w in sorted(W, key=lambda w: w["time"]):
        n = sum(1 for (t, _) in rows if t == w["time"])
        if n < 2:
            continue
        best, ranks = 0, []
        for _ in range(SIM):
            sk = [rng.gauss(0, s_skill) for _ in range(n)]
            ob = [s + rng.gauss(0, s_noise) for s in sk]
            i = max(range(n), key=ob.__getitem__)
            r = 1 + sum(1 for s in sk if s > sk[i])
            best += r == 1; ranks.append(r)
        per_week.append({"week": w["time"], "n": n, "p_top_is_best": best / SIM, "mean_true_rank_of_top": statistics.fmean(ranks)})
    return {"rows": len(rows), "rows_dropped_no_score": dropped, "entries": len({k for _, k in rows}),
            "entries_with_pairs": len(P), "pairs": len(allp), "rho": rho, "rho_ci95": [lo, hi],
            "sd_relative": sd_tot, "sd_skill": s_skill, "sd_noise": s_noise,
            "median_p_top_is_best": statistics.median(x["p_top_is_best"] for x in per_week),
            "median_true_rank_of_top": statistics.median(x["mean_true_rank_of_top"] for x in per_week),
            "per_week": per_week}, rows, idx


def e_max(k, rng, draws=200_000):
    return statistics.fmean(max(rng.gauss(0, 1) for _ in range(k)) for _ in range(draws // k + 1000))


def q2(O, s_noise):
    rng = random.Random(SEED)
    fam = {}
    for r in O:
        fam.setdefault(family_key(r), []).append(r)
    fams = []
    for f, v in fam.items():
        if len(v) < 2:
            continue
        avgs = [r["avgScore"] for r in v]
        w = statistics.median(r["weeksEvaluated"] for r in v)
        infl = s_noise / math.sqrt(w) * e_max(len(v), rng)
        lead = max(avgs) - statistics.fmean(avgs)
        fams.append({"family": f, "k": len(v), "members": [r["agentFramework"] for r in v], "median_weeks": w,
                     "best_minus_mean": lead, "expected_inflation": infl, "lead_within_inflation": lead <= infl})
    o = sorted(O, key=lambda r: -r["avgScore"])
    a, b = o[0], o[1]
    t = (a["avgScore"] - b["avgScore"]) / (s_noise * math.sqrt(1 / a["weeksEvaluated"] + 1 / b["weeksEvaluated"]))
    return {"overall_n": len(O), "families": sorted(fams, key=lambda x: -x["k"]),
            "top1": {k: a[k] for k in ("modelName", "agentFramework", "avgScore", "weeksEvaluated")},
            "top2": {k: b[k] for k in ("modelName", "agentFramework", "avgScore", "weeksEvaluated")},
            "t_top1_vs_top2": t, "distinguishable": t >= 2}


def q3(rows, idx, rho, new_dir, O_frozen):
    W2, O2 = load(new_dir)
    frozen_weeks = set(idx)
    new = [w for w in W2 if w["time"] > max(frozen_weeks)]
    _, _, nrows, _ = relative_rows(new)
    fz = {}
    for (t, k), r in rows.items():
        fz.setdefault(k, []).append(r)
    nw = {}
    for (t, k), r in nrows.items():
        nw.setdefault(k, []).append(r)
    pts = []
    for k in fz.keys() & nw.keys():
        n = len(fz[k]); s = n * rho / (1 + (n - 1) * rho)
        pts.append((s * statistics.fmean(fz[k]), statistics.fmean(nw[k])))

    def slope(p):
        mx = statistics.fmean(x for x, _ in p); my = statistics.fmean(y for _, y in p)
        return sum((x - mx) * (y - my) for x, y in p) / sum((x - mx) ** 2 for x, _ in p)
    rng = random.Random(SEED)
    b = sorted(slope([rng.choice(pts) for _ in pts]) for _ in range(BOOT)) if len(pts) > 2 else []
    top3 = sorted(O_frozen, key=lambda r: -r["avgScore"])[:3]
    return {"new_weeks": sorted(w["time"] for w in new), "entries": len(pts),
            "slope": slope(pts) if len(pts) > 2 else None,
            "slope_ci95": [b[int(0.025 * BOOT)], b[int(0.975 * BOOT) - 1]] if b else None,
            "frozen_top3": [r["agentFramework"] for r in top3]}


def main(raw, out, new_dir=None):
    W, O = load(raw)
    r1, rows, idx = q1(W)
    res = {"weeks": len(W), "first_week": min(w["time"] for w in W), "last_week": max(w["time"] for w in W),
           "Q1": r1, "Q2": q2(O, r1["sd_noise"])}
    if new_dir:
        res["Q3"] = q3(rows, idx, r1["rho"], new_dir, O)
    res["rows"] = [{"week": t, "entry": k, "relative_score": round(v, 4)} for (t, k), v in sorted(rows.items())]
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump(res, open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    s = {k: v for k, v in r1.items() if k != "per_week"}
    print(json.dumps({"weeks": res["weeks"], "Q1": s, "Q2": res["Q2"]}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(*sys.argv[1:4])
