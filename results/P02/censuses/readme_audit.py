#!/usr/bin/env python3
"""Regenerate the numbers of src/p02/EXTEND_README.md that are not seed censuses.

The seed censuses (radius 1000 and 4000) are the seed*_B*.json files of this directory
(run_censuses.sh).  This script recomputes every other number the README quotes: the rows of
the Results table, the brute-force table, the benchmark table, the rank-6 point count at
radius 800, the ellsaturation timings, the naive/canonical height gap, the point-count
formula, the review-r2 F1 curve T(2/23) (isogeny search, radius 1000 and 4000, and
ellheegner under a 300 s alarm), and the reviewer's three rank-uncertified random cases.  Run
from the repository root:

    nice -n 5 python3 -u results/P02/censuses/readme_audit.py >> results/P02/censuses/readme_audit.log 2>&1

Output: readme_audit.json (strict JSON) next to this file.  Resumable: the JSON is rewritten
atomically after every section, and sections already present are skipped on a re-run.
"""
import json
import math
import os
import sys
import time
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, REPO)
from src.p02 import extend as X, known as K, mw as MW  # noqa: E402

OUT = os.path.join(HERE, "readme_audit.json")
SEED1 = [Fr(s) for s in ("243/560", "1147/5040", "1100/63", "7820/567", "95/112")]
GIBBS = [Fr(s) for s in ("11/192", "35/192", "155/27", "512/27", "1235/48", "180873/16")]


def load() -> dict:
    if os.path.exists(OUT):
        with open(OUT) as fh:
            return json.load(fh)
    return {"started_utc": X._utc_now(), "provenance": X.provenance(X._utc_now()), "sections": {}}


def save(d: dict) -> None:
    tmp = OUT + ".tmp"
    with open(tmp, "w") as fh:
        json.dump(d, fh, indent=1, allow_nan=False, default=str)
    os.replace(tmp, OUT)


def run_row(S, **kw) -> dict:
    t0 = time.time()
    r = X.extend(S, **kw)
    return {"elements": [str(x) for x in S], "triple": list(r.triple),
            "triple_values": [str(S[i]) for i in r.triple], "rank": r.mw.r,
            "rank_bounds": [r.mw.rank_lower, r.mw.rank_upper], "torsion": r.mw.torsion_structure,
            "certified": r.certified, "certified_radius": X.json_float(r.radius),
            "points": r.points, "seconds": round(time.time() - t0, 3),
            "extensions": [[str(e.x), round(e.height, 4), e.zero_square] for e in r.sorted_extensions()]}


def sec_gibbs(d):
    rows = []
    for miss in range(6):
        S = [g for i, g in enumerate(GIBBS) if i != miss]
        row = run_row(S, height=200)
        row["missing_element"] = str(GIBBS[miss])
        row["exactly_the_missing_element"] = [e[0] for e in row["extensions"]] == [str(GIBBS[miss])]
        rows.append(row)
        print("Gibbs 1999 minus %-9s triple %s rank %d points %4d certified %s ext %s" % (
            GIBBS[miss], row["triple"], row["rank"], row["points"], row["certified"],
            [e[0] for e in row["extensions"]]), flush=True)
    return rows


def sec_fermat(d):
    out = {}
    for name, S in (("1,3,8,120", [Fr(1), Fr(3), Fr(8), Fr(120)]), ("1,3,8", [Fr(1), Fr(3), Fr(8)])):
        row = run_row(S, height=200)
        res = X.extend(S, triple=tuple(row["triple"]), height=200)
        row["regular_check"] = {k: v for k, v in X.regular_check(res).items()
                                if k in ("regular", "excluded", "in_coverage", "missing", "agree")}
        out[name] = row
        print("{%s} triple %s rank %d points %d certified %s ext %s regular %s" % (
            name, row["triple"], row["rank"], row["points"], row["certified"],
            [(e[0], e[1]) for e in row["extensions"]], row["regular_check"]), flush=True)
    return out


def sec_quads(d):
    rows = []
    for o in K.MULTI_EXTENSIONS:
        for tri in ((0, 1, 2), (1, 2, 3)):
            row = run_row(list(o.elements), triple=tri, height=80)
            row["name"] = o.name
            row["exactly_known_py"] = sorted(e[0] for e in row["extensions"]) == \
                sorted(str(x) for x in o.extensions)
            row["max_height"] = max(e[1] for e in row["extensions"])
            rows.append(row)
            print("%-45s %s rank %d points %d certified %s exactly known.py %s max hhat %.2f" % (
                o.name[:45], tri, row["rank"], row["points"], row["certified"],
                row["exactly_known_py"], row["max_height"]), flush=True)
    return rows


def sec_brute(d):
    Q = lambda *ss: [Fr(s) for s in ss]  # noqa: E731
    cases = [(Q(1, 3, 8), 2000), (Q(3, 8, 120), 3000), (Q("-49/32", "57/224", "2/7"), 2500),
             (Q("-16/21", "15/14", "7/6"), 1200), (Q(2, 4, 12), 1000),
             (Q("-16/21", "15/14", "7/6", "-910/1083"), 3500)]
    rows = []
    for S, N in cases:
        t0 = time.time()
        res = X.extend(S, height=40)
        rep = X.brute_force_check(res, N)
        row = {"elements": [str(x) for x in S], "N": N, "certified": res.certified,
               "engine": sorted(map(str, res.extensions)), "brute": rep["brute"],
               "brute_outside_coverage": rep["brute_outside_coverage"], "agree": rep["agree"],
               "mismatch": rep["mismatch"], "seconds": round(time.time() - t0, 3)}
        rows.append(row)
        print("brute %-40s N=%5d brute %s agree %s outside %s engine %s" % (
            [str(x) for x in S], N, rep["brute"], rep["agree"], rep["brute_outside_coverage"],
            row["engine"]), flush=True)
    return rows


def sec_bench(d):
    rows = X.bench()
    for r in rows:
        print("bench rank %d L %2d box %7d pts %6.2fs (%6.0f/s) radius %8.2f eig %8.2f | ell %6d pts "
              "%5.2fs (%6.0f/s) | %s" % (r["rank"], r["L"], r["points"], r["seconds"],
                                         r["points_per_second"], r["radius"], r["radius_eig"],
                                         r["ell_points"], r["ell_seconds"], r["ell_points_per_second"],
                                         r["extensions"]), flush=True)
    return rows


def sec_rank6(d):
    row = run_row(SEED1, triple=(0, 3, 4), height=800, check_triple="none")
    print("rank-6 curve seed1 (0,3,4) B=800: rank %d points %d in %.1fs, ext %s" % (
        row["rank"], row["points"], row["seconds"], [e[0] for e in row["extensions"]]), flush=True)
    return row


def sec_saturation(d):
    pari = MW.default_pari()
    mw = MW.TripleMW(*(SEED1[i] for i in (0, 3, 4)), extra_x=[SEED1[1], SEED1[2]])
    out = {"rank": mw.r, "regulator_Bsat1000": mw.regulator, "timings": []}
    for B in (1000, 3000, 5000, 10000):
        t0 = time.time()
        W = pari.ellsaturation(mw.E, mw.gens, B)
        dt = time.time() - t0
        reg = float(pari.matdet(pari.ellheightmatrix(mw.E, W, precision=MW.HEIGHT_BITS)))
        out["timings"].append({"Bsat": B, "seconds": round(dt, 3), "regulator_ratio": reg / mw.regulator})
        print("ellsaturation rank-6 curve Bsat %5d: %.2fs, regulator ratio %.12f" % (
            B, dt, reg / mw.regulator), flush=True)
    return out


def sec_height_gap(d):
    mw = MW.TripleMW(*(SEED1[i] for i in (0, 1, 3)), extra_x=[SEED1[2], SEED1[4]])
    pari, E = mw.pari, mw.E
    v = pari("(e)->my(v); ellminimalmodel(e, &v); v")(E)
    Em = pari.ellminimalmodel(E)

    def hx(T):
        X_ = T[0]
        return math.log(max(abs(int(X_.numerator())), int(X_.denominator())))
    rows = []
    for i in (0, 1):
        for n in (1, 7, 20):
            T = pari.ellmul(E, mw.gens[i], n)
            h = float(pari.ellheight(E, T, precision=MW.HEIGHT_BITS))
            Tm = pari.ellchangepoint(T, v)
            rows.append({"G": i, "n": n, "hhat": h, "naive_engine_model": hx(T),
                         "naive_minimal_model": hx(Tm), "gap_engine": hx(T) - h,
                         "gap_minimal": hx(Tm) - h})
            print("G%d n=%2d hhat %8.3f  log max(|num X|, den X): engine model %8.3f (gap %6.2f), "
                  "minimal model %8.3f (gap %6.2f)" % (i, n, h, hx(T), hx(T) - h, hx(Tm), hx(Tm) - h),
                  flush=True)
    return {"curve": "seed 1, triple (0,1,3), rank %d" % mw.r, "rows": rows,
            "disc_digits_engine_model": len(str(abs(int(E[11])))),
            "disc_digits_minimal_model": len(str(abs(int(Em[11]))))}


def sec_growth(d):
    out = []
    for tri, B in (((0, 1, 3), 4000.0), ((0, 3, 4), 800.0)):
        mw = MW.TripleMW(*(SEED1[i] for i in tri), extra_x=[SEED1[i] for i in range(5) if i not in tri])
        r = mw.r
        Vr = math.pi ** (r / 2) / math.gamma(r / 2 + 1)
        C = len(mw.coset_torsion)
        est = Vr * C * B ** (r / 2) / (2 ** (r + 1) * math.sqrt(mw.regulator))
        old = B ** (r / 2) / (2 ** (r + 1) * math.sqrt(mw.regulator))
        out.append({"triple": list(tri), "rank": r, "B": B, "V_r": Vr, "coset_torsion": C,
                    "regulator": mw.regulator, "estimate": est, "old_readme_formula": old})
        print("growth seed1 %s rank %d B=%g: V_r|C|B^(r/2)/(2^(r+1) sqrt Reg) = %.0f "
              "(old README formula without V_r|C|: %.0f)" % (tri, r, B, est, old), flush=True)
    return out


def sec_family(d):
    """Review r2 F1: the T(2/23) family curve (ellrank [1, 1], no point found on E)."""
    tri = list(K.family_triple(Fr(2, 23)))
    t0 = time.time()
    plain = MW.TripleMW(*tri, isogeny_search=False)
    t_plain = time.time() - t0
    r0 = X.extend(tri, height=50, mw=plain)
    t0 = time.time()
    mw = MW.TripleMW(*tri)
    t_iso = time.time() - t0
    out = {"triple": [str(x) for x in tri],
           "without_isogeny_search": {"rank_bounds": [plain.rank_lower, plain.rank_upper], "r": plain.r,
                                      "certified": r0.certified, "certified_radius": X.json_float(r0.radius),
                                      "coverage_statement": r0.coverage_statement(),
                                      "extensions": sorted(map(str, r0.extensions)),
                                      "mw_seconds": round(t_plain, 2)},
           "with_isogeny_search": {"rank_bounds": [mw.rank_lower, mw.rank_upper], "r": mw.r,
                                   "rank_certified": mw.rank_certified, "points_added": mw.points_added,
                                   "isogeny_info": mw.isogeny_info, "generator_height": mw.H[0][0],
                                   "mw_seconds": round(t_iso, 2), "runs": []}}
    print("T(2/23) %s: without isogeny search bounds %s r=%d certified=%s radius=%s ext=%s" % (
        out["triple"], [plain.rank_lower, plain.rank_upper], plain.r, r0.certified, r0.radius,
        sorted(map(str, r0.extensions))), flush=True)
    print("  with isogeny search (%.1fs): r=%d certified=%s added=%s hhat(G)=%.4f" % (
        t_iso, mw.r, mw.rank_certified, mw.points_added, mw.H[0][0]), flush=True)
    for B in (1000.0, 4000.0):
        r = X.extend(tri, height=B, mw=mw, check_triple="all")
        exts = [[str(e.x), round(e.height, 3), e.zero_square] for e in r.sorted_extensions()]
        out["with_isogeny_search"]["runs"].append({"B": B, "certified": r.certified, "points": r.points,
                                                  "extensions": exts})
        print("  B=%g: certified=%s points=%d extensions %d, heights %s" % (
            B, r.certified, r.points, len(exts), [e[1] for e in exts]), flush=True)
    return out


def sec_heegner(d):
    """ellheegner on the T(2/23) curve with a 300 s PARI alarm (why it is not used)."""
    tri = list(K.family_triple(Fr(2, 23)))
    mw = MW.TripleMW(*tri, isogeny_search=False)
    pari = mw.pari
    cond = pari.ellglobalred(mw.E)[0]
    f = pari("(e) -> alarm(300, ellheegner(e))")
    t0 = time.time()
    try:
        res = f(mw.E)                   # under cypari2 the alarm surfaces as AlarmInterrupt
    except KeyboardInterrupt as ex:     # cysignals.signals.AlarmInterrupt is a KeyboardInterrupt
        res = "%s: %s" % (type(ex).__name__, ex)
    dt = time.time() - t0
    finished = not isinstance(res, str) and str(res.type()) == "t_VEC"
    print("ellheegner on T(2/23) (conductor %d digits): %s after %.0fs" % (
        len(str(cond)), "point found" if finished else "stopped by alarm(300): %s" % str(res)[:80], dt),
        flush=True)
    return {"conductor_digits": len(str(cond)), "finished": finished, "seconds": round(dt, 1),
            "result": str(res)[:200]}


def sec_uncertified(d):
    """The 3 rank-uncertified runs of review r2's random sample (rand_tuples.log): the named
    triple with the isogeny search, and the default triple of the tuple."""
    cases = [(["-2/3", "-7/6", "720/841", "2093/5046", "-1157614634000/7076072564427"], (2, 3, 4), 100.0),
             (["-1", "16/25", "64200/83521", "270921/2088025",
               "-43657218816292711359696/34419725277276172553329"], (1, 2, 4), 100.0),
             (["-5/4", "96/245", "-4780/11449", "8359791/11220020",
               "-631411610250904242144/569331403317605557445"], (0, 2, 4), 60.0)]
    out = []
    for S, tri, B in cases:
        S = [Fr(x) for x in S]
        t0 = time.time()
        r = X.extend(S, triple=tri, height=B)
        m = r.mw
        row = {"elements": [str(x) for x in S], "triple": list(tri), "B": B, "certified": r.certified,
               "rank_bounds": [m.rank_lower, m.rank_upper], "r": m.r, "points_added": m.points_added,
               "isogeny_curves": None if m.isogeny_info is None else
               [[c["index"], c["ellrank"], c["points_found"], c["ap_check"]] for c in m.isogeny_info["curves"]],
               "certified_radius": X.json_float(r.radius), "coverage_statement": r.coverage_statement(),
               "extensions": sorted(map(str, r.extensions)), "seconds": round(time.time() - t0, 1)}
        dflt = X.extend(S, height=B)
        row["default"] = {"triple": list(dflt.triple), "certified": dflt.certified, "r": dflt.mw.r,
                          "certified_radius": X.json_float(dflt.radius),
                          "extensions": sorted(map(str, dflt.extensions))}
        out.append(row)
        print("uncertified case %s: bounds %s r=%d isogenous %s -> certified %s; default triple %s "
              "certified %s (rank %d), extensions %s" % (
                  tri, row["rank_bounds"], m.r, row["isogeny_curves"], r.certified, row["default"]["triple"],
                  dflt.certified, dflt.mw.r, row["default"]["extensions"]), flush=True)
    return out


SECTIONS = [("gibbs1999_five_subsets_B200", sec_gibbs), ("fermat_B200", sec_fermat),
            ("multi_extension_quadruples_B80", sec_quads), ("brute_force_B40", sec_brute),
            ("bench", sec_bench), ("rank6_B800", sec_rank6), ("saturation_timing", sec_saturation),
            ("height_gap", sec_height_gap), ("growth_formula", sec_growth),
            ("family_T2_23", sec_family), ("ellheegner_T2_23", sec_heegner),
            ("reviewer_uncertified_cases", sec_uncertified)]


def main() -> int:
    d = load()
    for name, fn in SECTIONS:
        if name in d["sections"]:
            print("== %s: done earlier, skipped" % name, flush=True)
            continue
        print("== %s (%s)" % (name, X._utc_now()), flush=True)
        t0 = time.time()
        d["sections"][name] = {"result": fn(d), "seconds": round(time.time() - t0, 2),
                               "finished_utc": X._utc_now()}
        save(d)
    d["finished_utc"] = X._utc_now()
    save(d)
    print("== all sections done (%s)" % d["finished_utc"], flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
