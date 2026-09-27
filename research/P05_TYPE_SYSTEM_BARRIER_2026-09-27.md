# P05 / MPS question (1): lane templates with arbitrary self-referential families still stop at minimum modulus 4

Scheduled run of 2026-09-27 (evening). Status: `VERIFIED_FINITE_RESULT` for the stated finite search (CP-SAT, one
solver, INFEASIBLE answers not independently re-proved), plus two short `PROOF_DRAFT` remarks (§4, §5). This note
extends `research/P05_LANE_TEMPLATE_BARRIER_2026-09-27.md` §3. It is **not** a dependency of any theorem, and the
frozen P05 package is unchanged. No human review.

**Question addressed.** MPS question (1) asks whether the least modulus of an IRDCS can be arbitrarily large. The P05
method proves all-large-n statements by lane templates (`research/P05_PROOF.md` Lemmas 2.3 and 2.6). With the two
families we can prove for all n, N3 (no modulus divisible by 3) and M3 (every modulus divisible by 3), it reaches
minimum modulus 4 (Corollary Q4). The earlier barrier search allowed only N3/M3 lanes. The open possibility was a
*new* family with its own recursion, possibly defined together with other new families. This note searches for such
systems of families directly.

## 1. Framework: type systems
A **type** is T = (P, μ): a set P of 2- and 3-adic valuation patterns, and a lower bound μ. The associated family
F(T) says "for every large n there is an IRDCS of [1, n] all of whose moduli have (v₂, v₃) in P and are ≥ μ".
Valuations are capped: v₂ ∈ {0, 1, 2, ≥3} and v₃ ∈ {0, 1, ≥2}.

In the second library a type also carries a set R of nonzero residues mod 5: every modulus is prime to 5 and lies in R
mod 5. Lifting by d multiplies residues by d. For example, doubling swaps the families "≡ ±1 (mod 5)" and "≡ ±2 (mod 5)",
which is a source of disjointness that valuations do not provide.

A **template** for T is an exact covering of ℤ/L (L = 2^a 3^b) by classes r mod d, d ≥ 2. Each class is used in one
of two ways:
* as a *single*, a class of the cover with modulus d. Then d ∈ T.
* as a *lane* carrying a family F(U), lifted by d. Then d·U ⊆ T (cells and residues) and d·μ(U) ≥ μ(T).

Three conditions complete the definition:
* singles are pairwise distinct;
* lifted lane sets d·U are pairwise disjoint;
* no single lies in a lifted lane set.

Since the cofactor prime to 6 (resp. 30) of a modulus is unconstrained, two lifted sets meet exactly when their
shifted cell sets (and residue sets) meet. This is the type-level conflict test of the earlier barrier note.

By the P05 lane lemmas, a template for T whose lanes are families that hold for all large n gives F(T) for all large
n, once finitely many base certificates are supplied. So the families obtainable this way lie in the **greatest fixed
point** of the operator "T has a template all of whose lanes are in the set". Every known P05 construction is a
template in this sense: N3, M3, Q4, and the even-moduli form of Q4.

## 2. Computation
The code is in `results/P05/type_system/`:
* `typesys.py`: valuation types;
* `typesys_q.py`: valuation plus mod-5 residue types;
* `exact_fixpoint.py` and `exact_fixpoint_gen.py`: the fixed-point driver;
* `check_templates.py`: the independent checker.

* **Libraries.**
  * *Valuation library:* all 105 product patterns S₂ × S₃, with S₂ ⊆ {0, 1, 2, ≥3} and S₃ ⊆ {0, 1, ≥2}
    nonempty, and μ ∈ {2, 3, 4, 5, 6}. That gives 525 types.
  * *Residue library:* 25 product patterns, with S₂ ∈ {all, {0}, {≥1}, {1}, {≥2}} and similarly for S₃, times the
    7 cosets of subgroups of (ℤ/5)^× ({1,2,3,4}, {1,4}, {2,3}, {1}, {2}, {3}, {4}), times μ ∈ {2, …, 6}. That gives
    875 types.
* **Templates.** CP-SAT (OR-Tools 9.15, one worker per model, four models in parallel) searches for a template with
  L ∈ {12, 36, 72}. Since 12 | 72 and 36 | 72, this is the same as searching L | 72.
* **Sound drops.** A type is removed only when CP-SAT reports INFEASIBLE for all three L against the currently alive
  set. An UNKNOWN keeps the type alive, and it is retried in the next round.
  * Soundness: the greatest fixed point is contained in the alive set at every round, so no member of it is ever
    proved template-free.
  * At termination every survivor has an explicit template over survivors.
  * An earlier run that also dropped on timeouts (`fp1.*`) reached the same survivor set.

**Results.**

| library | types | rounds | greatest fixed point | largest μ in it |
|---|---|---|---|---|
| valuation | 525 | 9 | 14 types (`fp_exact.txt`) | **4** |
| valuation + residues mod 5 | 875 | 9 | 10 types (`fpq5.txt`), all with R = all residues | **4** |

* The survivors are exactly the variants of the known families:
  * the full family and "no multiple of 3" (N3), each with μ = 2;
  * M3 and its μ = 3 form;
  * several "even" and "v₃-restricted" sub-families;
  * the Q4 family (all moduli, μ = 4) and its all-even form.
* No type with μ ≥ 5 survives. In particular the target (all moduli, μ = 5) has no template over the survivors for
  any L | 72.
* Every residue-restricted type dies. So the mod-5 colouring, although closed under lifting, does not supply new
  self-sustaining families.
* `check_templates.py` re-checks every surviving template without CP-SAT. It checks:
  * the exact covering of ℤ/L;
  * membership of singles and lifted sets, and μ;
  * pairwise disjointness of lifted sets on all explicit moduli ≤ 20,000.

  Output: `valuation library: (14, 4)`, `mod-5 residue library: (10, 4)`.
* Wall time: about 2.5 h on 4 cores for both runs together.

**Interpretation (`EXPERIMENTAL_SIGNAL` beyond the finite statement).** Lane templates cannot reach minimum
modulus 5 through any self-consistent system of families of these shapes, with L | 72:
* valuation patterns in v₂ and v₃;
* optionally, residue cosets mod 5.

This is stronger than the earlier barrier, which fixed the lane families to N3 and M3. It supports the view that
MPS question (1) needs a construction that is not a lane recursion. The limits of the search:
* patterns are products with capped valuations;
* μ ≤ 6;
* L | 72 (in particular no prime ≥ 5 in the template moduli);
* the INFEASIBLE answers come from a single solver.

## 3. What would be needed
In a template the largest modulus P of the covering of ℤ/L occurs at least p(P) times (Znám–Newman), so at least
p(P) − 1 of those classes are lanes with pairwise disjoint types. In the fixed point:
* every type whose pattern forces v₂ = 0 (odd moduli) dies in round 1;
* the only surviving source of disjointness is v₃ = 0 versus v₃ ≥ 1, that is, the N3/M3 split.

A family with μ ≥ 5 would need either lanes lifted by d ≥ 2 that carry μ ≥ 3 families disjoint from one another, or
singles ≥ 5 together with lanes. The search shows that the first option always closes a cycle back to a family that
needs the modulus 2 or 3.

## 4. Remark (`PROOF_DRAFT`): block inflation cannot work
A natural non-lane idea is to inflate a base IRDCS C of [1, n] by a factor k:
* replace the point x by the block B(x) = [k(x − 1) + 1, kx];
* replace each class (a, m) with h points by k classes of moduli km + δ_j, one point in each block of the base
  class.

The fullness conditions reduce to local conditions on the δ_j. With a base whose moduli are pairwise ≥ 2 apart, the
new moduli are automatically distinct across base classes. The minimum modulus grows like k·m_min.

**Obstruction.** For a base class with h ≥ 3 hits, the new classes need k distinct δ_j such that j, j + δ_j, …,
j + (h − 1)δ_j all lie in [1, k], and such that for each t the map j ↦ j + tδ_j is a bijection of [1, k].
* Then (h − 1)|δ_j| ≤ k − 1, which leaves 2⌊(k − 1)/(h − 1)⌋ + 1 possible values.
* For h ≥ 4 that is fewer than k.
* For h = 3 and k even it is k − 1.
* For h = 3 and k odd the values must be all of [−(k−1)/2, (k−1)/2]. Then δ = (k−1)/2 forces j = 1 and
  δ = −(k−1)/2 forces j = k, and both progressions have middle point (k+1)/2. That contradicts bijectivity at t = 1
  when k ≥ 3.

So inflation with one point per block fails for every k ≥ 2 whenever the base has a class with ≥ 3 hits. Every
IRDCS of length n ≥ 29 has one: a 2-hit class has 3m ≥ N, while Theorem LB (`PROOF_DRAFT`) gives a modulus
≤ λN + 2.16 < N/3 for N ≥ 30. A general construction must let classes run across
the blocks of different base classes.

## 5. Remark (`PROOF_DRAFT`): a packing reformulation
Let P(ℓ) be the largest number of IRDCS of [1, ℓ] with pairwise disjoint moduli sets. Lift q such covers onto the q
lanes mod q of [1, qℓ]. The result is an IRDCS with every modulus ≥ 2q (lane lemma).

Hence **sup_ℓ P(ℓ) = ∞ implies a positive answer to MPS question (1).** Two known cases:
* P(ℓ) ≥ 2 for ℓ ≥ 98, ℓ ≠ 108 (N3 and M3), which is Corollary Q4 at even n;
* by the harmonic-sum count (Σ_classes 1/m ≳ 1/2 for every IRDCS), P(ℓ) ≲ 2 ln ℓ, so the covers must be long.

Whether P is unbounded is open here. It is a finite-length packing question, so unlike an all-n family it can be
attacked by search at fixed ℓ.

## Artifacts
`results/P05/type_system/`:
* `fp_exact.log` and `fpq5.log`: every drop with its three CP-SAT statuses;
* `fp_exact.txt` and `fpq5.txt`: the survivors, each with one template;
* `fp_exact.pkl` and `fpq5.pkl`: the pickled survivors and templates;
* `fp1.*`: the first, timeout-dropping run;
* `base.py`: a small CP-SAT base search used for spot checks (§2 of the README).

Reproduce: `python3 exact_fixpoint.py 12,36,72` and `python3 exact_fixpoint_gen.py 12,36,72 typesys_q fpq5 10`
(about 1–1.5 h each on 4 cores), then `python3 check_templates.py`.
