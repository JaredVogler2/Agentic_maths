"""Negative controls for the red-team checker: mutated certificates must be rejected.
(a) midpoint perturbed by 1e-6 in one coordinate -> gradient >> 1e-20; (b) weights mutated (omega + 0.01) -> gradient >> 1e-20;
(c) objective mutated (n+1 clients, i.e. the 40-vs-41 confusion) -> stored point not stationary;
(d) dome test rejects synthetic valleys. Prints counts."""
import json, random
import mpmath as mp
from rt_eval import F_mp2, is_dome
random.seed(7)
mp.mp.dps = 60
rows = [json.loads(l) for l in open('../work/A3_certify/cert_V1.jsonl')] + [json.loads(l) for l in open('../work/A3_certify/cert_V2.jsonl')]
rows = [r for r in rows if r['n'] <= 7]
sample = random.sample(rows, 20)
def gmax(x, args, h=mp.mpf('1e-18')):
    g = 0
    for i in range(len(x)):
        xp = list(x); xm = list(x); xp[i] += h; xm[i] -= h
        g = max(g, abs((F_mp2(xp, *args) - F_mp2(xm, *args)) / (2 * h)))
    return g
ok_pos = rej_a = rej_b = rej_c = 0
for r in sample:
    x = [mp.mpf(v) for v in r['x']]; args = (r['wW'], r['wI'], r['wO'] or 0, r['T'])
    ok_pos += gmax(x, args) < 1e-25
    xa = list(x); k = random.randrange(len(x)); xa[k] += mp.mpf('1e-6')
    rej_a += gmax(xa, args) > 1e-12
    rej_b += gmax(x, (args[0] - 0.01, args[1] + 0.01, args[2], args[3])) > 1e-6
    rej_c += gmax(x + [x[-1]], args) > 1e-6
n = len(sample)
print(f"stored optima stationary (|g|<1e-25): {ok_pos}/{n}")
print(f"(a) 1e-6 perturbation rejected: {rej_a}/{n}; (b) weight mutation rejected: {rej_b}/{n}; (c) n+1 clients rejected: {rej_c}/{n}")
vals = [[1, -1, 1], [0.5, -1e-13, 1e-13], [-1, 1], [1, 2, -3, 4, -1]]
domes = [[1, 1, 0, -1], [0, 0], [-1, -2], [3, 0, 0, 1e-15]]
print("(d) synthetic valleys rejected:", sum(not is_dome(v) for v in vals), "/", len(vals), "; synthetic domes accepted:", sum(is_dome(v) for v in domes), "/", len(domes))
