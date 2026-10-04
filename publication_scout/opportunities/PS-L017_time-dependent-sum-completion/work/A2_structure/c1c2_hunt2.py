"""Targeted hunt (c_1, c_2 at the two ends): top two + a cluster just below them + a cluster near 1, N up to 18.
Usage: c1c2_hunt2.py seed count"""
import random, subprocess, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
seed, count = int(sys.argv[1]), int(sys.argv[2])
rng = random.Random(seed)
insts = []
for _ in range(count):
    N = rng.randint(6, 18)
    D = 100
    top = rng.uniform(1.5, 6.0)
    vals = set()
    kmid = rng.randint(1, N - 3)
    vals.add(int(D * top * 1.5)); vals.add(int(D * top * 1.02 + 1)); vals.add(int(D * top))
    while len(vals) < 3 + kmid:
        vals.add(int(D * rng.uniform(0.85 * top, 0.99 * top)))
    while len(vals) < N:
        vals.add(rng.randint(D + 1, int(D * rng.choice([1.05, 1.2, 1.5]))))
    insts.append((N, D, sorted(vals, reverse=True)[:N]))
inp = ''.join(f"{N} {D} {' '.join(map(str, bs))}\n" for N, D, bs in insts)
out = subprocess.run([os.path.join(HERE, 'venum'), '--noflip'], input=inp, capture_output=True, text=True).stdout.strip().split('\n')
chk = viol = ref = 0
for (N, D, bs), line in zip(insts, out):
    if line.startswith('ERROR'): ref += 1; continue
    kv = dict(t.split('=', 1) for t in line.split())
    seq = [int(x) for x in kv['optseq'].split(',')]
    chk += 1
    if {seq[0], seq[-1]} != {bs[1], bs[2]}:
        viol += 1
        if viol <= 10: print('VIOLATION', N, D, bs, 'optseq', seq, 'nopt', kv['nopt'])
print(f"seed={seed} instances_checked={chk} refused_overflow={ref} violations={viol}")
