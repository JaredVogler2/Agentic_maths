---
title: "The conjectured extremal orderings for higher moments of GI/GI/1 waiting times fail, in transient and in steady state"
author: "[Author(s) to be decided by the human researcher — see publication_scout/CONTRIBUTION_LOG.md. An AI system is not listed as an author.]"
date: "Draft of 2026-09-27 (status: exact and interval-certified counterexamples; not peer reviewed; not yet checked by a human expert)"
---

<!-- Claim labels: [CERTIFIED-EXACT] exact rational computation verified by an independent brute-force program;
[CERTIFIED-INTERVAL] rigorous interval arithmetic (Arb) cross-checked by an independent root solver;
[REPRODUCED] published numbers reproduced; [OBSERVED] computational pattern, not proved. -->

## Abstract

Chen and Whitt (Queueing Systems 97, 2021) stated extremal orderings for the moments E[W_n^k], k ≥ 2, of the waiting
time in the GI/GI/1 queue, for all 1 ≤ n ≤ ∞, over interarrival and service distributions with given first two moments
and bounded support. The special two-point distributions F_0, F_u (interarrival) and G_0, G_u (service) were claimed
extremal. A 2022 correction found errors in the proofs, and the statements became conjectures.

We show that every one of the six inequalities fails already for k = 2:
* at n = 2, with exact rational counterexamples;
* in steady state (n = ∞), with counterexamples certified by rigorous interval arithmetic on the Wiener–Hopf
  factorisation of a lattice random walk.

The failures include the joint upper bound E[W_n(F, G)^k] ≤ E[W_n(F_0, G_u)^k]. They are found systematically by a
first-order optimality test: an extension to k ≥ 2 of the linear-programming characterisation of Chen and Whitt
(Queueing Systems 101, 2022). The conjectured extremal pairs are not stationary in a positive fraction of the parameter
space. For n = 1 the orderings hold, as the Tchebycheff-system argument shows, and our tests agree. Our methods
reproduce the published numerical results of the 2022 paper exactly.

## 1. Introduction

Bounding the waiting time of the GI/GI/1 queue given only two moments of the interarrival time U and the service time V
is a classical problem (Whitt 1984). For the steady-state mean, the conjectured tight upper bound is attained
asymptotically by two-point distributions, and it remains open. Chen and Whitt (2021a) applied Tchebycheff systems to
higher moments and stated (display (1) of Chen & Whitt 2022), for all 1 ≤ n ≤ ∞ and k ≥ 2:

* (a) E[W_n(F_u,G)^k] ≤ E[W_n(F,G)^k] ≤ E[W_n(F_0,G)^k] for all G;
* (b) E[W_n(F,G_0)^k] ≤ E[W_n(F,G)^k] ≤ E[W_n(F,G_u)^k] for all F;
* (c) E[W_n(F_u,G_0)^k] ≤ E[W_n(F,G)^k] ≤ E[W_n(F_0,G_u)^k] for all F, G.

A correction (Chen & Whitt 2022, Queueing Systems 102:553–556) reported errors in a lemma and a theorem that invalidate
the proofs: "Theorems 1–3 become conjectures remaining to be proved or disproved." We disprove all six inequalities.

## 2. Contribution

1. **[CERTIFIED-EXACT]** For k = 2 each of the six inequalities (a)–(c), lower and upper, fails at n = 2 (Table 1).
   There are also failures for k = 3 and n = 2, 3, 4.
2. **[CERTIFIED-INTERVAL]** For k = 2 and k = 3 each of the six inequalities fails in steady state (Table 2).
3. **Method.** A first-order test: the gradient of E[W_n^k] with respect to F or G, computed exactly on a lattice,
   inside a moment-constrained LP. The conjectured extremal pairs (F_0, G_u) and (F_u, G_0) are not stationary in 90 of
   2,088 and 394 of 2,226 tested configurations (n ≤ 4, k ∈ {2, 3}). Each such case yields an exact counterexample.
4. **Method.** A rigorous steady-state method for lattice GI/GI/1 queues. E[s^M] = Π_{|z_j|>1}(z_j − 1)/(z_j − s) over
   the roots of E[z^{V−U}] = 1, with Arb root isolation. It is validated against closed forms and power iteration.
5. **[REPRODUCED]** The published results of Chen & Whitt (2022), exactly:
   * Table 1 (maximiser of E[W_4(F, G_0)]);
   * Example 1: the LP solution {0.02, 1.5, 1.52} with masses {38/111, 12/37, 1/3}, against the published 0.3423,
     0.3242, 0.3333;
   * the k = 1 steady-state finding that a three-point law beats F_0 for G_0.
   The reproduction also exposes a typo in §5.1 (the mass point of G_0 is ρ(1 + c²), not ρ²(1 + c²)).

## 3. Model and notation

W_0 = 0 and W_n = (W_{n−1} + V_{n−1} − U_{n−1})^+. Interarrival laws F lie in P(1, c_a², [0, M_a]) (mean 1, squared
coefficient of variation c_a², support in [0, M_a]); service laws G lie in P(ρ, c_s², [0, ρM_s]). The special laws are

F_0 = {0: c²/(1+c²), 1+c²: 1/(1+c²)},  F_u = {1 − c²/(M−1): (M−1)²/(c²+(M−1)²), M: c²/(c²+(M−1)²)},

and G_0, G_u have the same shapes scaled by ρ. All laws in our counterexamples have finitely many atoms, as F_0, F_u,
G_0 and G_u do. Our reproduction of the 2022 paper confirms that this parameterisation and the index convention for W_n
coincide with the authors' (Section 7).

## 4. Methods

**Exact transient moments.** E[W_n^k] is computed exactly from the Lindley recursion in rational arithmetic. It is
cross-checked by brute-force enumeration of all 2n-tuples, using W_n = max(0, max_j Σ_{i≥j}(V_i − U_i)), in an
independent program.

**First-order test.** E[W_n(F, G)^k] is a multilinear function of the n copies of F. Its derivative at F in direction
Q − F is Q·φ − nE, where φ(u) = Σ_{i<n} E[W_n^k | U_i = u]. Chen & Whitt (2022, Cor. 1) use this for k = 1; the algebra
is the same for every k. We compute φ exactly on the lattice with forward distributions and backward value functions.
We then solve max (or min) Σ_u φ(u)Q(u) over Q in the moment class restricted to the lattice. HiGHS proposes the
support; the optimum is certified exactly by LP duality. When the LP beats F (or G), the law (1 − γ)F + γQ, for a
rational γ ∈ {1, 1/2, 1/5, 1/20, 1/100}, is evaluated exactly and the violation is confirmed.

**Steady state.** For lattice laws, D = V − U ∈ {−a, …, b} in lattice units, and W = h·M with
M = sup_n (D_1 + ⋯ + D_n)^+.
* The equation E[z^D] = 1 has exactly b roots z_j with |z_j| > 1. The ascending ladder-height polynomial
  1 − E[s^H; τ_+ < ∞] has degree b and vanishes exactly there, and M is a geometric sum of ladder heights, so
  E[s^M] = Π_j (z_j − 1)/(z_j − s).
* Hence E[M] = σ_1, E[M(M − 1)] = σ_2 + σ_1², and E[M(M − 1)(M − 2)] = 2σ_3 + 3σ_1σ_2 + σ_1³, with
  σ_m = Σ_j (z_j − 1)^{−m}.
* We isolate the roots rigorously (Arb) and obtain intervals for E[W^k], k ≤ 3.
* Periodic walks are handled by rescaling by the gcd of the support of D.
* Validation: exact agreement with the skip-free case (geometric M), and with power iteration of the Lindley recursion.
* The rigorous values are cross-checked with PARI/GP `polroots` at 250 digits.

## 5. Results

**Table 1 [CERTIFIED-EXACT], k = 2, n = 2.** The violating pair lies in the classes; E values are exact.

| inequality | parameters (c_a², M_a, ρ, c_s², M_s) | violating law(s) | E[W_2²] violating | E[W_2²] extremal |
|---|---|---|---|---|
| (a)-upper and (c)-upper | (1, 3, 1/2, 2, 4) | F = {0: 32/65, 5/3: 1/5, 13/6: 4/13}, G = G_u | 3333766/4601025 ≈ 0.724570 | 1399/1936 ≈ 0.722624 (F_0, G_u) |
| (b)-lower and (c)-lower | (4, 8, 3/4, 1/2, 9/2) | F = F_u = {3/7: 49/53, 8: 4/53}, G = {3/7: 49/67, 13/8: 18/67} | 38691/44944 ≈ 0.860871 | 38891/44944 ≈ 0.865321 (F_u, G_0) |
| (b)-upper | (11/4, 9/2, 2/3, 3, 25/4) | F = F_u = {3/14: 49/60, 9/2: 11/60}, G = {0: 171/245, 5/3: 34/145, 49/12: 96/1421} | 1696610893/648270000 ≈ 2.61717 | 8861923919/3443342400 ≈ 2.57364 (F_u, G_u) |
| (a)-lower | (1/4, 3/2, 11/12, 7/4, 4) | F = {1/4: 8/35, 5/6: 9/28, 3/2: 9/20}, G = {0: 967/1968, 1: 473/1392, 41/12: 803/4756} | 114355546597303/51073102725120 ≈ 2.23906 | 116740858267/52115410944 ≈ 2.24004 (F_u, G) |

**Table 2 [CERTIFIED-INTERVAL], steady state n = ∞.** The certificate files are in
`DEEP_DIVES/pilots/chen_whitt/certificates/`.

| inequality | parameters (c_a², M_a, ρ, c_s², M_s), k | E[W^k] violating | E[W^k] extremal |
|---|---|---|---|
| (a)-upper (G = G_0) | (1/4, 9/4, 3/4, 1/4, 9/4), k = 2 | 0.943861930246698 ± 4e−16 | 0.943768448818450 ± 5e−16 (F_0, G_0) |
| (a)-upper and (c)-upper (G = G_u) | (1/4, 9/4, 3/4, 4, 6), k = 2 | 54.70645530 ± 5e−9 | 54.70486741 ± 4e−9 (F_0, G_u) |
| (b)-upper and (c)-upper (F = F_0) | (1/2, 5/2, 3/4, 1, 3), k = 2 | 8.317028074 ± 2e−10 | 8.315430839 ± 4e−10 (F_0, G_u) |
| (a)-lower and (c)-lower (G = G_0) | (1/4, 9/4, 3/4, 2, 4), k = 2 | 13.07954862 ± 3e−9 | 13.07987462 ± 2e−9 (F_u, G_0) |
| (b)-lower and (c)-lower (F = F_u) | (4, 8, 3/4, 1/2, 9/2), k = 2, laws of Table 1 row 2 | 74.72783890 ± 4e−9 | 76.92075976 ± 1e−9 (F_u, G_0) |

**Systematic picture [OBSERVED].**
* In the first-order sweeps, non-stationarity of (F_0, G_u) appears in the F direction already at n = 2, and in the G
  direction from n = 3.
* For (F_u, G_0) it appears in the G direction at n = 2, and in the F direction from n = 3.
* With non-extremal partner laws, random exact search also gives n = 2 failures of (a)-lower and (b)-upper (Table 1).
* No violation was ever found at n = 1, consistent with the Tchebycheff-system proof for n = 1.
* The relative size of the violations is 10^{−6} to 4 × 10^{−2}.

## 5b. Mechanism at n = 2: an exact family

For F = F_u = {a, M_a} and the "matched" two-point service law G^a(ρ), E[W_2(F_u, G^a)²] − E[W_2(F_u, G_0)²] is a
piecewise rational function of ρ. G^a(ρ) has mean ρ, scv c_s² and lower atom equal to a. We determine exactly where the
difference is negative, by branch splitting of W_2 = max(0, D_1, D_0 + D_1) and exact root isolation
(`ACTIVE_PROJECTS/PS-A02_chen_whitt/mechanism/`).

**[CERTIFIED-EXACT]** (b)-lower and (c)-lower fail at n = 2, k = 2, for **every** ρ in:
* (251/343, 1) when (c_a², M_a, c_s²) = (4, 8, 1/2);
* (83/96, 1) for (2, 5, 1/2);
* (69/80, 1) for (1, 3, 1/4);
* (1237/3993, 1) for (9, 12, 1/2);
* further parameter sets in the table there.

For low interarrival variability, when the lower atom a is near 1, the family yields no violation. The mechanism:
matching the service atom to the frequent interarrival atom makes the most likely increment exactly 0. The Tchebycheff
extreme G_0 instead forces a drain on that event and a larger jump otherwise. At n = 1 the objective is linear in G,
and G_0 is extremal; at n = 2 the second moment of the maximum of the two-step walk rewards the matched law.

## 6. Independent verification

* **Finite n.** 17 certificates (15 curated from the first-order search and 2 from the random search) were re-verified
  by a PARI/GP program. It enumerates all paths and uses the max-of-partial-sums formula rather than the Lindley
  recursion. All values agree exactly with the Python computation.
* **Steady state.** 129 certificates were cross-checked with GP `polroots` (250 digits), using the Wiener–Hopf formula
  implemented independently of the Arb code. All orderings agree.
* **Reproduction.** The code reproduces the 2022 paper's Table 1 and Example 1 exactly, and its k = 1 steady-state
  finding (Section 7).

## 7. Reproduction of Chen & Whitt (2022)

See `REPRODUCTIONS/PS-L021_REPRODUCTION.md`.
* Table 1: the two-point maximiser with lower atom 0.1 on the paper's grids, masses 0.3817/0.6183 (published
  0.3816/0.6184).
* Example 1: the exact LP optimum on the 0.02 grid is {0.02: 38/111, 1.5: 12/37, 1.52: 1/3}, against the published
  (simulation-based) masses 0.3423, 0.3242, 0.3333. The optima for n = 3 and n = 5 differ, which confirms the index
  convention.
* Steady state, k = 1: the published three-point stationary point {0: 29/88, 11/8: 32/99, 8/5: 25/72} beats F_0 given
  G_0 (0.332019 against 0.325694). For k = 2 and 3 that particular law does not beat F_0, but others do (Table 2).

## 8. Limitations and open questions

* We have not read Chen & Whitt (2021a). Its exact hypotheses are known to us only through the authors' own
  restatement (display (1) of the 2022 paper). If the theorems carried additional hypotheses, the counterexamples would
  have to be re-examined against them, for example the same support bound for F and G, densities, or ranges of
  (c², ρ).
* We have not read Yan Chen's dissertation (Columbia, 2022, DOI 10.7916/jev0-cy73; anti-bot protected). It may contain
  related results.
* Our counterexamples use distributions with at most five atoms. Smooth versions are not needed to refute the stated
  inequalities, which quantify over all distributions in the classes.
* Which weaker statements survive is open. Examples: the orderings at n = 1 (true), for completely monotone G, or
  asymptotically as ρ → 1.

## 9. Reproducibility and code availability

```
cd publication_scout/DEEP_DIVES/pilots/chen_whitt
python3 reproduce_cw2022.py                              # reproduction of the 2022 paper (37 s)
python3 cw_stationarity.py F0 Gu 2,3 2,3,4               # first-order sweep, upper pair (16 s)
python3 cw_stationarity.py Fu G0 2,3 2,3,4               # lower pair (18 s)
python3 cw_certificates.py                               # curated exact certificates (43 s)
python3 cw_steady_exact.py                               # validation of the steady-state method
python3 cw_steady_stationarity.py upperG0|upper|lower    # steady-state searches (minutes to ~1 h)
cd ../../../ACTIVE_PROJECTS/PS-A02_chen_whitt
python3 verify/export_gp.py && gp -q -f verify/verify_cw.gp < /dev/null   # independent verification
```

## 10. AI-use disclosure (draft)

> The computations, the certification methods and a first draft of this manuscript were produced with the assistance
> of an AI system (Anthropic's Claude, used as an autonomous research agent) under the direction of the author(s). All
> numerical claims are backed by exact or rigorously certified computations that can be re-run with the code provided.
> [To be completed by the author(s): which parts were checked by hand.] The AI system is not an author.

## References

* Y. Chen, W. Whitt (2021). Extremal GI/GI/1 queues given two moments: exploiting Tchebycheff systems. *Queueing
  Systems* 97(1–2):101–124 (online 2020). doi:10.1007/s11134-020-09675-7. [Crossref-verified metadata and abstract; not read in full]
* Y. Chen, W. Whitt (2022). Applying optimization theory to study extremal GI/GI/1 transient mean waiting times.
  *Queueing Systems* 101(3–4):197–220. doi:10.1007/s11134-021-09725-8. [full text; Crossref-verified]
* Y. Chen, W. Whitt (2022). Correction to: Extremal GI/GI/1 queues given two moments: exploiting Tchebycheff systems.
  *Queueing Systems* 102:553–556. doi:10.1007/s11134-022-09797-0. [full text]
* Y. Chen (2022). *Extremal Queueing Theory*. PhD thesis, Columbia University. doi:10.7916/jev0-cy73. [metadata only]
* W. van Eekelen, J.S.H. van Leeuwaarden (2022). Distributionally robust views on extremal queues. *Queueing Systems*
  100:485–487. doi:10.1007/s11134-022-09810-6. [metadata]
* W. Whitt (1984). On approximations for queues, I: Extremal distributions. *AT&T Bell Laboratories Technical Journal*
  63(1):115–138. doi:10.1002/j.1538-7305.1984.tb00005.x. [Crossref-verified metadata; not read]
