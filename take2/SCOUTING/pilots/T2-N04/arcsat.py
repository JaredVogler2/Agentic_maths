"""Exact existence model for (n,r)-arcs in PG(2,q), q prime: SAT (CaDiCaL via DIMACS) or CP-SAT (OR-Tools).

Question decided: is there a set S of at least n points with |S cap L| <= r for every line L?
(An (n',r)-arc with n' >= n contains one with exactly n points, so ">= n" and "= n" are equivalent.)

Symmetry breaking (option --sb, valid only if n > m_{r-1}(2,q) and r >= 3 and n > r):
  then some line meets S in exactly r points. PGL(3,q) is transitive on lines, the line stabiliser induces the sharply
  3-transitive PGL(2,q) on the line, and the kernel of that action contains all translations of the affine plane
  Z != 0. Hence WLOG: line Z=0 meets S in exactly r points, (1:0:0),(0:1:0),(1:1:0) in S, and (0:0:1) in S.
Option --sb2 (additionally valid under the same hypothesis): every line meets S in <= r points and line Z=0 is an
  r-line -- nothing more; kept for comparison with plain --sb.

Usage: python3 arcsat.py q r n [--sb] [--solver cadical|cpsat] [--timeout SEC] [--card seqcounter|totalizer|...]
Prints one summary line: q r n sb solver result seconds.
"""
import sys, time, subprocess, os, argparse, tempfile
from pg2 import pg2, normalise


def build_model(q, r, n, sb):
    pts, lines, pol, ltp, pindex = pg2(q)
    fixed_true, rline = [], None
    if sb:
        rline = lines.index((0, 0, 1))  # line Z = 0
        fixed_true = [pindex[normalise(v, q)] for v in [(1, 0, 0), (0, 1, 0), (1, 1, 0), (0, 0, 1)]]
    return pts, lines, pol, fixed_true, rline


def solve_cadical(q, r, n, sb, timeout, card, workdir, keep_cnf=None, proof=None):
    from pysat.card import CardEnc, EncType
    from pysat.formula import CNF, IDPool
    enc = getattr(EncType, card)
    pts, lines, pol, fixed_true, rline = build_model(q, r, n, sb)
    N = len(pts)
    pool = IDPool(start_from=N + 1)
    cnf = CNF()
    for j in range(len(lines)):
        cnf.extend(CardEnc.atmost(lits=[i + 1 for i in pol[j]], bound=r, vpool=pool, encoding=enc).clauses)
    cnf.extend(CardEnc.atleast(lits=list(range(1, N + 1)), bound=n, vpool=pool, encoding=enc).clauses)
    if sb:
        cnf.extend(CardEnc.atleast(lits=[i + 1 for i in pol[rline]], bound=r, vpool=pool, encoding=enc).clauses)
        for i in fixed_true:
            cnf.append([i + 1])
    path = keep_cnf or os.path.join(workdir, f"arc_q{q}_r{r}_n{n}_sb{int(sb)}.cnf")
    cnf.to_file(path)
    cmd = ['cadical', '-q', '-t', str(int(timeout)), path]
    if proof:
        cmd = ['cadical', '-q', '-t', str(int(timeout)), '--no-binary', path, proof]
    t0 = time.time()
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout + 30)
    dt = time.time() - t0
    res = 'UNKNOWN'
    model = None
    for line in p.stdout.splitlines():
        if line.startswith('s '):
            res = {'s SATISFIABLE': 'SAT', 's UNSATISFIABLE': 'UNSAT'}.get(line.strip(), 'UNKNOWN')
    if res == 'SAT':
        vals = []
        for line in p.stdout.splitlines():
            if line.startswith('v '):
                vals += [int(x) for x in line[2:].split()]
        model = [pts[v - 1] for v in vals if 0 < v <= N]
    return res, dt, model, (cnf.nv, len(cnf.clauses))


def solve_cpsat(q, r, n, sb, timeout):
    from ortools.sat.python import cp_model
    pts, lines, pol, fixed_true, rline = build_model(q, r, n, sb)
    N = len(pts)
    m = cp_model.CpModel()
    x = [m.NewBoolVar(f"x{i}") for i in range(N)]
    for j in range(len(lines)):
        m.Add(sum(x[i] for i in pol[j]) <= r)
    m.Add(sum(x) >= n)
    if sb:
        m.Add(sum(x[i] for i in pol[rline]) == r)
        for i in fixed_true:
            m.Add(x[i] == 1)
    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = timeout
    s.parameters.num_search_workers = 1
    if os.environ.get('CPSAT_SYMLEVEL'):
        s.parameters.symmetry_level = int(os.environ['CPSAT_SYMLEVEL'])
    t0 = time.time()
    st = s.Solve(m)
    dt = time.time() - t0
    res = {cp_model.OPTIMAL: 'SAT', cp_model.FEASIBLE: 'SAT', cp_model.INFEASIBLE: 'UNSAT'}.get(st, 'UNKNOWN')
    model = [pts[i] for i in range(N) if s.Value(x[i])] if res == 'SAT' else None
    return res, dt, model, (N, len(lines))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('q', type=int); ap.add_argument('r', type=int); ap.add_argument('n', type=int)
    ap.add_argument('--sb', action='store_true')
    ap.add_argument('--solver', default='cadical')
    ap.add_argument('--timeout', type=float, default=60)
    ap.add_argument('--card', default='seqcounter')
    ap.add_argument('--save', default=None, help='file to save a SAT model (point list)')
    a = ap.parse_args()
    with tempfile.TemporaryDirectory() as wd:
        if a.solver == 'cadical':
            res, dt, model, size = solve_cadical(a.q, a.r, a.n, a.sb, a.timeout, a.card, wd)
        else:
            res, dt, model, size = solve_cpsat(a.q, a.r, a.n, a.sb, a.timeout)
    extra = ''
    if model is not None:
        from pg2 import check_arc
        nn, mx, spec = check_arc(model, a.q)
        extra = f" check1: n={nn} max={mx}"
        if a.save:
            open(a.save, 'w').write('\n'.join(' '.join(map(str, p)) for p in model) + '\n')
    print(f"q={a.q} r={a.r} n={a.n} sb={int(a.sb)} solver={a.solver} card={a.card} size={size} "
          f"result={res} time={dt:.2f}s{extra}", flush=True)
