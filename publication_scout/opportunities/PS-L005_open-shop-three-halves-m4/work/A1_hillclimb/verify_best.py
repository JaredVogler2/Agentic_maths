"""Re-certify the best instance of every A1 run (m = 4 production files runs/m4_*.jsonl) with the independent DFS
oracle and the definition-level checker: the stored CP-SAT schedule must pass the checker at the stored C, and the
DFS oracle must say infeasible at C-1 and feasible at C. Prints the number of instances checked."""
import glob, json, os, sys
from fractions import Fraction
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "A0_tools"))
import dfs_oracle, checker
rows, best_overall = [], Fraction(0)
n_checked = 0
evals = 0
for fn in sorted(glob.glob(os.path.join(os.path.dirname(__file__), "runs", "m4_*.jsonl"))):
    recs = [json.loads(l) for l in open(fn) if l.startswith("{")]
    summ = [r for r in recs if r.get("summary")]
    pts = [r for r in recs if not r.get("summary")]
    if not pts:
        continue
    b = pts[-1]
    P = b["P"]
    starts = {tuple(map(int, k.split(","))): v for k, v in b["starts"].items()}
    chk = checker.check(P, starts, b["C"])
    assert chk["beta"] == b["beta"]
    assert dfs_oracle.feasible(P, b["C"]) and not dfs_oracle.feasible(P, b["C"] - 1)
    n_checked += 1
    r = Fraction(b["C"], b["beta"])
    best_overall = max(best_overall, r)
    if summ:
        evals += summ[0]["evals"]
    rows.append({"file": os.path.basename(fn), "complete": bool(summ), "best_ratio": str(r), "C": b["C"], "beta": b["beta"],
                 "P": P, "evals": summ[0]["evals"] if summ else None})
for r in rows:
    print(json.dumps(r))
print(f"instances certified: {n_checked}; candidate evaluations in complete runs: {evals}; best ratio: {best_overall}")
