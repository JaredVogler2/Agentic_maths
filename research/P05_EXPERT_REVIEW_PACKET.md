# P05 expert review packet — IRDCS of every length n ≥ 17 with all moduli ≥ 3

Date: 2026-09-26 (frozen 2026-09-27; §6–§7). Repository status: **EXPERT_REVIEW_READY**. This is a proposed new result, pending independent
human expert review and bibliographic confirmation. It is not peer reviewed and not published, and no priority is
claimed. A Lean 4 formal proof, including the 351 certificates, is kernel-checked in CI (§3a); a human should still
confirm that its ~15 lines of definitions match the intended notion. All text, proofs and programs were produced by AI agents (instances of
one LLM family) under the direction of Jared Vogler; no human has yet checked the mathematics.

**What we ask of you: please try to falsify the theorem** (§10). Reading time for the core argument: about 20 minutes.

## 1. The exact theorem

An *incongruent restricted disjoint covering system* (IRDCS) of length n [Myerson–Poon–Simpson 2009] is a finite set of
congruences x ≡ a_i (mod m_i) with pairwise distinct moduli m_i ≥ 2 such that every integer x ∈ [1, n] satisfies
exactly one of them and every congruence is satisfied by at least two integers of [1, n].

> **Main Theorem.** For every integer n ≥ 17 there is an IRDCS of length n in which every modulus is at least 3.

This answers question Q2 in G. Myerson's answer 499017 to MathOverflow question 462981. Verbatim (revision history
read 2026-09-26): the definition is *"I'll define an cover of length $n$ to be a finite collection of congruences
$x\equiv a_i\bmod{m_i}$, $1\le i\le r$, with $m_1<m_2<\dotsb<m_r$, such that every integer from $1$ to $n$, inclusive,
satisfies exactly one of the congruences, and each of the congruences is satisfied by at least two of the integers,
$1,2,\dotsc,n$."* and Q2 is *"Second question: Is it true that, for every $n\ge17$, there is a cover of length $n$ with
$m_1\ge3$?"* Since the moduli are listed in increasing order, m_1 ≥ 3 means every modulus is ≥ 3 (our reading). With
the complete enumeration of all IRDCS of length ≤ 16 (none except
two at n = 11, both with moduli {3, 4, 5, 6, 9}), it gives: an IRDCS with all moduli ≥ 3 exists **iff n = 11 or
n ≥ 17** (paper Corollary 8.1; the enumeration is not needed for the Main Theorem).

Optional and **not** a dependency: for n ≥ 109 the covers even have every modulus divisible by 3 (Theorem B); ten more
certificates extend this to 98 ≤ n ≤ 107 (Theorem C); a characterisation "all moduli divisible by 3 ⇔ n ≥ 98,
n ≠ 108" is only a candidate, because its non-existence half rests on SAT/CP-SAT computations without archived proof
certificates.

## 2. Why it appears new

* **The question is open.** Q2 is in G. Myerson's MathOverflow answer 499017 (posted 2025-08-11, community wiki). Its
  Q2 text is unchanged in all four revisions (last 2026-08-17), and no comment or answer addresses it (revision
  history re-read 2026-09-26).
* **Myerson–Poon–Simpson** (Discrete Math. 309 (2009) 4428–4434; IWOCA 2007; Western Number Theory problem 006:13,
  2006) define IRDCS and prove existence for n = 11 and every n ≥ 17. Their propagation is the doubling
  {x ≡ 1 (mod 2)} ∪ 2·C, which uses modulus 2, so it does not address Q2. Their "good IRDCS" tripling gives least
  modulus 3 only at lengths 27·3^k, and their Open Problem (3) gives one IRDCS of length 129 with every modulus
  divisible by 3, via a one-step three-lane construction.
* **Emanuel** (PhD thesis, Macquarie 2011; Integers 2012) studies large least modulus and odd IRDCS at particular
  lengths, and reports an all-divisible-by-3 IRDCS of length 99. His §2.4.0.2 asks whether all large n admit the
  consecutive moduli 9, 6, 3; our construction answers this with N ≤ 327 (paper Remark 9.7). Nothing there is an
  all-n statement about minimum modulus ≥ 3.
* **Lyman–Morris–Toomey (2012 Cornell REU report, unrefereed; the closest prior work).**
  * They conjecture (their Conjecture 1) that a 9-6-3 IRDCS exists for every n ≥ 25, and they compute such IRDCS for
    n = 19–23 and 25–490.
  * A 9-6-3 IRDCS contains modulus 3, so for n ≥ 6 it cannot contain modulus 2. Their conjecture therefore implies our
    headline for n ≥ 25. It is unproved.
  * They also sketch tripling "a cover with modulus 2 and a cover with modulus 3 with disjoint moduli" as a route to
    infinitely many lengths. Our N3/M3 recursion carries out exactly that idea at every length, and it proves their
    conjecture in the weaker form N ≤ 327.
  * We found this work late, via Google Scholar's citing list of MPS. Please judge whether it changes the novelty
    assessment.
* **Claimed delta: a proof, where there was only a question, a conjecture and computations.** Two auxiliary families,
  N3 (no modulus divisible by 3; modulus 2 allowed) and M3 (every modulus divisible by 3). They are closed under the
  known doubling step and the known three-lane mod-3 step, because 3-adic valuation makes the lifted modulus sets
  disjoint at every step. Together with finite bases, this turns the one-step construction into an induction over
  every length. Credited as prior art: the doubling, lane lifting, unequal lanes, the three-lane step and LMT's
  modulus-2/modulus-3 tripling idea.
* **Wording we use:** *to our knowledge this answers Q2 affirmatively; apparently new; specialist bibliographic
  confirmation required.*
  * **Known gaps.** Our agents did not access MathSciNet, and did not read the published journal version of MPS.
    That version is in Elsevier's open archive; we read the accepted manuscript, the preprint and IWOCA. Grey
    literature such as LMT may still be missing. "We did not find it" is not a novelty proof.
  * The construction is elementary, so an expert may know it as folklore; please tell us if so.
* Full record: `research/P05_NOVELTY_MATRIX_EXPERT_2026-09-26.md` (claim by claim),
  `research/P05_PRIOR_ART_SEARCH_2026-09-26.md` and `research/PRIOR_ART_AUDIT_2026-09-25.md`.

## 3. Proof skeleton (complete; only step 1 uses a computer)

Notation: a class is (a, m) with m ≥ 2, 1 ≤ a ≤ m; P(n), N3(n), M3(n) denote the IRDCS of length n with all moduli ≥ 3,
no modulus divisible by 3, all moduli divisible by 3.

1. **Lemma (H), finite.** 351 explicit covers: P(n) for 17 ≤ n ≤ 108, N3(a) for 41 ≤ a ≤ 81, M3(n) for 109 ≤ n ≤ 326.
2. **Lane lemma.** For q ≥ 2, 1 ≤ r ≤ q, the lane {x ∈ [1, n] : x ≡ r (mod q)} is the image of [1, ℓ],
   ℓ = ⌊(n − r)/q⌋ + 1, under t ↦ r + q(t − 1). A class (c, d) of a cover of [1, ℓ] lifts to (r + q(c − 1), qd), whose
   trace on [1, n] is exactly the image of the trace of (c, d) (because x − A = q(t − c)), so it lies inside the lane
   and keeps its hit count. Lifted moduli are q·(source moduli).
3. **Theorem A (N3, every a ≥ 41).** For a ≥ 82: (1, 2) on the odd lane, 2·N3(⌊a/2⌋) on the even lane;
   41 ≤ ⌊a/2⌋ < a. Moduli {2} ∪ 2D with D ∌ multiples of 3 and D ⊂ [2, ∞): distinct (2d ≥ 4), none divisible by 3.
4. **Theorem B (M3, every n ≥ 109).** For n ≥ 327: (3, 3) on lane 3 (length ⌊n/3⌋ ≥ 109), lift of N3(⌊(n + 1)/3⌋)
   to lane 2 (moduli 3d, 3 ∤ d, d ≥ 2: v_3 = 1, ≥ 6), lift of M3(⌈n/3⌉) to lane 1 (moduli 3d, 3 | d: v_3 ≥ 2), with
   109 ≤ ⌈n/3⌉ < n. The three groups are disjoint by 3-adic valuation (and 3 < 6), all divisible by 3.
5. **Main Theorem.** 17 ≤ n ≤ 108: (H-P). n ≥ 109: M3(n) ⊆ P(n), since a multiple of 3 that is ≥ 2 is ≥ 3.

No non-existence/UNSAT result is used. Full proofs: `research/P05_PAPER_DRAFT.md` §4–§8 (or `research/P05_PROOF.md`
§2–§8, the longer audited version).

*Worked example you can check by hand:* `results/P05/base/P/n0017.json` is
{3 mod 4, 4 mod 5, 6 mod 7, 8 mod 8, 1 mod 9, 2 mod 10, 5 mod 12}, with traces {3,7,11,15}, {4,9,14}, {6,13},
{8,16}, {1,10}, {2,12}, {5,17} — a partition of [1, 17] into 7 classes with distinct moduli ≥ 3, each hit ≥ 2 times.

## 3a. Lean 4 formal proof (machine-checked, including the finite lemma)

`lean/P05/` proves, in Lean 4 v4.24.0 (core library only, no Mathlib),

```lean
theorem P05.main : ∀ n, 17 ≤ n → HasP n          -- IRDCS of [1, n] with every modulus ≥ 3
theorem P05.m3_from_109 : ∀ n, 109 ≤ n → HasM3 n
-- 'P05.main' depends on axioms: [propext, Classical.choice, Quot.sound]
```

* **Formalised:** the lane lemma, the N3 and M3 steps, both well-founded inductions, and the final assembly.
* **The finite lemma (H351) is checked by the Lean kernel.** It uses `decide +kernel` to run a checker whose soundness
  is proved in Lean; no `native_decide` and no `sorry`.
* **Certificate data:** generated from `results/P05/verification/H351_manifest.sha256` by `lean/P05/gen_certs.py`,
  which re-checks every hash. CI (`.github/workflows/p05-lean.yml`) regenerates the files and fails on any diff, runs
  `lake build`, and rejects any axiom beyond the three standard ones.
* **Build:** `cd lean/P05 && lake build`, about 4 minutes.
* **Documentation:** `research/P05_LEAN_FORMALISATION_2026-09-26.md`.

**What you still need to check.** The definitions `mem`, `IsCover`, `HasP`, `HasN3` and `HasM3` in
`lean/P05/P05/Core.lean` (lines 1–35) must say what the MathOverflow question means:
* `mem x (a, m)` is `a ≤ x ∧ m ∣ x − a`;
* `IsCover n L` requires:
  * `2 ≤ m` and `1 ≤ a ≤ m`;
  * `a + m ≤ n`, which `two_hits_iff` proves equivalent to at least two hits;
  * pairwise distinct moduli;
  * every x ∈ [1, n] in exactly one class.

That reading is the only link between the formal theorem and the intended mathematics that the kernel cannot check.
The formalisation was written by the same model family, so the kernel check is independent of its authorship but the
choice of definitions is not.

## 4. Exact finite dependency

* The theorem depends on exactly the 351 files listed, with SHA-256, in
  `results/P05/verification/H351_manifest.sha256` (41 N3 + 218 M3 + 92 P; SHA-256 of the manifest file itself
  `9624d6642eb75141b62d075bc7dd7fdcc52de0fd5b04245a263ea579d824ea92`; aggregate digest of the proof,
  `f0768e6c739066810df7dfeeb2f1e5414a2fc51288d3840a66ba86ebccee6f8b`). `scripts/p05/check_h351.py` refuses any other
  manifest. The 271 other certificate files in `results/P05/base/` are exploratory and not used; the gate builds its
  constructed covers from a directory that contains only the 351 files.
* Format: JSON `{"n": …, "family": …, "min_hits": 2, "classes": [[a, m], …]}` with 1 ≤ a ≤ m.
* The checker specification (with pseudocode, independent of the repository code) is
  `research/P05_FINITE_LEMMA_SPEC.md`. Lengths are ≤ 326 and each file has ≤ 58 classes, so (H) can also be checked
  by hand or by a 20-line program of your own — this is the most valuable independent check you could make.

## 5. How to reproduce

From a clean checkout of the frozen commit (§7):

```sh
python3 -m pip install -r scripts/p05/requirements-publication.txt   # numpy 2.1.3, sympy 1.13.3, mpmath 1.3.0, z3-solver 4.13.3.0
rustup toolchain install 1.85.1 --profile minimal
bash scripts/p05/verify_publication.sh      # ~10 min; ends with P05_PUBLICATION_VERIFY_PASS, exit 0
```

Formal proof (Lean 4 via elan; the toolchain is pinned in `lean/P05/lean-toolchain`; about 4 minutes):

```sh
cd lean/P05 && lake build      # prints: 'P05.main' depends on axioms: [propext, Classical.choice, Quot.sound]
```

Reviewer-sized checks (standard library only, seconds):

```sh
python3 scripts/p05/check_h351.py                               # definition-level check of exactly H351, hashes, frozen identity
python3 results/P05/verification/minimal_independent_check.py   # 37 lines, no asserts; hashes, headers, definition, recursion replay; ends "bad 0 closure ok"
```

The one-command gate does the following:
* checks H351 against the frozen manifest with a definition-level checker, and requires deliberately corrupted
  certificates and manifests to be rejected;
* re-checks every H351 file with three verifier implementations (Python, C, Rust). The C and Python verifiers check the
  IRDCS definition with a minimum modulus only. The N3/M3 family predicates, which the 3-adic separation needs, are
  checked by the Rust verifier (`--family-check`), `check_h351.py`, the reconstruction and the Lean kernel;
* builds the constructed covers **from the 351 H351 files only** and checks every 17 ≤ n ≤ 100000 (C and Rust) and
  n = 10^6 and 10^7 (Python, C and Rust). It requires six corrupted covers to be rejected by all three verifiers;
* runs the lemma, threshold and hidden-assumption audits. Their Z3 and SymPy proofs are mandatory and never skipped;
* runs an H351-only clean-room construction and the minimal check above;
* runs an independent reconstruction (`tests/p05/reconstruct_independent.py`). It gives Z3 proofs of every step
  inequality for all n, shows every n ≤ 10^6 is reachable from H351 alone under the proof's fixed rule, tests the
  sensitivity of every base-range endpoint for that rule, and checks CRT-verified covers up to n = 10^15.

The Lean build is a separate workflow (`.github/workflows/p05-lean.yml`).

## 6. Successful clean-checkout CI run

Both workflows passed on a clean `ubuntu-24.04` GitHub runner **on the exact theorem-artifact commit**
`a2b0b34e0e4da4fc1e6237d85ee386ab6fec6cd5` (`main`, 2026-09-27):
* **publication gate** `.github/workflows/p05-publication.yml`: run
  [36286192721](https://github.com/JaredVogler2/Agentic_maths/actions/runs/36286192721) — success. It ran all 10 steps,
  ending in `P05_PUBLICATION_VERIFY_PASS`:
  * `H351_EXACT_PASS` with the frozen manifest and aggregate digests;
  * 99,984/99,984 covers built **from the 351 H351 files only**, accepted by the C and Rust verifiers;
  * audits with 0 failures, cleanroom `ALL_OK: true`, the minimal check `bad 0 closure ok`, and
    `P05_INDEPENDENT_RECONSTRUCTION_PASS`.

  The evidence bundle is artifact 10920133711, `p05-verification-a2b0b34e0e4da4fc1e6237d85ee386ab6fec6cd5`, kept for 90 days.
* **Lean build and axiom check** `.github/workflows/p05-lean.yml`: run
  [36286198824](https://github.com/JaredVogler2/Agentic_maths/actions/runs/36286198824) (workflow_dispatch on `main`)
  — success: `Build completed successfully (43 jobs)`, and both `'P05.main'` and `'P05.m3_from_109'` depend only on
  `[propext, Classical.choice, Quot.sound]`.

## 7. Frozen commit / release

* **Theorem-artifact commit (review this one):** `a2b0b34e0e4da4fc1e6237d85ee386ab6fec6cd5`.
* **H351 manifest:** `results/P05/verification/H351_manifest.sha256`, SHA-256
  `9624d6642eb75141b62d075bc7dd7fdcc52de0fd5b04245a263ea579d824ea92`; aggregate
  `f0768e6c739066810df7dfeeb2f1e5414a2fc51288d3840a66ba86ebccee6f8b`.
* **CI:** runs 36286192721 (publication gate) and 36286198824 (Lean), both green on that exact commit (§6).
* **Later commits on `main`.** The commit that records this freeze changes only this packet,
  `research/P05_AUTONOMOUS_HANDOFF_CHECKLIST.md`, `research/P05_STATUS.md` and `RESEARCH_STATUS.md`. Check with
  `git diff --stat a2b0b34 <later commit>`.
* **Tag `p05-expert-review-v1`: must be created by the repository owner.** The autonomous session created the annotated
  tag locally, but pushing it was refused by the session's git proxy (HTTP 403, organisation egress policy). Its
  GitHub tools cannot create tags or releases. Run once, from any clone:

  ```sh
  git fetch origin && git tag -a p05-expert-review-v1 a2b0b34e0e4da4fc1e6237d85ee386ab6fec6cd5 \
    -m "P05 expert-review snapshot v1: runs 36286192721 (publication) and 36286198824 (Lean) green" \
    && git push origin p05-expert-review-v1
  ```

  Until then, cite the commit SHA above; it identifies the snapshot exactly.

*Superseded freeze (history).* A first freeze was recorded at `becc2e9a8a6d9e024f0e3afcfcc9995f3bf888b1`, with
publication run 36282260436 and Lean run 36282260463, both green. It was superseded on 2026-09-27. Red-team B
(`research/P05_PREFREEZE_REDTEAM_B_2026-09-27.md`) had found missing prior art (Lyman–Morris–Toomey 2012) and a gate
step whose covers used non-H351 files. Neither changes the mathematics or the 351 certificates. Do not review
`becc2e9`.

## 8. Files to read (in this order)

1. This packet.
2. `research/P05_PAPER_DRAFT.md` §1–§8 (definitions, lane lemma, the two recursions, (H), Main Theorem) — the core,
   ~15 pages; §2 states exactly how we read the MathOverflow question.
3. `research/P05_FINITE_LEMMA_SPEC.md` — what exactly must be checked about the 351 files.
3a. `lean/P05/P05/Core.lean` lines 1–35 (the formal definitions) and `research/P05_LEAN_FORMALISATION_2026-09-26.md`.
4. `research/P05_NOVELTY_MATRIX_EXPERT_2026-09-26.md` — claim-by-claim prior-art status.
5. Optional: `research/P05_PROOF.md` (longer version with audit trail), `research/P05_INDEPENDENT_RECONSTRUCTION_2026-09-26.md`,
   `research/P05_FINAL_AUTONOMOUS_REDTEAM_2026-09-26.md`, `research/P05_AUDIT_{LEMMAS,THRESHOLDS,HIDDEN_ASSUMPTIONS}.md`,
   `research/PRIOR_ART_AUDIT_2026-09-25.md`, `verifiers/P05_VERIFIERS.md`.

## 9. Known limitations

* **No human has reviewed the proof.** Every audit, red-team and reconstruction was done by AI agents of one model
  family; a misreading of the definition shared by all of them would not be caught.
* **The verifiers are AI-generated.** Python, C and Rust checkers use different code and algorithms, but this is an
  implementation/algorithmic cross-check, not independent human verification. A human-written checker or a hand spot
  check of some certificates is still missing.
* **Bibliography.** MathSciNet and the published MPS text were not read by the agents, and the unrefereed LMT report
  was found only in the last pass (§2). Priority is not claimed.
* **Formalisation fidelity.** The Lean proof is kernel-checked, but its definitions were written by the same model
  family. A human must confirm that the definitions in `lean/P05/P05/Core.lean` match the intended notion (§3a).
* **Certificates are not canonical** (the search found them; a clean regeneration found different but equally valid
  ones for 156 lengths) and the base ranges are sufficient, not minimal.
* **Interpretation.** We read "minimum modulus ≥ 3" as "every modulus ≥ 3", and "restricted/disjoint" as referring to
  [1, n] only (classes may meet outside [1, n], as in the MPS example of length 11).
* The optional characterisation's non-existence half has no archived DRAT/LRAT proofs.

## 10. Request: please try to falsify the theorem

A useful review identifies the first invalid inference, an unverified finite dependency, a definition mismatch, or a
concrete prior-art collision. If you find none, please say exactly which components you checked. Specific questions:

1. Is the definition in §1 (and paper §2) exactly the standard IRDCS definition intended by Myerson's question — in
   particular distinct moduli, exactness only on [1, n], ≥ 2 hits, modulus 1 excluded, "minimum modulus ≥ 3" = all
   moduli ≥ 3?
1a. Do the Lean definitions `IsCover` / `HasP` (`lean/P05/P05/Core.lean`, about 15 lines) formalise exactly that notion?
2. Is the lane-lifting lemma valid as stated (residue map (c, d) ↦ (r + q(c − 1), qd), exact coverage and hit counts
   preserved, no leakage into other lanes)?
3. Are the N3 and M3 induction ranges exhaustive — bases 41..81 and 109..326, steps for a ≥ 82 and n ≥ 327, P bases
   17..108 — with no missing n and strictly smaller recursive lengths?
4. Is the 3-adic modulus-separation argument correct (3; 3d with 3 ∤ d, d ≥ 2; 3d with 3 | d — pairwise disjoint)?
5. Does any known theorem, construction or folklore result already imply the Main Theorem (or the all-n
   divisible-by-3 statement)? Please check MathSciNet/zbMATH citations of Myerson–Poon–Simpson 2009 and Emanuel.
6. Is a finite computer-assisted base lemma of 351 small covers acceptable as presented, or should the bases be
   reduced/structured (e.g. the 349- or 348-file minimal subsets of paper Remark 6.3(a)) or accompanied by a
   human-written checker?
7. Which venue would be appropriate (e.g. Integers, Discrete Mathematics, Electronic Journal of Combinatorics, a
   short note in Amer. Math. Monthly / Math. Magazine), and should the first step be contacting G. Myerson?

## 11. Post-freeze addendum (2026-09-27): the headline strengthens to minimum modulus ≥ 4
After the freeze, a scheduled run found a strengthening: **for every n ≥ 17 there is an IRDCS with every modulus
≥ 4.** It is computer-assisted and Lean-verified (see the last bullet), is not part of the frozen commit `a2b0b34`, and changes nothing above.
* For n ≥ 195, n ≠ 216, place the frozen families M3 and N3 on the two residue lanes mod 2 and lift them. The moduli
  become 2·(multiple of 3) and 2·(non-multiple of 3). These are disjoint, and the smallest possible is 4.
* 17 ≤ n ≤ 216 are covered by 200 direct CP-SAT certificates.
* Checked for every n ≤ 20000 by two independent checkers.
* Why 4 and not more: `research/P05_LANE_TEMPLATE_BARRIER_2026-09-27.md` (restricted barrier, `EXPERIMENTAL_SIGNAL`).
* **Lean-verified (later scheduled run, 2026-09-27).** `lean/P05Q4/` proves `P05.mainQ4 : ∀ n, 17 ≤ n → HasQ4 n`
  on top of the unchanged `lean/P05/` package. It kernel-checks the 200 certificates for 17 ≤ n ≤ 216 and lifts the
  frozen N3 and M3 families for n ≥ 217. Only the standard axioms are used. CI: `.github/workflows/p05-q4-lean.yml`.

Details are in `research/P05_MINMOD4_COROLLARY_2026-09-27.md`. **Question for the reviewer:** should the paper's
headline be restated with 4 in place of 3? Whether some N(M) works for every M (MPS question (1) for all large n) is
open.
