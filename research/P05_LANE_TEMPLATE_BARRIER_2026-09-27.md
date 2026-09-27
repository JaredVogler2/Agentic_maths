# P05: why the lane-lifting method stops at minimum modulus 4 (a restricted barrier)

Written in the scheduled run of 2026-09-27 (later run). Status: `EXPERIMENTAL_SIGNAL` together with a short
`PROOF_DRAFT` remark. This note supports the reviewer question "why 4?" in `research/P05_EXPERT_REVIEW_PACKET.md` §11.
It is **not** a dependency of any theorem.

## 1. Lane templates
The P05 constructions and Corollary Q4 (`research/P05_MINMOD4_COROLLARY_2026-09-27.md`, Lean-verified in
`lean/P05Q4/`) all have one shape. Take an exact covering system (ECS) of ℤ by residue classes a (mod d). Each class
of the ECS is used in one of two ways:
* as a **single class**, which becomes one class of the cover;
* as a **lane**, which carries a cover of the lane length from some all-large-n family, lifted by d.

Lemma 2.3 and Lemma 2.6 of `research/P05_PROOF.md` make this a cover of [1, n] for every large n if three conditions
hold: the single classes have pairwise distinct moduli, no single modulus equals a lifted modulus, and the lifted
modulus sets of different lanes are disjoint. Then
* the N3 step is the template {1 mod 2 single, 0 mod 2 N3-lane};
* the M3 step is {0 mod 3 single, 1 mod 3 M3-lane, 2 mod 3 N3-lane};
* Q4 is {1 mod 2 M3-lane, 0 mod 2 N3-lane}.

The minimum modulus of the result is the smallest of two kinds of number: the single moduli, and d·(smallest
modulus of the lane family), taken over all lanes.

## 2. A counting remark (`PROOF_DRAFT`)
Suppose the single classes have distinct moduli. By the Davenport–Mirsky–Newman–Radó theorem, and more precisely
the Znám–Newman theorem, the largest modulus P of an ECS occurs at least p(P) times, where p(P) is the least prime
factor of P. So at least p(P) − 1 classes of modulus P are lanes. Their lifted modulus sets are P·T₁, P·T₂, …, and
these must be disjoint, so the lane types T_i must be pairwise disjoint.

The only all-large-n families available to us with disjoint types are N3 and M3: two families. A template that
uses only them therefore has p(P) ≤ 3, so P = 2^a 3^b.

The same count shows why an **odd** IRDCS family for all large n (Emanuel 2012 found odd IRDCS for 83 ≤ n ≤ 101)
cannot come from a finite system of this kind without new ideas:
* a family whose moduli are all prime to 6 needs a template with p(P) ≥ 5;
* such a template needs at least 4 pairwise disjoint families prime to 6;
* each of those needs 4 more of the same kind, and this regress does not terminate on any finite base.

## 3. Search: no template with N3/M3 lanes reaches minimum modulus 5
`results/P05/minmod4/lane_template_search.py M L…` encodes templates whose moduli all divide L as a CP-SAT model:
* each residue mod L is covered exactly once;
* single classes have pairwise distinct moduli ≥ M;
* N3 lanes have lane moduli d with 2d ≥ M and pairwise distinct 3-adic valuations, and M3 lanes (at most one)
  have 3d ≥ M;
* conflicts are excluded **at the level of types**: a single modulus d is forbidden when d ∈ P·{3 ∤ k ≥ 2} for an
  N3 lane P, or when d ∈ Q·3ℤ for the M3 lane Q; an N3 lane P and the M3 lane Q are forbidden together when
  v₃(P) > v₃(Q).

Results (2026-09-27, OR-Tools 9.15; one worker; 900 s limit per L; every status below is a proof, not a timeout):

| M | L | result |
|---|---|---|
| 3 | 12 | template found: {N3 lane 1 mod 2, M3 lane 0 mod 2} |
| 4 | 12, 36 | templates found (Q4 and variants, e.g. {4 single, 6, 12, 18, N3 lanes at 4, 12, 18, M3 lane at 18}) |
| 5 | 12, 24, 36, 48, 72, 108, 144, 216, 288, 432, 648, 864, 1296 | **INFEASIBLE** |
| 5 | 60, 84, 120, 168, 180, 240, 252, 360, 420, 480, 720 (primes 5 and 7 allowed) | **INFEASIBLE** |
| 6, 8 | 12, 24, 36, 48, 72, 108, 144, 216 | **INFEASIBLE** |

Plain ECS with distinct moduli, except that the largest modulus occurs 2 or 3 times, and with minimum modulus ≥ 3
(every class a single class or a lane of an arbitrary family): **INFEASIBLE** for every L tested. With the largest
modulus twice: L = 12, 24, 36, 48, 72, 96, 144, 216, 288, 360, 432. With it three times: the same L, plus 480 and
720. (This search is not in the repository script; it is the same model without lane types.)

**Interpretation (`EXPERIMENTAL_SIGNAL`).**
* Within the lane-template method, with the two families we can prove for all n, minimum modulus 4 appears to be
  the limit.
* The search is restricted in two ways:
  * conflicts are checked by type, not for the actual covers;
  * only the listed values of L were tested.

  So this is evidence, not a theorem.
* Going further needs a genuinely new family (for example IRDCS with no modulus 2 and no multiple of 3 for all
  large n), or a construction that is not a lane template.
* Direct CP-SAT data (`research/P05_MINMOD4_COROLLARY_2026-09-27.md`) still suggest that minimum modulus ≥ M is
  attainable at every n ≥ L(M), for M = 5, 6 and 10 up to n = 150.

**Follow-up (2026-09-27, evening):** `research/P05_TYPE_SYSTEM_BARRIER_2026-09-27.md` removes the restriction to N3/M3
lanes. It computes the greatest fixed point of self-referential family systems (525 valuation-pattern types, and 875
types that also constrain the residue mod 5; L | 72; drops only on CP-SAT INFEASIBLE). The fixed point contains no type
with minimum modulus ≥ 5.

## 4. Side probe: odd IRDCS
CP-SAT (one worker) re-found an odd IRDCS of length 83 in 241 s. This agrees with Emanuel 2012 that the shortest
odd IRDCS has length 83. At n = 102, just past Emanuel's range 83..101, it was UNKNOWN after 600 s. Extending the
odd range needs an exact-cover engine (DLX) rather than CP-SAT. This is noted as a possible next experiment; no
claim is made.
