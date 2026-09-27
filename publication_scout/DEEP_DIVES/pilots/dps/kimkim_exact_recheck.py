"""Rebuild the hill-climb candidate with exact rational ratios so that every hypothesis holds exactly."""
from fractions import Fraction as Fr
from dps import dps_T
def T_overall(lam, mu, g):
    T = dps_T(lam, mu, g); return sum(l * t for l, t in zip(lam, T)) / sum(lam)
def check(mu, lam, ar, br, label=""):
    K = len(mu)
    assert all(mu[i] >= mu[i + 1] for i in range(K - 1)), "mu not non-increasing"
    assert all(0 < a <= b <= 1 for a, b in zip(ar, br)), "ratio condition violated"
    alpha = [Fr(1)]; beta = [Fr(1)]
    for r in ar: alpha.append(alpha[-1] * r)
    for r in br: beta.append(beta[-1] * r)
    rho = sum(l / m for l, m in zip(lam, mu)); assert rho < 1
    Ta, Tb = T_overall(lam, mu, alpha), T_overall(lam, mu, beta)
    print(label, "rho =", float(rho), " T(alpha) =", float(Ta), " T(beta) =", float(Tb), " T(alpha)-T(beta) =", float(Ta - Tb),
          "=> VIOLATION" if Ta > Tb else "=> holds")
    return Ta, Tb
# candidate from kimkim_climb.py seed 7 (float values), rationalised as ratios
mu_f = [1.0, 0.5096530968, 0.3286432958, 0.3221273116, 0.1514503225]
lam_f = [0.004467906, 0.149576, 0.030186, 0.012771, 0.07765]
alpha_f = [1.0, 0.011776610284837884, 2.692644915547184e-06, 6.457864488369292e-08, 5.039022793638474e-10]
beta_f = [1.0, 0.021871728476632418, 0.0001493611198650031, 2.9040569028765676e-05, 2.2806342838073203e-07]
ar = [Fr(alpha_f[i + 1] / alpha_f[i]).limit_denominator(10 ** 6) for i in range(4)]
br = [Fr(beta_f[i + 1] / beta_f[i]).limit_denominator(10 ** 6) for i in range(4)]
mu = [Fr(x).limit_denominator(10 ** 6) for x in mu_f]; lam = [Fr(x).limit_denominator(10 ** 6) for x in lam_f]
print("alpha ratios", [str(r) for r in ar]); print("beta ratios ", [str(r) for r in br])
check(mu, lam, ar, br, "K=5 candidate:")
