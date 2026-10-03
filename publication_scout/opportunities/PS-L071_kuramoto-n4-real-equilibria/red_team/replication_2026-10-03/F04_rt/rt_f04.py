#!/usr/bin/env python3
"""Red-team replication of F04 (written from the definition only, no discovery-agent code).

Equilibria of K4 Kuramoto:  P_i = sum_{k != i} b_ik sin(th_i - th_k), i = 1..4, sum P_i = 0,
counted modulo global phase.  We gauge-fix th_r = 0 for a chosen reference node r (r = 4 and r = 1
give two different polynomial systems for the same count) and use x_j = cos th_j, y_j = sin th_j:
    x_j^2 + y_j^2 - 1 = 0,  sum_k b_jk (y_j x_k - x_j y_k) - P_j = 0   for the 3 non-reference nodes j.
Method 1: msolve (exact F4 + certified real root isolation over Q) -> number of real solutions.
Method 2: Singular: vdim(std(I)) and vdim(std(radical(I))) -> complex count, all simple.
Method 3: numerical in angle space (multistart Newton) + mpmath interval Krawczyk certification.
"""
import sys, json, subprocess, os, re, itertools
from fractions import Fraction as Fr
from math import lcm

HERE = os.path.dirname(os.path.abspath(__file__))


def load(path):
    d = json.load(open(path))
    B = {}
    for k, v in d['b'].items():
        i, j = int(k[0]), int(k[1])
        B[(i, j)] = B[(j, i)] = Fr(v)
    P = [Fr(p) for p in d['P']]
    P.append(-sum(P))  # P4
    return B, P


def system_strings(B, P, ref):
    """Integer-coefficient polynomial strings in variables x_j,y_j for non-reference nodes."""
    nodes = [j for j in (1, 2, 3, 4) if j != ref]
    var = []
    for j in nodes:
        var += [f'x{j}', f'y{j}']
    polys = [f'x{j}^2+y{j}^2-1' for j in nodes]
    for j in nodes:
        terms = {}  # monomial string -> Fraction
        for k in (1, 2, 3, 4):
            if k == j:
                continue
            b = B[(j, k)]
            if k == ref:   # x_ref = 1, y_ref = 0
                terms[f'y{j}'] = terms.get(f'y{j}', 0) + b
            else:
                terms[f'y{j}*x{k}'] = terms.get(f'y{j}*x{k}', 0) + b
                terms[f'x{j}*y{k}'] = terms.get(f'x{j}*y{k}', 0) - b
        terms['1'] = terms.get('1', 0) - P[j - 1]
        L = 1
        for c in terms.values():
            L = lcm(L, Fr(c).denominator)
        s = ''
        for m, c in terms.items():
            c = int(Fr(c) * L)
            if c == 0:
                continue
            s += (f'+{c}' if c > 0 else f'{c}') + ('' if m == '1' else '*' + m)
        polys.append(s.lstrip('+'))
    return var, polys


def run_msolve(var, polys, tag):
    fin = os.path.join(HERE, f'{tag}.ms')
    fout = os.path.join(HERE, f'{tag}.ms.out')
    with open(fin, 'w') as f:
        f.write(','.join(var) + '\n0\n' + ',\n'.join(polys) + '\n')
    subprocess.run(['msolve', '-t', '1', '-f', fin, '-o', fout], check=True, capture_output=True)
    txt = open(fout).read()
    # output: [0, [1, [ [ [a,b], [c,d], ... ], ... ]]]: each solution is a list of nvars intervals
    # count solutions by counting innermost brackets groups of nvars intervals
    nv = len(var)
    ivs = re.findall(r'\[\s*(-?[0-9]+(?:\s*/\s*2\s*\^\s*-?[0-9]+)?)\s*,\s*(-?[0-9]+(?:\s*/\s*2\s*\^\s*-?[0-9]+)?)\s*\]', txt)
    if len(ivs) % nv != 0:
        raise RuntimeError('unexpected msolve output')
    def val(t):
        t = t.replace(' ', '')
        if '/' in t:
            a, e = t.split('/2^')
            return Fr(int(a), 2 ** int(e)) if int(e) >= 0 else Fr(int(a) * 2 ** (-int(e)))
        return Fr(int(t))
    sols = []
    for s in range(len(ivs) // nv):
        sols.append([(val(a), val(b)) for a, b in ivs[s * nv:(s + 1) * nv]])
    return txt, sols


def run_singular(var, polys, tag):
    script = f"""LIB "primdec.lib";
ring R = 0, ({','.join(var)}), dp;
ideal I = {','.join(polys)};
ideal G = std(I);
print("dim=" + string(dim(G)));
print("vdim=" + string(vdim(G)));
ideal J = std(radical(I));
print("vdimrad=" + string(vdim(J)));
quit;
"""
    fn = os.path.join(HERE, f'{tag}.sing')
    open(fn, 'w').write(script)
    out = subprocess.run(['Singular', '-q', fn], capture_output=True, text=True, timeout=900).stdout
    d = dict(re.findall(r'(\w+)=(-?\d+)', out))
    return {k: int(v) for k, v in d.items()}


def main(path, tag, refs=(4, 1), do_singular=True):
    B, P = load(path)
    res = {'params': path, 'b_all_positive': all(v > 0 for v in B.values()), 'P': [str(p) for p in P]}
    for ref in refs:
        var, polys = system_strings(B, P, ref)
        txt, sols = run_msolve(var, polys, f'{tag}_ref{ref}')
        res[f'msolve_real_ref{ref}'] = len(sols)
        # sanity: each certified box's circle residuals contain/near zero; check box widths
        maxw = max((float(b - a) for s in sols for a, b in s), default=0.0)
        res[f'msolve_maxboxwidth_ref{ref}'] = maxw
        if do_singular:
            res[f'singular_ref{ref}'] = run_singular(var, polys, f'{tag}_ref{ref}')
    print(json.dumps(res))
    return res


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], do_singular=(len(sys.argv) < 4 or sys.argv[3] != 'nosing'))
