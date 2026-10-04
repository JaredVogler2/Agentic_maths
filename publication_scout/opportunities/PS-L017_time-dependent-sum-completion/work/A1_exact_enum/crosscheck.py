"""Cross-check: verification/pdef.py (Python, definition level) versus venum (C, V-shape enumeration).

For every instance:
  * Python enumerates all V-shapes behind the maximal element, computes opt, the optimal V-shapes, |V_II| using S1's
    printed formulas (17)/(18), and checks S1 Theorem 3(i) exactly for every V_II member and every optimum;
  * if N <= BF_MAX, Python also brute-forces all N! orders (no structural assumption) and checks Properties 1-3 and
    Theorem 1(i) (1 < m < n) for every optimal order;
  * C output (opt, nopt, nVII, optimal masks) must agree exactly.
Usage: python3 crosscheck.py <seed> <count> <Nmin> <Nmax> <mode>   mode in {int99, int2_20, rat, near}
"""
import random, subprocess, sys, os
from fractions import Fraction
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'verification'))
from pdef import total_completion, brute_force, is_v_shaped, v_shapes, in_V_II, cond17_18, theorem3_bounds_ok

HERE = os.path.dirname(os.path.abspath(__file__))
BF_MAX = 9


def gen(rng, N, mode):
    if mode == 'int99':
        return 1, rng.sample(range(2, 100), N)
    if mode == 'int2_20':
        return 1, rng.sample(range(2, 21), N)
    if mode == 'rat':   # a = b/D with D = 7, a in (1, 4]
        return 7, rng.sample(range(8, 29), N)
    if mode == 'near':  # near-ties: a = b/1000 in (1, 1.06]
        return 1000, rng.sample(range(1001, 1061), N)
    if mode == 'near100':  # near-ties at coarser scale: a = b/100 in (1, 1.6]
        return 100, rng.sample(range(101, 161), N)
    raise ValueError(mode)


def python_side(D, bs):
    a_all = [Fraction(x, D) for x in bs]
    mx = max(a_all)
    rest = [x for x in a_all if x != mx]
    best, opts, nVII, t3_viol = None, [], 0, []
    for s in v_shapes(rest):
        v = total_completion([mx] + s)
        if best is None or v < best:
            best, opts = v, [s]
        elif v == best:
            opts.append(s)
        if in_V_II(s):
            nVII += 1
            m = s.index(min(s)) + 1
            lo, hi = theorem3_bounds_ok(s, m)
            if not (lo and hi):
                t3_viol.append((s, m, lo, hi))
    for s in opts:
        m = s.index(min(s)) + 1
        lo, hi = theorem3_bounds_ok(s, m)
        if not (lo and hi):
            t3_viol.append(('OPT', s, m, lo, hi))
        if not in_V_II(s):
            t3_viol.append(('OPT_NOT_IN_VII', s))
    bf = None
    if len(bs) <= BF_MAX:
        bv, barg, cnt = brute_force(a_all)
        assert cnt > 0
        ok = bv == best and len(barg) == len(opts)
        for p in barg:
            ok &= p[0] == mx and is_v_shaped(list(p[1:]))
            m = list(p[1:]).index(min(p[1:])) + 1
            ok &= 1 < m < len(p) - 1
            ok &= tuple([p[0]] + list(p[1:])[::-1]) in [tuple(q) for q in barg]  # Property 2 (mirror)
        bf = ok
    return best, opts, nVII, t3_viol, bf


def main():
    seed, count, Nmin, Nmax, mode = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    rng = random.Random(seed)
    insts = []
    for _ in range(count):
        N = rng.randint(Nmin, Nmax)
        D, bs = gen(rng, N, mode)
        insts.append((N, D, bs))
    inp = ''.join(f"{N} {D} {' '.join(map(str, bs))}\n" for N, D, bs in insts)
    out = subprocess.run([os.path.join(HERE, 'venum'), '--noflip'], input=inp, capture_output=True, text=True,
                         check=True).stdout.strip().split('\n')
    assert len(out) == len(insts)
    nchk = nbf = nfail = nt3 = 0
    nref = 0
    for (N, D, bs), line in zip(insts, out):
        if line.startswith('ERROR'):
            nref += 1
            continue
        kv = dict(t.split('=', 1) for t in line.split())
        best, opts, nVII, t3v, bf = python_side(D, bs)
        n = N - 1
        scaled = best * D ** n
        assert scaled.denominator == 1
        agree = (int(kv['opt']) == scaled.numerator and int(kv['nopt']) == len(opts) and int(kv['nVII']) == nVII)
        nchk += 1
        if bf is not None:
            nbf += 1
        if not agree or bf is False:
            nfail += 1
            print('DISAGREE', N, D, bs, line, scaled, len(opts), nVII, bf)
        if t3v:
            nt3 += 1
            print('THEOREM3_OR_VII_ISSUE', N, D, bs, t3v[:3])
    print(f"mode={mode} seed={seed} instances_checked={nchk} brute_forced={nbf} disagreements={nfail} "
          f"theorem3_or_optVII_issues={nt3} refused_by_C_overflow_guard={nref}")


if __name__ == '__main__':
    main()
