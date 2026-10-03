#!/usr/bin/env python3
"""Statement-fidelity check for Theorem M (PS-L055), 2026-10-03.

Checks the construction against the source definitions verbatim, NOT against the generator's own point lists:
 (D1) MPS 2009 manuscript / IWOCA 2007 / WCNT 006:13: a set of congruence classes x = a (mod m), 1 < m_1 < ... < m_t
      (distinct moduli), every x in [1,n] satisfies exactly one congruence, every congruence satisfied by >= 2
      numbers in [1,n].
 (D2) IWOCA 2007 alternate definition: sequence s_1..s_n with s_i = m iff s_{i+km} = m for all k with i+km in [1,n],
      every value appearing at least twice.
Each class from the generator is reduced to a pair (a mod m) using only its smallest point and its common difference;
membership is then recomputed from the congruence over the whole interval. Usage: fidelity_check.py t1 t2 ... | --range A B
"""
import sys, importlib.util, json
GEN = '/home/user/Agentic_maths/results/P05/mps1_construction/explicit_k45.py'
spec = importlib.util.spec_from_file_location('g', GEN); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)

def congruences(t):
    cls = g.construct(t)[0]
    out = []
    for c in cls:
        c = sorted(c); m = c[1] - c[0]
        out.append((c[0] % m, m))
    return out

def check_D1(cong, n):
    mods = [m for _, m in cong]
    assert len(set(mods)) == len(mods), 'moduli not distinct'
    assert min(mods) > 1
    hits = {}
    for a, m in cong:
        hits[(a, m)] = [x for x in range(1, n + 1) if (x - a) % m == 0]
        assert len(hits[(a, m)]) >= 2, ('class with <2 members', a, m)
    cnt = [0] * (n + 1)
    for v in hits.values():
        for x in v: cnt[x] += 1
    assert all(cnt[x] == 1 for x in range(1, n + 1)), 'not an exact cover'
    return min(mods), max(mods), sorted(mods)

def check_D2(cong, n):
    s = [0] * (n + 1)
    for a, m in cong:
        for x in range(1, n + 1):
            if (x - a) % m == 0: s[x] = m
    from collections import Counter
    C = Counter(s[1:])
    assert all(v >= 2 for v in C.values())
    for i in range(1, n + 1):
        m = s[i]
        for j in range(i % m or m, n + 1, m):
            assert s[j] == m
    return True

if __name__ == '__main__':
    a = sys.argv[1:]
    ts = list(range(int(a[1]), int(a[2]) + 1)) if a and a[0] == '--range' else [int(x) for x in a]
    ts = [t for t in ts if t >= 5 and t % 2 == 1 and t % 3 != 0]
    res = []
    for t in ts:
        n = 45 * t; h = (t - 1) // 2
        cong = congruences(t)
        mn, mx, mods = check_D1(cong, n); check_D2(cong, n)
        assert mods == list(range(12 * t - h, 31 * t + h + 1)), 'moduli set differs from [12t-h, 31t+h]'
        assert 2 * mn == 23 * t + 1
        assert len(cong) == 20 * t
        res.append({'t': t, 'n': n, 'classes': len(cong), 'min': mn, 'max': mx})
    print('checked %d objects (admissible t), all passed D1, D2, modulus-set and min=(23t+1)/2' % len(res))
    print(json.dumps(res[:3] + (['...'] if len(res) > 4 else []) + res[-1:]))
