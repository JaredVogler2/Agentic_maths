"""Adversarial hill-climb (float screening, exact confirmation) maximising (T(alpha)-T(beta))/T(beta) for the
Kim-Kim conjecture. Parameters live in log-space; constraints enforced by construction."""
import math, random, sys
from fractions import Fraction as Fr
from dps import dps_T
def T_overall(lam, mu, g):
    T = dps_T(lam, mu, g); return sum(l * t for l, t in zip(lam, T)) / sum(lam)
def build(x, K):
    # x: [log mu increments (K-1, >=0 via softplus)], rho logit, shares (K), log beta ratios (<=0), log alpha extra (<=0)
    i = 0
    mu = [1.0]
    for _ in range(K - 1): mu.append(mu[-1] * math.exp(-abs(x[i]))); i += 1          # non-increasing rates
    rho = 1 / (1 + math.exp(-x[i])); i += 1
    sh = [math.exp(x[i + j]) for j in range(K)]; i += K
    br = [math.exp(-abs(x[i + j])) for j in range(K - 1)]; i += K - 1
    ar = [br[j] * math.exp(-abs(x[i + j])) for j in range(K - 1)]
    s = sum(sh); lam = [rho * sh[j] / s * mu[j] for j in range(K)]
    beta = [1.0]; alpha = [1.0]
    for r in br: beta.append(beta[-1] * r)
    for r in ar: alpha.append(alpha[-1] * r)
    return lam, mu, alpha, beta, rho
def score(x, K):
    lam, mu, a, b, rho = build(x, K)
    F = lambda v: Fr(v).limit_denominator(10 ** 9)
    L = [F(v) for v in lam]; M = [F(v) for v in mu]
    try:
        Ta = T_overall(L, M, [F(v) for v in a]); Tb = T_overall(L, M, [F(v) for v in b])
    except (ZeroDivisionError, StopIteration):
        return -1, None
    return float((Ta - Tb) / Tb), (L, M, a, b, rho, Ta, Tb)
rng = random.Random(int(sys.argv[1])); best = (-1, None)
for restart in range(int(sys.argv[2])):
    K = rng.choice([2, 3, 4, 5]); n = (K - 1) + 1 + K + (K - 1) + (K - 1)
    x = [rng.gauss(0, 2) for _ in range(n)]; s, info = score(x, K)
    step = 1.0
    for it in range(150):
        y = [xi + rng.gauss(0, step) for xi in x]; sy, iy = score(y, K)
        if sy > s: x, s, info = y, sy, iy
        else: step *= 0.97
    if s > best[0]:
        best = (s, K, info); print(f"restart {restart} K={K} best rel diff {s:.3e} rho={info[4]:.4f}", flush=True)
print("FINAL best relative (T_alpha - T_beta)/T_beta =", best[0], "(negative means no violation found)")
if best[0] > 0: print(best)
