#!/usr/bin/env python3
"""Validate rp.c (poset counter and mdfs counter) against the definition-level brute force
verification/smp.py:count_brute (all n! matchings, every pair tested) on
 (a) random profiles n = 2..7,
 (b) random 1-3 swap mutants of high-count instances (85, 83, 81, 61, 48, 388-n9 is brute-forced too).
Prints the number of instances checked and fails loudly on any disagreement."""
import os, random, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "verification"))
import smp
RP = os.path.join(HERE, "rp")
VAL = os.path.join(HERE, "val")
os.makedirs(VAL, exist_ok=True)
rng = random.Random(20261003)
cases = []
for k in range(600):
    n = rng.randint(2, 7)
    MP = [rng.sample(range(n), n) for _ in range(n)]
    WP = [rng.sample(range(n), n) for _ in range(n)]
    cases.append(("rand", MP, WP))
seeds = ["findings/F03_order7-lower-bound/instance_n7_85.txt", "findings/F03_order7-lower-bound/instance_n7_83_superseded.txt",
         "reproduction/instances/ong2025_n7.txt", "reproduction/instances/latin_A351413_n7.txt",
         "reproduction/instances/latin_A351413_n6.txt", "findings/F04_order9-lower-bound/instance_n9.txt"]
for s in seeds:
    MP0, WP0 = smp.read_instance(os.path.join(ROOT, s))
    n = len(MP0)
    reps = 8 if n == 9 else 60
    for k in range(reps):
        MP = [list(x) for x in MP0]; WP = [list(x) for x in WP0]
        for _ in range(rng.randint(1, 3)):
            P = MP if rng.random() < 0.5 else WP
            a = rng.randrange(n); i, j = rng.sample(range(n), 2)
            P[a][i], P[a][j] = P[a][j], P[a][i]
        cases.append(("mut:" + os.path.basename(s), MP, WP))
files = []
for idx, (tag, MP, WP) in enumerate(cases):
    fn = os.path.join(VAL, f"v{idx:04d}.txt")
    smp.write_instance(fn, MP, WP, tag)
    files.append(fn)
out = subprocess.run([RP, "count"] + files, capture_output=True, text=True, check=True).stdout.splitlines()
assert len(out) == len(files)
bad = 0; maxc = 0
for fn, line, (tag, MP, WP) in zip(files, out, cases):
    d = dict(kv.split("=") for kv in line.split()[1:5])
    b = smp.count_brute(MP, WP)
    maxc = max(maxc, b)
    if int(d["poset"]) != b or int(d["mdfs"]) != b:
        bad += 1; print("DISAGREE", fn, tag, line, "brute", b)
for fn in files: os.remove(fn)
print(f"checked {len(cases)} instances (600 random n=2..7, {len(cases)-600} mutants of published/claimed instances); max count {maxc}; disagreements {bad}")
assert bad == 0 and len(cases) > 0
print("PASS")
