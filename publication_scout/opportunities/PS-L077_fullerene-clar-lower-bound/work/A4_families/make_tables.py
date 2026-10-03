"""Markdown tables from results/*.jsonl (A4). Usage: python3 make_tables.py ico|gc|families"""
import sys, os, json
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__))

def load(name):
    p = os.path.join(HERE, 'results', name + '.jsonl')
    return [json.loads(l) for l in open(p)] if os.path.exists(p) else []

def ub_str(r):
    if r.get('C_upper_certified') is not None: return str(r['C_upper_certified'])
    u = Fraction(r['lp_ub_exact'])
    return f"<= {u.numerator // u.denominator} (LP, exact)"

def row(r, cols):
    return '| ' + ' | '.join(str(c) for c in cols) + ' |'

def solver_str(r):
    s = []
    h = r.get('highs');
    if h: s.append(f"HiGHS {h['status']} {h['value']}" + ('' if h['status'] == 'Optimal' else f" (bd {h['dual_bound']:.2f})"))
    c = r.get('cpsat')
    if c: s.append(f"CP-SAT {c['status']} {c['value']}")
    return '; '.join(s)

if __name__ == '__main__':
    what = sys.argv[1]
    if what == 'ico':
        R = load('ico'); R.sort(key=lambda r: r['v'])
        print('| (h,k) | T | v | |Aut| | C (witness) | certified UB | (v-20)/10 | (v-20)/10 - C | cert | solvers |')
        print('|---|---|---|---|---|---|---|---|---|---|')
        for r in R:
            p = r['params']
            print(row(r, [f"({p['h']},{p['k']})", p['T'], r['v'], r.get('aut_order'), r['C_lower'], ub_str(r), r['bound'],
                          r['deficit'], r['cert'], solver_str(r)]))
    elif what == 'gc':
        R = load('gc')
        print('| graph | source (C) | transform | v | |Aut| | C (witness) | certified UB | (v-20)/10 | (v-20)/10 - C | cert |')
        print('|---|---|---|---|---|---|---|---|---|---|')
        for r in R:
            print(row(r, [r['name'], r.get('source') + (f" ({r['source_C']})" if 'source_C' in r else ''), r['family'], r['v'],
                          r.get('aut_order'), r['C_lower'], ub_str(r), r['bound'], r['deficit'], r['cert']]))
    elif what == 'families':
        R = load('families')
        R.sort(key=lambda r: (r['family_index'], r['params']['j']))
        print('| family | base | split | d | j | v | C (witness) | certified UB | (v-20)/10 | (v-20)/10 - C | cert |')
        print('|---|---|---|---|---|---|---|---|---|---|---|')
        for r in R:
            p = r['params']
            print(row(r, [r['family_index'], p['base'], p['split'], p['d'], p['j'], r['v'], r['C_lower'], ub_str(r), r['bound'],
                          r['deficit'], r['cert']]))
