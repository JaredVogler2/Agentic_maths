"""PS-L062 definition-level checker for claim F01 (publication gate, 2026-10-03). Standard library only, exact Fractions.

Claim F01: N = 7, p = (3/10, 3/10, 3/10, 3/10, 3/8, 3/8, 3/8). Then
  (i)   every p_i lies in the closed interval [1 - 1/sqrt2, (3 - sqrt5)/2] (exact, by squaring);
  (ii)  the decision tree in cert_N7_A.json is a legal NESTED procedure (Sobel-Groll class) that classifies every one
        of the 2^7 defect vectors correctly, with expected number of tests exactly 33126821/5120000;
  (iii) GPTA (Malinovsky 2020, Def. 1, fixed initial order, returned unit goes to the FRONT of the remaining order),
        minimised over ALL 7! = 5040 initial orders, has expected number of tests exactly 33135893/5120000;
  (iv)  hence E[tree] < min over orders E[GPTA], gap exactly 567/320000, and Conjecture 2 fails (literal reading).

This file re-implements both definitions from SPEC.md; it imports no project code. GPTA is evaluated two ways:
an exact expected-value recursion over the remaining queue for all 5040 orders, both tie-breaking choices, and a
direct per-defect-vector simulation for one representative of each of the 35 value-orders (all 128 vectors).

Usage: python3 check_definition.py --cert cert_N7_A.json --json OUT.json            (the claim)
       python3 check_definition.py --cert cert_N7_A.json --negative-controls --json OUT.json
Exit code 0 only if every check passed (for --negative-controls: every mutation rejected, the positive control
accepted)."""
import argparse
import copy
import json
import sys
import time
from fractions import Fraction as F
from functools import lru_cache
from itertools import permutations, product

CLAIM_P = [F(3, 10)] * 4 + [F(3, 8)] * 3
CLAIM_TREE = F(33126821, 5120000)
CLAIM_GPTA_STAR = F(33135893, 5120000)
CLAIM_GAP = F(567, 320000)
CLAIM_N_MIN_ORDERS = 288          # recorded by the blind replication (red_team/blind_node_2026-10-03/REPORT.md)


class Reject(Exception):
    """A certificate or instance is rejected; .code is a short reason code."""
    def __init__(self, code, msg):
        super().__init__(msg)
        self.code = code


# ---------------------------------------------------------------- (i) range, exact
def at_least_lower(x):
    """x >= 1 - 1/sqrt2  <=>  1 - x <= 1/sqrt2  <=>  (1-x <= 0) or (1-x)^2 <= 1/2."""
    return 1 - x <= 0 or (1 - x) ** 2 <= F(1, 2)


def at_most_upper(x):
    """x <= (3 - sqrt5)/2  <=>  3 - 2x >= sqrt5  <=>  3 - 2x > 0 and (3-2x)^2 >= 5."""
    return 3 - 2 * x > 0 and (3 - 2 * x) ** 2 >= 5


def in_range(x):
    return at_least_lower(x) and at_most_upper(x)


# ---------------------------------------------------------------- (ii) nested procedure walk
def walk(tree, x, n):
    """Run decision tree on defect vector x (x[i] = 1: defective). Status per unit: 'B' binomial (no information),
    'D' member of the contaminated set (the set is known to contain >= 1 defective), 'G' good, 'X' defective.
    Legal tests (Sobel-Groll nested class): if the contaminated set D is empty, a nonempty subset of B; otherwise a
    nonempty PROPER subset of D. Returns (number of tests, tuple of outcomes along the path)."""
    st = ['B'] * n
    node, tests, path = tree, 0, []
    while True:
        unclassified = [i for i in range(n) if st[i] in 'BD']
        if node is None:
            if unclassified:
                raise Reject('UNCLASSIFIED', 'procedure stops with unclassified units %s' % unclassified)
            break
        if not unclassified:
            raise Reject('EXTRA_TEST', 'test %s after every unit is classified' % node['test'])
        T = node['test']
        if len(T) == 0 or len(set(T)) != len(T) or any(not (0 <= i < n) for i in T):
            raise Reject('BAD_TEST', 'malformed test %r' % (T,))
        Ts = set(T)
        D = {i for i in range(n) if st[i] == 'D'}
        if any(st[i] in 'GX' for i in Ts):
            raise Reject('RETEST', 'test %s contains a classified unit' % sorted(Ts))
        if D:
            if not (Ts < D):
                raise Reject('NESTED', 'test %s is not a proper subset of contaminated set %s' % (sorted(Ts), sorted(D)))
        else:
            if not all(st[i] == 'B' for i in Ts):
                raise Reject('NESTED', 'test %s not inside the binomial set' % sorted(Ts))
        tests += 1
        positive = any(x[i] for i in Ts)
        path.append(1 if positive else 0)
        if positive:
            for i in D - Ts:          # remainder of the old contaminated set loses its information
                st[i] = 'B'
            for i in Ts:
                st[i] = 'D'
        else:
            for i in Ts:
                st[i] = 'G'
        D = [i for i in range(n) if st[i] == 'D']
        if len(D) == 1:               # a contaminated set of size 1 is a defective unit
            st[D[0]] = 'X'
        node = node['pos'] if positive else node['neg']
    for i in range(n):
        if (st[i] == 'X') != bool(x[i]):
            raise Reject('MISCLASSIFIED', 'unit %d classified %s but x=%d' % (i, st[i], x[i]))
    return tests, tuple(path)


def prob(x, p):
    r = F(1)
    for xi, pi in zip(x, p):
        r *= pi if xi else 1 - pi
    return r


def tree_cost(tree, p):
    n = len(p)
    vectors = list(product((0, 1), repeat=n))
    total, mass, leaves = F(0), F(0), {}
    for x in vectors:
        t, path = walk(tree, x, n)
        if path in leaves:            # two vectors reaching one leaf with different truth: impossible if classified
            raise Reject('LEAF', 'leaf %s reached by %s and %s' % (path, leaves[path], x))
        leaves[path] = x
        w = prob(x, p)
        total += w * t
        mass += w
    if mass != 1:
        raise Reject('PROB', 'probabilities sum to %s' % mass)
    return total, len(vectors), len(leaves)


# ---------------------------------------------------------------- (iii) GPTA
def gpta_solver(p, reading='front', tie=0, test_rule='larger_q'):
    """Exact expected number of tests of GPTA for an initial order (tuple of unit indices).
    Def. 1: test the first two units of the remaining order as a group; if negative both are good. If positive,
    test individually the one with the larger probability of being good (q = 1 - p); if it is good the other is
    defective by deduction; if it is defective the other unit returns to the remaining order (reading 'front':
    at the front) with its prior p (it is independent of everything observed). A lone last unit is tested alone.
    tie = 0/1 selects which unit of an equal-q pair is tested. reading/test_rule other than the defaults are
    deliberately WRONG variants, used only by the negative controls."""
    q = [1 - v for v in p]

    @lru_cache(maxsize=None)
    def f(seq):
        if len(seq) == 0:
            return F(0)
        if len(seq) == 1:
            return F(1)
        u, v, rest = seq[0], seq[1], seq[2:]
        if q[u] != q[v]:
            w, o = (u, v) if q[u] > q[v] else (v, u)
            if test_rule == 'smaller_q':
                w, o = o, w
        else:
            w, o = (u, v) if tie == 0 else (v, u)
        back = (o,) + rest if reading == 'front' else rest + (o,)
        both_good = q[u] * q[v]
        return 1 + both_good * f(rest) + (1 - both_good) * 1 + p[w] * f(back) + q[w] * p[o] * f(rest)
    return f


def gpta_simulate(order, x, p):
    """Direct simulation of Def. 1 on one defect vector (front reading); returns the number of tests."""
    q = [1 - v for v in p]
    seq, n = list(order), 0
    while seq:
        if len(seq) == 1:
            return n + 1
        u, v = seq.pop(0), seq.pop(0)
        n += 1
        if not (x[u] or x[v]):
            continue
        w, o = (u, v) if q[u] >= q[v] else (v, u)
        n += 1
        if x[w]:
            seq.insert(0, o)
    return n


def gpta_star(p, **kw):
    n = len(p)
    f = gpta_solver(p, **kw)
    vals = {}
    for order in permutations(range(n)):
        vals[order] = f(order)
    best = min(vals.values())
    return best, vals


# ---------------------------------------------------------------- the claim
def check_claim(cert, expect=True):
    """Returns a dict of results; raises Reject if the certificate is not a valid F01 counterexample."""
    p = [F(s) for s in cert['p']]
    n = len(p)
    out = {'N': n, 'p': [str(v) for v in p]}
    if expect and p != CLAIM_P:
        raise Reject('POINT', 'certificate point %s is not the F01 point' % out['p'])
    bad = [str(v) for v in p if not in_range(v)]
    if bad:
        raise Reject('RANGE', 'p values outside [1-1/sqrt2, (3-sqrt5)/2]: %s' % bad)
    out['p_in_closed_range'] = n
    out['p_strictly_inside'] = sum(1 for v in p if in_range(v) and v != 0 and (1 - v) ** 2 != F(1, 2) and (3 - 2 * v) ** 2 != 5)
    e_tree, n_vec, n_leaves = tree_cost(cert['tree'], p)
    out.update(tree_vectors_checked=n_vec, tree_leaves=n_leaves, E_tree=str(e_tree))
    best, vals = gpta_star(p)
    out['gpta_orders_checked'] = len(vals)
    # second tie-break choice: must give identical values for every order
    best1, vals1 = gpta_star(p, tie=1)
    if vals1 != vals:
        raise Reject('TIE', 'GPTA value depends on the tie-break choice')
    out['gpta_orders_checked_tie1'] = len(vals1)
    # value-orders: permutations with the same sequence of p-values must have the same value
    classes = {}
    for order, v in vals.items():
        key = tuple(p[i] for i in order)
        classes.setdefault(key, set()).add(v)
    if any(len(s) != 1 for s in classes.values()):
        raise Reject('VALUE_ORDER', 'two unit orders with the same value-order differ')
    out['value_orders'] = len(classes)
    # direct simulation for one representative per value-order, all 2^n vectors
    reps = {}
    for order in vals:
        reps.setdefault(tuple(p[i] for i in order), order)
    vectors = list(product((0, 1), repeat=n))
    pr = {x: prob(x, p) for x in vectors}
    n_sim = 0
    for key, order in reps.items():
        e = sum(pr[x] * gpta_simulate(order, x, p) for x in vectors)
        n_sim += len(vectors)
        if e != vals[order]:
            raise Reject('SIM', 'simulation and recursion differ for order %s' % (order,))
    out['gpta_simulation_order_vector_pairs'] = n_sim
    argmin = [o for o, v in vals.items() if v == best]
    out['gpta_min_orders'] = len(argmin)
    out['gpta_min_value_orders'] = sorted({''.join('L' if p[i] == min(p) else 'H' for i in o) for o in argmin})
    out['GPTA_star'] = str(best)
    gap = best - e_tree
    out['gap'] = str(gap)
    if 'claimed_value' in cert and F(cert['claimed_value']) != e_tree:
        raise Reject('CLAIMED', 'claimed_value %s != recomputed %s' % (cert['claimed_value'], e_tree))
    if not gap > 0:
        raise Reject('NO_VIOLATION', 'E[tree] = %s is not < GPTA* = %s' % (e_tree, best))
    if expect:
        for name, got, want in (('E_tree', e_tree, CLAIM_TREE), ('GPTA_star', best, CLAIM_GPTA_STAR),
                                ('gap', gap, CLAIM_GAP), ('min_orders', len(argmin), CLAIM_N_MIN_ORDERS)):
            if got != want:
                raise Reject('VALUE', '%s = %s, F01 states %s' % (name, got, want))
    out['violation'] = True
    return out


# ---------------------------------------------------------------- negative controls
def first_internal(node, pred, path=()):
    """Depth-first search for an internal node satisfying pred; returns its path of 'pos'/'neg' keys."""
    if node is None:
        return None
    if pred(node, path):
        return path
    for k in ('neg', 'pos'):
        r = first_internal(node[k], pred, path + (k,))
        if r is not None:
            return r
    return None


def get(tree, path):
    for k in path:
        tree = tree[k]
    return tree


def negative_controls(cert, n6_path):
    controls = []

    def mutant(name, expect_codes, mutate=None, whole=None, fn=None):
        controls.append((name, expect_codes, mutate, whole, fn))

    def m_whole_D(c):          # positive child of the root re-tests the whole contaminated set
        c['tree']['pos']['test'] = list(c['tree']['test'])
    mutant('re-test whole contaminated set', {'NESTED'}, m_whole_D)

    def m_cut(c):              # subtree cut: stop early
        c['tree']['neg']['neg'] = None
    mutant('subtree cut (stops early)', {'UNCLASSIFIED'}, m_cut)

    def m_swap(c):
        c['tree']['neg'], c['tree']['pos'] = c['tree']['pos'], c['tree']['neg']
    mutant('root branches swapped', {'RETEST', 'NESTED', 'UNCLASSIFIED', 'EXTRA_TEST', 'MISCLASSIFIED'}, m_swap)

    def m_mix(c):              # in a contaminated state, test a set mixing D and B units
        path = first_internal(c['tree'], lambda nd, pa: pa == ('pos',))
        nd = get(c['tree'], path)
        nd['test'] = list(c['tree']['test'][:1]) + [i for i in range(7) if i not in c['tree']['test']][:1]
    mutant('test mixes contaminated and binomial units', {'NESTED'}, m_mix)

    def m_extra(c):            # a leaf replaced by an extra test
        path = first_internal(c['tree'], lambda nd, pa: nd['neg'] is None)
        get(c['tree'], path)['neg'] = {'test': [0], 'neg': None, 'pos': None}
    mutant('extra test after full classification', {'EXTRA_TEST', 'RETEST'}, m_extra)

    def m_empty(c):
        c['tree']['neg']['test'] = []
    mutant('empty test', {'BAD_TEST'}, m_empty)

    def m_relabel(c):          # unit labels of one 3/10 and one 3/8 unit swapped in the tree only
        def rel(nd):
            if nd is None:
                return
            nd['test'] = [{0: 4, 4: 0}.get(i, i) for i in nd['test']]
            rel(nd['neg']); rel(nd['pos'])
        rel(c['tree'])
    mutant('tree units 0 and 4 relabelled', {'VALUE', 'NO_VIOLATION', 'CLAIMED'}, m_relabel)

    def m_claim(c):
        c['claimed_value'] = str(CLAIM_TREE - F(1, 5120000))
    mutant('claimed tree value off by 1/5120000', {'CLAIMED'}, m_claim)

    def m_out_hi(c):
        c['p'] = ['3/10'] * 4 + ['3/8'] * 2 + ['2/5']
    mutant('one p moved to 2/5 (above (3-sqrt5)/2)', {'RANGE'}, m_out_hi, fn=lambda c: check_claim(c, expect=False))

    def m_out_lo(c):
        c['p'] = ['29289/100000'] + ['3/10'] * 3 + ['3/8'] * 3
    mutant('one p moved to 29289/100000 (just below 1-1/sqrt2)', {'RANGE'}, m_out_lo, fn=lambda c: check_claim(c, expect=False))

    def m_point(c):
        c['p'] = ['3/10'] * 4 + ['19/50'] * 3
    mutant('different point (3/10^4, 19/50^3) presented as F01', {'POINT'}, m_point)

    mutant('N=6 control certificate (no violation expected)', {'NO_VIOLATION'},
           whole=json.load(open(n6_path)), fn=lambda c: check_claim(c, expect=False))

    results, ok = [], 0
    for name, codes, mutate, whole, fn in controls:
        c = copy.deepcopy(whole if whole is not None else cert)
        if mutate:
            mutate(c)
        try:
            (fn or check_claim)(c)
            code, msg = 'ACCEPTED', 'accepted'
        except Reject as e:
            code, msg = e.code, str(e)
        good = code in codes
        ok += good
        results.append({'control': name, 'rejected_with': code, 'expected': sorted(codes), 'ok': good, 'detail': msg[:160]})
        print('  [%s] %-55s -> %s (%s)' % ('ok' if good else 'FAIL', name, code, msg[:100]))

    # wrong GPTA readings must change GPTA* (the checker is sensitive to Def. 1)
    p = CLAIM_P
    for label, kw in (('returned unit to the BACK', {'reading': 'back'}),
                      ('test the unit with the SMALLER q', {'test_rule': 'smaller_q'})):
        best, _ = gpta_star(p, **kw)
        good = best != CLAIM_GPTA_STAR
        ok += good
        results.append({'control': 'wrong GPTA reading: ' + label, 'GPTA_star': str(best), 'ok': good})
        print('  [%s] wrong GPTA reading (%s): GPTA* = %s != %s' % ('ok' if good else 'FAIL', label, best, CLAIM_GPTA_STAR))

    # positive control: the unmutated certificate is accepted
    try:
        check_claim(copy.deepcopy(cert))
        pos_ok = True
    except Reject as e:
        pos_ok = False
        print('  positive control rejected:', e)
    print('  [%s] positive control: unmutated F01 certificate accepted' % ('ok' if pos_ok else 'FAIL'))
    return {'negative_controls_checked': len(results), 'negative_controls_rejected': ok,
            'positive_controls_accepted': int(pos_ok), 'controls': results}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--cert', required=True)
    ap.add_argument('--n6-control', default=None, help='N=6 control certificate (negative controls)')
    ap.add_argument('--negative-controls', action='store_true')
    ap.add_argument('--json', required=True)
    a = ap.parse_args()
    t0 = time.time()
    cert = json.load(open(a.cert))
    if a.negative_controls:
        res = negative_controls(cert, a.n6_control)
        res['seconds'] = round(time.time() - t0, 1)
        json.dump(res, open(a.json, 'w'), indent=1)
        n = res['negative_controls_checked']
        print('negative controls checked: %d; rejected as required: %d; positive controls accepted: %d'
              % (n, res['negative_controls_rejected'], res['positive_controls_accepted']))
        assert n >= 14, 'too few negative controls'
        return 0 if res['negative_controls_rejected'] == n and res['positive_controls_accepted'] == 1 else 1
    try:
        res = check_claim(cert)
    except Reject as e:
        print('FAIL [%s]: %s' % (e.code, e))
        json.dump({'result': 'FAIL', 'code': e.code, 'detail': str(e)}, open(a.json, 'w'), indent=1)
        return 1
    res['seconds'] = round(time.time() - t0, 1)
    res['result'] = 'PASS'
    json.dump(res, open(a.json, 'w'), indent=1)
    assert res['tree_vectors_checked'] == 128 and res['gpta_orders_checked'] == 5040 and res['value_orders'] == 35
    print('p = %s; %d/%d values in the closed range (exact squaring), %d strictly inside'
          % (res['p'], res['p_in_closed_range'], res['N'], res['p_strictly_inside']))
    print('tree: %d defect vectors walked, all nested-legal and correctly classified, %d distinct leaves; E[tree] = %s'
          % (res['tree_vectors_checked'], res['tree_leaves'], res['E_tree']))
    print('GPTA: %d initial orders (x2 tie-breaks: %d), %d value-orders, %d (order, vector) simulations agree'
          % (res['gpta_orders_checked'], res['gpta_orders_checked_tie1'], res['value_orders'],
             res['gpta_simulation_order_vector_pairs']))
    print('GPTA* = %s attained by %d orders (value-orders %s)' % (res['GPTA_star'], res['gpta_min_orders'],
                                                                   res['gpta_min_value_orders']))
    print('gap GPTA* - E[tree] = %s > 0' % res['gap'])
    print('objects checked: %d tree vectors, %d GPTA orders, %d value-orders' %
          (res['tree_vectors_checked'], res['gpta_orders_checked'], res['value_orders']))
    print('F01 VERIFIED FROM DEFINITIONS (%.1fs)' % res['seconds'])
    return 0


if __name__ == '__main__':
    sys.exit(main())
