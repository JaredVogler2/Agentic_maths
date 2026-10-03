import sys, json, random, sympy as sp
sys.path.insert(0,'/home/user/Agentic_maths/publication_scout/opportunities/PS-L071_kuramoto-n4-real-equilibria/work/A2_p0_exact')
sys.path.insert(0,'/home/user/Agentic_maths/publication_scout/opportunities/PS-L071_kuramoto-n4-real-equilibria/verification')
import indep, reduce as rd, exact_count as ec
q = sp.Rational
rng = random.Random(20261003)
cases = [('MNMH', rd.mnmh()), ('F02', rd.load('/home/user/Agentic_maths/publication_scout/opportunities/PS-L071_kuramoto-n4-real-equilibria/findings/F02_certified-18-real-p0/certificate_params.json'))]
for t in range(4):
    cases.append((f'rt_rand{t}', {e: q(rng.randint(-300,300) or 11, rng.randint(1,97)) for e in (12,13,14,23,24,34)}))
for t in range(2):
    cases.append((f'rt_pos{t}', {e: q(rng.randint(1,300), rng.randint(1,97)) for e in (12,13,14,23,24,34)}))
n = 0; agree = 0
for name, b in cases:
    r = rd.count(b); deg, nreal = indep.full(b); pl = indep.plane(b)
    bb = {(e//10, e%10): v for e, v in b.items()}
    ex = ec.certify(bb, [0,0,0], seed=3, verbose=False); assert ex['squarefree'], 'exact_count form not separating'
    ok = (deg == 20 and nreal == r['total_real_equilibria'] == pl['pred'] == ex['n_real'] and r['admissible']==pl['N_c'] and r['hyperbolic']==pl['N_h'])
    n += 1; agree += ok
    print(name, {k:str(v) for k,v in b.items()}, 'reduce:', r['total_real_equilibria'], (r['admissible'], r['hyperbolic']), '| msolve full: deg', deg, 'real', nreal, '| msolve plane:', pl, '| exact_count:', ex['D'], ex['n_real'], 'AGREE' if ok else 'MISMATCH', flush=True)
print(f'objects checked: {n} instances; all-four-methods agree: {agree}/{n}')
