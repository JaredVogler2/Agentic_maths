"""Computer-assisted proof of a sharp threshold for small k:  (2.34) holds for Lin/Con/k/n:F  <=>  n < N_k.

Part 1 (exact, integers): N_k = smallest n at which (2.34) fails (exhaustive over all t >= 2 and all i; the same
suffix-minima scan as find_first.py). Hence (2.34) holds for every n < N_k.
Part 2 (rigorous tail bound, Arb): with R(m) = N(m)/2^m = C_1 lam^m (1 + e(m)) and j = t*k + 1 for a t with e(tk) > 0,
    Delta(n) := (P_n(i) - P_n(j)) / (C_1^2 phi^(n-1))
             <= -e(j-1) + D r^(i-1) + D r^(n-i) + D^2 r^(n-1) + D r^(n-j) (1 + D r^(j-1)),
where |e(m)| <= D r^m with D = sum_{j>=2} |C_j/C_1| and r = max_{j>=2} |y_j|/phi (Binet; PROOF_DRAFT Lemmas 2-4).
With i = floor(n/2) the bound decreases in n; N' is the first n (> 2j+2) where the rigorous upper bound is below the
rigorous lower bound of e(j-1). Then (2.34) fails for every n >= N' (witness i = floor(n/2), j = tk+1).
Part 3 (exact): every n in [N_k, N') is checked to fail (any witness).
Conclusion if Parts 1-3 succeed: (2.34) fails exactly for n >= N_k.
First-half convention: 'floor' (n >= 2i, default) or 'ceil' (i <= ceil(n/2)); the tail-bound witness i = floor(n/2) is
admissible under both.
Usage: python3 verify/exact_threshold.py KMIN KMAX [floor|ceil]"""
import sys, json, math
import flint
from flint import arb, acb, fmpz_poly

kmin, kmax = int(sys.argv[1]), int(sys.argv[2])
conv = sys.argv[3] if len(sys.argv) > 3 else "floor"
assert conv in ("floor", "ceil")


def Nseq(k, M):
    N = [2 ** m for m in range(min(k, M + 1))]
    for m in range(k, M + 1):
        N.append(sum(N[m - k:m]))
    return N


def fails_at(N, k, n):
    """exact: does (2.34) fail at n? returns a witness (t, j, i) or None."""
    h = n // 2 if conv == "floor" else (n + 1) // 2
    P = [None] + [N[i - 1] * N[n - i] for i in range(1, h + 1)]
    best = [None] * (h + 2); cur = None
    for i in range(h, 0, -1):
        if cur is None or P[i] <= cur[0]:
            cur = (P[i], i)
        best[i] = cur
    for t in range(2, n // k + 1):
        j = t * k + 1
        if j + 1 > h:
            break
        m, i = best[j + 1]
        if m <= P[j]:
            return (t, j, i)
    return None


results = []
for k in range(kmin, kmax + 1):
    # Part 1
    N = Nseq(k, 60 * k * k)
    n = 2 * k + 1
    while fails_at(N, k, n) is None:
        n += 1
    Nk = n
    # Part 2: rigorous constants
    flint.ctx.prec = 64 + 4 * 60 * k
    psi = fmpz_poly([-1] * k + [1]); dpsi = psi.derivative()
    roots = [z for z, m in psi.complex_roots()]
    phi_c = [z for z in roots if z.abs_lower() > 1][0]; phi = phi_c.real
    others = [z for z in roots if z is not phi_c and z.abs_upper() < 1]
    assert len(roots) == k and len(others) == k - 1, "root isolation did not separate the unit circle"
    C = {id(z): z ** k / dpsi(z) for z in roots}
    C1 = C[id(phi_c)].real
    D = sum((abs(C[id(z)]) / C1 for z in others), arb(0))
    r = max((abs(z) / phi for z in others), key=lambda b: float(b.upper()))
    r_up = arb(r.upper()); D_up = arb(D.upper())
    # choose t*: smallest t >= 2 with e(tk) > 0 (certified), e(tk) = N(tk)/(C1 phi^(tk)) - 1
    tstar = None
    for t in range(2, 60 * k):
        e = arb(N[t * k]) / (C1 * phi ** (t * k)) - 1
        if e > 0:
            tstar, e_low = t, arb(e.lower()); break
        if not (e < 0):
            raise RuntimeError("sign of e(tk) undecided; raise precision")
    j = tstar * k + 1
    Nprime = None
    for n in range(2 * j + 3, 60 * k * k):
        i = n // 2
        B = D_up * r_up ** (i - 1) + D_up * r_up ** (n - i) + D_up ** 2 * r_up ** (n - 1) + \
            D_up * r_up ** (n - j) * (1 + D_up * r_up ** (j - 1))
        if B.upper() < e_low.lower():
            Nprime = n; break
    # Part 3: exact check of [Nk, Nprime)
    gaps = [n for n in range(Nk, Nprime) if fails_at(N, k, n) is None]
    ok = not gaps
    results.append(dict(k=k, convention=conv, N_k=Nk, t_star=tstar, j=j, N_prime=Nprime, D_upper=float(D.upper()), r_upper=float(r.upper()),
                        e_tstar_lower=float(e_low.lower()), gaps_in_exact_range=gaps[:20], n_gaps=len(gaps),
                        conclusion=("(2.34) fails exactly for n >= N_k" if ok else
                                    f"(2.34) fails for all n >= {Nprime}; {len(gaps)} non-failing n in [N_k, N')")))
    print(f"k={k}: N_k={Nk}; tail bound with t*={tstar} (j={j}) proves failure for all n >= N'={Nprime}; "
          f"exact check of [N_k, N'): {'all fail' if ok else f'{len(gaps)} n do not fail, e.g. {gaps[:8]}'}", flush=True)
suffix = "" if conv == "floor" else "_ceil"
json.dump(results, open(f"certificates/exact_threshold_k{kmin}-{kmax}{suffix}.json", "w"), indent=1)
