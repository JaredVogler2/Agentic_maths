"""Adversarial hunt for optima violating "c_1 and c_2 (largest two of a_1..a_n) lie on opposite branches"
(equivalently: they occupy positions 1 and n). Mixture generators with clusters of huge / medium / near-1 rates.
Usage: c1c2_hunt.py seed count"""
import random, subprocess, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
seed, count = int(sys.argv[1]), int(sys.argv[2])
rng = random.Random(seed)
insts = []
for _ in range(count):
    N = rng.randint(4, 11)
    D = rng.choice([10, 100, 1000])
    vals = set()
    kind = rng.random()
    while len(vals) < N:
        u = rng.random()
        if kind < 0.33:   # two clusters
            x = rng.uniform(1.001, 1.5) if u < 0.6 else rng.uniform(5, 60)
        elif kind < 0.66:  # three clusters
            x = rng.uniform(1.001, 1.2) if u < 0.4 else (rng.uniform(1.5, 3) if u < 0.8 else rng.uniform(10, 200))
        else:             # log-uniform wide
            x = 10 ** rng.uniform(0.0005, 2.5)
        b = int(round(D * x))
        if b > D: vals.add(b)
    insts.append((N, D, sorted(vals, reverse=True)))
inp = ''.join(f"{N} {D} {' '.join(map(str, bs))}\n" for N, D, bs in insts)
out = subprocess.run([os.path.join(HERE, 'venum'), '--noflip'], input=inp, capture_output=True, text=True).stdout.strip().split('\n')
chk = viol = ref = 0
for (N, D, bs), line in zip(insts, out):
    if line.startswith('ERROR'): ref += 1; continue
    kv = dict(t.split('=', 1) for t in line.split())
    seq = [int(x) for x in kv['optseq'].split(',')]
    c1, c2 = bs[1], bs[2]
    chk += 1
    if {seq[0], seq[-1]} != {c1, c2}:
        viol += 1
        if viol <= 10: print('VIOLATION', N, D, bs, 'optseq', seq, 'nopt', kv['nopt'])
print(f"seed={seed} instances_checked={chk} refused_overflow={ref} violations={viol}")
