"""Exploratory (floating point, mpmath 60 digits; not a proof). For fixed components i, j and n -> infinity,
sign(I_n(i) - I_n(j)) -> sign(e_p(i-1) - e_p(j-1)), and a component in the middle behaves like e = 0, where
R(m) = c lam^m (1 + e_p(m)) (lam = dominant root of x^k - p(x^{k-1} + q x^{k-2} + ... + q^{k-1})).
This probes the n -> infinity versions of Yao's conjectures on a p-grid:
 (2.36) e(k)  < e(m) for all m > k,  and e(k)  < 0      [uniform in p]
 (2.35) e(2k) < e(m) for all m > 2k, and e(2k) < 0      [uniform]
 (2.37) e(2k+1) > e(2k)   (2.38) e(2k) > e(k)   (2.39) e(3k+1) > e(3k)   [uniform]
 (2.32) e(2k-2) > e(2k) (p = 1/2, k >= 4)   (2.33) e(i) > e(i-1), 2k < i < 3k-1 (p = 1/2)"""
import mpmath as mp
mp.mp.dps = 60
def e_seq(k, p, M):
    p = mp.mpf(p); q = 1 - p
    # cancellation-free order-k recurrence with positive coefficients (the order-(k+1) form
    # R(m) = R(m-1) - p q^k R(m-k-1) loses ~log10(1/lam) digits per step and gave spurious "failures" at small p)
    R = []
    w = [p * q ** j for j in range(k)]
    for m in range(M + 1):
        R.append(mp.mpf(1) if m < k else sum(w[j] * R[m - 1 - j] for j in range(k)))
    coeffs = [1] + [-p * q ** j for j in range(k)]            # x^k - p sum_j q^j x^{k-1-j}
    lam = max((r for r in mp.polyroots(coeffs, maxsteps=200, extraprec=200)), key=lambda z: abs(z)).real
    c = R[M] / lam ** M
    return [R[m] / (c * lam ** m) - 1 for m in range(M + 1)]
grid = [mp.mpf(i) / 200 for i in range(1, 200)]
if __name__ != "__main__": grid = []
for k in range(2, 13):
    M = 12 * k
    bad = {c: [] for c in ("2.35", "2.36", "2.37", "2.38", "2.39")}
    for p in grid:
        e = e_seq(k, p, M + 200 * k)
        if not (e[k] < 0 and all(e[k] < e[m] for m in range(k + 1, M))): bad["2.36"].append(float(p))
        if not (e[2 * k] < 0 and all(e[2 * k] < e[m] for m in range(2 * k + 1, M))): bad["2.35"].append(float(p))
        if not e[2 * k + 1] > e[2 * k]: bad["2.37"].append(float(p))
        if not e[2 * k] > e[k]: bad["2.38"].append(float(p))
        if not e[3 * k + 1] > e[3 * k]: bad["2.39"].append(float(p))
    e = e_seq(k, mp.mpf(1) / 2, M + 200 * k)
    c32 = (e[2 * k - 2] > e[2 * k]) if k >= 4 else None
    c33 = all(e[i] > e[i - 1] for i in range(2 * k + 1, 3 * k - 1))
    print(f"k={k:2d}: n->oo failures on p-grid (199 points): " +
          ", ".join(f"{c}: {len(v)}" + (f" (p in [{min(v):.3f},{max(v):.3f}])" if v else "") for c, v in bad.items()) +
          f" | (2.32) at 1/2: {c32}, (2.33) at 1/2: {c33}", flush=True)
