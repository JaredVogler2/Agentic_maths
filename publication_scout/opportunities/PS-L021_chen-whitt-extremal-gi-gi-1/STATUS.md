# PS-L021 status

Track: P · Ladder level: 6 · Label: `INDEPENDENTLY_VERIFIED_CANDIDATE` · Status: active · Claim owner: Jared Vogler (pending review)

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

**Strongest prior art (with inspection level):** 2026-10-03: the PUBLISHED QUESTA 97 paper was read in full (publisher PDF
hosted by the author, columbia.edu/~ww2040/Extremal_T_Questa_pub.pdf); see literature/HYPOTHESIS_MATCH_2026-10-03.md.
Published Theorem 1(a) is steady-state only (G fixed with finite mgf (9), F in P_{a,2}(1,c²,M_a), k >= 2); the transient
claims are Theorem 3 (`<=_{2,2}` order of W_n, systems start empty, U_1 >=_{3-cx} U_2) and the authors' published
restatement (QUESTA 101 (2022), Sect. 1, display (1), "bounded support", 1 <= n <= ∞, k >= 2). All of C1–C4, S1–S3 satisfy
every stated hypothesis. Read in full as well: correction, cumulants WP (2022), 2021b WP, two-point WP, Yan Chen's
2022 thesis (restates (1) as proved, no mention of the correction). None gives a k >= 2 counterexample. PARTIAL prior
art: k = 1 counterexamples (cited in the paper itself) already contradict Theorem 3 as stated (F06), and at n = ∞
moment failures can only occur on top of mean failures (F05) — this narrows the novelty margin.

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
verification/ss_spitzer_check.py; one-command gate verification/verify_publication.sh (local run 2026-10-02; no CI). 2026-10-03: work/A4_hypothesis_match/ (exact hypothesis check of all certificates, swap-lemma check
60/60 k>=2 comparisons ordered, cumulants of steady-state instances, re-scan of 119 screened violations).

**Kill criteria applied 2026-10-03:** (a) NOT triggered (every stated hypothesis satisfied; no density/shape/n restriction
in the published statements). (b) NOT triggered within sources read (gaps: Google Scholar cited-by, MathSciNet/zbMATH,
van Eekelen–van Leeuwaarden 2022 full text).

**Next gate:** (level 7) targeted search for a transient instance with mean order intact but E[W_n^k] order violated
(k >= 2), or a proof that none exists; second rigorous steady-state implementation; smoothing for C3/S1; human check of
F05 and of the hypothesis match.

**Human-only items:** (access to QUESTA 97 and the working papers: resolved 2026-10-03 via the author's site) Google Scholar
cited-by check; expert review; MathSciNet/zbMATH check; any contact with the authors (not done; needs owner approval).

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-02 | 0 → 1 | Openness checked: correction full text says conjectures; citation graph (15 records) and web search show no resolution (literature/SOURCES.md; gaps listed) |
| 2026-10-02 | 1 → 2 | Baseline reproduced: correction's Lemma 5 counterexample exactly (reproduction/) |
| 2026-10-02 | 2 → 3 | New signal: exact violations of display (1) line 1 at n = 2 (work/A1_exact_lindley) |
| 2026-10-02 | 3 → 4 | Survived self red-team (red_team/RT1): definitions, indexing, densities (smoothing bound), steady state, float artefacts |
| 2026-10-02 | 4 → 5 | Independently reproduced: 3 exact implementations, Monte Carlo (z ≈ 17 for C1, C2), Spitzer cross-check of steady-state enclosures (agent-only; correlated-verification caveat) |
| 2026-10-03 | 5 → 6 | Mechanism stated precisely and hypotheses matched: published Theorems 1/3 read in full, all 7 counterexamples satisfy every stated hypothesis (literature/HYPOTHESIS_MATCH_2026-10-03.md); n = ∞ mechanism F05 (k>=2 cumulants always ordered, so moment failure needs mean failure; proof draft, exact checks); n = 1 holds (F03); transient co-occurrence pattern F07 |
