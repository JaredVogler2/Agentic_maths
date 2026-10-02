import sys, collections, pickle
from ortools.sat.python import cp_model
T, tl = int(sys.argv[1]), float(sys.argv[2])
SH = (-1, 0, 1)
TS = [7, 9, 11, 13, 15, 51, 101, 1001]
def P1(t, i, j, ex, ey, dl): return [((i-1)*t + 1 + ex + s, j*t + ey - s, 2) for s in range(t + dl)]
def SP(t, xr, ex, dr, rho, c, ey, h):
    X = (xr-2)*t + 1 + ex; L = (3*t + dr - rho + 2)//3
    return [(X + rho + 3*s, (c-1)*t + 1 + ey + s, h) for s in range(L)]
def mirror(t, cls):
    N = T*t + 1; out = []
    for a, b, h in cls:
        m = b - a; last = a + (h-1)*m; out.append((N - last, N - last + m, h))
    return out
def valid(t, cls):
    n = T*t
    for a, b, h in cls:
        m = b - a
        if not (1 <= a <= m) or a + (h-1)*m > n or a + h*m <= n: return False
    return True
def punit(p, t): return ('q', (p-1)//t) if (p-1) % t == 0 else ('C', (p-1)//t + 1)
def munit(v, t):
    if v % t == 0: return ("V", v//t)
    b = v//t; D = b if (v % 2) == (b % 2) else b+1
    return ("up", b) if D == b else ("lo", b+1)
def usize_p(u, t): return 1 if u[0] == 'q' else t - 1
def usize_m(u, t):
    k, b = u
    if k == "V": return 1
    lo, hi = ((b-1)*t, b*t) if k == "lo" else (b*t, (b+1)*t)
    return sum(1 for v in range(lo+1, hi) if munit(v, t) == u)
def gen():
    for i in range(1, T+1):
        for j in range(i+1, T+1):
            for ex in SH:
                for ey in SH:
                  for dl in SH:
                    yield ("P1", (i, j, ex, ey, dl), lambda t, a=(i, j, ex, ey, dl): P1(t, *a), None)
    for a in range(0, T):
        for b in range(a+1, T):
            yield ("Q2", (a, b), lambda t, a=a, b=b: [(a*t + 1, b*t + 1, 2)], None)
            if 2*b - a < T:
                yield ("Q3", (a, b), lambda t, a=a, b=b: [(a*t + 1, b*t + 1, 3)], None)
    for xr in range(2, T):
        for c in range(xr+1, T+1):
            for ex in SH:
              for dr in SH:
                for ey in SH:
                    for rho in range(3):
                        for h in (2, 3):
                            a = (xr, ex, dr, rho, c, ey, h)
                            f = lambda t, a=a: SP(t, *a)
                            reg = lambda t, a=a: ((a[0]-2)*t + 1 + a[1], a[3], 3*t + a[2])
                            yield ("S", a, f, (False, reg))
                            yield ("Sm", a, lambda t, f=f: mirror(t, f(t)), (True, reg))
def profile(kind, f, sp, t):
    cl = f(t)
    if not valid(t, cl): return None
    pts = [p for a, b, h in cl for p in range(a, a + h*(b-a), b-a)]
    if len(set(pts)) != len(pts): return None
    spread = set()
    region = None
    if sp:
        mir, reg = sp; X, rho, RL = reg(t)
        spread = set(range(X + rho, X + RL, 3))
        if mir: spread = set(T*t + 1 - p for p in spread)
        if not spread <= set(pts): return None
        region = ("R", mir, (X - 1) // t if not mir else None, (X - 1) % t, rho)
    rest = collections.Counter(punit(p, t) for p in pts if p not in spread)
    if any(c != usize_p(u, t) for u, c in rest.items()): return None
    mods = collections.Counter(munit(b - a, t) for a, b, h in cl)
    if any(c != usize_m(u, t) for u, c in mods.items()): return None
    return frozenset(rest), frozenset(mods), region
cands = []
for kind, a, f, sp in gen():
    if not all(valid(t, f(t)) for t in TS): continue
    p1 = profile(kind, f, sp, 101); p2 = profile(kind, f, sp, 103)
    if p1 is None or p2 is None or p1 != p2: continue
    cands.append((kind, a, p1))
print("candidates", len(cands), collections.Counter(k + str(a[-1]) if k[0] == 'S' else k for k, a, _ in cands), flush=True)
if "--count" in sys.argv: sys.exit()
if "--supp" in sys.argv:
    supp = pickle.load(open(sys.argv[sys.argv.index("--supp")+1], "rb"))
    keep = set((k, tuple(a)) for k, a, w in supp)
    rad = int(sys.argv[sys.argv.index("--rad")+1]) if "--rad" in sys.argv else 0
    def near(k, a):
        if (k, tuple(a)) in keep: return True
        if rad == 0: return False
        for kk, aa in keep:
            if kk == k and len(aa) == len(a) and sum(abs(x-y) for x, y in zip(a, aa)) <= rad: return True
        return False
    cands = [c for c in cands if near(c[0], c[1])]
    print("restricted", len(cands), flush=True)
# region objects: key -> units covered (computed at t=101 with region start X)
md = cp_model.CpModel()
cov = collections.defaultdict(list); mu = collections.defaultdict(list); regs = collections.defaultdict(list)
var = []
for kind, a, (pu, mm, region) in cands:
    v = md.NewBoolVar(""); var.append(v)
    for u in pu: cov[u].append(v)
    for u in mm: mu[u].append(v)
    if region: regs[(kind, a[0], a[1], a[2])].append((a[3], v))
t = 101
for (kind, xr, ex, dr), lst in regs.items():
    r = md.NewBoolVar("")
    for rho in range(3): md.Add(sum(v for rr, v in lst if rr == rho) == r)
    X = (xr-2)*t + 1 + ex
    pts = range(X, X + 3*t + dr)
    if kind == "Sm": pts = [T*t + 1 - p for p in pts]
    us = collections.Counter(punit(p, t) for p in pts)
    if any(c != usize_p(u, t) for u, c in us.items()):
        md.Add(r == 0); continue
    for u in us: cov[u].append(r)
units = [('C', b) for b in range(1, T+1)] + [('q', b) for b in range(0, T)]
unc = []
for u in units:
    if "--exact" in sys.argv: md.AddExactlyOne(cov[u]); continue
    x = md.NewBoolVar(""); unc.append((u, x)); md.Add(sum(cov[u]) + x == 1)
for u, vs in mu.items(): md.AddAtMostOne(vs)
md.Minimize(sum(x for _, x in unc))
s = cp_model.CpSolver(); s.parameters.max_time_in_seconds = tl; s.parameters.num_workers = 4
st = s.Solve(md); print(T, s.StatusName(st), s.ObjectiveValue(), flush=True)
if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
    sol = [(k, a) for v, (k, a, _) in zip(var, cands) if s.Value(v)]
    for k, a in sol: print(k, a)
    print("uncovered", [u for u, x in unc if s.Value(x)])
    pickle.dump(sol, open(f"sol3_{T}.pkl", "wb"))
