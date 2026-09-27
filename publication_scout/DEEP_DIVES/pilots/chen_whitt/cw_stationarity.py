"""First-order (Frank-Wolfe / Corollary-1 style) stationarity test of a candidate extremal pair for E[W_n^k].

E[W_n(F,G)^k] is a multilinear function of the n interarrival laws (and of the n service laws). Its derivative at F in
direction Q - F is Q.phi - n E, where phi(u) = sum_i E[W_n^k | U_i = u] (Chen & Whitt 2022, Prop. 1 / Cor. 1, k = 1;
the same algebra holds for any k). If max_Q Q.phi over the moment class exceeds F.phi = n E, then F is not stationary
and moving from F towards the LP solution increases E; the increase is then confirmed EXACTLY (Fractions) at a
concrete rational step. The same is done for G with psi(v) = sum_i E[W_n^k | V_i = v].

Model (as in cw_lattice.py): W_0 = 0, W_{i+1} = (W_i + V_i - U_i)^+; F in P(1, ca2, [0, Ma]); G in P(rho, cs2, [0, rho Ms]).
All support points are multiples of 1/q (lattice). Float numpy for screening; exact confirmation via cw_lattice.exact_moment.

Usage: python3 cw_stationarity.py  (runs the parameter sweep in __main__)"""
import sys, itertools, time
from fractions import Fraction as Fr
import numpy as np
from scipy.optimize import linprog
from cw_lattice import F0, Fu, exact_moment


def to_vec(D, q, size):
    v = np.zeros(size)
    for x, p in D.items():
        j = x * q
        assert j.denominator == 1, "atom not on lattice"
        v[int(j)] += float(p)
    return v


def step(w, g, f):
    """distribution of (W + V - U)^+ on the lattice; w, g, f are prob. vectors indexed by lattice value >= 0."""
    a = np.convolve(w, g)                    # W + V, index s
    A = len(f) - 1
    c = np.convolve(a, f[::-1])              # W + V - U, index s - u + A
    neg = c[:A].sum()
    out = c[A:].copy(); out[0] += neg
    return out


def moments_and_gradients(f, g, n, k, q):
    """float: E[W_n^k], phi (len(f)), psi (len(g))."""
    A, B = len(f) - 1, len(g) - 1
    ws = [np.array([1.0])]
    for i in range(n):
        ws.append(step(ws[-1], g, f))
    # backward value functions H_m(x) = E[W_n^k | W_m = x], x = 0..m*B  (H_n(x) = (x/q)^k)
    H = [None] * (n + 1)
    H[n] = (np.arange(n * B + 1) / q) ** k
    for m in range(n - 1, -1, -1):
        size = m * B + 1
        x = np.arange(size)
        Hm = np.zeros(size)
        for vi in np.nonzero(g)[0]:
            for ui in np.nonzero(f)[0]:
                y = np.maximum(x + vi - ui, 0)
                Hm += g[vi] * f[ui] * H[m + 1][y]
        H[m] = Hm
    E = float(H[0][0])
    phi = np.zeros(A + 1); psi = np.zeros(B + 1)
    for i in range(n):
        w = ws[i]; Hn = H[i + 1]
        a = np.convolve(w, g)                                    # W_i + V_i, s = 0..(i+1)B
        for u in range(A + 1):
            s = np.arange(len(a)); y = np.maximum(s - u, 0)
            phi[u] += float(a @ Hn[y])
        b = np.convolve(w, f[::-1])                              # W_i - U_i, index d + A
        d = np.arange(len(b)) - A
        for v in range(B + 1):
            y = np.maximum(d + v, 0)
            psi[v] += float(b @ Hn[y])
    return E, phi, psi


def lp_best(grad, q, mean, second, stride=1, sense=1):
    """max sum grad(x) p(x) s.t. sum p = 1, sum p x = mean, sum p x^2 = second, p >= 0 on lattice points x = j/q,
    j a multiple of `stride` (LP support grid coarser than the lattice if stride > 1)."""
    idx = np.arange(0, len(grad), stride)
    xs = idx / q
    res = linprog(-sense * grad[idx], A_eq=np.vstack([np.ones_like(xs), xs, xs ** 2]), b_eq=[1.0, mean, second],
                  bounds=(0, None), method="highs")
    if res.status != 0:
        return None, None
    res.fun = sense * res.fun
    sup = {int(idx[j]): res.x[j] for j in range(len(idx)) if res.x[j] > 1e-10}
    return -res.fun, sup


def exact_law_on_support(sup_idx, q, mean, second):
    """exact probabilities on the given lattice support (<= 3 points) matching the two moments; None if infeasible."""
    import sympy
    xs = [Fr(j, q) for j in sup_idx]
    M = sympy.Matrix([[1] * len(xs), xs, [x * x for x in xs]])
    sol, params = M.gauss_jordan_solve(sympy.Matrix([1, mean, second]))
    if params.shape[0] != 0:
        return None
    ps = [Fr(int(sympy.fraction(p)[0]), int(sympy.fraction(p)[1])) for p in sol]
    if min(ps) < 0:
        return None
    return {x: p for x, p in zip(xs, ps) if p != 0}


def mix(F, Q, gam):
    out = {x: (1 - gam) * p for x, p in F.items()}
    for x, p in Q.items():
        out[x] = out.get(x, 0) + gam * p
    return out


def test_pair(ca2, Ma, rho, cs2, Ms, n, k, q, Fname="F0", Gname="Gu", verbose=False, sense=1, which_list=("F", "G")):
    Fd = F0(ca2) if Fname == "F0" else Fu(ca2, Ma)
    Gs = F0(cs2) if Gname == "G0" else Fu(cs2, Ms)
    Gd = {rho * x: p for x, p in Gs.items()}
    A = int(Ma * q); B = int(rho * Ms * q)
    assert Fr(A, q) == Ma and Fr(B, q) == rho * Ms
    f = to_vec(Fd, q, A + 1); g = to_vec(Gd, q, B + 1)
    E, phi, psi = moments_and_gradients(f, g, n, k, q)
    out = {"E": E}
    for which, grad, mean, second, D in (("F", phi, 1.0, 1.0 + float(ca2), Fd),
                                          ("G", psi, float(rho), float(rho) ** 2 * (1 + float(cs2)), Gd)):
        if which not in which_list:
            out[which] = (float("nan"), float("nan"), None); continue
        cur = float(sum(float(p) * grad[int(x * q)] for x, p in D.items()))       # = n E
        best, sup = lp_best(grad, q, mean, second, sense=sense)
        out[which] = (best, cur, sup)
        if best is not None and sense * (best - cur) > 1e-9 * abs(cur) + 1e-12:
            # candidate ascent: confirm exactly
            ex_mean = Fr(1) if which == "F" else rho
            ex_second = (1 + ca2) if which == "F" else rho * rho * (1 + cs2)
            Q = exact_law_on_support(sorted(sup), q, ex_mean, ex_second)
            if Q is None:
                out[which + "_exact"] = "LP support not exactly feasible"; continue
            base = exact_moment(Fd, Gd, n, k)
            for gam in (Fr(1, 2), Fr(1, 5), Fr(1, 20), Fr(1, 100), Fr(1, 1000)):
                if which == "F":
                    val = exact_moment(mix(Fd, Q, gam), Gd, n, k)
                else:
                    val = exact_moment(Fd, mix(Gd, Q, gam), n, k)
                if sense * (val - base) > 0:
                    out[which + "_exact"] = (gam, Q, base, val)
                    break
            else:
                out[which + "_exact"] = "no exact ascent at tested steps"
    return out


def lattice_q(atoms, cap=240):
    import math
    L = 1
    for x in atoms:
        L = L * x.denominator // math.gcd(L, x.denominator)
    return L if L <= cap else None


if __name__ == "__main__":
    t0 = time.time()
    Fname = sys.argv[1] if len(sys.argv) > 1 else "F0"
    Gname = sys.argv[2] if len(sys.argv) > 2 else "Gu"
    sense = 1 if (Fname, Gname) == ("F0", "Gu") else -1 if (Fname, Gname) == ("Fu", "G0") else None
    assert sense is not None, "pairs: F0 Gu (upper) or Fu G0 (lower)"
    ks = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else [2, 3]
    ns = [int(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 else [2, 3, 4]
    count = 0; nonstat = 0
    for ca2 in (Fr(1, 4), Fr(1, 2), Fr(1), Fr(2), Fr(4)):
        for cs2 in (Fr(1, 4), Fr(1, 2), Fr(1), Fr(2), Fr(4)):
            for rho in (Fr(1, 4), Fr(1, 2), Fr(3, 4), Fr(9, 10)):
                for dA, dS in ((1, 1), (3, 3), (1, 4), (4, 1)):
                    Ma = 1 + ca2 + dA; Ms = 1 + cs2 + dS
                    Fd = F0(ca2) if Fname == "F0" else Fu(ca2, Ma)
                    Gs = F0(cs2) if Gname == "G0" else Fu(cs2, Ms)
                    q = lattice_q([Ma, rho * Ms] + list(Fd) + [rho * x for x in Gs])
                    if q is None or q * (Ma + rho * Ms) > 900:
                        continue
                    for n in ns:
                        for k in ks:
                            r = test_pair(ca2, Ma, rho, cs2, Ms, n, k, q, Fname, Gname, sense=sense)
                            count += 1
                            fs = r["F"]; gs = r["G"]; flag = []
                            for w in ("F", "G"):
                                if w + "_exact" in r:
                                    x = r[w + "_exact"]
                                    flag.append((w, x if isinstance(x, str) else "EXACT VIOLATION gamma=%s" % x[0]))
                            if flag:
                                nonstat += 1
                            print(f"ca2={ca2} cs2={cs2} rho={rho} Ma={Ma} Ms={Ms} q={q} n={n} k={k}: E={r['E']:.6f} "
                                  f"F-LP {fs[0]:.6f} vs {fs[1]:.6f}; G-LP {gs[0]:.6f} vs {gs[1]:.6f} "
                                  f"{flag if flag else 'stationary'}", flush=True)
    print(f"pairs tested {count}, non-stationary {nonstat}, time {time.time() - t0:.1f}s")
