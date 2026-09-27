# P05 independent reconstruction and falsification pass (2026-09-26, expert-review freeze)

Scope: the headline theorem only.

> For every integer n ≥ 17 there is an IRDCS of [1, n] (pairwise distinct moduli, every x ∈ [1, n] in exactly one
> class, every class hitting [1, n] at least twice) in which every modulus is at least 3.

The optional exact M3 characterisation (n ≥ 98, n ≠ 108) is **not** part of this pass and is not a dependency.

This pass was done by a new agent session (another instance of the same LLM family as every earlier author; see
"Epistemic boundary"). It started from the definitions in `research/P05_FINITE_LEMMA_SPEC.md` and the statements of
`research/P05_PROOF.md` §2–§8, re-derived every step by hand below, and then wrote a new machine check,
`tests/p05/reconstruct_independent.py`, that imports no repository module and copies no verifier, construction or
audit code. That check is now step 10 of `bash scripts/p05/verify_publication.sh`.

## 1. Reconstruction by hand

Notation: a class is (a, m) with m ≥ 2, 1 ≤ a ≤ m; its trace on [n] is {a, a + m, …} ∩ [n]; it has ≥ 2 hits iff
a + m ≤ n. A cover of length n is a set of classes with distinct moduli whose traces partition [n] and each have ≥ 2
points. Families: P (all m ≥ 3), N3 (no 3 | m; m = 2 allowed), M3 (all 3 | m).

**Lane lifting.** Fix q ≥ 2, 1 ≤ r ≤ q, n ≥ q. The lane Λ_r = {x ∈ [n] : x ≡ r (mod q)} is the image of
[ℓ] (ℓ = ⌊(n − r)/q⌋ + 1) under t ↦ x = r + q(t − 1), a bijection. A source class (c, d) on [ℓ] maps to
(A, M) = (r + q(c − 1), qd). Then 1 ≤ A ≤ qc ≤ qd = M. For x = r + q(t − 1): x − A = q(t − c), so
qd | x − A ⇔ d | t − c. Conversely any x ∈ [n] with x ≡ A (mod qd) has x ≡ r (mod q), so it lies in Λ_r. Hence the
trace of (A, M) on [n] is exactly the image of the trace of (c, d) on [ℓ]: exact coverage inside the lane and hit counts
are preserved, and a lifted class never meets another lane. Lifted moduli are q times the source moduli, so they stay
pairwise distinct.

**N3 step.** For a ≥ 82 take the class (1, 2) on the odd lane (⌈a/2⌉ ≥ 41 hits) and 2·C on the even lane, where C is
an N3 cover of length ⌊a/2⌋. Since ⌊a/2⌋ ≥ 41 ⇔ a ≥ 82 and ⌊a/2⌋ < a, strong induction from the bases 41..81 gives
N3(a) for every a ≥ 41. Moduli: source moduli d ≥ 2 with 3 ∤ d become 2d ≥ 4 with 3 ∤ 2d; 2 ∉ 2D and 3 ∤ 2. No
collision between the new modulus 2 and doubled moduli. Boundaries: a = 81 has even lane 40 < 41, so 81 must be (and
is) a base; a = 82 and 83 use N3(41).

**M3 step.** For n ≥ 327: lane 1 has ℓ_1 = ⌈n/3⌉, lane 2 has ℓ_2 = ⌊(n + 1)/3⌋, lane 3 has ℓ_3 = ⌊n/3⌋, all
in [109, n − 1]. Put M3(ℓ_1) lifted to lane 1 (residues 3c − 2, moduli 3d with 3 | d, so v_3 ≥ 2, modulus ≥ 9),
N3(ℓ_2) lifted to lane 2 (residues 3c − 1, moduli 3d with 3 ∤ d, d ≥ 2, so v_3 = 1 and modulus ≥ 6), and the single
class (3, 3) on lane 3 (ℓ_3 ≥ 109 hits; v_3 = 1, modulus exactly 3). The three modulus groups are pairwise disjoint
(valuation separates the first from the other two; size separates 3 from 3·N3) and all divisible by 3. The N3 input
comes from the already-proved N3 theorem (no circularity); the M3 input has length ⌈n/3⌉ < n and ≥ 109. Boundaries:
n = 326 has lanes (109, 109, 108), n = 325 has (109, 108, 108); the fixed rule needs bases up to 326 (325 and 326 are
redundant if the step is allowed there — documented in the proof §7, not used).

**Final induction.** 17 ≤ n ≤ 108: direct P base. n ≥ 109: M3(n) (base for 109..326, step for n ≥ 327). An M3 modulus
is a positive multiple of 3, hence ≥ 3, so M3(n) ⊆ P(n). The ranges [17, 108] and [109, ∞) are contiguous and disjoint;
no n ≥ 17 is missed.

No step uses a non-existence (UNSAT/INFEASIBLE) result, a file outside the 351-file set H351, or the search code.

## 2. Falsification attempts and machine checks (`tests/p05/reconstruct_independent.py`)

| id | attempt | result |
|---|---|---|
| R1 | Re-check H351 at definition level: manifest has exactly 351 rows and equals the required set, SHA-256 of every file, JSON `n` = filename n, `family` field, integer pairs, normalisation, distinct moduli, family predicate, exact partition by the literal test (x − a) % m == 0, ≥ 2 hits | 351/351 pass (N3 41, M3 218, P 92); largest class counts 29 / 58 / 42 |
| R2 | Recompute the aggregate digest quoted in `research/P05_PROOF.md` §11.2 from the same files | `f0768e6c…ee6f8b` reproduced, so the proof text, the manifest and the files agree |
| R3 | Lane lemma, exhaustively: q ∈ {2, 3, 4, 5}, all r, all n ≤ 90, all 1 ≤ c ≤ d ≤ 14 — trace equality (so coverage and hit counts), normalisation, lane partition, lane-length bounds | 128,100 instances, no counterexample |
| R4 | Z3 proofs with free (universally quantified) variables, no bounded range: N3 step thresholds; M3 step thresholds; lane lengths sum to n; 2 ∉ 2D and 3 ∤ 2d; injectivity of ×2, ×3; the three M3 modulus groups disjoint; M3 modulus ≥ 3. Controls: the off-by-one claims "a ≥ 81 ⇒ ⌊a/2⌋ ≥ 41" and "n ≥ 326 ⇒ ⌊n/3⌋ ≥ 109" must be refuted | all proved (z3 4.13.3); both controls refuted |
| R5 | Reachability with the proof's fixed lane rule, using only H351: every n ∈ [17, 10^6] resolves to base files, with strictly decreasing arguments | pass |
| R6 | Sensitivity: delete each endpoint of each base range (N3 41, N3 81, M3 109, M3 326, P 17, P 108) | each deletion makes some n unreachable (first gaps 491, 485, 109, 326, 17, 108), so the stated ranges are load-bearing **for the proof's fixed rule** (step at n ≥ 327, lane 2 for N3), and nothing outside H351 is silently used. (With other lane choices M3/325, M3/326 and N3/81 are redundant; proof §5, §10.3.) |
| R7 | Build explicit covers by the fixed rule and check them: literal check for 17 ≤ n ≤ 1000; sorted-trace check for 17 ≤ n ≤ 12000 (and the M3 predicate for n ≥ 109); N3 covers for 41 ≤ a ≤ 652; an O(r²) CRT pairwise-disjointness + total-hit-count check at n = 100001, 3^13, 10^7 + 7, 2·3^15 + 1, 10^9, 10^12 + 39, 10^15 | all pass; class counts 184, 264, 328, 365, 495, 818, 1174 (the 3^13 and 10^9 counts agree with `research/P05_PROOF.md` §9/§11.3; the count 328 at 10^7 + 7 equals the proof's count at 10^7) |
| R8 | Negative controls: residue shift, dropped class, duplicated class, modulus +3, added (1, 2), repeated modulus, and M3 covers checked against the N3 predicate, at eight lengths, each against all three R7 checkers | 159/159 corrupted inputs rejected |
| R9 | **Secondary only** (not a headline dependency): the ten files M3/98..107 used by the optional Theorem C, checked literally and against the digest `7b1a9a6a…3066937` quoted in the paper (§7) | 10/10 pass; digest reproduced |

Runtime about 14 s. Evidence file in CI: `reconstruction.json` in the uploaded `p05-verification-<sha>` bundle.

## 3. Findings of this pass

1. **No mathematical error, dependency gap or boundary error was found** in the headline proof.
2. **Fixed: fail-open reviewer script.** `results/P05/verification/minimal_independent_check.py`, cited in the expert
   packet as the "two-minute" check, printed `bad N` but exited 0 when a certificate failed, and it was not run by CI.
   It is now step 9 of `scripts/p05/verify_publication.sh`, and it exits 1 on any bad certificate (confirmed by
   corrupted-copy negative controls). After the pre-freeze red-team it also no longer relies on `assert`, so
   `python -O` cannot weaken it. It also checks each file's SHA-256, filename/JSON n, directory family, integer types
   and normalisation.
3. **Fixed: stale status wording.** `research/P05_PROOF.md` still labelled the Main Theorem "candidate theorem …
   conditional on (H)" and the publication status `NOT_READY_FOR_PUBLIC_SOLVED_CLAIM`; `research/P05_PAPER_DRAFT.md`
   still titled §8 "Main theorem (candidate)". Both now describe a computer-assisted theorem whose only computational
   input is the explicitly verified finite Lemma (H), pending independent human review. The optional characterisation
   keeps its "candidate" label, because its "only if" half rests on solver non-existence results.

## 4. Epistemic boundary

This is one more AI-authored check of an AI-authored proof. The code is new and shares no code with earlier checkers,
but the author is another instance of the same model family, so a misreading of the definition shared across
instances would not be caught. It is evidence for expert review, not a substitute for it.
