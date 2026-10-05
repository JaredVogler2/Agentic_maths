"""C-D attack: Proposition 2 for structured / extreme positive Delta arrays (exact B&B certification)."""
import subprocess, random, sys, json
from driver import RT
rng = random.Random(4242)
cases = []
for n in (3, 4):
    E = n * (n - 1) // 2
    for big in (10, 100, 1000, 10**4, 10**5):
        for pos in range(E):                      # one huge coefficient at each position
            D = [1] * E; D[pos] = big; cases.append((n, D))
    cases.append((n, list(range(1, E + 1))))       # ascending
    cases.append((n, list(range(E, 0, -1))))       # descending
    cases.append((n, [10**4 if i % 2 else 1 for i in range(E)]))
    cases.append((n, [1] * (E - 1) + [10**5]))
    for _ in range(25 if n == 3 else 8):            # random wide range, log-uniform
        cases.append((n, [int(10 ** rng.uniform(0, 4.5)) for _ in range(E)]))
tot = ok = 0
out = open("results/delta_attack.jsonl", "w")
for n, D in cases:
    try:
        r = subprocess.run([RT, "decide", str(n), "0", "30"] + [str(x) for x in D], capture_output=True, text=True, timeout=300)
        s = r.stdout.strip(); good = "VERDICT=OPT_EQUALS_FORMULA" in s
        if r.returncode != 0 and not s: s = "ERROR rc=%d %s" % (r.returncode, r.stderr[-200:])
    except subprocess.TimeoutExpired:
        s, good = "TIMEOUT", False
    tot += 1; ok += good
    out.write(json.dumps({"n": n, "Delta": D, "out": s}) + "\n")
    if not good: print("NOT OK", n, D, s)
print(f"SUMMARY delta_attack instances={tot} opt_equals_formula={ok}")
