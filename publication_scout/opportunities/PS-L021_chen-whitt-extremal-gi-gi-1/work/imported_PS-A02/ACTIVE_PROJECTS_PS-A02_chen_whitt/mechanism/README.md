# Mechanism at n = 2: the "matched-atom" family (strategy D)

`n2_matched_family.py` computes, **exactly and symbolically in ρ**, the set of loads at which the matched two-point
service law beats G_0 at n = 2.
* The interarrival law is F_u = {a, M_a}, with a = 1 − c_a²/(M_a − 1).
* The matched law G^a(ρ) is the two-point law with mean ρ, scv c_s² and **lower atom equal to a**, the lower
  interarrival atom.
* "Beats" means E[W_2(F_u, G^a)²] < E[W_2(F_u, G_0)²]. This violates (b)-lower and (c)-lower.

Method:
* W_2 = max(0, D_1, D_0 + D_1).
* The ρ-axis is split at every branch point of the max.
* On each piece, E[W_2²] is a rational function of ρ.
* The sign of the difference is decided by exact real-root isolation.
* The run reproduces the curated certificate at ρ = 3/4 exactly (38691/44944 against 38891/44944).

## Results (`n2_matched_family_output.txt`)

| c_a² | M_a | a | c_s² | exact set of ρ ∈ (a, 1) where (b)-lower fails at n = 2 |
|---|---|---|---|---|
| 4 | 8 | 3/7 | 1/2 | (251/343, 1) |
| 4 | 8 | 3/7 | 1/4 | (1206/1715, 1) |
| 4 | 8 | 3/7 | 1 | (1053/1372, 1) |
| 4 | 8 | 3/7 | 2 | (ρ₀, 1), ρ₀ ≈ 0.803213, a root of a sextic |
| 2 | 5 | 1/2 | 1/2 | (83/96, 1) |
| 2 | 5 | 1/2 | 1 | (ρ₀, 1), ρ₀ ≈ 0.907144 (a sextic) |
| 1 | 3 | 1/2 | 1/2 | (ρ₀, 1), ρ₀ ≈ 0.902383 (a sextic) |
| 1 | 3 | 1/2 | 1/4 | (69/80, 1) |
| 9 | 12 | 2/11 | 1/2 | (1237/3993, 1) ≈ (0.3098, 1) |
| 1 | 10 | 8/9 | 1/2 | none |
| 1/2 | 2 | 1/2 | 1/4 | none |
| 4 | 20 | 15/19 | 1/2 | none |

The service support bound M_s can always be chosen large enough (ρM_s ≥ the upper atom of G^a), so G^a lies in the
class.

## Reading (`OBSERVED_PATTERN`; not a theorem beyond the exact intervals above)

* The violation always occupies a **heavy-traffic interval (ρ₀, 1)**.
* ρ₀ decreases as the interarrival law becomes more variable: the lower atom a of F_u moves towards 0.
* When a is close to 1 (low interarrival variability), the matched mechanism does not produce violations.
* Intuition: when V can equal the frequent interarrival value a exactly, the most likely increment D = V − U is exactly
  0. The waiting time then neither grows nor drains on the most common event. G_0 instead puts mass at V = 0, which
  forces a drain of a on that event and a larger jump otherwise. For the second moment of the maximum of a
  two-step walk, concentrating D at 0 beats the two-point extreme G_0.
* The Tchebycheff argument that makes G_0 extremal at n = 1 does not see this: at n = 1 the objective is linear in G.

Each row is an exact statement: for every ρ in the listed interval, (b)-lower and (c)-lower fail at n = 2 for k = 2.
