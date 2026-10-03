# Asymptotic behaviour of four-worker bucket brigades with decreasing speeds

**Status of this text.** Draft manuscript, 2026-10-03 (run `claude/jolly-faraday-ajtslt`). It is a **proposed new result
pending independent expert review and bibliographic confirmation**. It is not peer reviewed, not published, and no
priority is claimed. Every step was produced and checked by AI agents of one model family; no human has yet checked the
mathematics (see "AI-use disclosure"). Author line: **to be decided by the responsible human (Jared Vogler)**; AI systems
are not listed as authors.

**Verified artifact.** The full proof is `manuscript/THEOREM_A_WRITEUP.md` (henceforth *the write-up*, cited as W§k), as
frozen in commit `fb14b7b05a5f66ac6c2f740d78891a5040545412`, SHA-256
`416c65a323f6c776d246649257361b496e59ea70988510304c49be451478ebda` (listed in `verification/manifest.sha256`). This
manuscript re-presents that proof in journal form; where it abbreviates, the write-up section is named and is
authoritative. If the two disagree, the write-up is the verified text. **Known deliberate deviations** (wording only,
from the dispositions of the F07 referee's minor issues m1–m2, `red_team/REFEREE_F07_2026-10-03.md`): (i) §6 item 3
locates slow landing near v_2 = v_4 or v_1 = v_4, where W§8A says "near ties" (the referee's runs show tie vectors with
r_2 ≥ 1.05 and r_1 ≥ 1.1 resolve quickly); (ii) the hypothesis r_1 ≥ r_2 ≥ r_3 ≥ 1 is stated for Lemmas 2 and 3, which
the write-up states only in W§8A step 2. Neither changes a statement or a proof step.

**Claim tags.** **[PROVED]**: proved by hand (pencil-and-paper checkable). **[COMPUTER-VERIFIED (exact)]**: checked by
exact symbolic or rational computation in `verification/theorem_a_certificates.py`, stage label given (C0–C7, C4T, C5N,
C5T), and re-run by the CI gate. **[OBSERVED]**: finite experimental evidence; no proof step depends on it.

---

## Abstract

We study the no-station bucket brigade of Bartholdi and Eisenstein in the form used by Alghouass, Driouch, Lagmah and
Meunier (2026): n workers on the unit interval with constant speeds, blocking (no overtaking) and instantaneous
walk-back. That paper classifies the asymptotic behaviour for three workers ordered from fastest to slowest and calls
the case of four or more workers "a challenging open problem". We treat four workers ordered from fastest to slowest.
For v_1 > v_2 > v_3 > v_4 > 0 we prove that every orbit of the reset map, after finitely many resets, lies exactly on
one of five periodic orbits: the standard 4-cycle in which the three faster workers are blocked behind the slowest, the
balanced fixed point (reached only from itself), a 4-cycle with one zero gap, a 4-cycle with two adjacent zero gaps,
and a 2-cycle with two opposite zero gaps. All five exist for every such speed vector, and there is no other asymptotic
behaviour. The same holds for v_1 > v_2 ≥ v_3 ≥ v_4 with v_2 > v_4, with the adjacent 4-cycle absent when v_3 = v_4;
when v_2 = v_3 = v_4 the statement fails, because a continuum of neutral periodic orbits appears. The proof combines a
monotone "glue count" (zero gaps are never lost), the observation that on a set of constant glue the map is a fixed
cyclic product of linear face maps, and an expansion lemma for the four resulting return maps, which forces exact
landing. All algebraic identities are short and are also certified by exact symbolic computation. The result is a
partial answer to the open question: it covers four workers, one ordering class, and makes no measure or rate
statements.

**Keywords.** bucket brigade; self-balancing production line; piecewise-affine map; periodic orbits; work sharing.
**MSC 2020 (suggested, to be confirmed by the author).** 37E99 (low-dimensional dynamical systems), 37N40 (dynamical
systems in optimization and economics), 90B30 (production models).

## 1. Introduction

### 1.1 Model

Bucket brigades are a work-sharing protocol for assembly lines and order picking [S3, S2]. We use the no-station model
of [S1, Sec. 1.2]. Workers 1, …, n move on the line [0, 1] in this order and never pass each other; worker i has
constant speed v_i > 0. A worker strictly behind its successor walks at its own speed; a worker who has caught up walks
at min(own speed, successor's current speed) (blocking). When worker n reaches 1 an item is completed and, instantly,
worker n takes over worker n−1's item at its position, worker n−1 takes over worker n−2's item, and so on, while worker 1
returns to 0 and starts a new item (the reset). The state just after a reset is x = (x_1, …, x_n) with
x_1 = 0 ≤ x_2 ≤ … ≤ x_n ≤ 1, and the reset map F sends it to the state just after the next reset. If x_n = 1 the reset is
immediate, following [S1, Sec. 1.2.2] ("the smallest t such that x_n(t) = 1").

[S1] describes the blocking rule in two slightly different wordings (Sec. 1.2.1: a caught-up worker moves at "the
velocity of worker i + 1"; Sec. 1.2.2: ẋ_i = min(v_i, ẋ_{i+1})). For non-increasing speeds they define the same motion
(W§1) **[PROVED]**, so nothing below depends on which is intended.

### 1.2 The question

Alghouass, Driouch, Lagmah and Meunier [S1, Thm 1.3] prove for three workers with v_3 ≤ v_2 < v_1 that the system
either stays at the fixed point, or reaches after finitely many resets the 3-cycle (0,1,1), (0,0,1), (0,0,0), or a
second explicit 3-cycle, and that "There is no other asymptotic behavior". They then write [S1, Sec. 3.3, p. 9]
(verbatim, including the original spelling):

> "Describing the asymptotic behavior of bucket brigades for four workers and more (still assuming constant velocities
> and instantaneous walk-balks) seem to be a challenging open problem."

### 1.3 Contribution, with its exact scope

We give a [S1, Thm 1.3]-type answer for **four workers**, **constant speeds**, **instantaneous walk-back**, ordered
**from fastest to slowest**:

* **Theorem A:** v_1 > v_2 > v_3 > v_4 > 0;
* **Theorem A′:** v_1 > v_2 ≥ v_3 ≥ v_4 with v_2 > v_4 (the ties v_2 = v_3 > v_4 and v_2 > v_3 = v_4).

"[S1, Thm 1.3]-type" means: an exhaustive list of the eventual periodic orbits of the reset map, each realised for every
speed vector in the class, every orbit landing on one of them after finitely many resets, and no other asymptotic
behaviour. **Excluded:** the tie v_2 = v_3 = v_4 (where the analogous statement is false, Proposition S), the tie
v_1 = v_2 (also excluded by [S1, Thm 1.3]), the other 23 strict orderings of four speeds, and every n ≥ 5. **No measure
or rate statement** is made: we do not prove that the exceptional orbits attract only a null set of initial states, and
we give no bound on the landing time. This is therefore a **partial answer** to the question quoted above, not a
resolution of it.

One structural difference from n = 3 is worth stating: the exceptional set for n = 4 contains a 2-cycle, so the n = 3
pattern "periods 1 and n only" does not extrapolate.

## 2. Related work

* **Origin and convergence.** The foundational analysis of bucket brigades is Bartholdi and Eisenstein [S3], which
  shows that a line ordered from slowest to fastest self-balances (converges to a fixed point). Bartholdi, Bunimovich
  and Eisenstein [S2] analysed two and three workers over the whole speed space, found regions with convergence,
  2-cycles and cycles of many lengths, and remarked (Sec. 7) that for lines of more than three workers "examples to the
  contrary are easily found", i.e. that putting the fastest worker last no longer guarantees convergence (quoted from
  the authors' 1996 preprint of [S2]; the published scan was not text-checked).
* **Three workers, fastest to slowest.** [S1] proves uniqueness of the fixed point for every n (Thm 1.1) and the n = 3
  classification quoted above (Thm 1.3); it also exhibits an invariant set and reports, from experiments, a cycle of
  length 63,667 for another ordering (Sec. 3.1). The present paper is the n = 4 analogue of Thm 1.3. As far as we could
  determine, [S1] has no citing works yet (Semantic Scholar and OpenAlex, 2026-10-03).
* **Folklore for the typical outcome.** A 1998 teaching note by Bartholdi and Eisenstein [S11] states, without proof,
  that when workers are sequenced from faster to slower "Eventually the faster workers will be constantly blocked by the
  slowest worker"; a 1996 two-picker simulation report by the same authors [N4] observes the same tendency. This is
  case 1 of Theorem A (landing on the standard cycle), which is also the outcome of all but 1 of 960 random starts in
  certificate C5 [OBSERVED; no measure statement is proved]. [S11] gives no proof, no exceptional orbits and no
  finite-time statement, and [S1] shows that the literal n = 3 version admits exceptions.
* **The reset map in closed form.** For n = 3 the reset map is written out in [S1, Lemma 2.1]. Course notes by S.
  Childress [S12] describe the reset map informally as a "chain of minima" valid for n workers, and claim that for
  n ≥ 4 the dynamics can be chaotic (one numerical example with non-monotone speeds). Proposition 1 below adds a proof
  of existence and uniqueness of the blocked motion; the chain-of-minima form itself is not claimed as new.
* **Variants.** Two workers with stations and blocking are classified in [S4]; non-dominating speeds in [S5]; chaos
  with finite walk-back in [S6]; discrete stations and U-lines in [N11, S8]; a survey is [S9]; the doctoral thesis of
  Lim [N1] surveys the field to 2005. None of those we could read ([S4], [S6], [N1] in full or in part; [S5], [S8],
  [N11] by abstract or metadata) treats n ≥ 4 in a non-slowest-to-fastest order in the no-station model; the survey
  [S9] is paywalled and was **not read**.
* **Piecewise contractions.** Results for piecewise contractions (asymptotic periodicity for almost every parameter;
  see [N12], known to us only from search snippets) do not apply: the relevant return maps here are expanding, and the
  theorem holds for every parameter in the class.

Bibliographic caveat: this survey is based on a citation screen of 371 works citing [S2] or [S3] (Semantic Scholar),
zbMATH Open, Crossref, arXiv and author pages (`literature/NOVELTY_REAUDIT_2026-10-03.md`). MathSciNet, Google Scholar,
OpenAlex citing lists and several paywalled papers (Bratcu–Dolgui, Mînzu–Bratcu, Hirotani et al.) could not be checked
by us and remain to be checked.

## 3. Main results

Write r_j := v_j / v_4, s := 1 − x_4, and use gap coordinates d_k := x_{k+1} − x_k (k = 1..4, x_5 := 1). The state space
is the simplex Δ = {d ≥ 0, Σd_k = 1}, which is ADLM's state space in different coordinates. The zero set is
Z(x) = {k : d_k = 0}, the glue count is g(x) = |Z(x)| ≤ 3, and rot(Z) = {k + 1 mod 4 : k ∈ Z}. The **standard 4-cycle**
(0,0,0) → (1,1,1) → (0,1,1) → (0,0,1) → (0,0,0) (listing x_2, x_3, x_4) consists of the four states with g = 3.
Identification with [S1]: d ↦ (x_2, x_3, x_4) = (d_1, d_1+d_2, d_1+d_2+d_3) is a linear bijection of Δ onto ADLM's △.
As in [S1, Sec. 1.2.2], initial states are post-reset states (x_1 = 0); a configuration with x_1 > 0 enters Δ after one
reset, so the theorems apply to it from that reset on (only the clause "t_0 = 0 and x = x*" refers to post-reset states).

> **Theorem A [PROVED; identities COMPUTER-VERIFIED (exact), C1–C4].** Let v_1 > v_2 > v_3 > v_4 > 0. For every
> initial state x ∈ Δ there is a finite t_0 ≥ 0 (the first time from which g(F^t x) is constant) such that F^{t_0}(x)
> lies on exactly one of five periodic orbits:
> 1. the standard 4-cycle (g = 3);
> 2. the balanced fixed point x* = (0, r_1, r_1+r_2, r_1+r_2+r_3)/(r_1+r_2+r_3+1) (g = 0); in this case t_0 = 0 and x = x*;
> 3. a 4-cycle O_1 with one zero gap (g = 1);
> 4. a 4-cycle O_adj with two cyclically adjacent zero gaps (g = 2);
> 5. a 2-cycle O_opp with two opposite zero gaps (g = 2).
>
> All five orbits exist for every strictly decreasing speed vector (closed forms in Section 5). No orbit converges to
> an exceptional orbit without landing on it exactly, and there is no other asymptotic behaviour.

> **Theorem A′ [PROVED; tie-face certificates COMPUTER-VERIFIED (exact), C4T; true-map cross-check at tie speeds, C5T].** Let v_1 > v_2 ≥ v_3 ≥ v_4 > 0 with
> v_2 > v_4. The conclusion of Theorem A holds with the following list: the standard 4-cycle, x*, O_1, O_opp, and, only
> if v_3 > v_4, O_adj. When v_3 = v_4 the closed form of O_adj degenerates onto the standard cycle and no orbit has an
> eventually constant adjacent zero set (W§8A).

> **Corollary 6 [PROVED].** Under either theorem, if F^t(x) = x* for some t, then x = x*.

> **Proposition S (sharpness at v_2 = v_3 = v_4) [PROVED by substitution; COMPUTER-VERIFIED (exact), C6 at
> v = (2,1,1,1)].** If v_1 > v_2 = v_3 = v_4, then for every a ∈ (0, 1) the states (0, a, a) → (1−a, 1−a, 1) →
> (0, 1−a, 1−a) → (a, a, 1) → (0, a, a) form a periodic orbit. This continuum of non-isolated periodic orbits shows that
> the conclusion of Theorem A′ fails there. [OBSERVED] At v = (2,1,1,1) it captured 20 of 40 random exact starts.

**Example (v = (4,3,2,1)) [COMPUTER-VERIFIED (exact), C6].** x* = (2/5, 7/10, 9/10); O_opp: (0, 3/4, 3/4) ↔ (3/4, 3/4, 1);
O_adj: (0,0,4/7) → (6/7,6/7,6/7) → (4/7,1,1) → (0,4/7,1); O_1: (4/9,7/9,1) → (0,4/9,7/9) → (2/3,2/3,8/9) → (4/9,8/9,8/9).

## 4. Proof architecture

The logical structure is:

> **Proved lemmas (Prop. 1, Lemmas 1–4, Lemma E_4, Cor. 5, existence) + exact symbolic identities that the proofs
> use (C1–C4, C4T; each also expandable by hand) ⇒ Theorems A and A′.**
> Independently, the exact cross-checks C0, C5, C5N, C5T, C6 test the lemmas against a definition-level simulation of
> the blocking motion, and C7 confirms that the checkers reject five planted errors. No step of the proof depends on
> an [OBSERVED] statement or on floating-point arithmetic.

| step | statement | tag | write-up |
|---|---|---|---|
| Prop. 1 (W Prop. 2.1) | Closed form: z_n = 1, z_i = min(x_i + r_i s, z_{i+1}), F(x) = (0, z_1, …, z_{n−1}); the blocked motion exists and is unique among absolutely continuous motions obeying the rules (any positive speeds) | PROVED; C0 (3000 resets vs event simulation) | W§2 |
| Lemma 1 | Glue is never lost: Z(Fx) ⊇ rot Z(x), so g is non-decreasing (needs only r_1 ≥ r_2 ≥ r_3 ≥ 1) | PROVED; tested by C5(c), C5N, C5T | W§3 |
| Lemma 2 | (r_1 ≥ r_2 ≥ r_3 ≥ 1) Rigid phase: if g(Fx) = g(x) then Z(Fx) = rot Z(x) and d' = M_Z d with an explicit linear "leader" map M_Z | PROVED; C1 (symbolic, same hypothesis), tested by C5(c) | W§3 |
| Lemma 3 | (r_1 ≥ r_2 ≥ r_3 ≥ 1) Converse regime criterion: if M_Z d is positive off rot Z, it is the true image | PROVED; tested by C5(b) (4805 regime points) | W§3 |
| Face table | The 11 step maps M_Z, |Z| ≤ 2; four rotation classes (empty, one, adjacent, opposite) with periods 1, 4, 4, 2 | PROVED; C1 | W§4 |
| Char. polys | χ_∅ = λ³ + r_3λ² + r_2λ + r_1; χ_1 = λ² − Tλ + D, T = 2r_1r_3 + r_2² − r_2r_3², D = r_1²r_2; χ_adj = λ − r_1r_3; χ_opp = λ + r_2 | PROVED; C2 (all 11 class × phase return maps) | W§4 |
| Lemma E_4 | Every root of every χ has modulus > 1 (for χ_opp iff r_2 > 1) | PROVED (direct Eneström–Kakeya and Schur–Cohn arguments); C3, C4T | W§5 |
| Lemma 4 | An affine map whose linear part has all eigenvalues of modulus > 1 has a unique fixed point, and the only point with a bounded forward orbit is that fixed point | PROVED (standard linear algebra) | W§6 |
| Cor. 5 | Once g is constant, the orbit sits exactly on the unique periodic orbit of its rotation class | PROVED | W§6 |
| Existence | The four exceptional orbits exist, with closed forms; all gaps off the zero set are positive (hand decompositions into manifestly positive terms; and nonnegative-coefficient certificates after r_3 = 1+γ, r_2 = r_3+β, r_1 = r_2+α) | PROVED; C4 (28 gaps, 44 certificates), C5 (960 orbits), C5N (160 near-tie orbits) | W§7 |
| Theorem A | g is non-decreasing and bounded, hence eventually constant; g* = 3 gives the standard cycle, g* ≤ 2 gives exact landing by Cor. 5, existence by W§7 | PROVED | W§8 |
| Theorem A′ | Each step re-checked under weak inequalities; O_adj collapses at r_3 = 1 | PROVED; C4T (70 certificates), C5T (74 orbits at 21 tie vectors) | W§8A |

**Idea in one paragraph.** A zero gap means two workers move together; Lemma 1 shows that such a pair stays together
(shifted by one index at each reset), because a faster follower that has caught up cannot fall back behind a slower
leader. So the number of zero gaps never decreases and eventually stops changing. If it stops at 3, the line is in the
standard cycle. If it stops at g ≤ 2, Lemma 2 shows the map acts, period after period, as one fixed linear map on a
face of the simplex; Lemma E_4 shows that every such return map is expanding, and an expanding affine map has only one
bounded orbit, its fixed point. So the orbit must already sit on that fixed point: it has landed exactly on an
exceptional orbit. Section 7 of the write-up shows each of the four candidate fixed points is admissible (for Theorem A′
with v_3 = v_4 the adjacent candidate degenerates to a state with g = 3, so the adjacent class cannot persist; W§8A
step 5).

**Where the computer is used.** Only for exact symbolic algebra (characteristic polynomials of 11 small matrices, and
polynomial identities and positivity certificates for the closed forms) that the write-up also gives in hand-checkable
form, and for exact rational cross-checks. Floating point is not used anywhere in the proof.

## 5. Closed forms of the exceptional orbits [PROVED; COMPUTER-VERIFIED (exact), C4]

In gap coordinates (W§7):
* **x*:** d* = (r_1, r_2, r_3, 1)/(r_1 + r_2 + r_3 + 1). This is the fixed point of [S1, p. 3] after scaling.
* **O_opp:** with b = r_2/(1 + r_2), the phases are (0, b, 0, 1−b) and (b, 0, 1−b, 0).
* **O_adj:** with a = r_1(r_3 − 1)/(r_1r_3 − 1), the phases are (0,0,a,1−a), (r_3(r_1−1), 0, 0, r_3−1)/(r_1r_3−1),
  (a,1−a,0,0), (0,a,1−a,0). These exist iff r_3 > 1.
* **O_1:** the phases are Γ^{−1}(r_1N_G, N_B, N_C, 0), Γ^{−1}(0, r_1N_G, N_B, N_C), Γ^{−1}(r_2N_C, 0, N_E, N_H),
  Γ^{−1}(r_1N_H, N_F, 0, N_G), with Γ = 1 + D − T and the polynomials N_• listed in W§7(4), each with a hand
  decomposition into manifestly positive terms (e.g. N_G = (r_1−1)(r_2−r_3) + (r_3−1)², N_H = (r_2−1)(r_1−r_2+r_3−1)).

## 6. Limitations

1. **Scope.** n = 4 only; one ordering class (fastest to slowest); v_2 = v_3 = v_4 and v_1 = v_2 excluded; the other 23
   strict orderings are open. For n = 3, [S1, Sec. 3.1] reports from experiments very long cycles in another ordering,
   so a finite list of this kind is not expected for every ordering.
2. **No measure statement.** We do not prove that the union of the exceptional basins has Lebesgue measure zero. The
   basins are larger than the orbits (preimages exist; 1 of 960 random starts in C5 landed on an exceptional orbit
   [OBSERVED]). The map has rank-deficient pieces, so the natural countable-union argument needs care.
3. **No rate.** No bound on t_0 is given. Near v_2 = v_4 or v_1 = v_4, where some expansion rates approach 1, landing
   can take thousands of resets [OBSERVED: in the F07 referee runs all 94 slow orbits were followed to exact landing,
   the slowest after about 26,000 resets; C5T left 40 of 420 starts undecided at its 400-reset cap, and the blind
   reconstruction C8 left 32 orbits undecided after 3000 resets at a 0.1% near-tie vector. Undecided runs are not
   counterexamples: Theorem A guarantees finite landing, only its time is unbounded]. (W§8A attributes the C5T slowness
   to "ties"; the referee's runs locate it near v_2 = v_4 or v_1 = v_4, see the deviation note at the top.)
4. **n ≥ 5.** Prop. 1, Lemmas 1–4 and the empty-class case of the expansion lemma hold for all n with strictly
   decreasing speeds. The dichotomy for n ≥ 5 is conditional on the expansion lemma for all rotation classes, which we
   have not proved (numerically it held in 40,200 random float cases for n = 4..7 [OBSERVED]); existence of exceptional
   orbits for n ≥ 5 is not addressed. These are not claims of this paper.
5. **Boundary observations, not claims.** An AI referee sketched (not certified) that at v_2 = v_3 = v_4 every orbit
   lands on the standard cycle, x*, or a member of the neutral family, and observed that at v_1 = v_2 > v_3 = v_4 the
   fixed point is not isolated (`red_team/REFEREE_F07_2026-10-03.md`, m4–m5).
6. **n = 3 is not re-derived.** We do not claim that this method reproves [S1, Thm 1.3]; an earlier internal claim to
   that effect was withdrawn as unsupported after referee review (W change log, issue 6).
7. **No throughput or design consequence** (production rate on each orbit, advice on sequencing) is derived here.
8. **Verification is correlated.** The proof, a blind reconstruction from the definitions, two hostile referee passes, a
   statement-fidelity check and all checkers were produced by AI agents of one model family. Their agreement is not
   independent confirmation. A human expert reading is required.

## 7. Reproducibility statement

From a clean checkout of commit `fb14b7b05a5f66ac6c2f740d78891a5040545412`:

```
bash publication_scout/opportunities/PS-L025_bucket-brigades-four-workers/verification/verify_publication.sh
```

This needs Python 3 with `sympy==1.14.0` and `mpmath==1.3.0` (pinned and verified at run time), runs in about 30 s on
one core, and prints `PASS` only as its last line after: the certificate script (C0–C7, C4T, C5N, C5T; 26 asserted
object counts), the independent event-simulation verifier `verify_all.py` (V1–V7), a standard-library definition-level
checker `check_minimal.py` written from `verification/SPEC.md` (M1–M6), 10 negative controls, and a SHA-256 manifest
check of the 8 files the claim depends on. The same gate runs as the GitHub Actions workflow
`.github/workflows/ps-l025-publication.yml`; run 37140337785 on commit fb14b7b concluded `success` (evidence artifact
`ps-l025-verification-fb14b7b05a5f66ac6c2f740d78891a5040545412`, retained to 2027-01-01).

## 8. Data and code availability

No data are used. All code (certificate script, verifiers, specification, CI workflow) is in the private repository
`JaredVogler2/Agentic_maths` under `publication_scout/opportunities/PS-L025_bucket-brigades-four-workers/verification/`.
It is **private until the responsible human decides on release**; on submission it would be deposited with the paper
(e.g. as supplementary material or an archived repository snapshot).

## 9. AI-use disclosure (draft; the responsible human must review and adapt it to the venue's policy)

> The analysis, the proofs, the computer code and the text of this paper were produced by AI agents (Anthropic Claude
> models, one model family, run as autonomous research agents in 2026) under the general direction of [human author].
> The agents chose the problem from the literature, derived the reset map, found and proved the theorems, wrote the
> exact-arithmetic certificates and verification scripts, carried out the literature search, and drafted the
> manuscript. Internal review (a blind re-derivation, hostile referee passes and a statement-fidelity check) was also
> carried out by AI agents of the same model family and is therefore not independent. [Human author] has [describe:
> read and verified the proofs / checked the computations / revised the text] and takes full responsibility for the
> content. No AI system is listed as an author.

Status: the bracketed parts can only be filled in truthfully after the human author has actually done that work. Venue
policies differ on where this statement goes (see `expert_review/VENUE_FIT.md`).

## 10. Acknowledgements

[To be written by the human author. Include the AI disclosure if the venue requires it in this section.]

## References

Only sources recorded in `literature/SOURCES.md` and `literature/NOVELTY_REAUDIT_2026-10-03.md` are cited. Inspection
level is given in those files; items marked "(metadata)" were not read in full.

* **[S1]** Y. Alghouass, A. Driouch, M. Lagmah, F. Meunier. Bucket Brigades: Uniqueness of the Fixed Point and
  Three-Worker Asymptotics. arXiv:2604.17127v1 [math.DS], 18 Apr 2026.
* **[S2]** J. J. Bartholdi III, L. A. Bunimovich, D. D. Eisenstein. Dynamics of two- and three-worker "bucket brigade"
  production lines. Operations Research 47(3):488–491, 1999. doi:10.1287/opre.47.3.488.
* **[S3]** J. J. Bartholdi III, D. D. Eisenstein. A production line that balances itself. Operations Research
  44(1):21–34, 1996. doi:10.1287/opre.44.1.21.
* **[S4]** K. S. Gurumoorthy, A. Banerjee, A. Paul. Dynamics of 2-worker bucket brigade assembly line with blocking and
  instantaneous walk-back. Operations Research Letters 37(3):159–162, 2009.
* **[S5]** D. Armbruster, E. S. Gel. Bucket brigades revisited: Are they always effective? European Journal of
  Operational Research 172(1):213–229, 2006. (metadata)
* **[S6]** J. J. Bartholdi III, D. D. Eisenstein, Y. F. Lim. Deterministic chaos in a model of discrete manufacturing.
  Naval Research Logistics 56:293–299, 2009. doi:10.1002/nav.20337.
* **[S8]** Y. F. Lim, K. K. Yang. Maximizing throughput of bucket brigades on discrete work stations. Production and
  Operations Management 18(1), 2009. (metadata)
* **[S9]** A. I. Bratcu, A. Dolgui. A survey of the self-balancing production lines ("bucket brigades"). Journal of
  Intelligent Manufacturing 16(2):139–158, 2005. doi:10.1007/s10845-004-5885-7. (metadata)
* **[S11]** J. J. Bartholdi III, D. D. Eisenstein. Bucket brigades: A self-organizing scheme for sharing work. Teaching
  note, 26 Feb 1998, https://www2.isye.gatech.edu/~jjb/bucket-brigades/papers/bbrigade.pdf.
* **[S12]** S. Childress. Notes on the bucket-brigade production line. Course notes, New York University, Feb 2005,
  https://math.nyu.edu/~childres/bb.pdf.
* **[N1]** Y. F. Lim. Some Generalizations of Bucket Brigade Assembly Lines. PhD thesis, Georgia Institute of
  Technology, 2005.
* **[N4]** J. J. Bartholdi III, D. D. Eisenstein. Bucket brigades: a self-balancing order-picking system for a
  warehouse. Report, 1 Aug 1996, https://www2.isye.gatech.edu/~jjb/bucket-brigades/papers/bbwh.pdf. (keyword-searched)
* **[N12]** Piecewise-contraction literature, e.g. work of A. Nogueira, B. Pires and J. P. Gaivão; "Piecewise
  contractions", Ergodic Theory Dynam. Systems (2024), Cambridge Core id S0143385724000786. (**search snippets only;
  authors, title and volume to be confirmed and a specific reference chosen by the human author**)
* **[N11]** Y. F. Lim, Y. Wu. Cellular bucket brigades on U-lines with discrete work stations. Production and
  Operations Management 23(7), 2014. doi:10.1111/poms.12091. (abstract)

Bibliographic data for [S4], [S5], [S8], [N1] page ranges and issue numbers were taken from reference lists, Crossref or
repository pages, not from the published versions; the human author must confirm them before submission.
