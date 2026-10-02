#!/usr/bin/env python3
"""Independent MIP model (HiGHS, via highspy) for: IRDCS of [1,n] with every modulus >= M.
Usage: highs_mip.py N M TIME_LIMIT   (run from this directory).  Appends one row to highs_mip.jsonl; a cover found
is re-checked here against the literal definition (a copy of least_length.check; importing OR-Tools alongside
highspy clashes on a shared HiGHS symbol), and written to certs/M###_n###_highs.json.
HiGHS is a floating-point MIP solver: an "Infeasible" status is evidence, not an exact certificate.
Variables y[a,m] for M <= m <= n-1, 1 <= a <= m, a+m <= n (class has >= 2 points in [1,n]).
Each modulus used at most once; each point covered exactly once."""
import sys, time, json, highspy, numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent


def check(n, cl, M):  # = least_length.check
    cov = [0] * (n + 1)
    mods = set()
    for a, m in cl:
        assert 1 <= a <= m and m >= M and m not in mods
        mods.add(m)
        pts = list(range(a, n + 1, m))
        assert len(pts) >= 2
        for p in pts:
            cov[p] += 1
    assert all(c == 1 for c in cov[1:])

n, M, tl = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3])
cls = [(a, m) for m in range(M, n) for a in range(1, m + 1) if a + m <= n]
idx = {c: i for i, c in enumerate(cls)}
h = highspy.Highs(); h.setOptionValue("time_limit", tl); h.setOptionValue("threads", 1)
h.setOptionValue("output_flag", True); h.setOptionValue("log_to_console", True)
N = len(cls)
h.addVars(N, np.zeros(N), np.ones(N))
h.changeColsIntegrality(N, np.arange(N, dtype=np.int32), np.array([highspy.HighsVarType.kInteger] * N))
inf = highspy.kHighsInf
for m in range(M, n):
    ids = [idx[a, m] for a in range(1, m + 1) if (a, m) in idx]
    if ids: h.addRow(-inf, 1, len(ids), np.array(ids, dtype=np.int32), np.ones(len(ids)))
for p in range(1, n + 1):
    ids = [idx[a, m] for (a, m) in cls if a <= p and (p - a) % m == 0]
    h.addRow(1, 1, len(ids), np.array(ids, dtype=np.int32), np.ones(len(ids)))
t = time.time(); h.run()
st = h.modelStatusToString(h.getModelStatus())
row = {"n": n, "M": M, "solver": "HiGHS " + h.version(), "status": st, "secs": round(time.time() - t, 1), "classes": N}
if st == "Optimal":
    x = h.getSolution().col_value
    sol = [cls[i] for i in range(N) if x[i] > 0.5]
    cnt = [0] * (n + 1)
    for a, m in sol:
        for q in range(a, n + 1, m): cnt[q] += 1
    assert all(c == 1 for c in cnt[1:]) and len({m for _, m in sol}) == len(sol)
    check(n, sol, M)
    out = HERE / "certs" / f"M{M:03d}_n{n:03d}_highs.json"
    out.write_text(json.dumps({"n": n, "min_modulus": M, "classes": sorted(([a, m] for a, m in sol), key=lambda c: c[1])}) + "\n")
    row["cert"] = str(out.relative_to(HERE))
with open(HERE / "highs_mip.jsonl", "a") as f:
    f.write(json.dumps(row) + "\n")
print("RESULT", json.dumps(row), flush=True)
