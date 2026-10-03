"""Red-team F08: own symbolic re-derivation (sympy), written from the L/U recursion definitions, not from the
project's certificate. Route: assume the first integral at n-1, push one step of the (L,U) recursion, show it at n.
"""
import sympy as sp
a, b, n = sp.symbols('a b n', positive=True)
Lp, Up = sp.symbols('Lp Up')           # L(n-1), U(n-1), free
cnt = 0
def ok(name, expr):
    global cnt
    e = sp.simplify(sp.together(expr))
    assert e == 0, (name, sp.factor(e))
    cnt += 1; print('  [rt sym ok]', name)

c0 = b / a; c1 = (b + 1) / (a + 1); F = b * (a - b) / a
kap = lambda j: (a - 1) * j + a * b
# one step of F07's recursions (n >= 2)
Ln = n * (Lp + b / (b + n - 1)) / (n + a)
Un = ((n - 1) * Up + b * Lp) / (n + b)
Dp = (b + n - 1) * Lp / (n - 1) - c0
Dn = (b + n) * Ln / n - c0
Zp = (b + 1) * (Lp - Up) - c0
Zn = (b + 1) * (Ln - Un) - c0
Y = lambda j, Zj, Dj: (b + 1 - a) * (b + j) * Zj - (b + 1) * (F - kap(j) * Dj)
# Lemma 1, 2 from the definitions
ok('Lemma1 from L recursion', (n + a) * (b + n - 1) * Dn - (b + n) * (n - 1) * Dp - F)
ok('Lemma2 from L,U recursions', (n + b) * Zn - (n - 1) * Zp - (b + 1) * (n * Dn - (n - 1) * Dp))
# first-integral step: impose Y_{n-1} = 0 by solving for Up, then Y_n must vanish identically
sol = sp.solve(sp.Eq(Y(n - 1, Zp, Dp), 0), Up)
assert len(sol) == 1
ok('First integral step: Y_{n-1}=0 => Y_n=0 (a != b+1)', Y(n, Zn, Dn).subs(Up, sol[0]))
# base n=1: L(1)=1/(1+a), U(1)=0
L1 = 1 / (1 + a); Z1 = (b + 1) * L1 - c0; D1 = (b + 1) * L1 - c0
ok('First integral base n=1', Y(1, Z1, D1))
# also check generic linear combination proof does not need a != b+1: Y_n - lam*Y_{n-1} with lam=(n-1)/(n+b-1)
ok('Y_n*(n+b-1) - (n-1)*Y_{n-1} vanishes identically in Lp, Up', ((n + b - 1) * Y(n, Zn, Dn) - (n - 1) * Y(n - 1, Zp, Dp)))
# (*) : (n+a)(b+n) k_{n-1} Z(n) = (b+n)(n-1) k_n Z(n-1) + a(b+1)F, given first integral at n-1 (Up eliminated)
star = (n + a) * (b + n) * kap(n - 1) * Zn - (b + n) * (n - 1) * kap(n) * Zp - a * (b + 1) * F
ok('(*) given Y_{n-1}=0 (a != b+1)', star.subs(Up, sol[0]))
# a = b+1 directly (no continuity argument): then Y_{n-1}=0 says D(n-1)=F/k_{n-1}; Zp coefficient must cancel
starA = star.subs(a, b + 1)
coefUp = sp.simplify(sp.diff(starA, Up))
print('  coefficient of U(n-1) in (*) at a=b+1:', coefUp)
assert coefUp == 0; cnt += 1
DpA = Dp.subs(a, b + 1); FA = F.subs(a, b + 1)
LpA = sp.solve(sp.Eq(DpA, FA / kap(n - 1).subs(a, b + 1)), Lp)[0]
ok('(*) at a=b+1 directly, given D(n-1)=F/k_{n-1}', starA.subs(Lp, LpA))
# check D(n)=F/k_n is propagated at a=b+1 (so first integral at a=b+1 is consistent with Lemma 1)
ok('a=b+1: D(n-1)=F/k_{n-1} => D(n)=F/k_n', (Dn.subs(a, b + 1) - FA / kap(n).subs(a, b + 1)).subs(Lp, LpA))
# Corollary 7' closed form, symbolic for n<=6 against (*) unrolled
for N in range(1, 7):
    Zs = Z1
    for j in range(2, N + 1):
        Zs = ((b + j) * (j - 1) * kap(j) * Zs + a * (b + 1) * F) / ((j + a) * (b + j) * kap(j - 1))
    S = 0
    for k in range(1, N + 1):
        num = sp.prod([sp.Integer(i) for i in range(k, N)]) if k < N else 1
        den = sp.prod([(i + a) for i in range(k, N + 1)]) * (b + k) * kap(k - 1) * kap(k)
        S += num / den
    ok(f"Cor 7' closed form n={N}", Zs - a * (b + 1) * F * kap(N) * S)
# Explicit L,U computed symbolically from scratch for n<=8: first integral and (*) as rational functions of a,b
L = [sp.Integer(0)]; U = [None, sp.Integer(0)]
for j in range(1, 9):
    L.append(sp.together(j * (L[j - 1] + b / (b + j - 1)) / (j + a)))
for j in range(2, 9):
    U.append(sp.together(((j - 1) * U[j - 1] + b * L[j - 1]) / (j + b)))
for j in range(1, 9):
    Zj = (b + 1) * (L[j] - U[j]) - c0; Dj = (b + j) * L[j] / j - c0
    ok(f'first integral explicit n={j}', Y(j, Zj, Dj))
print(f'RT-SYM: {cnt} identities verified')
