"""Structure of exact optima (A2). For random instances of several distributions, get every optimal V-shape from venum
(exact, int128) and record, in rank order of the non-minimal remaining elements c_1 > ... > c_{n-1} (mirror chosen
so that c_1 is on the right branch):
  * whether the optimum equals the period-4 rank pattern R L L R R L L ... (the pattern of S1 Examples 1-4),
  * the longest run of consecutive ranks on one branch,
  * whether c_1 and c_2 are on opposite branches,
  * whether the optimum is unique up to the mirror (nopt == 2),
  * how many flip-local optima exist (S1 Sec. 7 cyclic-shift descent landscape) and how many are not optimal.
Usage: structure.py seed count Nmin Nmax dist     dist in {u99, u20, near, logu, geom}
"""
import random, subprocess, sys, os, collections
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__))


def gen(rng, N, dist):
    if dist == 'u99':
        return 1, rng.sample(range(2, 100), N)
    if dist == 'u20':
        return 1, rng.sample(range(2, 21), N)
    if dist == 'near':
        return 1000, rng.sample(range(1001, 1101), N)
    if dist == 'logu':   # log-uniform a in [~1.1, 100], a = b/10: wide spread
        D = 10
        s = set()
        while len(s) < N:
            s.add(int(round(D * 10 ** rng.uniform(0.04, 2.0))))
        s = {x for x in s if x > D}
        while len(s) < N:
            s.add(rng.randint(D + 1, 100 * D))
        return D, sorted(s)
    if dist == 'geom':   # rates spread geometrically with jitter
        r = rng.uniform(1.3, 3.0)
        D = 10
        vals = set()
        x = 1.05
        while len(vals) < N:
            x *= r
            vals.add(int(D * (1 + x)))
        return D, sorted(vals)
    raise ValueError


def mask_sides(mask, n):
    # bit i (0-based) = 1 means c_{i+1} on the LEFT branch; normalise so that c_1 is RIGHT
    sides = ['L' if mask >> i & 1 else 'R' for i in range(n - 1)]
    if sides and sides[0] == 'L':
        sides = ['R' if s == 'L' else 'L' for s in sides]
    return ''.join(sides)


def period4(k):
    pat = 'RLLR'
    return ''.join(pat[i % 4] for i in range(k))


def main():
    seed, count, Nmin, Nmax, dist = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    rng = random.Random(seed)
    insts = []
    for _ in range(count):
        N = rng.randint(Nmin, Nmax)
        insts.append((N,) + gen(rng, N, dist))
    inp = ''.join(f"{N} {D} {' '.join(map(str, bs))}\n" for N, D, bs in insts)
    proc = subprocess.run([os.path.join(HERE, 'venum')], input=inp, capture_output=True, text=True)
    out = proc.stdout.strip().split('\n')
    stats = collections.Counter()
    runs = collections.Counter()
    examples = []
    for (N, D, bs), line in zip(insts, out):
        if line.startswith('ERROR'):
            stats['refused_overflow'] += 1
            continue
        kv = dict(t.split('=', 1) for t in line.split())
        n = N - 1
        masks = [int(x) for x in kv['optmasks'].split(',')]
        sides = sorted(set(mask_sides(m, n) for m in masks))
        stats['checked'] += 1
        stats['unique_up_to_mirror'] += int(kv['nopt']) == 2 and len(sides) == 1
        s = sides[0]
        stats['period4'] += s == period4(n - 1)
        stats['c1_c2_opposite'] += len(s) < 2 or s[1] != s[0]
        L = max(len(x) for x in s.replace('L', ' L').replace('R', ' R').split()) if s else 0
        # longest run of equal letters
        best = cur = 1
        for i in range(1, len(s)):
            cur = cur + 1 if s[i] == s[i - 1] else 1
            best = max(best, cur)
        runs[best] += 1
        stats['flip_local_optima_total'] += int(kv['nflip'])
        stats['instances_with_bad_flip_local_opt'] += int(kv['nflip_bad']) > 0
        if s != period4(n - 1) and len(examples) < 5:
            examples.append((N, D, bs, s, period4(n - 1)))
        if best >= 3 and len(examples) < 8:
            examples.append(('RUN>=3', N, D, bs, s))
    print(f"dist={dist} seed={seed} N={Nmin}..{Nmax} " + ' '.join(f"{k}={v}" for k, v in sorted(stats.items())))
    print('longest_run_hist', dict(sorted(runs.items())))
    for e in examples:
        print('  example', e)


if __name__ == '__main__':
    main()
