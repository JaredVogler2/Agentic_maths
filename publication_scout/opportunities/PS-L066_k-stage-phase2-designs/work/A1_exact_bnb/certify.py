#!/usr/bin/env python3
"""Driver: run the float branch-and-bound (kstage) to get a top-M candidate
superset, then decide optimality in exact rational arithmetic.

Optimal design (min EN0) over class with N_K <= Nmax:
  candidates sorted by float EN; the exact optimum is the min exact EN among
  exactly-feasible candidates whose float EN is within TIE of the first
  exactly-feasible one.  Certified iff the candidate list was not truncated
  above that value (ntop < M or last float EN > chosen + TIE); otherwise M is
  doubled and the search repeated.
Minimax design: smallest N_K admitting an exactly feasible design (each N
  scanned from N=K upward with fixedN), then min EN0 at that N.

usage: certify.py K p0 p1 alpha beta Nmax type(optimal|minimax) inccap out.jsonl [M]
"""
import subprocess, sys, os, json, time
from fractions import Fraction as F
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '../../verification'))
from exact_eval import eval_dp

TIE = 1e-7
EXE = os.path.join(here, 'kstage')


def run(K, p0, p1, al, be, Nmin, Nmax, M, inccap, fixedN=None, ub=None):
    env = dict(os.environ, KS_INCCAP=str(inccap))
    if ub is not None:
        env['KS_UB'] = repr(float(ub))
    else:
        env.pop('KS_UB', None)
    args = [EXE, str(K), p0, p1, al, be, str(Nmin), str(Nmax), str(M)] + ([str(fixedN)] if fixedN else [])
    tmo = float(os.environ.get('CERT_TIMEOUT', '0')) or None
    out = subprocess.run(args, capture_output=True, text=True, env=env, check=True, timeout=tmo).stdout.splitlines()
    head = out[0]
    cands = []
    for line in out[1:]:
        t = line.split()
        des = [tuple(map(int, x.split('/'))) for x in t[3:]]
        cands.append((float(t[0]), des))
    meta = dict(kv.split('=') for kv in head[2:].split())
    return meta, cands


def decide(cands, M, p0, p1, al, be):
    """returns (status, best list, exact EN, n_exact_evals)"""
    first = None; nev = 0; exact = []
    for en_f, des in cands:
        if first is not None and en_f > first + TIE:
            break
        a = eval_dp(des, p0); nev += 1
        if a['rej'] > F(al):
            continue
        b = eval_dp(des, p1)
        if b['rej'] < 1 - F(be):
            continue
        if first is None:
            first = en_f
        exact.append((a['EN'], des, a['rej'], b['rej']))
    if first is None:
        return ('none_feasible_in_list' if len(cands) == M else 'infeasible'), [], None, nev
    if len(cands) == M and cands[-1][0] <= first + TIE:
        return 'truncated', [], None, nev
    enmin = min(e[0] for e in exact)
    best = [e for e in exact if e[0] == enmin]
    return 'certified', best, enmin, nev


def optimal(K, p0, p1, al, be, Nmax, inccap, M=50, ub=None):
    """ub: EN of a design known (exactly) to be feasible in the class; valid upper bound."""
    while True:
        meta, cands = run(K, p0, p1, al, be, 1, Nmax, M, inccap, ub=ub)
        st, best, en, nev = decide(cands, M, p0, p1, al, be)
        if st in ('certified', 'infeasible'):
            return st, best, en, meta
        M *= 4


def minimax(K, p0, p1, al, be, Nmax, inccap, M=50, ub_at_Nmax=None):
    for N in range(K, Nmax + 1):
        m = M
        while True:
            meta, cands = run(K, p0, p1, al, be, 1, N, m, inccap, fixedN=N, ub=ub_at_Nmax if N == Nmax else None)
            st, best, en, nev = decide(cands, m, p0, p1, al, be)
            if st in ('certified', 'infeasible'):
                break
            m *= 4
        if st == 'certified':
            return st, best, en, meta, N
    return 'infeasible', [], None, meta, None


def fmt(des):
    return ', '.join(f'{r}/{n}' for r, n in des)


if __name__ == '__main__':
    K, p0, p1, al, be, Nmax, typ, inccap, outp = sys.argv[1:10]
    K = int(K); Nmax = int(Nmax); inccap = int(inccap)
    t0 = time.time()
    if typ == 'optimal':
        st, best, en, meta = optimal(K, p0, p1, al, be, Nmax, inccap)
        Nopt = best[0][1][-1][1] if best else None
    else:
        st, best, en, meta, Nopt = minimax(K, p0, p1, al, be, Nmax, inccap)
    rec = dict(K=K, p0=p0, p1=p1, alpha=al, beta=be, Nmax=Nmax, type=typ, inccap=inccap, status=st,
               EN_exact=str(en) if en is not None else None, EN=float(en) if en is not None else None,
               N=Nopt, designs=[fmt(b[1]) for b in best],
               alpha_exact=[float(b[2]) for b in best], power_exact=[float(b[3]) for b in best],
               nodes=meta.get('nodes'), leaves=meta.get('leaves'), secs=round(time.time() - t0, 2))
    with open(outp, 'a') as f:
        f.write(json.dumps(rec) + '\n')
    print(json.dumps(rec))
