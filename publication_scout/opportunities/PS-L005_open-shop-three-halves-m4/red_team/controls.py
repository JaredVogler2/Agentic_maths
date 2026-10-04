"""Red-team controls (independent of work/): W(m) family via rt_enum inst mode, plus mutation controls."""
import subprocess, json, math, sys
EXE = sys.argv[1]
def run(P):
    s = f"{len(P)} {len(P[0])}\n" + "\n".join(" ".join(map(str, r)) for r in P)
    return json.loads(subprocess.run([EXE, "inst"], input=s, capture_output=True, text=True, timeout=600).stdout)
def W(m):  # Woeginger: job j<m has m-1 on machine j; job m has 1 on every machine
    return [[(m - 1 if j == i else 0) for j in range(m)] + [1] for i in range(m)]
out = []
for m in range(2, 8):
    r = run(W(m)); exp = math.ceil(m / 2) + m - 1
    r.update(name=f"W({m})", expected_C=exp, match=(r["C"] == exp and r["beta"] == m and r["feasible_at_C_minus_1"] == 0)); out.append(r)
P = [list(row) for row in W(3)]; P.append([0] * len(P[0]))
r = run(P); r.update(name="W(3)+empty machine", match=(r["C"] == 4 and r["beta"] == 3)); out.append(r)
P = [[0,0,1,2],[0,2,1,0],[1,1,0,1],[2,0,1,0]]
r = run(P); r.update(name="F03 example B=3", match=(r["C"] == 4 and r["beta"] == 3)); out.append(r)
for r in out: print(json.dumps(r))
print("ALL_MATCH", all(r["match"] for r in out), "ALL_MUTANTS_REJECTED", all(r["mutants"] == r["mutants_rejected"] for r in out),
      "NO_SCHEDULE_VALID_AT_C-1", all(r["schedule_valid_for_C_minus_1"] == 0 for r in out))
