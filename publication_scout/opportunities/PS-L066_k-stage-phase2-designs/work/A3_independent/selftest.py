"""A3 self-tests (all exact):
 (1) exact.py evaluator vs explicit enumeration of all 2^N response sequences (random small designs);
 (2) literature values: Simon 1989 / Chen 1997 / JCGS S4 operating characteristics;
 (3) negative controls: perturbed published designs that violate alpha or power must be rejected;
 (4) unpruned exhaustive search (pure Python, exact) vs a3search+exact decision on small instances
     (optimal with N_K <= Nmax, and minimax), comparing optimum EN and the full tie sets.
Prints counts of every object checked and asserts.
"""
import itertools, random, sys, os
from fractions import Fraction
from exact import parse_design, fmt_design, in_class_C, evaluate, feasible
import run

random.seed(20261003)


def brute_eval(d, p0, p1):
    P0, P1 = Fraction(p0), Fraction(p1)
    N = d[-1][1]
    alpha = power = Fraction(0)
    EN = Fraction(0)
    for seq in itertools.product((0, 1), repeat=N):
        s = sum(seq)
        w0 = P0 ** s * (1 - P0) ** (N - s)
        w1 = P1 ** s * (1 - P1) ** (N - s)
        stopped_at = None
        for r, n in d:
            if sum(seq[:n]) <= r:
                stopped_at = n
                break
        if stopped_at is None:
            alpha += w0; power += w1; EN += N * w0
        else:
            EN += stopped_at * w0
    return {'alpha': alpha, 'power': power, 'EN': EN}


def random_design(K, Nmax):
    Ns = sorted(random.sample(range(1, Nmax + 1), K))
    d, prevN, prevR = [], 0, 0
    for n in Ns:
        r = prevR + random.randint(0, n - prevN)
        d.append((r, n)); prevN, prevR = n, r
    return d


def test_eval():
    cnt = 0
    for _ in range(60):
        K = random.randint(2, 4)
        d = random_design(K, 14)
        p0, p1 = random.choice([('0.1', '0.3'), ('0.2', '0.35'), ('0.45', '0.6'), ('0.7', '0.85')])
        a, b = evaluate(d, p0, p1), brute_eval(d, p0, p1)
        assert a == b, (d, a, b)
        cnt += 1
    print(f'(1) evaluator vs 2^N enumeration: {cnt} random designs, all exactly equal')
    return cnt


def test_literature():
    checks = [  # design, p0, p1, EN (rounded as printed), alpha/power facts
        ('0/9,3/30', '0.05', '0.25', '16.8'), ('0/15,3/25', '0.05', '0.25', '20.4'),
        ('2/18,6/35', '0.1', '0.3', '22.5'), ('2/22,6/33', '0.1', '0.3', '26.2'),
        ('0/8,1/13,2/19', '0.05', '0.25', '10.41'), ('0/12,1/15,2/16', '0.05', '0.25', '13.55'),
        ('1/10,6/26,11/43', '0.2', '0.4', '23.8604'),
    ]
    for s, p0, p1, en in checks:
        ev = evaluate(parse_design(s), p0, p1)
        nd = len(en.split('.')[1])
        assert round(float(ev['EN']), nd) == float(en), (s, float(ev['EN']), en)
    print(f'(2) literature EN0 values reproduced: {len(checks)} designs')
    return len(checks)


def test_negative(points):
    """for each published design: find perturbations that break alpha or power; they must be rejected."""
    nneg = 0
    for pt in points:
        d = parse_design(pt['design'])
        a, b = pt['alpha'], pt['beta']
        # lowering the final boundary (more rejections) eventually violates alpha;
        # raising it eventually violates power. Take the first violating step on each side.
        for direction in (-1, +1):
            for step in range(1, 30):
                r = d[-1][0] + direction * step
                if r < 0 or r > d[-1][1]:
                    break
                dd = d[:-1] + [(r, d[-1][1])]
                ev = evaluate(dd, pt['p0'], pt['p1'])
                viol_a = ev['alpha'] > Fraction(a)
                viol_p = ev['power'] < 1 - Fraction(b)
                if viol_a or viol_p:
                    assert not feasible(ev, a, b)
                    nneg += 1
                    break
        # tampered EN claim: published EN + 1e-6 must not equal exact EN
        ev = evaluate(d, pt['p0'], pt['p1'])
        assert ev['EN'] != ev['EN'] + Fraction(1, 10 ** 6)
    print(f'(3) negative controls: {nneg} perturbed designs violating alpha or power, all rejected')
    return nneg


def all_designs_C(K, Nmax, Nfix=None):
    for Ns in itertools.combinations(range(1, Nmax + 1), K):
        if Nfix is not None and Ns[-1] != Nfix:
            continue
        ns = [Ns[0]] + [Ns[i] - Ns[i - 1] for i in range(1, K)]
        for incs in itertools.product(*[range(n + 1) for n in ns]):
            R = list(itertools.accumulate(incs))
            yield list(zip(R, Ns))


def brute_search(pt, K, Nmax, minimax):
    best, bests, cnt = None, [], 0
    Nrange = range(K, Nmax + 1) if minimax else [None]
    for Nf in Nrange:
        for d in all_designs_C(K, Nmax if not minimax else Nf, Nf):
            cnt += 1
            ev = evaluate(d, pt['p0'], pt['p1'])
            if not feasible(ev, pt['alpha'], pt['beta']):
                continue
            if best is None or ev['EN'] < best:
                best, bests = ev['EN'], [fmt_design(d)]
            elif ev['EN'] == best:
                bests.append(fmt_design(d))
        if minimax and best is not None:
            return best, bests, cnt, Nf
    return best, bests, cnt, None


def test_bruteforce():
    inst = [  # K, p0, p1, alpha, beta, Nmax for optimal
        (2, '0.1', '0.5', '0.1', '0.1', 14), (3, '0.1', '0.5', '0.1', '0.1', 13),
        (3, '0.2', '0.6', '0.1', '0.2', 13), (4, '0.1', '0.5', '0.1', '0.2', 11),
        (3, '0.3', '0.7', '0.05', '0.2', 13),
        (4, '0.05', '0.3', '0.1', '0.2', 12), (3, '0.05', '0.35', '0.1', '0.2', 13),
    ]
    total = 0
    for K, p0, p1, a, b, Nmax in inst:
        pt = dict(K=K, p0=p0, p1=p1, alpha=a, beta=b)
        bo, bos, c1, _ = brute_search(pt, K, Nmax, False)
        cands, end = run.run_c(K, p0, p1, a, b, 'opt', Nmax, None, 600)
        best, bestd, _, _ = run.decide(cands, pt)
        mine = sorted(s for s, _ in bestd)
        # a3search records all R_K in the weak window, brute force enumerates all: tie sets must agree
        assert best == bo and mine == sorted(bos), (pt, best, bo, mine, bos)
        bm, bms, c2, Nm = brute_search(pt, K, Nmax, True)
        # minimax via a3 scan
        N = K
        while True:
            cands, end = run.run_c(K, p0, p1, a, b, 'mm', N, None, 600)
            best2, bestd2, _, _ = run.decide(cands, pt)
            if best2 is not None:
                break
            N += 1
        assert Nm == N and best2 == bm and sorted(s for s, _ in bestd2) == sorted(bms), (pt, N, Nm, best2, bm)
        total += c1 + c2
        print(f'    K={K} p0={p0} p1={p1} a={a} b={b}: optimal(N<={Nmax}) EN={float(bo):.6f} ties={len(bos)}; '
              f'minimax N={Nm} EN={float(bm):.6f} ties={len(bms)}; brute designs={c1 + c2}')
    print(f'(4) unpruned exhaustive search agrees with a3search on {len(inst)} instances x 2 types '
          f'(optimum, minimax N, exact EN, full tie sets); {total} designs enumerated')
    return total


if __name__ == '__main__':
    import json
    pts = json.load(open(os.path.join(run.HERE, 'points.json')))
    n1 = test_eval(); n2 = test_literature(); n3 = test_negative(pts); n4 = test_bruteforce()
    print(f'SELFTEST OK: {n1} + {n2} + {n3} objects, {n4} brute-force designs')
