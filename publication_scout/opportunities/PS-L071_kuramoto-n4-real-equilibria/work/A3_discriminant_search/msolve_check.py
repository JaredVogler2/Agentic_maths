"""Independent exact check with msolve (F4 + real root isolation over Q): writes the polynomial system (variables
c_i = cos theta_i, s_i = sin theta_i, node 4 reference), runs msolve for (i) the real solutions and (ii) the rational
parametrisation (-P 1) to read off the degree of the ideal. usage: msolve_check.py CERT_JSON OUTPREFIX"""
import sys, json, subprocess, re
import sympy as sp
sys.path.insert(0, sys.path[0] + '/../../verification')
import exact_count as ec
d = json.load(open(sys.argv[1])); out = sys.argv[2]
b = {(int(k[0]), int(k[1])): sp.Rational(v) for k, v in d['b'].items()}
P = [sp.Rational(p) for p in d['P']]
eqs = ec.system(b, P)
names = ['c1', 's1', 'c2', 's2', 'c3', 's3']
sub = dict(zip(ec.X, sp.symbols(names)))
lines = []
for e in eqs:
    e = sp.Poly(sp.expand(e).subs(sub), *sp.symbols(names))
    den = sp.ilcm(*[sp.fraction(c)[1] for c in e.coeffs()])
    lines.append(str((e * den).as_expr()).replace('**', '^').replace(' ', ''))
open(out + '.ms', 'w').write(','.join(names) + '\n0\n' + ',\n'.join(lines) + '\n')
subprocess.run(['msolve', '-f', out + '.ms', '-o', out + '.msolve.out'], check=True)
subprocess.run(['msolve', '-P', '1', '-f', out + '.ms', '-o', out + '.msolveP.out'], check=True)
txt = open(out + '.msolve.out').read()
# each real solution is a list of 6 intervals [[a,b],...]; count boxes = count of '[[' at depth of solutions
import ast
s = txt.strip().rstrip(':').replace('/', '//')
# parse intervals robustly: count occurrences of a 6-interval box
nbox = len(re.findall(r'\[\[[^\[\]]+\],\s*\[[^\[\]]+\],\s*\[[^\[\]]+\],\s*\[[^\[\]]+\],\s*\[[^\[\]]+\],\s*\[[^\[\]]+\]\]', txt))
ptxt = open(out + '.msolveP.out').read()
m = re.match(r'\[0,\s*\[0,\s*(\d+),\s*(\d+),', ptxt.replace('\n', ''))
print(json.dumps(dict(msolve_real_solution_boxes=nbox, parametrisation_dim_flag=int(m.group(1)) if m else None,
                      degree=int(m.group(2)) if m else None)))
print('objects checked:', nbox, 'real boxes')
