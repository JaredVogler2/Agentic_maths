# P05 side result: minimum modulus ≥ 4 for every n ≥ 17

Scheduled run of 2026-09-27. Status: computer-assisted, **Lean-verified** (later scheduled run of 2026-09-27: the
whole corollary, including all 200 certificates, is kernel-checked in `lean/P05Q4/`; see "Lean formalisation" below).
No human review yet. It is **not** part of the
frozen P05 theorem package (`a2b0b34`, `research/P05_EXPERT_REVIEW_PACKET.md`), and that package is unchanged. It is
recorded for the expert reviewer, because it strengthens the headline.

## Statement
**Corollary Q4.** For every n ≥ 17 there is an IRDCS of [1, n] with every modulus ≥ 4. For n ≥ 195, n ≠ 216, one
such IRDCS has every modulus even.

Every class keeps ≥ 2 points and the moduli are pairwise distinct. So the P05 Main Theorem (minimum modulus ≥ 3,
every n ≥ 17) holds with 3 replaced by 4. The threshold 17 cannot be lowered. No IRDCS exists for n ≤ 10 or
12 ≤ n ≤ 16 (P05 §10.2), and the IRDCS of length 11 all have minimum modulus ≤ 3 (Emanuel Ch. 5; re-checked by
exhaustive search in the red-team).

## Proof
Notation and lemmas as in `research/P05_PROOF.md` / `src/p05/construct.py`.

1. **Two-lane lift (the lane lemma with q = 2).** Let ℓ_1 = ⌈n/2⌉ and ℓ_2 = ⌊n/2⌋ be the lane lengths mod 2.
   Suppose one lane length is in dom(M3) and the other in dom(N3). Put M3 on a lane whose length is in dom(M3) and
   N3 on the other lane, and lift both by 2. At n = 215, for example, the lanes have lengths (108, 107), so M3 goes on
   lane 2. The result is a cover of [1, n] with the same hit counts.
   * The lifted M3 moduli are 2m with 3 | m, so they are multiples of 6 and at least 6.
   * The lifted N3 moduli are 2m with 3 ∤ m, so they are not multiples of 3 and at least 4.
   * So the two moduli sets are disjoint, the moduli are distinct within each lane, and every modulus is even and
     at least 4.
2. **Domains**, from the frozen P05 Theorems N and M3 together with the (H) certificates:
   * dom(N3) ⊇ [41, ∞) (Theorem N, from (H-N));
   * dom(M3) ⊇ [98, 107] ∪ [109, ∞) (Theorem M3, from (H-M) and (H-M′)).

   The argument uses only lane lengths ≥ 97.

   For n ≥ 195, the pair {⌈n/2⌉, ⌊n/2⌋} contains an element of dom(M3) and the other element is in dom(N3), unless
   ⌈n/2⌉ = ⌊n/2⌋ = 108, that is, n = 216. So step 1 applies to every n ≥ 195 except 216.
3. **Finite part, 17 ≤ n ≤ 216.** CP-SAT (OR-Tools 9.15, one worker) found an IRDCS with every modulus ≥ 4 at every
   such n; each solved within the 120 s limit (the slowest took 103 s, at n = 189). The certificates are in `results/P05/minmod4/certs/`, with the search
   log in `results/P05/minmod4/search_log.jsonl`. Each certificate was checked by the literal-definition checker
   when it was written.

**Verification.** `python3 results/P05/minmod4/check_q4.py 17 20000` rebuilds each cover (from a certificate for
n ≤ 194 and n = 216, otherwise by step 1). It then checks each cover with its own routine, which shares no code with
`src/p05/families.py`; it still imports `src.p05.construct` to build M3 and N3: exact partition, distinct moduli, min modulus ≥ 4, and ≥ 2 points per class. Run on
2026-09-27: OK for every n in [17, 20000].

An adversarial red-team on the same day found no blocker. It had its own verifier, which imports nothing from
`src/p05`. That verifier re-checked all 200 certificates, and re-checked the lifted covers for every n in
[195, 3000] (only n = 216 has no construction). The red-team's minor findings are applied in this version.

Beyond that range, correctness rests on the proof above and on the frozen (H) certificates. The only new
computational input is the 200 certificates for 17 ≤ n ≤ 216, and only n ≤ 194 and n = 216 are logically needed.

## Lean formalisation (later scheduled run, 2026-09-27)
`lean/P05Q4/` is a Lean 4 package (core only, no Mathlib, toolchain `v4.24.0` as in `lean/P05/`). It depends on the
frozen package `lean/P05/` by path and does not modify it.
* `P05Q4/Lift.lean` proves the two-lane lift `q4_step`: an M3 cover of length ⌈n/2⌉ on the odd lane and an N3 cover
  of length ⌊n/2⌋ on the even lane give an IRDCS of [1, n] with every modulus ≥ 4. It reuses `IsCover`, `lift`,
  `count_lift` and the other lane lemmas of `lean/P05/P05/Core.lean`.
* `q4_from_217` applies it for every n ≥ 217, where ⌈n/2⌉ ≥ 109 and ⌊n/2⌋ ≥ 108 ≥ 41. So the Lean proof uses only the
  frozen N3 bases (41..81) and M3 bases (109..326) of H351. It does **not** use the ten extra M3 certificates
  98..107 that step 2 of the prose proof uses.
* The 200 certificates n = 17..216 (`results/P05/minmod4/Q4_manifest.sha256`, new) are turned into Lean by
  `lean/P05Q4/gen_q4.py`, which checks every SHA-256. They are then checked by `decide +kernel` with the sound
  checker `checkRange` of `Core.lean`, in 20 chunks of 10.
* `P05.mainQ4 : ∀ n, 17 ≤ n → HasQ4 n`, where `HasQ4 n` means that some `L` satisfies `IsCover n L` and every
  modulus in `L` is ≥ 4. `#print axioms` gives `[propext, Classical.choice, Quot.sound]`: no `sorry`, no
  `native_decide`.
* Local build on 2026-09-27: `lake build` succeeded in 2 min 39 s of wall time on 4 cores, after `lean/P05` had been
  built (3 min 53 s). CI: `.github/workflows/p05-q4-lean.yml` (also checks that the generated files match the manifest).

The prose proof above is therefore now machine-checked in a slightly different split: certificates for
17 ≤ n ≤ 216, and the lift for n ≥ 217. The status becomes: **computer-assisted, Lean-verified, pending human
review.** A reviewer still has to read the definition `IsCover` (about 15 lines, shared with the frozen P05
formalisation) and the statement `HasQ4`.

## Why this matters for the P05 paper
* The P05 headline ("minimum modulus ≥ 3 for every n ≥ 17") is not the strongest statement the method gives. A
  referee will ask "why 3?". The reviewer should decide whether the paper states Q4 as the main result or as a
  corollary.
* Q4 uses exactly the frozen N3/M3 machinery plus one extra lane step. It needs no new recursion.
* Prior art. The sources already audited for P05 (MPS 2007/2009, Emanuel 2011/2012, LMT 2012, MathOverflow;
  `research/P05_NOVELTY_MATRIX_EXPERT_2026-09-26.md`) treat large minimum modulus only at particular lengths. Emanuel's Ch. 5 lists the least length
  with minimum modulus M (M = 3..15: 11, 17, 18, 22, …; `research/PRIOR_ART_AUDIT_2026-09-25.md` §3). For M = 4 that
  least length is 17, which agrees with Q4 being sharp at 17. None of these sources states an every-large-n result
  for any M ≥ 3.
* Step 1 is not new as a device. Emanuel's thesis §2.4.0.3 observes that an even IRDCS without modulus 2 splits into
  two IRDCS with disjoint modulus sets, and conversely. What is new is feeding it the all-n families N3 and M3.
* LMT 2012 Conjecture 1 would give minimum modulus 3, not 4, so it does not anticipate Q4. No new web search was
  run for Q4 itself.

## The general question (MPS question (1) for all large n): open

See also `research/P05_LANE_TEMPLATE_BARRIER_2026-09-27.md`: a CP-SAT search over lane templates built from N3/M3 lanes finds none reaching minimum modulus 5 (restricted, `EXPERIMENTAL_SIGNAL`).
Is there, for every M, an N(M) such that every n ≥ N(M) has an IRDCS with minimum modulus ≥ M? That would answer
MPS question (1) in a strong form. We do not know whether N(M) exists for M ≥ 5.

In Q4 the bound 4 comes from the modulus 2 that the N3 recursion always adds, which the lift doubles to 4. A
lift-based proof for M ≥ 5 seems to need an all-n family with no modulus 2 and every modulus prime to 3. We have no
recursion for such a family. (An earlier draft of this section had a counting "obstruction". The red-team showed it
was inconsistent, since Q4 itself fits that model, so it was withdrawn.)

**Data (`EXPERIMENTAL_SIGNAL`, CP-SAT, 60 s per n, no certificates kept):** for M = 5, 6 and 10, every n ≤ 150 was
tested. An IRDCS with minimum modulus ≥ M was found at **every** n from the least length L(M) up to 150, with
L(5) = 18, L(6) = 22 and L(10) = 37. Below L(M) CP-SAT proved infeasibility, and these values agree with Emanuel's
table. The slowest n took 35 s. This suggests (`CONJECTURE`) that, once L(M) is reached, minimum modulus ≥ M is
attainable at every larger length. The obstacle is an infinite construction, not the finite search.

## Artifacts
* `results/P05/minmod4/search_q4.py`: the direct CP-SAT search.
* `results/P05/minmod4/certs/n0017.json` … `n0216.json`, and `search_log.jsonl`.
* `results/P05/minmod4/check_q4.py`: the independent checker for the whole claim.
