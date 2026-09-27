#!/usr/bin/env python3
"""Mutation tests for the three exact checkers of PS-A03 (run from this directory):
  C1 = pilot pos_exact.analyze            (DEEP_DIVES/pilots/PS-L040/pos_exact.py, imported read-only)
  C2 = pilot verify_independent.py        (run as a subprocess on a temporary JSON file)
  C3 = check3.check                       (this directory)
For each base instance (DFKM Fig. 2(b) and the pilot's 9554/6071 instance):
  * invariance mutations (scaling, relabelling, reversed pairs, permuted players, pendant vertex, useless expensive
    chord, subdivided edge): the value must NOT change;
  * value mutations (every edge cost +1 and -1, deleting an edge, cheap chord, expensive NE edge): all three checkers
    must agree on the new value; for +-1 we also compare with the value predicted from the unperturbed NE / OPT edge sets
    (exact prediction when the combinatorial structure is robust);
  * verdict mutation: a wrong claimed PoS must be reported as a disagreement by C2 and C3;
  * malformed inputs must be rejected by C3.
Exit code 0 iff every assertion holds."""
import os
import re
import sys
import json
import random
import tempfile
import subprocess
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
PILOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', 'DEEP_DIVES', 'pilots', 'PS-L040'))
sys.path.insert(0, HERE)
sys.path.insert(0, PILOT)
import check3                      # noqa: E402
from pos_exact import analyze      # noqa: E402

TMP = tempfile.mkdtemp(prefix='ps_a03_mut_')
FAILS = []


def c1(J):
    edges = {tuple(k.split('|')): Fraction(str(v)) for k, v in J['edges'].items()}
    return analyze(edges, [tuple(p) for p in J['players']])['PoS']


def c2(J, tag):
    path = os.path.join(TMP, f'{tag}.json')
    json.dump(J, open(path, 'w'))
    out = subprocess.run([sys.executable, os.path.join(PILOT, 'verify_independent.py'), path],
                         capture_output=True, text=True, timeout=600).stdout
    m = re.search(r'PoS=(\S+)', out)
    agree = re.search(r'agree=(\w+)', out)
    return Fraction(m.group(1)), (agree.group(1) == 'True') if agree else None


def c3(J):
    return check3.check(J)['PoS']


def all3(J, tag):
    J = dict(J)
    J.setdefault('PoS', '1')
    a = c1(J)
    b, _ = c2(J, tag)
    c = c3(J)
    if not (a == b == c):
        FAILS.append(f'{tag}: checkers disagree C1={a} C2={b} C3={c}')
    return c


def expect(cond, msg):
    print(('ok   ' if cond else 'FAIL ') + msg)
    if not cond:
        FAILS.append(msg)


def load(name):
    return json.load(open(os.path.join(PILOT, name)))


def with_edges(J, edges):
    K = {'players': [list(p) for p in J['players']], 'edges': edges}
    if 'PoS' in J:
        K['PoS'] = J['PoS']
    return K


def structure(J):
    """Edge sets of the best NE and of an optimal profile (from C3's exact run), for the +-1 predictions."""
    r = check3.check(J)
    return r


def run_base(name, J):
    base = Fraction(J['PoS'])
    v0 = all3(J, name + '_base')
    expect(v0 == base, f'{name}: base value {v0} equals claimed {base}')
    E = dict(J['edges'])
    # ---- invariance mutations
    inv = {}
    inv['scale x7'] = with_edges(J, {k: 7 * v for k, v in E.items()})
    names = sorted({x for k in E for x in k.split('|')})
    perm = names[:]
    random.Random(1).shuffle(perm)
    ren = {a: f'v{j}_{b}' for j, (a, b) in enumerate(zip(names, perm))}
    inv['relabel'] = {'players': [[ren[s], ren[t]] for s, t in J['players']],
                      'edges': {f"{ren[k.split('|')[0]]}|{ren[k.split('|')[1]]}": v for k, v in E.items()}}
    inv['reverse pairs'] = {'players': [[t, s] for s, t in J['players']], 'edges': E}
    inv['permute players'] = {'players': [J['players'][2], J['players'][0], J['players'][1]], 'edges': E}
    inv['pendant vertex'] = with_edges(J, dict(E, **{f'{names[0]}|pendant': 1}))
    nonadj = [(a, b) for i, a in enumerate(names) for b in names[i + 1:]
              if f'{a}|{b}' not in E and f'{b}|{a}' not in E]
    if nonadj:
        a, b = nonadj[0]
        inv['expensive chord'] = with_edges(J, dict(E, **{f'{a}|{b}': 10 ** 9}))
    k0 = list(E)[1]
    u, w = k0.split('|')
    sub = {k: v for k, v in E.items() if k != k0}
    x = Fraction(E[k0])
    sub[f'{u}|mid'] = x * Fraction(2, 5)
    sub[f'mid|{w}'] = x - x * Fraction(2, 5)
    inv['subdivide edge'] = with_edges(J, {k: str(v) for k, v in sub.items()})
    for tag, K in inv.items():
        v = all3(K, f'{name}_{tag.replace(" ", "_")}')
        expect(v == v0, f'{name}: invariance [{tag}] -> {v}')
    # ---- +-1 perturbation of every edge, with predicted values
    r = structure(J)
    ne_edges = set(tuple(e) for e in r['best_NE_edges'][0])
    unique = r['n_NE'] == 1
    # optimal edge set: recompute from C1 rows (profile with minimal cost)
    edges_c1 = {tuple(k.split('|')): Fraction(v) for k, v in E.items()}
    a1 = analyze(edges_c1, [tuple(p) for p in J['players']])
    opt_rows = [row for row in a1['rows'] if row[1] == a1['opt']]
    opt_sets = {frozenset(e for p in row[0] for e in p) for row in opt_rows}
    opt_edges = set(next(iter(opt_sets))) if len(opt_sets) == 1 else None
    costN, costO = r['best_NE'], r['OPT']
    n_pred_ok = n_changed = 0
    for key in E:
        u, w = key.split('|')
        e = tuple(sorted((u, w)))
        for d in (+1, -1):
            if Fraction(E[key]) + d <= 0:
                continue
            K = with_edges(J, dict(E, **{key: Fraction(E[key]) + d if isinstance(E[key], str) else E[key] + d}))
            K['edges'] = {kk: str(vv) for kk, vv in K['edges'].items()}
            v = all3(K, f'{name}_pm_{u}_{w}_{d}')
            pred = None
            if unique and opt_edges is not None:
                inN = e in ne_edges
                inO = e in {tuple(sorted(map(str, ee))) for ee in opt_edges}
                pred = (costN + (d if inN else 0)) / (costO + (d if inO else 0))
            n_changed += (v != v0)
            if pred is not None and v == pred:
                n_pred_ok += 1
            print(f'      {name}: {key} {d:+d}: PoS {v} ~ {float(v):.6f}  predicted {pred}  '
                  f'{"=" if pred == v else "differs (structure changed)"}')
    print(f'   {name}: +-1 perturbations: {n_changed} changed the value; {n_pred_ok} equal the structural prediction')
    # ---- structural value mutations
    keys = list(E)
    ne_key = [kk for kk in keys if tuple(sorted(kk.split('|'))) in ne_edges][0]
    Kx = with_edges(J, dict(E, **{ne_key: 10 ** 6 * int(Fraction(E[ne_key]))}))
    v = all3(Kx, f'{name}_expensive_NE_edge')
    expect(v != v0, f'{name}: NE edge {ne_key} x10^6 changes the value -> {v}')
    opt_key = [kk for kk in keys if tuple(sorted(kk.split('|'))) not in ne_edges][0]
    Kd = with_edges(J, {kk: vv for kk, vv in E.items() if kk != opt_key})
    v = all3(Kd, f'{name}_delete_edge')
    expect(v != v0, f'{name}: deleting {opt_key} changes the value -> {v}')
    if nonadj:
        a, b = nonadj[0]
        Kc = with_edges(J, dict(E, **{f'{a}|{b}': 1}))
        v = all3(Kc, f'{name}_cheap_chord')
        expect(v != v0, f'{name}: cheap chord {a}|{b} (cost 1) changes the value -> {v}')
    # ---- verdict mutation: wrong claim
    Kw = dict(J)
    Kw['PoS'] = str(Fraction(base.numerator + 1, base.denominator))
    _, agree2 = c2(Kw, f'{name}_wrong_claim')
    r3 = check3.check(Kw)['PoS'] == Fraction(Kw['PoS'])
    expect(agree2 is False and r3 is False, f'{name}: wrong claimed PoS {Kw["PoS"]} rejected by C2 and C3')


def run_rejections(J):
    E = dict(J['edges'])
    k0 = list(E)[0]
    u, w = k0.split('|')
    bad = {
        'zero cost': with_edges(J, dict(E, **{k0: 0})),
        'negative cost': with_edges(J, dict(E, **{k0: -5})),
        's = t': {'players': [[J['players'][0][0], J['players'][0][0]]] + J['players'][1:], 'edges': E},
        'parallel edge': with_edges(J, dict(E, **{f'{w}|{u}': 3})),
        'unknown terminal': {'players': [['nowhere', J['players'][0][1]]] + J['players'][1:], 'edges': E},
        'bad key': with_edges(J, dict(E, **{'a|b|c': 3})),
        'self-loop': with_edges(J, dict(E, **{f'{u}|{u}': 3})),
    }
    for tag, K in bad.items():
        try:
            check3.check(K)
            expect(False, f'C3 rejects malformed input [{tag}]')
        except check3.InstanceError as ex:
            expect(True, f'C3 rejects malformed input [{tag}]: {ex}')


if __name__ == '__main__':
    D = load('instance_disser_fig2b.json')
    I = load('instance_lp_polish_scale1000000.json')
    run_base('DFKM_fig2b', D)
    run_base('pilot_9554_6071', I)
    run_rejections(D)
    # a rounded pilot instance where near-ties destroyed the effect (PoS = 1, two NE)
    R = load('instance_seed2_scale10000.json')
    v = all3(R, 'pilot_seed2_rounded')
    expect(v == 1, f'pilot rounded instance (seed 2, scale 10^4): PoS = {v} (expected 1)')
    print()
    print('FAILURES:', len(FAILS))
    for f in FAILS:
        print('  ', f)
    sys.exit(1 if FAILS else 0)
