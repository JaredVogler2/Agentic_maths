#!/usr/bin/env python3
"""PS-L041 F09 checker: swap-schedule instances (findings/F09_swap-schedule-search/instance_n{n}_{count}.txt).
Claimed counts are read from the file names. Counters used (none is the search code work/A8_boundary_defects/sa*.c,
the abstract DP in sched.py, or work/A5_rotation_poset/rp.c):
  (1) verification/smp.py count_lattice (Gale-Shapley + rotation elimination; each reached matching re-checked), and
      every listed matching re-tested here by an inline O(n^2) blocking-pair test;
  (2) red_team/rt_count.py count_stable (DFS with blocking-pair pruning; red-team code);
  (3) red_team/rt_brute.c (all n! matchings), for n <= 11.
Negative controls: 20 single-swap mutants per instance (n <= 11) recounted by (1) and (2) (must agree; not all equal
the claim); 200 random non-listed matchings per instance rejected by the inline test.
Usage: python3 verification/check_f09.py [--no-brute]"""
import os, sys, re, glob, math, random, subprocess, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, "red_team"))
import smp, rt_count
FDIR = os.path.join(ROOT, "findings", "F09_swap-schedule-search")
PUBLISHED = {7: 81, 8: 268, 9: 365, 10: 1000, 11: 1690, 12: 6472, 13: 7123, 15: 27059, 17: 200832}
PREVIOUS_OURS = {7: 85, 9: 388, 11: 1790, 13: 8048, 15: 35525, 17: 154684}

def stable_def(MP, WP, match):
    n = len(MP); hus = [None] * n
    for m, w in enumerate(match):
        if hus[w] is not None: return False
        hus[w] = m
    for m in range(n):
        for w in range(n):
            if MP[m].index(w) < MP[m].index(match[m]) and WP[w].index(m) < WP[w].index(hus[w]): return False
    return True

def rt(MP, WP):
    n = len(MP)
    mr, wr = rt_count.lists_to_ranks(n, [[x + 1 for x in L] for L in MP], [[x + 1 for x in L] for L in WP])
    return rt_count.count_stable(n, mr, wr)[0]

brute = None
if "--no-brute" not in sys.argv:
    brute = os.path.join(HERE, "rt_brute_bin")
    subprocess.run(["gcc", "-O2", "-o", brute, os.path.join(ROOT, "red_team", "rt_brute.c")], check=True)
files = sorted(glob.glob(os.path.join(FDIR, "instance_n*_*.txt")), key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])
files = [p for p in files if "stable_matchings" not in p]
rng = random.Random(9); ninst = nmatch = nmut = diff = rej = fails = 0
for p in files:
    n, claim = map(int, re.match(r"instance_n(\d+)_(\d+)\.txt", os.path.basename(p)).groups())
    MP, WP = smp.read_instance(p); assert len(MP) == n
    c1, allm = smp.count_lattice(MP, WP, return_all=True)
    assert len(set(allm)) == len(allm)
    for M in allm:
        assert stable_def(MP, WP, M); nmatch += 1
    c2 = rt(MP, WP)
    c3 = None
    if brute and n <= 11:
        out = subprocess.run([brute, p], capture_output=True, text=True, check=True).stdout
        c3 = int(out.split("stable=")[1]); assert int(out.split("matchings_checked=")[1].split()[0]) == math.factorial(n)
    ok = c1 == claim and c2 == claim and c3 in (None, claim)
    fails += not ok; ninst += 1
    h = hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]
    print(f"{os.path.basename(p)} n={n} sha256={h} claim={claim} lattice={c1} rt_dfs={c2} rt_brute={c3} "
          f"published_best={PUBLISHED.get(n)} previous_ours={PREVIOUS_OURS.get(n)} {'OK' if ok else 'FAIL'}", flush=True)
    with open(p.replace(".txt", "_stable_matchings.txt"), "w") as f:
        for M in sorted(allm): f.write(" ".join(str(w + 1) for w in M) + "\n")
    if n <= 11:
        for _ in range(20):
            A = [list(L) for L in MP]; B = [list(L) for L in WP]
            P = A if rng.random() < .5 else B; a = rng.randrange(n); i, j = rng.sample(range(n), 2)
            P[a][i], P[a][j] = P[a][j], P[a][i]
            x, y = smp.count_lattice(A, B), rt(A, B)
            assert x == y, (p, x, y); nmut += 1; diff += x != claim
    S = set(allm)
    for _ in range(200):
        M = tuple(rng.sample(range(n), n))
        if M not in S:
            assert not stable_def(MP, WP, M); rej += 1
print(f"checked {ninst} instances; {nmatch} listed stable matchings re-tested; {nmut} mutants (lattice == rt_dfs on all, "
      f"{diff} differ from the claim); {rej} random non-listed matchings rejected; fails={fails}")
assert ninst > 0 and fails == 0 and (nmut == 0 or diff > 0) and rej > 0
print("PASS")
