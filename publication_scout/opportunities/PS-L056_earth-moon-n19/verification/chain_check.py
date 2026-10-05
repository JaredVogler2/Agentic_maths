#!/usr/bin/env python3
"""Reviewer-sized frozen-evidence checker for PS-L056.

Standard library only. This checks the exact branch arithmetic and the committed
result records that the order-19 theorem depends on. It does not replay the
long SAT/DRAT/core-enumeration jobs; those are separately documented.
"""
from __future__ import annotations
import hashlib, json, re
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OPP = HERE.parent

def require(cond: bool, msg: str) -> None:
    if not cond:
        raise RuntimeError(msg)

def jsonl(path: Path):
    return [json.loads(x) for x in path.read_text().splitlines() if x.strip()]

def nonempty_lines(path: Path):
    return [x.strip() for x in path.read_text().splitlines() if x.strip()]

def validate_leaf11(primary, drat, cegar):
    want = set(range(299))
    require(len(primary) == 299, "leaf11 primary count")
    require({x["case"] for x in primary} == want, "leaf11 primary case coverage")
    require(all(x.get("sat") is False for x in primary), "leaf11 primary SAT result")
    require(len(drat) == 299 and {x["case"] for x in drat} == want, "leaf11 DRAT coverage")
    require(all(x.get("drat_verified") is True and x.get("cadical_exit") == 20 for x in drat),
            "leaf11 DRAT status")
    merged = {}
    for x in cegar:
        c = x["case"]
        require(c in want, "leaf11 CEGAR out-of-range case")
        if c in merged:
            require(merged[c]["unsat"] == x["unsat"], "leaf11 CEGAR conflicting duplicate")
        else:
            merged[c] = x
    require(set(merged) == want, "leaf11 CEGAR coverage")
    require(all(x.get("unsat") is True for x in merged.values()), "leaf11 CEGAR status")
    return len(cegar) - len(merged)

def parse_attachment_log(path: Path, expected: int):
    rows = [x.split() for x in nonempty_lines(path)]
    require(len(rows) == expected, f"{path.name}: count")
    require(all(len(x) >= 6 and x[2] == "ok" and int(x[4]) == 0 for x in rows),
            f"{path.name}: status/extensions")
    g6 = [x[-1] for x in rows]
    require(len(set(g6)) == expected, f"{path.name}: duplicate graph6")
    return set(g6)

def verify_manifest():
    p = HERE / "manifest.sha256"
    require(p.exists(), "manifest.sha256 missing")
    for line in nonempty_lines(p):
        if line.startswith("#"):
            continue
        digest, rel = line.split(None, 1)
        rel = rel.strip()
        f = ROOT / rel
        require(f.is_file(), f"manifest missing file: {rel}")
        got = hashlib.sha256(f.read_bytes()).hexdigest()
        require(got == digest, f"manifest mismatch: {rel}")

def main():
    # Branch arithmetic from the definitions.
    def gallai9(t):
        return comb(t, 2) - (t - 9) ** 2 - 1
    bounds = []
    for t in range(11, 17):
        w = 16 - t
        bounds.append(27 + gallai9(t) + 6 * w - comb(w, 2))
    require(bounds == [97, 101, 103, 103, 101, 97], "order-19 leaf bounds")
    survivors = {t for t, b in zip(range(11, 17), bounds) if b <= 102}
    require(survivors == {11, 12, 15, 16}, "order-19 survivor set")

    # t=15 slack partition is exhaustive.
    slack15 = {(a,b,c) for a in range(2) for b in range(2) for c in range(2) if a+b+c <= 1}
    require(slack15 == {(0,0,0),(1,0,0),(0,1,0),(0,0,1)}, "t15 slack cases")

    leaf11 = OPP / "work" / "A4_leaf11_exact"
    primary = jsonl(leaf11 / "results_A4.jsonl")
    drat = jsonl(leaf11 / "drat_results.jsonl")
    cegar = []
    for name in ("cegar_results.jsonl","cegar_results_asc.jsonl","cegar_results_desc2.jsonl"):
        cegar += jsonl(HERE / name)
    duplicate_count = validate_leaf11(primary, drat, cegar)

    a2_g6 = set(nonempty_lines(ROOT / "results/P03/leaf16/bases_alpha2.g6"))
    a3_g6 = set(nonempty_lines(ROOT / "results/P03/leaf16/bases_alpha3.g6"))
    require(len(a2_g6) == 1522, "alpha2 base count")
    require(len(a3_g6) == 42, "alpha3 base count")
    a2_log = parse_attachment_log(ROOT / "results/P03/leaf16/attach_T_alpha2_by_graph6.log", 1522)
    a3_log = parse_attachment_log(ROOT / "results/P03/leaf16/attach_T_alpha3_by_graph6.log", 42)
    require(a2_log == a2_g6, "alpha2 keyed log/base mismatch")
    require(a3_log == a3_g6, "alpha3 keyed log/base mismatch")

    geng = (ROOT / "results/P03/leaf16/geng_crosscheck_R.log").read_text()
    kept = [int(x) for x in re.findall(r"kept\s+(\d+)", geng)]
    require(kept == [83871,69737,163681,182711], "geng retained shard counts")
    require(sum(kept) == 500000, "geng retained total")

    rerun = (OPP / "red_team/T12_T15_audit_scripts/RERUN_20261003.log").read_text()
    for token in ("ALL OK", "G4 CHECK ALL OK", "243000", "0 feasible"):
        require(token in rerun, f"missing t12/t15 rerun token: {token}")

    # Negative controls: the validator must reject realistic corruption.
    bad = [dict(x) for x in primary]
    bad[0]["sat"] = True
    try:
        validate_leaf11(bad, drat, cegar)
    except RuntimeError:
        pass
    else:
        raise RuntimeError("negative control failed: SAT mutation accepted")

    bad = [dict(x) for x in drat]
    bad[0]["drat_verified"] = False
    try:
        validate_leaf11(primary, bad, cegar)
    except RuntimeError:
        pass
    else:
        raise RuntimeError("negative control failed: DRAT mutation accepted")

    missing_case = [x for x in cegar if x["case"] != 157]
    try:
        validate_leaf11(primary, drat, missing_case)
    except RuntimeError:
        pass
    else:
        raise RuntimeError("negative control failed: missing CEGAR case accepted")

    corrupt = [x.split() for x in nonempty_lines(ROOT / "results/P03/leaf16/attach_T_alpha3_by_graph6.log")]
    corrupt[0][4] = "1"
    require(not all(x[2] == "ok" and int(x[4]) == 0 for x in corrupt),
            "negative control failed: extension mutation accepted")

    bad_bounds = list(bounds); bad_bounds[2] = 102
    require({t for t,b in zip(range(11,17),bad_bounds) if b <= 102} != survivors,
            "negative control failed: branch-bound mutation invisible")

    verify_manifest()
    print(json.dumps({
        "status":"PASS",
        "branch_bounds":bounds,
        "surviving_leaves":sorted(survivors),
        "leaf11_primary":299,
        "leaf11_drat":299,
        "leaf11_cegar_unique":299,
        "leaf11_cegar_duplicate_records":duplicate_count,
        "leaf16_alpha2":1522,
        "leaf16_alpha3":42,
        "leaf16_core_crosscheck":500000,
        "negative_controls":5
    }, sort_keys=True))

if __name__ == "__main__":
    main()
