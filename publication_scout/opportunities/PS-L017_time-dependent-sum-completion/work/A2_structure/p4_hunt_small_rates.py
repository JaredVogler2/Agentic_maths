"""P4 hunt in the regime NOT covered by Lemma L1 (n > c_1 + 3): all rates small, many jobs.
a = b/D with b drawn without repetition from (D, Dmax]. For each optimum check {x_1, x_n} = {c_1, c_2}.
Also counts instances in the unproven regime. Usage: p4_hunt_small_rates.py seed count Nmin Nmax D Dmax"""
import random, subprocess, sys, os
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__))
seed, count, Nmin, Nmax, D, Dmax = map(int, sys.argv[1:7])
rng = random.Random(seed)
insts = []
for _ in range(count):
    N = rng.randint(Nmin, Nmax)
    insts.append((N, D, rng.sample(range(D + 1, Dmax + 1), N)))
inp = ''.join(f"{N} {D} {' '.join(map(str, bs))}\n" for N, D, bs in insts)
out = subprocess.run([os.path.join(HERE, 'venum'), '--noflip'], input=inp, capture_output=True, text=True).stdout.strip().split('\n')
chk = viol = ref = unproven = 0
for (N, D, bs), line in zip(insts, out):
    if line.startswith('ERROR'): ref += 1; continue
    kv = dict(t.split('=', 1) for t in line.split())
    srt = sorted(bs, reverse=True); c = srt[1:]; n = N - 1
    if Fraction(n) > Fraction(c[0], D) + 3: unproven += 1
    for mask in map(int, kv['optmasks'].split(',')):
        L = [c[i] for i in range(n - 1) if mask >> i & 1]; R = [c[i] for i in range(n - 1) if not mask >> i & 1]
        x = L + [c[-1]] + R[::-1]
        chk += 1
        if {x[0], x[-1]} != {c[0], c[1]}:
            viol += 1
            if viol <= 5: print('VIOLATION', N, D, srt, x)
print(f"seed={seed} N={Nmin}..{Nmax} D={D} b<={Dmax} optima_checked={chk} instances_in_unproven_regime={unproven} refused={ref} violations={viol}")
