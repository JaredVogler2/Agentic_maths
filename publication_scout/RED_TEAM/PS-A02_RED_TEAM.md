# PS-A02 red-team report: display (1) of Chen & Whitt (2022), higher moments of GI/GI/1 waiting times

**Date:** 2026-09-27.

**Author:** red-team subagent (independent replication, adversarial method review, novelty audit).

**Order of work.**
* The replication in §2.1–2.3 was written from the model statement in the brief, before any project file was read.
  The files are `rt_laws.py`, `rt_transient.py`, `rt_n2_claims.py`, `rt_steady_monotone.py` and `rt_steady_claims.py`.
* Only then were the following read:
  * the project files (`ACTIVE_PROJECTS/PS-A02_chen_whitt/*`, `DEEP_DIVES/PS-L021_*`, `REPRODUCTIONS/PS-L021_*`);
  * the pilot code in `DEEP_DIVES/pilots/chen_whitt/`;
  * the manuscript `MANUSCRIPTS/PS-A02/paper/manuscript.md`;
  * the Chen–Whitt texts in the scratchpad.

**Sources read.** The 2022 paper, its supplement and the 2021 preprint were read in full text. The 2021a paper
(Theorems 1 and 3) was **not** read: only its abstract and metadata are available. The novelty sources are in
`PS-A02_NOVELTY_ADDENDUM.md`.

**Code and logs.** `RED_TEAM/PS-A02_replication/` (see its `README.md`).

**Isolation.**
* No project file was modified.
* Project modules were imported only with `PYTHONDONTWRITEBYTECODE=1`, and the GP verifier was run on copies.
* No git command that changes state was run.

Nothing here is peer reviewed and no human has checked it.

## 1. Summary verdict

| item | verdict |
|---|---|
| n = 2, k = 2 counterexamples (all six inequalities) | **Replicated exactly.** Three independent exact methods agree to the last digit on all four named examples: Lindley iteration, pathwise enumeration, and the maximum of the random walk. Every law lies in its class. |
| n = ∞, k = 2 counterexamples | **Replicated with a different rigorous method** (directed-rounding iteration plus a Chernoff/Kingman tail bound; no Wiener–Hopf roots). Both named examples are certified: gap ≥ 2.19292 for (b)-lower and ≥ 9.348e-5 for (a)-upper. All 39 unique steady-state certificates of the project are certified the same way, and every recorded Arb value lies inside my enclosures. |
| Wiener–Hopf method (root count, periodic lattices, σ_m moment formulas) | **Correct.** The derivation checks out. The code passes 33 closed-form tests (including periodic lattices) and 120 random cross-checks against the root-free method. |
| Gradient φ(u) = Σ_i E[W_n^k \| U_i = u] and the LP test | **Correct.** The float gradient agrees with an exact per-step computation to 6e-15, and the first-order identity holds exactly. The LP only proposes; every certificate is confirmed exactly. |
| Model and parameterisation | **Match** the 2022 paper (§2: W_0 = 0, the Lindley recursion, P(μ, c², M)) and its supplement (service support [0, ρM_s]). |
| k = 3 ("also for k = 3"; manuscript: "for k = 2 and k = 3 each of the six inequalities fails in steady state") | **Not supported by the project's saved evidence (MAJOR, F1).** There is no k = 3 certificate at all for (a)-lower, none at finite n for (b)-upper, and three steady-state k = 3 claims exist only as log lines. **The red team closed every gap:** exact k = 3 counterexamples to (a)-lower (n = 2 and n = 4) and (b)-upper (n = 2, 3, 4); a certified steady-state k = 3 counterexample to (a)-lower; the three log-only claims regenerated and certified. |
| Unclaimed consequence | **MAJOR (F2), for framing and novelty.** Spitzer's identity gives κ_j(W) = Σ_n E[(S_n^+)^j]/n. So every steady-state cumulant of order j ≥ 2 obeys all six orderings (proof draft, §3), and a steady-state moment counterexample must also be a counterexample **for the mean**. This was checked on 45/45 records: κ_2 and κ_3 are always in the conjectured order. The project's certificates therefore give certified steady-state counterexamples to case (c) **for k = 1** with bounded support, for both (c)-upper and (c)-lower. Chen & Whitt (2022, §1) say this case was *not* constructed. The upper-G example refutes the supplement's statement that "G_u is optimal given F_0 for the steady-state mean", for that bounded class. |
| Independent GP verifier | **Incomplete as a certificate checker (MAJOR, F3).** Mutants that replace F_0 by F_u, or put a violating law outside its support class, are **accepted**. It checks arithmetic, not the claim. |
| Hypotheses of the unread 2021a theorems | Exact counterexamples to all six inequalities also exist under both common-support readings (R1: M_a = M_s; R2: M_a = ρM_s), at n ≤ 4, k = 2. A density hypothesis would not rescue the conjecture, by a continuity argument; the manuscript should include it. |
| Novelty | Downgrade to `OPENNESS_UNCONFIRMED` (see the addendum). The project's audit missed the authors' own 2022 working paper on **extremal higher cumulants**, cited as ref. [3] in the correction; it is not located. Together with the unread dissertation and the 2021b working paper, it is the main collision risk, especially for the steady-state results and for F2. |

## 2. Independent replication

### 2.1 Method (written from the model statement only)

**Exact transient values** (`rt_transient.py`). E[W_n^k] is computed three ways in Fractions, and `EWk(check=True)`
asserts that they agree:

* **A.** distribution iteration of W_{m+1} = (W_m + V_m − U_m)^+ from W_0 = 0;
* **B.** pathwise recursion over every sample path (U_0, V_0, …, U_{n−1}, V_{n−1});
* **C.** max(0, S_1, …, S_n) over the i.i.d. increments X = V − U.

**Steady state, root-free** (`rt_steady_monotone.py`).

*Iteration.*
* All atoms are rational, so W_n lives on (1/L)Z.
* I propagate integer vectors q_n ≤ 2^P·law(W_n) pointwise, rounding down (floor) after each Lindley step.
* Truncation drops mass, and dropping only lowers the vector.

*Lower bound.* E[W^k] ≥ E[W_N^k] ≥ Σ q_N(i)(i/L)^k/2^P. This holds because W_n =_d max_{m≤n} S_m increases in n.

*Upper bound.* E[W^k] ≤ Σ q_N(i)(i/L)^k/2^P + δ_N (N·max X^+)^k + (k/(eθ))^k φ(θ)^{N+1} γ/(γ − θ), where:
* δ_N is the exactly known missing mass;
* the last term bounds E[((sup_{m>N} S_m)^+)^k], using the coupling W^k − W_N^k ≤ ((sup_{m>N} S_m)^+)^k,
  independence, and Kingman's bound P(W ≥ x) ≤ e^{−γx};
* the Kingman bound needs φ(γ) = E e^{γX} ≤ 1, which is certified in Arb.

*Arithmetic.* All arithmetic is integer or rational except exp, which is evaluated in Arb balls.

*Self-tests.*
* The enclosures contain the exact Fraction values for n ≤ 6, k = 2, 3.
* They contain three closed forms (geometric maxima of skip-free walks, including a golden-ratio case), with widths
  of about 1e-14.

### 2.2 The four n = 2, k = 2 claims (`rt_n2_claims.log`)

For each claim:
* all laws, and the rebuilt F_0, F_u, G_0, G_u, pass the exact class test (probabilities > 0 summing to 1, exact
  mean, exact second moment ρ²(1 + c²), support inside [0, M_a] or [0, ρM_s]);
* feasibility c² ≤ M − 1 holds;
* ρ < 1.

| claim | violating value (exact) | comparison value (exact) | sign as claimed | rel. gap |
|---|---|---|---|---|
| (a)-upper and (c)-upper: F = {0: 32/65, 5/3: 1/5, 13/6: 4/13}, G = G_u = {1/6: 9/11, 2: 2/11} | 3333766/4601025 | E[W_2(F_0,G_u)²] = 1399/1936 | > ✔ | +2.69e-3 |
| (b)-lower and (c)-lower: F = F_u = {3/7: 49/53, 8: 4/53}, G = {3/7: 49/67, 13/8: 18/67} | 38691/44944 | E[W_2(F_u,G_0)²] = 38891/44944, G_0 = {0: 1/3, 9/8: 2/3} | < ✔ | −5.14e-3 |
| (b)-upper: F = F_u = {3/14: 49/60, 9/2: 11/60}, G = {0: 171/245, 5/3: 34/145, 49/12: 96/1421} | 1696610893/648270000 | E[W_2(F_u,G_u)²] = 8861923919/3443342400, G_u = {2/7: 147/163, 25/6: 16/163} | > ✔ | +1.69e-2 |
| (a)-lower: F = {1/4: 8/35, 5/6: 9/28, 3/2: 9/20}, G = {0: 967/1968, 1: 473/1392, 41/12: 803/4756} | 114355546597303/51073102725120 | E[W_2(F_u,G)²] = 116740858267/52115410944, F_u = {1/2: 1/2, 3/2: 1/2} | < ✔ | −4.41e-4 |

### 2.3 The two n = ∞ claims (`rt_steady_claims.log`; no Wiener–Hopf roots)

| claim | pair | certified enclosure of E[W²] | N, P |
|---|---|---|---|
| (b)-lower (and (c)-lower), c_a² = 4, M_a = 8, ρ = 3/4, c_s² = 1/2 | (F_u, G = {3/7: 49/67, 13/8: 18/67}) | [74.7278389040535, 74.7278389065983] | 3000, 160 |
| | (F_u, G_0 = {0: 1/3, 9/8: 2/3}) | [76.9207597610862, 76.9207597634872] | |
| | **certified gap ≥ 2.19292** | | |
| (a)-upper, c_a² = c_s² = 1/4, ρ = 3/4, M_a = M_s = 9/4 | (F = {0: 1994/9975, 19/16: 2/95, 5/4: 19/25, 21/16: 2/105}, G_0) | 0.943861930246697589 (width < 1e-25) | 800, 200 |
| | (F_0 = {0: 1/5, 5/4: 4/5}, G_0 = {0: 1/5, 15/16: 4/5}) | 0.943768448818449546 (width < 1e-25) | |
| | **certified gap ≥ 9.34814e-5** | | |

The claimed approximate values 74.72784, 76.92076, 0.943861930 and 0.943768449 all lie in (or round to) these
enclosures.

### 2.4 Extended cross-checks (after reading the project)

**All 17 finite-n certificates** (`rt_finite_certs_check.log`).
* The extremal laws were rebuilt from the recorded (c_a², M_a, ρ, c_s², M_s) with my own definitions and they match.
* Every law is in its class, and the exact values match with all three methods.
* I re-derived the refuted inequalities from the laws themselves, not from the tags.
* At k = 2, all six inequalities are refuted at n = 2 (and 3, 4).
* At k = 3, the project's finite certificates refute only (a)-upper and (c)-upper (n = 2, 3, 4) and (b)-lower and
  (c)-lower (n = 3, 4).

**All steady-state certificates** (`rt_crosscheck_certs.log`).
* 47 records: 39 unique violation certificates, plus 8 finite-n certificates that the project says do *not* persist.
* The extremal laws and classes are correct for **every** duplicate's parameters (47/47).
* Every recorded Arb ball lies inside my root-free enclosure (47/47).
* **39/39 violation orderings and 8/8 non-persistence orderings are certified independently.**

**Third, formula-level check** (`rt_spitzer_series.log`).
* E[W_n] = Σ_{j≤n} E[S_j^+]/j was verified exactly against the Lindley values (8 cases).
* A float Spitzer series reproduces E[W], E[W²] and E[W³] of the (c)-upper certificate to 9–10 digits.

**Project numbers reproduced.**
* The manuscript's k = 1 claim (a three-point law beats F_0 given G_0: 0.332019 against 0.325694) is certified.
  For k = 2, 3 that law does not beat F_0, as the manuscript says (`rt_k1_reproduction_check.log`).
* Re-running the current `cw_stationarity.py` reproduces the committed sweep counts exactly: 90/2,088 and
  394/2,226 non-stationary.

## 3. Method review (numbered findings)

### F1 — MAJOR: the k = 3 claims exceed the saved evidence

**Where.** Manuscript §2 item 2 ("For k = 2 and k = 3 each of the six inequalities fails in steady state (Table 2)");
`MASTER_STATUS.md` and the project README ("also for k = 3").

**What the saved evidence supports.**
* Table 2 contains only k = 2 rows.
* **(a)-lower, k = 3:** the project has *no* evidence at any n. The random search found no float violation
  (`cw_breakdown_output.txt` has no ('line1','lower',3) entry). The first-order sweep at (F_u, G_0) found no
  F-direction k = 3 ascent, and the steady-state `lower` search logged no dir=F k = 3 certificate.
* **(b)-upper, k = 3:** no finite-n certificate. The G-direction k = 3 sweep at (F_0, G_u) gives nothing for n ≤ 4.
* **(a)-upper with G = G_u, (b)-upper and (c)-upper, k = 3, n = ∞:** these exist only as `CERTIFIED` log lines in
  `cw_steady_upper.txt`. The runs were stopped before `json.dump`, so the laws were never saved and never passed
  through the GP verifier.
* **(a)-upper with G = G_0, and (b)-lower and (c)-lower, k = 3, n = ∞:** saved and GP-checked.

**What the red team found** (all exact or certified).

*(a)-lower, k = 3, n = 2.*
* Parameters: c_a² = 1, M_a = 9/4, ρ = 9/10.
* F = {1/10: 25/129, 1/4: 5/12, 9/4: 67/172}; G = {1/4: 1379/1613, 16/5: 13/1613, 19/4: 117/1613, 49/10: 104/1613}.
* E[W_2(F,G)³] = 14430705220387847/615765872768000 (23.43537675) < E[W_2(F_u,G)³] = 204995504656577/8747147378000
  (23.43569804), with F_u = {1/5: 25/41, 9/4: 16/41}.
* Checked with all three exact methods (`rt_alower_k3_n2_verify.log`).

*(a)-lower, k = 3, n = 4.*
* Parameters: c_a² = 1/4, M_a = 3/2, ρ = 9/10.
* F = {1/4: 1/25, 1/2: 2/5, 3/4: 1/15, 3/2: 37/75}; G = {3/4: 43/46, 11/4: 21/460, 15/4: 9/460}.
* E[W_4(F,G)³] = 21793123476767047/5037138000000000 (4.3264893) < E[W_4(F_u,G)³] = 2479624111683/573114368000
  (4.3265782), checked by three methods (`rt_alower_k3_n2_verify.log`).
* For this pair the inequality holds at n = 2 and 3 and fails at n = 4.
* In all, 21 exact hits at n = 2, 3, 4, 6 (`rt_alower_k3_search.log`, seeds 1–6).

*(a)-lower, k = 3, n = ∞.*
* Parameters: c_a² = 1/2, M_a = 7/4, ρ = 3/4.
* F = {0: 3/70, 1/3: 9/34, 5/12: 9/40, 7/4: 445/952}; G = {5/12: 27/31, 3: 4/31}.
* Root-free: E[W³] ∈ [99.705351738, 99.705408955] < [99.766160523, 99.766217190] for F_u.
* Wiener–Hopf agrees. `rt_alower_k3_steady.log` has 28 certified hits in 30 seeds.

*(b)-upper, k = 3, n = 2.*
* Parameters: c_a² = 1, M_a = 5/2, ρ = 3/4, c_s² = 2, M_s = 5; F = F_u = {1/3: 9/13, 5/2: 4/13}.
* G = {1/4: 12/35, 11/24: 216/395, 15/4: 61/553} gives 913501499213/124036130400 (7.36480) >
  E[W_2(F,G_u)³] = 9659489/1314144 (7.35040).
* 115 exact hits at n = 2, 3, 4 (`rt_bupper_k3_search.log`).
* The project missed these because it varied G only at the partner F_0.

*The three log-only steady-state k = 3 claims.* Regenerated with the project's deterministic procedure and certified
root-free (`rt_k3_regen.log`):
* upper-F: 58.95394 > 58.94541;
* upper-G: 58.94915 > 58.94541;
* lower-G: 5.02179 < 5.14408.

**Fix.**
1. Add these certificates, or regenerate equivalent ones, to the certificate set with saved laws.
2. Run them through the (strengthened, see F3) verifier.
3. Either add k = 3 rows to Table 2 or restrict the k = 3 sentence to what is certified.
4. Record which certificates the red team found (`CONTRIBUTION_LOG.md`).

### F2 — MAJOR (framing, significance, novelty): the steady-state failures are mean-driven, and they imply new k = 1 counterexamples

**Argument** (`PROOF_DRAFT`, red team; to be checked by an expert).

*Step 1: cumulants as series.* Spitzer's identity for W = sup_n S_n with bounded increments and negative drift gives
log E e^{θW} = Σ_{n≥1} n^{−1} E[e^{θS_n^+} − 1]. Hence κ_j(W) = Σ_n E[(S_n^+)^j]/n.

*Step 2: 3-convexity.* For j ≥ 2, h(x) = (x^+)^j is 3-convex (h'' is nondecreasing). Hence:
* u ↦ E h(Y − u) is 3-concave;
* v ↦ E h(Y + v) is 3-convex.

*Step 3: extremal laws.* On [0, M] with fixed mean and variance, the 3-convex order has minimum F_0 (atom at 0) and
maximum F_u (atom at M). This is the classical s-convex extremal result, Karlin–Studden and Denuit–Lefèvre–Shaked
(1998), `UNVERIFIED_FROM_MEMORY`. A quick check with u³: 4 for F_0 against 5.5 for F_u when c² = 1, M = 3.

*Step 4: coordinate replacement.* Replacing one i.i.d. coordinate at a time shows that every E[(S_n^+)^j] is maximal
at F_0 or G_u and minimal at F_u or G_0.

*Conclusion.*
* **All six inequalities of (1) hold in steady state for the cumulants κ_j, j ≥ 2.** This is probably the content of
  the authors' unread 2022 cumulants working paper (ref. [3] of the correction).
* E[W²] = κ_2 + κ_1². So a steady-state k = 2 violation forces a violation of the **mean** ordering in the same
  direction.
* The same holds for k = 3, since E[W³] = κ_3 + 3κ_1κ_2 + κ_1³.

**Check on every certificate** (`rt_cumulant_check.log`). With rigorous enclosures of E[W], E[W²] and E[W³]:
* κ_2 and κ_3 are in the conjectured order;
* the mean is violated in the same direction.

No certificate contradicts the argument (counts in §3.1 below).

**Consequence the project does not claim.** Certified by the project's Wiener–Hopf/Arb code *and* by my root-free
method (`rt_cupper_mean_quick.log`), with a float Spitzer-series cross-check:

*(c)-upper, k = 1, n = ∞, first example.*
* Parameters: c_a² = 1/4, M_a = 9/4, ρ = 3/4, c_s² = 4, M_s = 6.
* F = {0: 119/600, 21/20: 1/33, 5/4: 19/25, 8/5: 1/88}; G = G_u = {3/20: 25/29, 9/2: 4/29}.
* E[W] ∈ [4.600896103125, 4.600896103129] > E[W(F_0,G_u)] ∈ [4.600362207522, 4.600362207526].

*(c)-upper, k = 1, n = ∞, second example.*
* Parameters: c_a² = 1/2, M_a = 5/2, ρ = 3/4, c_s² = 1, M_s = 3.
* F = F_0; G = {1/4: 3/160, 3/8: 19/25, 1/2: 3/140, 9/4: 1119/5600}.
* E[W] = 1.7495662223 > E[W(F_0,G_u)] = 1.7487491971.

*The headline n = 2 laws at n = ∞.* The laws of the manuscript's first Table 1 row, (c_a², M_a, ρ, c_s², M_s) =
(1, 3, 1/2, 2, 4), F = {0: 32/65, 5/3: 1/5, 13/6: 4/13}, G = G_u, lose their k = 2 violation at n = ∞. They
nevertheless give E[W] = 0.91869719027 > E[W(F_0,G_u)] = 0.91757554385, again a steady-state (c)-upper failure
for the mean.

*(c)-lower for the mean.* The (c)-lower steady-state certificates also violate it:
* the LG n = 2 laws: E[W(F_u,G)] = 5.8255666025 < E[W(F_u,G_0)] = 6.0442727158 (−3.6 %);
* LG n = 3: 1.62850 < 1.79768 (−9.4 %);
* lower-F: 2.2723220372 < 2.2728606581.

All of these are certified root-free (`rt_cumulant_check.log`) and by Wiener–Hopf/Arb (`rt_c_mean_wh_crosscheck.log`).

**What the authors said.**
* Chen & Whitt (2022, §1): for k = 1, counterexamples were known "to cases (a) and (b) … for n ≤ ∞ and for case (c)
  … for n < ∞".
* Their §5 reports numerical evidence that (F_0, G_u) is stationary for the steady-state mean (M = 10, ρ = 0.1).
* The supplement (29 Nov 2021, §5.2) states "the accumulated evidence indicates that G_u is optimal given F_0 for the
  steady-state mean".

The upper-G example (F = F_0, ρ = 3/4, c_s² = 1, ρM_s = 9/4) refutes that belief for this bounded-support class. The
upper-F example and the headline n = 2 laws show that F_0 is not optimal given G_u for the steady-state mean.

**What this does not refute.** The long-standing *unbounded-support* conjecture (the supremum is approached by
(F_0, G_u) as M_s → ∞) is not refuted.

**Why it matters.**
1. It changes the story of the paper. The steady-state moment failures are not independent phenomena: they are mean
   failures that survive the opposite ordering of κ_2 (and κ_3). The finite-n failures are *not* explained this way,
   because there is no Spitzer-type cumulant formula for W_n.
2. The steady-state failure of case (c) for the mean may be the most significant result in the project. It is also
   the one most exposed to prior art (the 2021b three-/two-point working paper, the cumulants working paper, the
   dissertation).

**Fix.**
1. Add the cumulant argument (or cite it once the working paper is found).
2. State the k = 1 consequence carefully (bounded support only).
3. Re-audit novelty for it.
4. Have an expert check the argument.

### F3 — MAJOR: the independent verifier checks arithmetic, not the claim

The gpdata records carry no parameters (c_a², M_a, ρ, c_s², M_s). `verify_cw.gp` checks positivity,
normalisation, equal first two moments of violating and comparison laws, mean 1, and the strict inequality.

Mutation tests (`rt_verifier_mutations.log`), run on scratch copies:

| mutant | must be rejected | verifier |
|---|---|---|
| M0 control | no | accepted ✔ |
| M1 probabilities not summing to 1 | yes | rejected ✔ |
| M2 violating and extremal laws swapped | yes | rejected ✔ |
| **M3 F_ext = F_u (same moments) instead of F_0** | yes | **ACCEPTED** (prints VERIFIED, rel +2.06e-1) |
| **M4 b-upper with G = G_u(M_s = 8), atom 16/3 > ρM_s = 25/6** | yes | **ACCEPTED** |
| M5, M5b service laws rescaled (ρ changed) | yes | rejected, but only because the inequality happened to fail ("no violation"); ρ is never checked |
| M6 sense flipped | yes | rejected ✔ |

The claim "17/17 finite and 129/132 steady certificates independently verified" is therefore arithmetic-only. My
semantic audit (§2.4) found no actual error, so the certificates are right, but the verifier would not have caught
one.

**Fix.**
1. Put the parameters and the name of the inequality in each record.
2. In GP, rebuild F_0, F_u, G_0 and G_u from the parameters and assert identity.
3. Check supports against M_a and ρM_s, the mean and scv against (1, c_a²) and (ρ, c_s²), and ρ < 1.
4. Derive the refuted inequality from the laws, not from the tag.

### F4 — MINOR: certificate counts are inflated by duplicates

* "124 certified cases" for (a)-upper with G = G_0 are **30 distinct counterexample pairs** (33 pair–k
  combinations). The other records re-certify the same laws under different (M_a, M_s), which F_0 and G_0 do not
  depend on (2–8 copies each).
* The GP "ALL 132 STEADY-STATE CERTIFICATES" are **39 unique**.
* README, manuscript and MASTER_STATUS quote 124, 129 and 132 inconsistently.

**Fix.** Report unique certificates, and list parameter multiplicity separately.

### F5 — MINOR: interrupted runs and unsaved laws

The `upper` and `lower` steady-state searches were stopped before writing JSON, so certified k = 3 claims had no
recorded laws (see F1). `rt_k3_regen.py` shows the regeneration is deterministic.

**Fix.** Write results incrementally (append per hit).

### F6 — MINOR: log provenance

The committed `cw_stationarity_*.txt` logs label hits "EXACT ASCENT"; the current code prints "EXACT VIOLATION".
A rerun of the current code reproduces the logs line by line apart from this label (90/2,088 and 394/2,226).

**Fix.** Regenerate the logs with the current code, or record the code version.

### F7 — MINOR: overstatements in the manuscript

| manuscript text | problem | fix |
|---|---|---|
| "reproduce the published numerical results of the 2022 paper exactly" (Abstract) | The published values are simulation-based 4-decimal numbers (0.3423/0.3242 against 38/111 and 12/37; 0.3816 against 0.3817). | "to the published precision" |
| "not stationary in a positive fraction of the parameter space" | It is a finite grid. | "in 90/2,088 and 394/2,226 grid configurations (n ≤ 4)" |
| Table 2 "± 4e−16" and "± 5e−9" | These are display rounding, not the Arb radii. | Say so, or give the certified intervals. |
| "No violation was ever found at n = 1" | It is fine as [OBSERVED]. | Also give the one-paragraph proof (F8). |

### F8 — MINOR: missing short proofs

**n = 1.** The positive control should be proved in the text:
* h(u) = E[((V − u)^+)^k] has h'' = k(k−1)E[((V−u)^+)^{k−2}] nonincreasing (3-concave), so F_0 maximises and F_u
  minimises;
* symmetrically, G_u maximises and G_0 minimises;
* for k = 2, h'' = 2P(V > u) is a step function, so the non-strict version of the argument is needed.

**Wiener–Hopf.** The derivation needs:
* a citation (Feller Vol. II §XII, or Asmussen, *Applied Probability and Queues*, Ch. VIII, `UNVERIFIED_FROM_MEMORY`);
* the remark that P(D = b) > 0 gives 1 − χ_+(s) degree exactly b;
* the remark that 1 − χ_−(s) ≠ 0 for |s| > 1.

### F9 — NOTE: the Wiener–Hopf formula as used (brief item i) is correct

**Root count.** The b roots of E[z^D] = 1 in |z| > 1 are exactly the zeros of the degree-b ladder polynomial.

**Periodic lattices.** Rescaling D by g = gcd(supp D) removes the g roots on |z| = 1. The code computes the gcd over
the support, including 0, which is correct.

**Moment formulas.** With K = log E s^M, K^{(m)}(1) = (m−1)!σ_m. This gives E M = σ_1, E M(M−1) = σ_2 + σ_1², and
E M(M−1)(M−2) = 2σ_3 + 3σ_1σ_2 + σ_1³. The conversion to raw moments is right.

**Rigour.** Root isolation is rigorous (Arb isolating balls; |z| certified > 1 or < 1). The comparisons are
"certainly true" Arb comparisons (python-flint semantics verified).

**Tests (`rt_wh_attack.log`).**
* ±1 walks (r = 1/5, 1/3, 2/5), periodic ±2 walks, a gcd-2 walk in 1/2-lattice units, a lazy walk with
  P(D = 0) > 0, and the {+1, −2} walk (golden ratio): all agree for k = 1, 2, 3.
* 120 random lattice cases: every Arb ball lies inside the root-free enclosure.

### F10 — NOTE: gradient and LP (brief item ii)

The gradient and the LP are correct (`rt_gradient_check.log`).

**What the LP can and cannot prove.** The LP is restricted to a lattice (step 1/q, q ≤ 48 or 240):
* a *non*-stationarity finding is a proof, because it is confirmed exactly;
* a "stationary" outcome proves nothing about the continuum.

The manuscript does not claim otherwise; keep it that way.

**Search design.** The sweeps vary only one law at the conjectured pairs (F_0, G_u) and (F_u, G_0). This is why they
missed the k = 3 (a)-lower and (b)-upper failures, which need a non-extremal partner law.

### F11 — NOTE: floating-point dependence (brief item v)

No claimed inequality depends on a float:
* finite-n values are exact rationals;
* steady-state orderings are Arb-certain comparisons;
* HiGHS only proposes supports;
* GP `polroots` (250 digits, margin 1e-30) is a non-rigorous cross-check, and is described as such.

The only float-dependent statements are search statistics and "no violation found" statements. These are [OBSERVED]
and are labelled as such.

### F12 — NOTE: references

The manuscript's reference list has correct bibliographic data (Crossref-checked: 97(1–2):101–124;
101(3–4):197–220; 102(3–4):553–556; 100(3–4):485–487).

It lacks:
* Wolff & Wang (2003);
* Chen & Whitt (2020a, 2021b working paper);
* the 2022 cumulants working paper;
* Bergman–Daley–Rolski–Stoyan (1979), on bounds for waiting-time cumulants;
* Rolski & Stoyan (1976);
* Rao & Feldman (2001), on variance bounds;
* the MAD paper (van Eekelen et al. 2022);
* Karlin & Studden (1966) and Denuit–Lefèvre–Shaked (1998);
* a random-walk or Wiener–Hopf source.

See the addendum.

### 3.1 Cumulant-check tally (`rt_cumulant_check.log`)

The 45 records examined are:
* the unique steady-state certificates;
* the finite-n certificates, evaluated at n = ∞;
* three red-team k = 3 certificates.

Two heavy records (N > 9000) were skipped. They are of the same type as the others, and their own-k orderings are
certified in `rt_crosscheck_certs.log`.

| check | count |
|---|---|
| κ_2 in the conjectured order | **45/45** |
| κ_3 in the conjectured order | **45/45** |
| certified moment violation (k = 2 or 3) at n = ∞ **without** a same-direction mean violation | **0** |
| mean violated in the same direction | 42/45 (the other 3 are finite-n records with no steady-state moment violation either) |

Steady-state (c)-upper failures for the mean were certified for five distinct (F, G) pairs in four parameter
settings (the log lists six entries; two coincide).
(c)-lower failures for the mean were certified for the LG and lower-F pairs.

The float Spitzer series (`rt_spitzer_series.log`) reproduces κ_1, κ_2 and κ_3 of these pairs to 8–10 digits.

## 4. Convention and hypothesis risks (brief items iii and iv)

**Conventions, confirmed from the sources read.**
* The 2022 paper, §2: W_n(F,G) is the waiting time of customer n starting empty; W_0 = 0;
  W_n = [W_{n−1} + V_{n−1} − U_{n−1}]^+, n ≥ 1; P(μ, c², M) is the set of laws on [0, M] with mean μ and scv c².
* The supplement, §4 and §5: service support [0, ρM_s] (e.g. "c_a² = c_s² = 0.5, M_a = 10, ρM_s = 10"). This
  matches the project.
* The project's reproduction pins the index n: the LP support at n = 4 matches the paper, and n = 3, 5 do not.

**Unread hypotheses of Theorems 1 and 3 (2021a).** The abstract speaks of "sufficient conditions for classical
two-point distributions to yield the extreme values". The 2022 restatement quotes (1) for all 1 ≤ n ≤ ∞ and k ≥ 2,
"for interarrival-time and service-time distributions with bounded support", with no further conditions. The
following residual readings were attacked.

* **A common support bound** (`rt_common_M.log`, `rt_common_M_verify.log`: exact, three methods).
  * Reading R1 (M_a = M_s = M, G on [0, ρM]) and reading R2 (M_a = ρM_s, both laws on [0, M]) both admit
    counterexamples to **all six** inequalities at n ≤ 4, k = 2.
  * The R2 (a)-lower example also satisfies R1: G_0 does not depend on M_s. It is c_a² = 1/4, M = 2, ρ = 9/10,
    c_s² = 1/2, n = 4, F = {3/5: 3/28, 3/4: 16/25, 6/5: 1/16, 2: 533/2800}, G = G_0.
  * Among the project's own certificates, (a)-upper and (b)-lower do not depend on the support convention: F_0 and
    G_0 do not involve M.
  * UF n = 3, 4 (M_a = M_s = 4) and the n = ∞ (a)-upper G_0 example (M_a = M_s = 9/4) already satisfy R1.
* **Densities.** Display (1) compares against the atomic laws F_0, F_u, G_0 and G_u, so a density requirement can
  apply only to the "for all" law. For finite n, E[W_n^k] is continuous under weak convergence on bounded supports.
  For n = ∞ with ρ < 1 it is continuous as well (uniform exponential tails). Hence any strict discrete counterexample
  can be smoothed, with the two moments restored by an affine correction, keeping strictness.
  **Fix:** state this as a lemma, or give one explicit smoothed certificate (ATTACK_PLAN strategy E).
* **Parameter ranges.** The certificates span c² ∈ [1/4, 4], ρ ∈ [1/2, 11/12], and M from tight (M = 1 + c² + 1/4)
  to 9. All satisfy c² ≤ M − 1 and ρ < 1.
* **Class membership (item iv).** Verified exactly for every law in every certificate, and for every duplicate's
  parameters.

## 5. Verifier attacks (brief item vi)

* `verify/verify_cw.gp`, run on copies of the certificates, gives output identical to
  `verify_cw_gp_output.txt` (42 s).
* `export_gp.py`, rerun in scratch against the JSON certificates, reproduces both `.gpdata` files byte for byte.
* Mutation tests: see F3 (two gaps).
* `cw_steady_exact.py`:
  * its built-in tests are weak (only the ±1 walk is asserted; T2 just prints);
  * it passed my 33 closed-form and 120 random tests;
  * **fix:** add the periodic and {+1, −2} cases, and assert them.
* The sweeps are reproducible (F6).

## 6. Residual risks

1. **Prior art** (addendum):
   * the 2022 cumulants working paper (not located);
   * the 2021b three-/two-point working paper;
   * Yan Chen's dissertation (Anubis-protected);
   * van Eekelen's 2023 thesis (Cloudflare-protected).
   Any of these may contain moment counterexamples or the steady-state (c) mean failure (F2).
2. **The 2021a hypotheses are unread.** Readings R1 and R2 and densities are covered (§4). An exotic hypothesis (for
   example specific (c², ρ) ranges) cannot be excluded without the text.
3. **F2 rests on my proof draft of the cumulant ordering.** The certified *numerical* facts (both the moment and the
   mean orderings) do not depend on it.
4. The counterexamples are small (relative gaps 1e-6 to 4e-2). They are exact or certified, but a referee may ask for
   larger margins or a parametric family (ATTACK_PLAN strategy D).

## 7. What a human expert must check

1. Read Theorems 1 and 3 (and 2) of Chen & Whitt 2021a with their exact hypotheses. Compare them with §4.
2. Obtain and read:
   * the 2022 working paper "Extremal higher cumulants for GI/GI/1 queues given two moments" (ref. [3] of the
     correction);
   * the 2021b working paper "three-point and two-point distributions";
   * Yan Chen's dissertation (DOI 10.7916/jev0-cy73).
   In particular, check whether any of them already contains (i) counterexamples for moments k ≥ 2, (ii) the Spitzer
   cumulant ordering, or (iii) a steady-state case-(c) counterexample for the mean.
3. Check the cumulant argument of F2 (Spitzer identity; 3-convex extremals on [0, M]). Assess whether the
   steady-state bounded-support (c) mean counterexamples matter for the main conjecture.
4. Recompute one finite example by hand or in an independent CAS (the n = 2 (b)-lower example is 4×4 atoms). Recompute
   one steady-state example with an independent solver.
5. Decide authorship and credit for red-team-found certificates (F1), and whether to contact the authors (not done;
   requires human authorisation).
