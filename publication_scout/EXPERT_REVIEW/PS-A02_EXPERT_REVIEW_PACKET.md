# EXPERT-REVIEW PACKET — PS-A02: the withdrawn Chen–Whitt extremal orderings for GI/GI/1 higher moments

**Prepared:** 2026-09-27 by the publication_scout program (AI-generated research package). **Draft:** it is to be
updated with the PS-A02 red-team report (`RED_TEAM/PS-A02_RED_TEAM.md`, in progress when this was written).
**Status:**
* Counterexamples: `INDEPENDENTLY_VERIFIED_CANDIDATE` (exact at finite n; Arb-certified at n = ∞; independent GP
  cross-checks).
* Novelty: `APPARENTLY_NOVEL_PENDING_EXPERT_REVIEW` at best, because Yan Chen's 2022 dissertation is unread.
* Overall: **not yet `EXPERT_REVIEW_READY`**; see §6.

**No one has been contacted.**

## 1. One-paragraph summary

Chen and Whitt (Queueing Systems 97, 2021) stated that special two-point distributions are extremal for the moments
E[W_n^k], k ≥ 2, of GI/GI/1 waiting times, for all 1 ≤ n ≤ ∞, given the first two moments and bounded supports. The
statement covers three pairs of inequalities (display (1) of their 2022 paper). A 2022 correction reduced the theorems
to conjectures.

We show that all six inequalities fail for k = 2, and also for k = 3:
* at n = 2, with exact rational counterexamples;
* in steady state, with values certified by interval arithmetic on the Wiener–Hopf factorisation of a lattice random
  walk.

The failures are found systematically by a first-order LP test, which extends the authors' own 2022 method to k ≥ 2.
For (b)-lower, an exact symbolic family ("matched atom") fails on whole heavy-traffic intervals of ρ. The code
reproduces the 2022 paper's numerical results exactly.

## 2. Exact main claims

| # | claim | evidence |
|---|---|---|
| C1 | Each of (a)-lower, (a)-upper, (b)-lower, (b)-upper, (c)-lower, (c)-upper fails at n = 2 for k = 2 | 17 exact certificates, re-verified by GP brute force (max-of-partial-sums formula, no Lindley recursion); manuscript Table 1 |
| C2 | Each of the six fails at n = ∞ (k = 2; several also for k = 3) | 132 certificates; Arb root isolation (`cw_steady_exact.py`); GP polroots cross-check; manuscript Table 2 |
| C3 | (b)-lower fails at n = 2 for every ρ ∈ (251/343, 1) when (c_a², M_a, c_s²) = (4, 8, 1/2), and on similar exact intervals for other parameters | exact symbolic computation (`mechanism/`) |
| C4 | The conjectured extremal pairs are non-stationary in a positive fraction of tested configurations | first-order LP sweeps (`cw_stationarity_*.txt`) |
| R | Reproduction of Chen & Whitt (2022): Table 1 limit, the Example 1 LP solution (exact masses 38/111, 12/37, 1/3), the k = 1 steady-state three-point finding | `REPRODUCTIONS/PS-L021_REPRODUCTION.md` |

## 3. What appears new (subject to §6)

* Counterexamples to every inequality of display (1), at finite n and in steady state.
* The first-order LP test for k ≥ 2 combined with exact confirmation.
* A rigorous steady-state method for lattice GI/GI/1 queues (Wiener–Hopf roots with interval arithmetic). The formula
  is classical; its certified use for comparing moments is, as far as we can see, not in this literature.
* The matched-atom mechanism at n = 2.

## 4. Strongest related prior art

* Chen & Whitt (2021), Queueing Systems 97:101–124. Metadata and abstract only; **full text not read** (paywall).
* Chen & Whitt (2022), Queueing Systems 101:197–220, and its supplement. Read in full.
* The 2022 correction, 102:553–556. Read in full.
* Yan Chen, *Extremal Queueing Theory*, PhD thesis, Columbia, 2022, DOI 10.7916/jev0-cy73. Metadata only; the full text
  is behind an anti-bot wall.
* Whitt (1984), BSTJ 63(1):115–138 (metadata).
* van Eekelen & van Leeuwaarden (2022), Queueing Systems 100:485–487 (metadata).

## 5. Evidence and verification

* **Finite n.** Exact rationals from two independent algorithms (the Lindley recursion; brute-force path enumeration in
  GP) that agree exactly.
* **Steady state.** Arb intervals, which are rigorous given the Wiener–Hopf formula.
  * The formula is validated against a closed form and against power iteration, and it reproduces a published k = 1
    finding.
  * The GP cross-check uses independent code.
* **Red team** (separate agent). It performs blind replication, including steady-state bounds by a different method.
  The report is pending.

## 6. Unresolved bibliographic questions (blocking `EXPERT_REVIEW_READY`)

1. What are the exact hypotheses of Theorems 1–3 in Chen & Whitt (2021)? Could any hypothesis exclude our laws? For
   example: the same support bound for F and G, densities, parameter ranges, or restrictions on M relative to c².
2. Does Yan Chen's dissertation (2022) contain updated statements or counterexamples written after the correction?
3. Are counterexamples known privately to the authors? Only the human researcher may decide whether to ask them.

## 7. Reproducibility

```
cd publication_scout/DEEP_DIVES/pilots/chen_whitt
python3 reproduce_cw2022.py && python3 cw_steady_exact.py && python3 cw_certificates.py
cd ../../../ACTIVE_PROJECTS/PS-A02_chen_whitt
python3 verify/export_gp.py && gp -q -f verify/verify_cw.gp < /dev/null
python3 mechanism/n2_matched_family.py 4 8 1/2
```

## 8. Known weaknesses

* The violations are small in relative terms (10^−6 to 4 × 10^−2); their validity does not depend on size.
* The steady-state certificates rely on the classical Wiener–Hopf formula for random walks with bounded upward jumps.
  Our derivation is sketched in the code docstring; an expert should confirm it.
* The counterexample laws have at most five atoms. That is legitimate for the stated classes, but a referee might ask
  about densities (strategy E, not done).
* The package is AI-generated. The agents' agreement is correlated evidence.

## 9. Questions for an expert reviewer

1. Do Theorems 1 and 3 of Chen & Whitt (2021) carry hypotheses beyond those quoted in display (1) of the 2022 paper?
2. Is the Wiener–Hopf formula E[s^M] = Π_{|z_j|>1}(z_j − 1)/(z_j − s) for upward-bounded lattice walks correctly
   applied, including periodicity?
3. Is the first-order (Frank–Wolfe/LP) test for k ≥ 2 correctly derived (derivative = Q·φ − nE)?
4. Which weaker statements are worth conjecturing now, given these counterexamples? For example, heavy-traffic limits,
   completely monotone G, or n = 1 only.
5. Would Queueing Systems consider a counterexample note, given that it published the theorems and the correction?
6. Is the matched-atom mechanism known in the extremal-queue literature?

## 10. Suggested subject-matter experts (from the literature found; affiliations not verified)

| name | why relevant |
|---|---|
| Ward Whitt | author of the theorems, the correction and the 1984 extremal-distributions paper |
| Yan Chen | first author of the theorems; dissertation *Extremal Queueing Theory* (2022) |
| Johan S.H. van Leeuwaarden, Wouter van Eekelen | authors of *Distributionally robust views on extremal queues* (2022) |

## 11. Draft outreach text (DO NOT SEND without explicit authorisation from the human researcher)

> Subject: Counterexamples to the extremal orderings for GI/GI/1 higher moments (Queueing Systems 97, 2021)
>
> Dear Professor Whitt,
>
> Following your 2022 correction, which turned Theorems 1–3 of "Extremal GI/GI/1 queues given two moments" into
> conjectures, we examined the orderings for k = 2. We find exact counterexamples to each of the six inequalities
> already at n = 2, and certified counterexamples in steady state. An example is c_a² = 1, M_a = 3, ρ = 1/2,
> c_s² = 2, M_s = 4, G = G_u, F = {0: 32/65, 5/3: 1/5, 13/6: 4/13}, which gives E[W_2²] = 0.724570 > 0.722624 for
> (F_0, G_u). Our code also reproduces your 2022 Table 1 and Example 1 exactly.
>
> Before circulating a preprint we would be grateful to know whether these are already known, for instance from
> Yan Chen's dissertation, and whether the original theorems carried hypotheses that exclude such laws. A draft, the
> certificates and the code are at [link].
>
> [name, affiliation]
