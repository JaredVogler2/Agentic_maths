# Pilot: Chen–Whitt withdrawn Theorems 1–3 (scout lead S2-01)

Exploratory, 2026-09-27. `cw.py SEED TRIALS` computes E[W_n^k] exactly (Fractions) by the Lindley recursion with
W_0 = 0, for a random 3-point interarrival law F in P_2(1, c², [0, M]) and a random 2–3-point service law G with mean
ρ, and tests line 1 of display (1) of Chen–Whitt (2021, preprint `Extremal_Opt_040421sub.pdf`):
E[W_n(F_u,G)^k] <= E[W_n(F,G)^k] <= E[W_n(F_0,G)^k] for k = 2, n = 1..4.
F_0 = mass c²/(1+c²) at 0 and 1/(1+c²) at 1+c²; F_u = mass (M−1)²/(c²+(M−1)²) at 1 − c²/(M−1) and
c²/(c²+(M−1)²) at M (definitions from §2.2 of the preprint).
Seed 1, 150 trials: 76 exact comparisons, 0 violations. Smoke test only; a real search needs float screening and
structured F, G.
