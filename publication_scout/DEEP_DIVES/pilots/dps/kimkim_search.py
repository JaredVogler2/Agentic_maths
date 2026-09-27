"""Search for counterexamples to the Kim-Kim DPS monotonicity conjecture (as stated in Osipova 2008):
mu_1 >= ... >= mu_K (rates); alpha, beta non-increasing; alpha_{i+1}/alpha_i <= beta_{i+1}/beta_i for all i
=> mean sojourn time (overall, arrival-rate weighted) under alpha <= under beta.
Exact rational arithmetic; random search over K = 2..4 with rho < 1."""
import random, sys
from fractions import Fraction as Fr
from dps import dps_T
def overall(lam, mu, g):
    T = dps_T(lam, mu, g); L = sum(lam)
    return sum(l * t for l, t in zip(lam, T)) / L
rng = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 0); trials = int(sys.argv[2]) if len(sys.argv) > 2 else 20000
viol = 0; worst = None
for t in range(trials):
    K = rng.choice([2, 3, 3, 4])
    mu = sorted([Fr(rng.randint(1, 60), 10) for _ in range(K)], reverse=True)
    rho = Fr(rng.randint(1, 98), 100)
    shares = [Fr(rng.randint(1, 20)) for _ in range(K)]; s = sum(shares)
    lam = [rho * sh / s * m for sh, m in zip(shares, mu)]  # rho_k = lam_k/mu_k proportional to shares
    # beta: non-increasing weights; alpha: ratios <= beta's ratios (closer to priority)
    br = [Fr(rng.randint(1, 100), 100) for _ in range(K - 1)]           # beta_{i+1}/beta_i in (0,1]
    ar = [r * Fr(rng.randint(1, 100), 100) for r in br]                  # alpha ratio <= beta ratio
    beta = [Fr(1)]; alpha = [Fr(1)]
    for r in br: beta.append(beta[-1] * r)
    for r in ar: alpha.append(alpha[-1] * r)
    Ta, Tb = overall(lam, mu, alpha), overall(lam, mu, beta)
    if Ta > Tb:
        viol += 1
        rel = (Ta - Tb) / Tb
        if worst is None or rel > worst[0]:
            worst = (rel, K, [str(x) for x in mu], [str(x) for x in lam], [str(x) for x in alpha], [str(x) for x in beta], float(Ta), float(Tb), float(rho))
print("trials", trials, "violations", viol)
if worst: print("worst relative violation:", worst)
