# Referee report: Theorem A write-up (PS-L025), 2026-10-03

Referee: hostile-referee agent (AI, same model family as the authors, so this review is correlated evidence, brief §9.4).
Objects reviewed:
- `manuscript/THEOREM_A_WRITEUP.md` (477 lines), read line by line.
- `verification/theorem_a_certificates.py` (609 lines), read in full and re-run.
- ADLM arXiv:2604.17127v1. I downloaded the pdf again today; its sha256 `cff74e21...c147924` matches `literature/SOURCES.md`. I re-read Sec. 1.2 (model, equations, reset function), Thm 1.1 and the fixed-point formula, Thm 1.3, and Sec. 3.1 to 3.3 with pdftotext.

**Verdict: MINOR_FIXES.** I found no fatal or major mathematical gap. Every lemma is proved, every zero set with |Z| ≤ 2 (11 sets) is covered, and the boundary cases s = 0 / x_4 = 1 and simultaneous catch-ups are handled by the closed form together with Lemmas 1 to 3. Finite-time landing is genuinely justified: glue is monotone, then Lemma E_4 plus "a bounded orbit of an expanding affine map is its fixed point". The existence proofs are valid through the converse Lemma 3. The fixes below are about rigor of the foundation (issue 1), attribution and fidelity wording (issues 2 to 4, 10), small inaccuracies (5, 6), and overstated descriptions of the script (7, 8).

## What I re-checked myself

- **Script run.** `taskset -c 0 python3 verification/theorem_a_certificates.py` exited 0 and printed `Failures: 0`, `PASS`. Its stdout is byte-identical to `verification/logs/theorem_a_certificates_20261003.log`. Every count quoted in the write-up matches the log: 3000 C0 resets, 11 step maps, 11 return maps, 28 orbit gaps, 44 positivity certificates, 960 exceptional orbits, 4805 regime points, 4962 Lemma 1/2 steps, 1 EXC out of 960 random starts, and 5 negative controls.
- **By hand:** the face table in Sec. 4 (all 11 rows, from the leader formula); the companion polynomial and its factorisation for Z = ∅; the four 3×3 step determinants (1, r_2, r_1, r_1) for the one-zero class; the adjacent and opposite 2×2 steps and their determinants; the Lemma E_4 proofs (all four classes); Lemmas 1, 2 and 3 with their index bookkeeping (d'_{k+1} = z_{k+1} − z_k, z_n = 1); Corollary 5; the main proof; the O_adj and O_opp closed forms and their x-coordinates; and all numbers in Sec. 9 (T = 13, D = 48, Δ = 36, a = 4/7, b' = 6/7, b = 3/4).
- **Own sympy script**, not the author's (scratchpad `ref_check.py`). I rebuilt the one-zero return map from the step list in Sec. 4 item 2. It gives det = r_1^2 r_2, trace = 1 + 2r_1r_3 + r_2^2 − r_2r_3^2, and charpoly (λ−1)(λ² − Tλ + D). The trace expansion in Sec. 4 is an identity. I retyped the Sec. 7(4) closed forms: the {4}-phase vector is fixed by Q and sums to 1, and the {2} and {3} phases equal the table entries exactly.
- **Own exact true-map runs** (Fractions) at near-tie speeds r = (1.003, 1.002, 1.001), (1+3e-6, 1+2e-6, 1+1e-6), (3, 2, 1+1e-9), (1000, 2, 1.001) and (100, 99, 98). O_1, O_adj and O_opp close under the true map with the stated zero-set sequences in every case.

## Numbered issues

**1. (minor, substantive; must fix) Prop. 2.1 relies on a well-posedness claim that [S1] does not supply.** The write-up says uniqueness of the blocking motion "is taken from the model definition [S1, Sec. 1.2.2]". [S1] Sec. 1.2.2 says the opposite of a well-posedness result: "The content of this subsection is for completeness only, and not used elsewhere in the paper". It gives the ODE and proves no existence or uniqueness. The proof also blurs "the motion y_i" with "the candidate w_i" in its first bullet. It argues about y_i's derivative where h = 0 before y_i = w_i is established. The fix is short and removes the dependence entirely. Downward induction, assuming y_{i+1} = w_{i+1}, and taking any absolutely continuous motion that obeys (i) y_i ≤ y_{i+1}, (ii) y_i' ≤ v_i a.e., (iii) y_i' = v_i whenever y_i < y_{i+1}:
- (i) and (ii) give y_i ≤ x_i + v_i t and y_i ≤ y_{i+1}, so y_i ≤ w_i.
- Let φ := w_i − y_i ≥ 0. Then w_i' ≤ v_i a.e., because w_i is the line on [0, τ] and equals y_{i+1}, of slope ≤ v_i, on [τ, T]; this is the concavity argument already in the proof. So φ' ≤ 0 a.e. on the open set {y_i < y_{i+1}}. On its complement, φ ≤ y_{i+1} − y_i = 0, so φ = 0.
- On each component (α, β) of the open set, φ(α) = 0 and φ is nonincreasing, so φ ≡ 0. Hence y_i = w_i.

The existing concavity argument then serves only to show that w itself obeys the rules, which is existence. With this fix, Prop. 2.1 holds for every absolutely continuous motion consistent with ADLM's rules, for any positive speeds, and no ODE theory is needed.

**2. (minor) The s = 0 convention can now be cited directly instead of via F01's n = 3 record.** ADLM Sec. 1.2.2 defines the inter-reset time as "the smallest t such that x_n(t) = 1", so x_n = 1 gives t = 0 and an immediate reset. ADLM's Thm 1.3(ii) cycle (0,1,1) → (0,0,1) → (0,0,0) uses exactly this convention. I read both today. Replace the second-hand attribution in Sec. 2 with these citations.

**3. (minor) Model paraphrase: make the 1.2.1 vs 1.2.2 discrepancy explicit and show it is harmless.** ADLM Sec. 1.2.1 says that a worker who has caught up "his velocity is equal to the velocity of worker i + 1". Sec. 1.2.2 uses min(v_i, ẋ_{i+1}) and remarks that a min attained by the first term holds only instantaneously. The write-up silently adopts 1.2.2. Add one sentence: for v_1 > … > v_n, every worker's actual velocity is ≤ its own speed < its predecessor's speed, so the two readings coincide. The fidelity of Theorem A therefore does not depend on which reading is intended.

**4. (minor, fidelity and scope) The tie remark in Sec. 10 is misleading, and the natural ADLM-type hypothesis is nearly within reach.** Sec. 10 says "ADLM's n = 3 theorem allows v_3 = v_2; the n = 4 analogue with ties must include neutral families." The exact analogue of ADLM's hypothesis v_3 ≤ v_2 < v_1 is v_4 ≤ v_3 ≤ v_2 < v_1. My sketch, UNVERIFIED (not written as a proof and not certified), suggests that within this class only v_2 = v_3 = v_4 is neutral:
- Lemmas 1 to 3 need only r nonincreasing.
- Lemma E_4 survives r_3 = 1 or r_2 = r_3 as long as r_2 > 1. The equality step in the empty case still forces μ > 0 because the μ² and μ³ terms are nonzero. χ_1(1) ≥ r_2(r_1 − r_3)² > 0. The opposite multiplier −r_2 is neutral exactly when r_2 = 1, which is F05's case.
- For existence: at v_2 = v_3 > v_4, all four orbits persist (all decompositions stay positive). At v_3 = v_4 (r_3 = 1), a = 0 and O_adj collapses onto the standard cycle, so only three exceptional orbits remain.

Exact runs (scratchpad `tie23.py`, `tie34.py`; OBSERVED only) agree: at v = (3,2,2,1) and (5,3/2,3/2,1), O_1 and O_adj close with the right zero sets. At (3,3/2,1,1), the closed-form adjacent orbit is the standard cycle. At (3,2,1,1), (5,3,1,1) and (7/2,3/2,1,1), 899 of 900 random starts reach the standard cycle and one (with denominator 7) sits on x*. Recommendation:
- Either prove "Theorem A′" for v_1 > v_2 ≥ v_3 ≥ v_4 with v_2 > v_4, with orbit counts 4/4/3 according to the ties, which would make the result the full analogue of ADLM Thm 1.3;
- or at least replace the quoted sentence with an accurate one: neutral families arise when v_2 = v_4, and the other tie cases are unexamined.

**5. (minor) "Where strictness is used" (end of Sec. 5) is inaccurate.**
- The empty case does not need r_3 > 1 in the equality step. Equal arguments of 1, (r_2−r_3)μ² and (r_1−r_2)μ³ already force μ > 0.
- The one-zero case uses r_1 > r_3 (for χ_1(1) > 0 via r_2(r_1−r_3)²) and D > 1. It does not use r_2 > 1 essentially. The decomposition in Sec. 5 uses (r_2 − 1)(…) ≥ 0, but positivity survives r_2 = 1.

Restate this paragraph after deciding on issue 4.

**6. (minor) Theorem B paragraph (Sec. 10) overstates.**
- "Lemmas 1–3, Lemma 4, Corollary 5 … hold for every n": Corollary 5 invokes Lemma E. For n ≥ 5 it is conditional on Lemma E_n and should be listed with the conditional part.
- "(and n = 3, re-deriving ADLM)": no n = 3 argument appears in this note. Either add the two-line n = 3 computation (classes ∅ and one-zero with period 3, matching ADLM's θ-cycle) or delete the parenthesis.

**7. (minor) C1's independence is overstated.** The write-up says C1 "does not use the leader formula as its input" and derives the step maps "from the min-formula definition". This is literally true, but for i ∉ Z the script simply sets z_i := x_i + r_i s (`symbolic_step`, else-branch). That is the rigid-phase hypothesis itself, so C1 recomputes Lemma 2's conclusion by a second route under the same hypothesis. The "branch certificate" for i ∈ Z checks (x_i + r_i s) − (x_{i+1} + r_{i+1} s) = (r_i − r_{i+1}) s on F_Z, which is a tautology there because x_i = x_{i+1}. The matrices are not hard-coded, so the claim "derived, not hard-coded" is fair. The independent tests of the branch logic are C5(b), with 4805 regime points against the true min map (this tests Lemma 3), and C5(c), with 4962 steps (this tests Lemma 2). Say so in Sec. 3 and Sec. 11.

**8. (minor) "Including near ties" (Sec. 7, C5) is not supported by the sampler.** `rand_speeds` draws three distinct integers from range(den+1, top·den+2), with den up to 10^6. Typical relative spacings are therefore O(1), and the smallest grid (den = 3, top = 2) has spacing 1/3. Near-tie stress was done in C8, not in C5. Either drop the phrase, or add a near-tie sampler (for example r_j = 1 + k_j·10^{-6}). My own spot checks at 10^{-6} and 10^{-9} spacings pass, so the claim is harmless but inaccurate as written.

**9. (minor, presentation)**
- Δ denotes both the state simplex and 1 + D − T.
- F denotes both the reset map and the faces F_Z.
- Lemma 4's "Φ(u) = u_0 + A(u − u_0) + b" is needlessly baroque; Φ(u) = Au + c suffices.
- In Sec. 4, say that "cyclic rotations … same characteristic polynomial" is the fact that AB and BA have equal characteristic polynomials for square A and B.
- Sec. 1 "g ≤ 3": fine.
- Sec. 8: state explicitly that t_0 can be taken as the first time g stabilises, and that the basin of x* is {x*}. The latter is a nice corollary of Lemma 1 plus Cor. 5, and the theorem asserts it only implicitly.

**10. (minor) Upgrade two "not re-read" tags (verified by this referee today).**
- (a) ADLM p. 3 gives the constant-speed fixed point (v_1, v_1+v_2, …, v_1+…+v_{n−1})/Σv_i. Dividing by v_4, this is x* in Sec. 1 and Sec. 7(1).
- (b) The Sec. 3.3 quote in `STATUS.md` and `SOURCES.md` is verbatim, including "walk-balks" and "seem".

Mark both as re-read by the referee rather than as from C8.

No issue was found in Lemma 1, Lemma 2, Lemma 3, the face table, the characteristic polynomials, Lemma E_4 (both the triangle-inequality and the sign-at-±1 arguments are correct and complete, including double and complex roots), Lemma 4, Corollary 5 (minimal period p follows from the distinct zero sets), the existence proofs (Lemma 3 applied phase by phase needs positivity off rot(Z) at every phase, and the closed forms supply it), or the main proof. Simultaneous events (several catch-ups at the reset instant, or a catch-up exactly at T) are absorbed by the closed form: they create new zero gaps and so fall under "g increases" (Lemma 1), not under Lemma 2.

## Statement fidelity

ADLM Sec. 3.3 (p. 9, verbatim): "Describing the asymptotic behavior of bucket brigades for four workers and more (still assuming constant velocities and instantaneous walk-balks) seem to be a challenging open problem." The question covers every n ≥ 4 and every speed vector. Its model of reference is Sec. 1.2 with constant speeds, and its template for an answer is Thm 1.3:
- an exhaustive list of asymptotic behaviours, each realised by some initial position;
- "reaches after finitely many resets" for the cycles;
- "no other asymptotic behavior".

Theorem A gives exactly a Thm 1.3-type answer, list plus existence plus finite-time exact landing plus nothing else, for n = 4 and strictly decreasing speeds v_1 > v_2 > v_3 > v_4. Its model matches ADLM Sec. 1.2.2: the min rule, and the inter-reset time defined as the smallest t with x_n(t) = 1. For decreasing speeds this also agrees with the 1.2.1 wording (issue 3). Theorem A therefore answers the strictly-fastest-to-slowest, n = 4 slice of the question. It does not resolve the open problem as posed, and the manuscript and any abstract should say "resolves the strictly fastest-to-slowest four-worker case of the question in [S1, §3.3]".

What it leaves open:
1. **Ties within the fastest-to-slowest class.** ADLM's n = 3 theorem allows v_3 = v_2. The n = 4 analogue v_4 ≤ v_3 ≤ v_2 < v_1 is not covered. It genuinely changes at v_2 = v_3 = v_4 (F05 neutral family), and per issue 4 it is probably cheap to settle elsewhere.
2. **The other 23 orderings of four speeds.** In these, n = 3 already shows invariant open sets and cycles of length 63,667 (ADLM Sec. 3.1), so no analogous list is expected.
3. **Every n ≥ 5.** Theorem B is conditional on Lemma E_n, and existence of exceptional orbits is unaddressed.
4. **Quantitative statements.** These include the measure of the exceptional basins (not proved to be null) and landing-time bounds. ADLM's Thm 1.3 does not give these either, so their absence does not affect fidelity to the template.

Variable speeds are excluded by §3.3 itself. Novelty: the forward-citation records report no follow-up to ADLM. I did not re-check them.

## Recommendation

Level 6 is appropriate once issues 1, 4 (at least the wording), 6 and 7 are fixed. The others are editorial. Human expert reading remains required before any external use.
