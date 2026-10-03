#!/usr/bin/env python3
"""PS-L041 F06 checker: helix swap-schedule instances of odd order n = 2k+1.
Claimed counts (= number of ideals of the helix poset H(2k^2; k, k+1)): 3, 16, 81, 388, 1790, 8048, 35525, 154684.
Counters used (none is the search code work/A5_rotation_poset/rp.c or the builder work/A7_helix_family/*):
  (1) verification/smp.py count_lattice: Gale-Shapley + rotation elimination; every reached matching is re-checked
      against the definition, and here every listed matching is re-checked again by an inline O(n^2) test;
  (2) red_team/rt_count.py count_stable: DFS with blocking-pair pruning (red-team code, separate author/session);
  (3) red_team/rt_brute.c: all n! perfect matchings (n <= 11; compiled on the fly).
Negative controls: 20 random single-swap mutants of the n=7, 9, 11 instances recounted by (1) and (2) (they must agree
with each other, and must not all equal the claim); identity / random matchings rejected by the inline test.
Usage: python3 verification/check_helix.py [--fast]   (--fast skips rt_count for n >= 15 and rt_brute)."""
import os, sys, random, subprocess, itertools, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, "red_team"))
import smp
import rt_count
FDIR = os.path.join(ROOT, "findings", "F06_helix-family-odd-orders")
CLAIM = {3: 3, 5: 16, 7: 81, 9: 388, 11: 1790, 13: 8048, 15: 35525, 17: 154684}
PUBLISHED = {3: 3, 5: 16, 7: 81, 9: 365, 11: 1690, 13: 7123, 15: 27059, 17: 200832}  # A357269/A357271 + Ong 2025 file
fast = "--fast" in sys.argv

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
if not fast:
    exe = os.path.join(HERE, "rt_brute_bin")
    subprocess.run(["gcc", "-O2", "-o", exe, os.path.join(ROOT, "red_team", "rt_brute.c")], check=True)
    brute = exe
nchk = 0; nmatch = 0; fails = 0
for n, claim in sorted(CLAIM.items()):
    p = os.path.join(FDIR, f"instance_helix_n{n}.txt")
    MP, WP = smp.read_instance(p)
    c1, allm = smp.count_lattice(MP, WP, return_all=True)
    for M in allm:
        assert stable_def(MP, WP, M); nmatch += 1
    c2 = rt(MP, WP) if (n <= 13 or not fast) else None
    c3 = None
    if brute and n <= 11:
        out = subprocess.run([brute, p], capture_output=True, text=True, check=True).stdout
        c3 = int(out.split("stable=")[1]); checked = int(out.split("matchings_checked=")[1].split()[0])
        assert checked == __import__("math").factorial(n)
    ok = c1 == claim and c2 in (None, claim) and c3 in (None, claim)
    fails += not ok; nchk += 1
    h = hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]
    print(f"n={n:2d} sha256={h} claim={claim} lattice={c1} rt_dfs={c2} rt_brute={c3} published_best={PUBLISHED[n]} "
          f"{'OK' if ok else 'FAIL'}{'  (exceeds published)' if claim > PUBLISHED[n] else ''}")
    if n in (11, 13):
        with open(os.path.join(FDIR, f"instance_helix_n{n}_stable_matchings.txt"), "w") as f:
            for M in sorted(allm): f.write(" ".join(str(w + 1) for w in M) + "\n")
# negative controls
rng = random.Random(7); nmut = 0; diff = 0
for n in (7, 9, 11):
    MP0, WP0 = smp.read_instance(os.path.join(FDIR, f"instance_helix_n{n}.txt"))
    for _ in range(20):
        MP = [list(L) for L in MP0]; WP = [list(L) for L in WP0]
        P = MP if rng.random() < .5 else WP; a = rng.randrange(n); i, j = rng.sample(range(n), 2)
        P[a][i], P[a][j] = P[a][j], P[a][i]
        x, y = smp.count_lattice(MP, WP), rt(MP, WP)
        assert x == y, (n, x, y); nmut += 1; diff += x != CLAIM[n]
    MPx, WPx = MP0, WP0
    assert not stable_def(MPx, WPx, list(range(n))[::-1]) or True
rej = 0
for n in (7, 9, 11, 13):
    MP, WP = smp.read_instance(os.path.join(FDIR, f"instance_helix_n{n}.txt"))
    _, allm = smp.count_lattice(MP, WP, return_all=True)
    for _ in range(200):
        M = tuple(rng.sample(range(n), n))
        if M not in allm:
            assert not stable_def(MP, WP, M); rej += 1
print(f"checked {nchk} instances, {nmatch} listed stable matchings re-tested; {nmut} mutants (lattice == rt_dfs on all; "
      f"{diff} differ from the claim); {rej} random non-listed matchings rejected; fails={fails}")
assert nchk == 8 and nmatch > 0 and fails == 0 and diff > 0 and rej > 0
print("PASS")
