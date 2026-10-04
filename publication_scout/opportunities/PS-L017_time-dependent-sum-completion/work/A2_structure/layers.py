"""Test layered-pair properties of exact optima (all optimal V-shapes from venum, int128 exact):
  P4  : the two largest remaining elements c_1, c_2 occupy positions 1 and n;
  PAIR: for every level k <= min(|L|, |R|) (|L| = m-1 elements before the minimum, |R| = n-m after it),
        {x_k, x_{n+1-k}} = {c_{2k-1}, c_{2k}} (ranks among the n remaining elements, descending).
Generators: u99, u20, near (a in (1, 1.6]), logu (a in [1.1, 100]), clusters. Usage: layers.py seed count Nmin Nmax"""
import random, subprocess, sys, os, collections
HERE = os.path.dirname(os.path.abspath(__file__))
seed, count, Nmin, Nmax = map(int, sys.argv[1:5])
rng = random.Random(seed)

def gen(N):
    kind = rng.choice(['u99', 'u20', 'near', 'logu', 'clu'])
    if kind == 'u99': return kind, 1, rng.sample(range(2, 100), N)
    if kind == 'u20': return kind, 1, rng.sample(range(2, 2 + max(N, 19)), N)
    if kind == 'near': return kind, 100, rng.sample(range(101, 161), N)
    vals = set()
    while len(vals) < N:
        if kind == 'logu': x = 10 ** rng.uniform(0.04, 2.0)
        else: x = rng.choice([rng.uniform(1.01, 1.3), rng.uniform(2, 3), rng.uniform(8, 20)])
        vals.add(int(round(10 * x)))
    vals = {v for v in vals if v > 10}
    while len(vals) < N: vals.add(rng.randint(11, 200))
    return kind, 10, list(vals)

insts = []
for _ in range(count):
    N = rng.randint(Nmin, Nmax); insts.append((N,) + gen(N))
inp = ''.join(f"{N} {D} {' '.join(map(str, bs))}\n" for N, k, D, bs in insts)
out = subprocess.run([os.path.join(HERE, 'venum'), '--noflip'], input=inp, capture_output=True, text=True).stdout.strip().split('\n')
st = collections.Counter(); ex = []
for (N, kind, D, bs), line in zip(insts, out):
    if line.startswith('ERROR'): st['refused'] += 1; continue
    kv = dict(t.split('=', 1) for t in line.split())
    n = N - 1
    srt = sorted(bs, reverse=True); c = srt[1:]          # c[0] = c_1 ... c[n-1] = min
    rank = {v: i + 1 for i, v in enumerate(c)}
    mn = c[-1]
    # rebuild every optimal sequence from its mask (same convention as venum.build)
    for mask in map(int, kv['optmasks'].split(',')):
        L = [c[i] for i in range(n - 1) if mask >> i & 1]; R = [c[i] for i in range(n - 1) if not mask >> i & 1]
        x = L + [mn] + R[::-1]
        st['opt_sequences'] += 1
        p4 = {x[0], x[-1]} == {c[0], c[1]}
        st['P4_ok'] += p4
        kmax = min(len(L), len(R))
        pair = all({rank[x[k - 1]], rank[x[n - k]]} == {2 * k - 1, 2 * k} for k in range(1, kmax + 1))
        st['PAIR_ok'] += pair
        st[f'kind_{kind}'] += 1
        if (not p4 or not pair) and len(ex) < 8:
            ex.append((kind, N, D, sorted(bs, reverse=True), [rank[v] for v in x], 'P4' if not p4 else 'PAIR'))
    st['instances'] += 1
print(f"seed={seed} N={Nmin}..{Nmax} " + ' '.join(f"{k}={v}" for k, v in sorted(st.items())))
for e in ex: print('  counterexample', e)
