"""Independent red-team checker for verification/cert_N7_A.json (PS-L062).
Written from the Sobel-Groll nested definition quoted in deep_dive.md; imports no discovery-agent code.
Checks:
 (1) legality: replays each root-to-leaf path symbolically, maintaining (B, D, C) per Sobel-Groll;
     a test must be a proper nonempty subset of D when |D|>=2, else a nonempty subset of B; no test once B=D=empty.
 (2) correctness: at each leaf, the set of the 128 defect vectors consistent with the path outcomes must be a
     single vector (classification determined) -- an information-theoretic check independent of (1).
     Also each leaf must be reached only when the nested state says everything is classified.
 (3) value: E[#tests] computed two ways: (a) sum over leaves of depth * P(leaf) with integer weights;
     (b) per-vector walk (simulate tree on each of 128 vectors). Exact.
 (4) optimum: independent exact DP over nested states (B,D) with posterior reasoning (Result 1),
     to see whether the claimed value is the nested optimum (not strictly part of claim).
 (5) negative controls: mutated trees must be rejected / change value.
"""
import json, sys, copy, itertools
from fractions import Fraction as F
from functools import lru_cache

path = sys.argv[1]
cert = json.load(open(path))
p = [F(x) for x in cert['p']]
N = len(p)
q = [1 - x for x in p]
claimed = F(cert['claimed_value'])
ALL = (1 << N) - 1

def prob_vec(v):
    r = F(1)
    for i in range(N):
        r *= p[i] if (v >> i) & 1 else q[i]
    return r

def mask(lst):
    m = 0
    for i in lst:
        assert 0 <= i < N, i
        assert not (m >> i) & 1, "duplicate unit in test"
        m |= 1 << i
    return m

class Bad(Exception): pass

def check_tree(tree):
    """returns (E_leafsum, n_leaves, n_internal); raises Bad on violation."""
    stats = {'leaves': 0, 'internal': 0}
    def rec(node, B, D, C, consistent, depth):
        # normalise: singleton D is classified defective
        if bin(D).count('1') == 1:
            C |= D; D = 0
        if node is None:
            if B or D:
                raise Bad(f"leaf with unclassified units B={B:b} D={D:b}")
            if C != ALL: raise Bad("leaf: C != all")
            if len(consistent) != 1:
                raise Bad(f"leaf with {len(consistent)} consistent vectors (not determined)")
            stats['leaves'] += 1
            return depth * sum(prob_vec(v) for v in consistent)
        stats['internal'] += 1
        if set(node.keys()) - {'test', 'pos', 'neg'}: raise Bad("bad keys")
        T = mask(node['test'])
        if T == 0: raise Bad("empty test")
        if D:
            if (T & ~D) or T == D: raise Bad(f"test {T:b} not a proper subset of D={D:b}")
            # positive: D <- T, D\T back to B ; negative: C += T, D <- D\T (still defective)
            posst = (B | (D & ~T), T, C)
            negst = (B, D & ~T, C | T)
        else:
            if not B: raise Bad("test with nothing left to classify")
            if T & ~B: raise Bad(f"test {T:b} not subset of B={B:b}")
            posst = (B & ~T, T, C)
            negst = (B & ~T, 0, C | T)
        cpos = [v for v in consistent if v & T]
        cneg = [v for v in consistent if not v & T]
        e = F(0)
        # Both branches must exist structurally (a None child is a leaf). If a branch has zero consistent
        # vectors it is unreachable; require it then to be a leaf, but it must still be legal (it won't be
        # determined -> we allow 0-probability unreachable leaf only if consistent set empty).
        for key, st, cons in (('pos', posst, cpos), ('neg', negst, cneg)):
            if key not in node: raise Bad("missing branch")
            if not cons:
                if node[key] is not None: raise Bad("unreachable subtree")
                continue
            e += rec(node[key], st[0], st[1], st[2], cons, depth + 1)
        return e
    e = rec(tree, ALL, 0, 0, list(range(1 << N)), 0)
    return e, stats

def walk_value(tree):
    tot = F(0); counts = {}
    for v in range(1 << N):
        node = tree; d = 0
        known_pos = []; known_neg = []
        while node is not None:
            T = mask(node['test']); d += 1
            if v & T: known_pos.append(T); node = node['pos']
            else: known_neg.append(T); node = node['neg']
        # re-derive classification: units in negative tests are good; check unique consistency
        cands = [w for w in range(1 << N) if all(w & T for T in known_pos) and all(not w & T for T in known_neg)]
        if cands != [v]: raise Bad(f"vector {v:07b} not determined: {len(cands)} candidates")
        counts[d] = counts.get(d, 0) + 1
        tot += d * prob_vec(v)
    return tot, counts

# integer weight check: p_i = a_i/b_i ; common denominator
from math import lcm
den = 1
for x in p: den = den * x.denominator
def int_value(tree):
    tot = 0
    for v in range(1 << N):
        node = tree; d = 0
        while node is not None:
            T = mask(node['test']); d += 1
            node = node['pos'] if v & T else node['neg']
        w = 1
        for i in range(N):
            x = p[i] if (v >> i) & 1 else q[i]
            w *= x.numerator * (den // x.denominator) if False else 1
        # exact integer weight: prod(num_i)/prod(den_i), prod(den_i) == den
        num = 1
        for i in range(N):
            x = p[i] if (v >> i) & 1 else q[i]
            num *= x.numerator * (p[i].denominator // x.denominator)
        tot += d * num
    return F(tot, den)

@lru_cache(maxsize=None)
def opt(B, D):
    """min expected further tests; D nonempty means 'at least one defective in D', |D|>=2."""
    if bin(D).count('1') == 1: D = 0
    if D == 0 and B == 0: return F(0)
    best = None
    def qprod(S):
        r = F(1)
        for i in range(N):
            if (S >> i) & 1: r *= q[i]
        return r
    if D:
        qD = qprod(D)
        sub = (D - 1) & D
        while sub:
            if sub != D:
                pp = (1 - qprod(sub)) / (1 - qD)
                val = 1 + pp * opt(B | (D & ~sub), sub) + (1 - pp) * opt(B, D & ~sub)
                if best is None or val < best: best = val
            sub = (sub - 1) & D
    else:
        sub = B
        while sub:
            qs = qprod(sub)
            val = 1 + (1 - qs) * opt(B & ~sub, sub) + qs * opt(B & ~sub, 0)
            if best is None or val < best: best = val
            sub = (sub - 1) & B
    return best

if __name__ == '__main__':
    import math
    lo, hi = 1 - 1 / math.sqrt(2), (3 - math.sqrt(5)) / 2
    print("N =", N, "p =", [str(x) for x in p])
    print("all p in [1-1/sqrt2, (3-sqrt5)/2]:", all(lo <= float(x) <= hi for x in p), (lo, hi))
    tree = cert['tree']
    e1, st = check_tree(tree)
    print("legality+determinacy: PASS; leaves =", st['leaves'], "internal nodes =", st['internal'])
    e2, counts = walk_value(tree)
    e3 = int_value(tree)
    print("E (leaf-sum)   =", e1, float(e1))
    print("E (per-vector) =", e2, " depth histogram:", dict(sorted(counts.items())))
    print("E (int-weight) =", e3)
    print("claimed        =", claimed, " match all three:", e1 == e2 == e3 == claimed)
    o = opt(ALL, 0)
    print("independent nested-optimum DP =", o, float(o), " equals claimed:", o == claimed,
          " states:", opt.cache_info().currsize)
    # ---------- negative controls ----------
    print("--- negative controls ---")
    nc_pass = 0; nc_total = 0
    def expect_reject(name, t):
        global nc_pass, nc_total
        nc_total += 1
        try:
            check_tree(t); walk_value(t)
            print("  NOT rejected:", name)
        except (Bad, AssertionError, TypeError, KeyError) as ex:
            nc_pass += 1; print("  rejected OK:", name, "->", str(ex)[:70])
    # (a) delete the last test in a deep branch (truncate): replace some internal node by leaf
    def nodes(t, pathk=()):
        if t is None: return
        yield pathk, t
        yield from nodes(t['pos'], pathk + ('pos',))
        yield from nodes(t['neg'], pathk + ('neg',))
    allnodes = list(nodes(tree))
    import random
    rng = random.Random(1)
    def setat(t, pathk, val):
        t = copy.deepcopy(t)
        if not pathk: return val
        cur = t
        for k in pathk[:-1]: cur = cur[k]
        cur[pathk[-1]] = val
        return t
    for pk, nd in rng.sample(allnodes[1:], 5):
        expect_reject(f"truncate at {''.join(k[0] for k in pk)}", setat(tree, pk, None))
    # (b) swap pos/neg at root
    t = copy.deepcopy(tree); t['pos'], t['neg'] = t['neg'], t['pos']
    expect_reject("swap pos/neg at root", t)
    # (c) non-nested test: after root positive on {3,6}, test {3,0} (mixes D with B)
    t = copy.deepcopy(tree); t['pos']['test'] = [3, 0]
    expect_reject("mix D with B unit after positive", t)
    # (d) test whole D (not proper subset)
    t = copy.deepcopy(tree); t['pos']['test'] = [3, 6]
    expect_reject("retest all of D", t)
    # (e) relabel units randomly within tree (should break correctness or legality, or keep legal by symmetry)
    # (f) a legal but suboptimal tree: individual testing of 7 units -> value must be 7, accepted
    def indiv(i):
        if i == N: return None
        return {'test': [i], 'pos': indiv(i + 1), 'neg': indiv(i + 1)}
    ti = indiv(0)
    e, _ = check_tree(ti)
    print("  positive control individual testing: accepted, E =", e, "(expect 7)", e == 7)
    # (g) random leaf-depth perturbation: random subtree mutations of test sets
    rej = 0; trials = 200
    for _ in range(trials):
        pk, nd = rng.choice(allnodes)
        newtest = sorted(rng.sample(range(N), rng.randint(1, 3)))
        if newtest == sorted(nd['test']): continue
        t = setat(tree, pk + ('test',), newtest)
        try:
            check_tree(t); walk_value(t)
            ev = int_value(t)
            if ev == claimed: print("  WARNING mutated tree with same value", pk, newtest)
        except (Bad, AssertionError):
            rej += 1
    print(f"  random test-set mutations: {rej}/{trials} rejected (rest legal-but-different trees)")
    print(f"negative controls: {nc_pass}/{nc_total} rejected as expected")
