# PS-L021 status

Track: P · Ladder level: 5 · Label: `INDEPENDENTLY_VERIFIED_CANDIDATE` · Status: active · Claim owner: Jared Vogler (pending review)

**Frozen statement (2026-10-02).** Source: Chen & Whitt, "Applying optimization theory to study extremal GI/GI/1
transient mean waiting times", author preprint dated April 4, 2021 (http://www.columbia.edu/~ww2040/Extremal_Opt_040421sub.pdf),
p. 2, display (1), restating Theorems 1 and 3 of Chen & Whitt, QUESTA 97 (2021) 101–124:
> "For these performance measures and for interarrival-time and service-time distributions with bounded support,
> Theorems 1 and 3 of Chen and Whitt (2021a) show that the following order relations hold for all n, 1 ≤ n ≤ ∞
> (n = ∞ means steady-state) and k ≥ 2:
> E[Wn(Fu,G)^k] ≤ E[Wn(F,G)^k] ≤ E[Wn(F0,G)^k] for all G,
> E[Wn(F,G0)^k] ≤ E[Wn(F,G)^k] ≤ E[Wn(F,Gu)^k] for all F,
> E[Wn(Fu,G0)^k] ≤ E[Wn(F,G)^k] ≤ E[Wn(F0,Gu)^k] for all F and G.   (1)"

Definitions (same preprint, Sect. 2.1–2.2): U ~ F with E[U] = 1, scv c²; V ~ G with E[V] = ρ < 1; W_n by the Lindley
recursion W_n = [W_{n−1} + V_{n−1} − U_{n−1}]^+ with W_0 = 0 (E[W_n] ≡ E[W_n | W_0 = 0], eq. (4)); W the steady-state
limit. P_2(M) = P_2(1, c², [0, M]): cdfs on [0, M] with mean 1 and second moment 1 + c², c² + 1 < M < ∞.
**F_0** = two-point cdf with mass c²/(1+c²) at 0 and 1/(1+c²) at 1+c².
**F_u** = two-point cdf with mass (M−1)²/(c²+(M−1)²) at 1 − c²/(M−1) and c²/(c²+(M−1)²) at M.
(G_0, G_u analogously for the service time.) The 2022 correction (QUESTA 102:553–556) states: "The error in Lemma 5
invalidates the proofs of Theorems 1 and 3. The error in Theorem 5 invalidates the proof of Theorem 2. Thus,
Theorems 1–3 become conjectures remaining to be proved or disproved."

**Claim tested here:** line 1 of (1), for finite n and n = ∞, k >= 2, G arbitrary with bounded support.
**Result:** both inequalities of line 1 fail — transient (n = 2, 3; k = 2, 3, 4; exact rationals, F01) and steady
state (upper side k = 2, 3, 4; lower side k = 2; rigorous enclosures, F02). n = 1 holds (F03).

**Why an agent can win here (§5):** exact rational evaluation + float screening over 2–3-point laws; see lead.md.

**Strongest prior art (with inspection level):** the 2022 correction (full text): counterexample to Lemma 5 only;
preprint S3 (full text): k = 1 counterexamples are known (Chen–Whitt 2021b, not read). Published 2021 paper:
metadata only. See literature/SOURCES.md.

**Attack strategies:** A1 exact Lindley moments over 2–3-point F, G with float screen + exact confirmation: DONE
(violations found); A2 steady state via rigorous lattice enclosures + Spitzer cross-check: DONE (violations
certified); A3 theory: n = 1 proof sketch, mechanism (first-step coordinate not 3-concave; F_0 not stationary): DONE
(draft).

**Kill criteria (pre-registered 2026-10-02):** KILL as a publication lead if (a) the published Theorems 1–3 carry
hypotheses that exclude every counterexample family we can construct (including smoothed ones), or (b) a prior
publication already gives an explicit counterexample to the k >= 2 orderings (then label PRIOR_ART_COLLISION and
keep only as REPRODUCED_BASELINE).

**Evidence so far:** verification/verify_transient.py (3 exact implementations agree), verification/monte_carlo.py,
verification/smoothing_bound.py, verification/verify_steady_state.py (+ work/A2_steady_state/ss_certify.py),
verification/ss_spitzer_check.py; one-command gate verification/verify_publication.sh (local run 2026-10-02; no CI).

**Next gate:** obtain and read the published 2021 paper (Theorems 1–3 hypotheses) and the 2022 cumulants / 2021b
working papers; done when each counterexample is either shown to satisfy every stated hypothesis or the hypotheses
are recorded that exclude it (then search again within them).

**Human-only items:** access to the paywalled QUESTA 97 paper and the Columbia working papers (library or author
copy); expert review; MathSciNet/zbMATH check; any contact with the authors (not done; needs owner approval).

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-02 | 0 → 1 | Openness checked: correction full text says conjectures; citation graph (15 records) and web search show no resolution (literature/SOURCES.md; gaps listed) |
| 2026-10-02 | 1 → 2 | Baseline reproduced: correction's Lemma 5 counterexample exactly (reproduction/) |
| 2026-10-02 | 2 → 3 | New signal: exact violations of display (1) line 1 at n = 2 (work/A1_exact_lindley) |
| 2026-10-02 | 3 → 4 | Survived self red-team (red_team/RT1): definitions, indexing, densities (smoothing bound), steady state, float artefacts |
| 2026-10-02 | 4 → 5 | Independently reproduced: 3 exact implementations, Monte Carlo (z ≈ 17 for C1, C2), Spitzer cross-check of steady-state enclosures (agent-only; correlated-verification caveat) |
