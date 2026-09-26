# P06 notes: the Biane–Cheballah programme, reimplemented and checked

**Status line.** Nothing here is a new bijection, and nothing is claimed as novel. This file reproduces and
checks the published Biane–Cheballah constructions, and reports what they solve, what they reduce the problem
to, which of their printed statements fail as written, and which of their structures bear on k = 3.

* **Written:** 2026-09-26 (12:25–TBD UTC) by the P06 Biane–Cheballah worker, resuming a run that a usage limit
  stopped at 07:54 UTC. Every result file in `results/P06/bc/` was regenerated in one pass with the final module
  (SHA-256 TBD), so all provenance records agree.
* **Labels** are those of `prompts/00_VERIFICATION_PROTOCOL.md`. A finite exhaustive check done by two
  independent implementations is VERIFIED_FINITE_RESULT. A finite check done by one implementation, or any
  statement read as evidence for a conjecture, is EXPERIMENTAL_SIGNAL.
* **Owned files:**
  * `src/p06/biane_cheballah.py`;
  * `tests/p06/test_biane_cheballah.py`;
  * `results/P06/bc/`;
  * this file.

  Used read-only: `src/p06/gogmagog.py`, the Rust checker `verifiers/p06/`, and R1's certificates and code
  (`results/P06/synth/r1/`, `src/p06/synth/r1/`).
* **Conventions:** `research/P06_FROZEN_STATEMENT.md` §1–3. The statistics dictionary is §2.2 below.

---

## 0. Summary

1. **What BC solve** (§4). Every explicit bijection they give has at most two diagonals, except one small table:
   * **right (n,1) and (n,2) trapezoids,** by the CB12 map: the standard procedure plus two repair rules, then
     S. This is, with Bettinelli's map, the published k ≤ 2 case of Zeilberger's problem;
   * **left (n,1) and (n,2) trapezoids** (BC13), a *different* conjecture, since left GOGAm ≠ S(Magog);
   * the **(3,3,3,n) pentagons**, which are 3-row triangles, by a table with one non-standard case;
   * **triangles of size ≤ 4,** and the restrictions of the k ≤ 2 maps to pentagons and rectangles.

   There is nothing for right trapezoids with k ≥ 3. BC14 announced a bijection for the (n,3,3,5) "squares",
   but it was never printed.
2. **What they reduce the problem to** (§3).
   * S (Berenstein–Kirillov toggles) sends Magog to GOGAm, which has an explicit zigzag-inequality description,
     and it preserves right trapezoids. So the (n,k) problem becomes right Gog(n,k) → right GOGAm(n,k).
   * The standard procedure SP subtracts, from each entry, the number of inversions covering it. It is a
     bijection {Gog X : SP(X) is GT} → {GOGAm Y : SP⁻¹(Y) is Gog}.
   * What remains is a bijection between two "defect" sets of equal size: 1, 34, 1222, 59424 triangles for
     n = 4..7, and 1, 33, 675, 13707, 297323 right (n,3) trapezoids for n = 4..8. CB12 builds it for k = 2 by
     step-level repairs.
3. **Reproduced** (VERIFIED_FINITE_RESULT):
   * every printed example (18 checks);
   * S equals RSK evacuation;
   * **CB12 for n ≤ 9** (1,070,324 objects at n = 9): bijection, inverse, rule usage and both statistics;
   * CB12 certificates for n = 3..9, accepted by both the Python and the Rust checker;
   * **R1's independently written CB12 agrees with ours object by object for n = 3..8** (TBD pairs, 0
     disagreements, equal map digests);
   * the left (n,2) map for n ≤ 9, the pentagon table for n ≤ 14, and the inversion–coinversion theorems of
     BC14 and Bia18 for n ≤ 7.
4. **Printed statements that fail** (§6). Six are substantive:
   * the printed inverse of the left (n,2) map has typos, and read literally it fails at n = 4;
   * the CB12 inverse has an unprinted edge case;
   * CB12's "(n,2,k)" restriction is false as printed (a corrected version holds);
   * BC14 Prop. 9.3 is false without the admissibility hypothesis (n = 4);
   * BC14 Prop. 11.5 is false as printed (n = 3); Bia18 corrects it;
   * **BC14 Conj. 8.1 is false in its α part (n = 6).** The journal version silently drops that statistic.
5. **Conjectures** (§5; EXPERIMENTAL_SIGNAL as evidence for them):
   * BC16's refined pentagon conjecture holds for **all 120 parameter sets at n = 8**, one size beyond BC's
     "all parameters ≤ 7", and BC16's two printed samples are reproduced;
   * BC16 Conj. 3.3 and 3.4 hold for n ≤ 8, including BC's printed n = 8 table;
   * BC16's claim that CB12 preserves β holds on all objects for n ≤ 9. No proof is known.
6. **k = 3** (§9).
   * **CB12 keeps SP on the admissible objects only.** On objects whose SP output is GT without being
     admissible, it does something else: 2, 32, 393 and 4481 of them for n = 5..8.
   * **At k = 3 most of BC's features are compatible.** The bottom entry x, the ι-embeddings, the lower-left
     blocks and all pentagon completions are jointly count-compatible for n ≤ 7. CB12 on the embedded (n,2) part
     and the (3,3,3,n) table form a consistent partial map.
   * **BC16's β is the exception.** It cannot be kept together with pentagon compatibility from n = 6, and the
     obstruction is exactly BC's announced (n,3,3,5) squares.
   * **The repair vocabulary is too small.** BC's k = 3 prototype repairs only the middle diagonal, whereas R1
     shows right (n,3) needs a repair of the rightmost diagonal. The BC toolbox is count-consistent at k = 3,
     but its known moves do not suffice.

---

## 1. Sources, and a correction to the repo's bibliography

| key | paper | read |
|---|---|---|
| CB12 | H. Cheballah, P. Biane, *Gog and Magog triangles, and the Schützenberger involution*, Sém. Lothar. Combin. 66 (2012) B66d; arXiv:1105.4986 (v1 only, May 2011) | in full, text and page images |
| BC13 | P. Biane, H. Cheballah, *Gog, Magog and Schützenberger II: left trapezoids*, FPSAC 2013, DMTCS proc.; arXiv:1209.4799 v2 (May 2013) | in full |
| BC14 | P. Biane, H. Cheballah, *Inversions and the Gog-Magog problem*, arXiv:1401.6516 (v1 only, 25 Jan 2014) | in full |
| BC16 | P. Biane, H. Cheballah, *Gog and GOGAm pentagons*, J. Combin. Theory Ser. A 138 (2016) 133–154; author copy hal-01249327 (dated 7 Oct 2015) | in full (HAL copy) |
| Bia18 | P. Biane, *Gog and Magog triangles*, Abel Symposia 13 (2018); hal-01829708 (dated 17 Oct 2017) | in full (HAL copy) |
| Che11 | H. Cheballah, PhD thesis, Paris 13 (2011) | **not read.** The URL printed in BC14's reference [7] returns 404 (checked 2026-09-26); the thesis is not on HAL; a Wayback query was rate-limited (429) and not retried |

The PDFs, extracted text and page images are in the scratchpad (`…/scratchpad/p06_sources/` and
`…/scratchpad/p06_bc/`).

**arXiv:1401.6516 is not the JCTA paper.** `research/P06_FROZEN_STATEMENT.md` (§3, §4.3–4.4) and
`research/P06_TECHNIQUES.md` §2.3 cite "BC16 = arXiv:1401.6516 = JCTA 138 (2016)". arXiv:1401.6516 has a single
version, titled *Inversions and the Gog-Magog problem*. The journal paper *Gog and GOGAm pentagons* is a revised
text whose statements differ. Numbers such as "Conj. 8.1" and "§11" exist only in the arXiv text.

| topic | BC14 (arXiv:1401.6516) | BC16 (JCTA) |
|---|---|---|
| standard procedure lands in GOGAm | Prop. 9.3, stated for **every** Gog triangle (false, §6 E4) | Prop. 5.5, for **admissible** triangles |
| statistics | §8: α (leftmost column), β (X₁₁), γ (rightmost column); Conj. 8.1 | §3.3: α := X₁₁, β := #{X_kk = n} with a path statistic on Magog; Conj. 3.3 (triangles) and 3.4 (trapezoids); an n = 8 table |
| pentagon convention | Def. 6.1: (n,k,l,m) = k left diagonals, l right diagonals, m bottom rows | Def. 4.1: (k,l,m,n) = k right, l left, m rows, with max(k,l) ≤ m ≤ k+l−1 |
| pentagon conjecture | Conj. 7.3, unrefined | Conj. 4.4, refined by the bottom entry x, with numerical evidence (§4.3) |
| inversions and coinversions | §11 (Table 1, Prop. 11.2, Thm 11.3, Prop. 11.5) | absent; it reappears as Bia18 §5, with Prop. 5.5 corrected |
| triangles of size ≤ 4 | — | §5.2.3 |
| CB12 and β | — | §5.1: "it seems also that our bijection has the virtue of preserving the statistic β" |
| (n,3,3,5) "squares" | a bijection is announced, "too long to be reported" | not mentioned |

In the code, `[BC14]` always means the arXiv text and `[BC16]` the journal text.

## 2. Coordinates and statistics

### 2.1 Coordinates

BC use Gelfand–Tsetlin (GT) indexing: X_{i,j} with n ≥ i ≥ j ≥ 1, row i = n on top, interlacing
X_{i+1,j} ≤ X_{i,j} ≤ X_{i+1,j+1}. A fixed j is a NW–SE diagonal (j = 1 is the leftmost); a fixed i−j is a
SW–NE diagonal (i−j = 0 is the rightmost).

| object | BC definition | canonical (Zeilberger) coordinates |
|---|---|---|
| Gog triangle | GT, strictly increasing rows, top row 1..n | a_{r,·} = row r from the top: X_{i,j} = a_{n+1−i,j} |
| **left** (n,k) Gog trapezoid | the k leftmost NW–SE diagonals (j ≤ k) | **our Gog(n,k), literally** |
| **right** (n,k) Gog trapezoid | the k rightmost SW–NE diagonals (i−j ≤ k−1); canonical completion X_{i,j} = j for i−j ≥ k | ρ(our Gog(n,k)), where ρ(X)_{i,j} = n+1−X_{i,i+1−j} is the vertical mirror of the ASM |
| Magog triangle | GT of positive integers with X_{j,j} ≤ j | c_{r,s} = X_{s+r−1,s} |
| right (n,k) Magog trapezoid | X_{i,j} = 1 for i−j ≥ k | our Magog(n,k), literally (first k rows) |
| GOGAm triangle | GT triangle X with S(X) Magog | — |
| right (n,k) GOGAm trapezoid | S of a completed right Magog (n,k) trapezoid | — |
| left (n,k) GOGAm trapezoid | the k leftmost NW–SE diagonals of a GOGAm triangle | **not** an S-image of Magog trapezoids |

Zeilberger's (n,k) problem is therefore right Gog (n,k) ↔ right Magog (n,k). Left trapezoids and pentagons are
BC's own, different conjectures (frozen §8.4).

### 2.2 Statistics dictionary

The same letters mean different things in different BC papers. Below, **x** and **b** are our names.

| our name | Gog side | in canonical Gog(n,k) | Magog side | papers |
|---|---|---|---|---|
| **x** | X₁₁ of the right-frame (completed) object | n+1−d_{n,1} | Σ_j X_{n,j} − Σ_j X_{n−1,j}, which equals X₁₁ of S(Magog) | CB12 §3.5.3; BC14 β; BC16 α; Bia18 β; frozen β_G/β |
| **b** | #{k : X_{k,k} = n} (right frame) | #{r : d_{r,1} = 1} = Krattenthaler's t(d) | the path statistic of BC16 §3.3.2 | BC14 γ; BC16 β |
| α₁₄ | #{k : X_{k,1} = 1} (left frame) | — | α_GOGAm of S(Magog), BC14 §8.1 | BC14 α (dropped in BC16) |
| μ, ν | numbers of inversions X_{i,j} = X_{i+1,j} and coinversions X_{i,j} = X_{i+1,j+1} | — | — | BC14 §11, Bia18 §5 |

**ASM readings** (checked for n ≤ 7 with BC's Gog ↔ ASM correspondence, CB12 §2.2.1):
* X₁₁ is the column, from the left, of the 1 in the bottom row;
* #{k : X_{k,k} = n} is the row, from the top, of the 1 in the rightmost column;
* #{k : X_{k,1} = 1} is the row, from the top, of the 1 in the leftmost column.

So (x, b) is a pair of adjacent boundary statistics of the ASM. μ is the exponent i(M) of Bia18 (3.1): the
λ-determinant expansion Σ_M (1+λ)^{#(−1)} λ^{μ} Π A_{ij}^{M_{ij}}, computed by λ-Dodgson condensation, holds
symbolically for d ≤ 4 (`scratchpad/p06_bc/lambda_det.py`).

## 3. What they reduce the problem to

**Step 1: Schützenberger (S).** S is transported to GT patterns by the Berenstein–Kirillov formula
S = ω₁ω₂⋯ω_{n−1}, ω_j = s_j s_{j−1}⋯s₁, where the toggle s_k reflects each X_{k,j} in the interval given by its
four neighbours. GOGAm := S(Magog). CB12 Lemma 1 gives the right diagonal of S(X) as a maximum over zigzag
paths, and Prop. 1 turns it into an explicit description: X is GOGAm iff it is GT, X_{n,n} ≤ n, and every
zigzag sum ending on SW–NE diagonal n−k is ≤ k. S keeps the entries X_{i,j} = 1 with i−j ≥ k equal to 1, so it
maps right Magog (n,k) trapezoids onto right GOGAm (n,k) trapezoids. **The (n,k) problem becomes: an explicit
bijection from right Gog (n,k) to right GOGAm (n,k) trapezoids; composing with S finishes.** For k = 2 the
GOGAm inequalities are CB12 §3.2; for k = 3 they are the four families (I0)–(I3) of `P06_SYNTH_R1.md` §3.

S alone does not relate the two families. Gog ∩ Magog is the single triangle X_{i,j} = j, so S(Gog_n) ∩ GOGAm_n
is a single triangle too; we observed this for n ≤ 7.

What we checked about S (VERIFIED_FINITE_RESULT):
* the Berenstein–Kirillov formula equals an independent RSK-evacuation implementation on all Magog and Gog
  triangles for n ≤ 6, and on 400 random GT triangles;
* S is an involution and fixes the top row (n ≤ 7);
* Lemma 1 (the right diagonal of S(X)) and X₁₁(S(X)) = top-row difference hold (n ≤ 7);
* Prop. 1 agrees with "S(X) is Magog" on every GT triangle with entries in [1,n] for n ≤ 5 (4, 35, 672 and
  28314 triangles), and the set it defines is S(Magog);
* S preserves the ones region (n ≤ 6, all k).

**Step 2: the standard procedure (SP).** For each inversion (X_{i,j} = X_{i+1,j}), subtract 1 from every entry
it covers, i.e. the entries up-right of it on its SW–NE diagonal. The inversions are scanned NW–SE diagonal by
diagonal from the right, each from NW to SE; X is *admissible* when every intermediate array is GT.
* SP is a bijection of integer arrays of triangular shape. Its inverse reads the inversions diagonal by diagonal
  from the left, adding back (checked on random arrays; exact by construction).
* For a Gog triangle X, SP(X) = X − c always satisfies the zigzag inequalities (the proof of BC16 Prop. 5.5 uses
  nothing else), so **SP(X) is GOGAm iff SP(X) is GT**. We found no GT output outside GOGAm (n ≤ 7).
* Hence SP is a bijection {X ∈ Gog : SP(X) is GT} → {Y ∈ GOGAm : SP⁻¹(Y) ∈ Gog}. The two complements, the
  "defect" sets, have equal sizes.
* All permutation matrices are admissible (BC14 Prop. 9.4 = BC16 Prop. 5.6).

| n | Gog triangles | admissible | SP(X) is GT | defects (triangles) | permutations, all admissible |
|---|---|---|---|---|---|
| 2 | 2 | 2 | 2 | 0 | 2 |
| 3 | 7 | 7 | 7 | 0 | 6 |
| 4 | 42 | 41 | 41 | 1 | 24 |
| 5 | 429 | 392 | 395 | 34 | 120 |
| 6 | 7436 | 6021 | 6214 | 1222 | 720 |
| 7 | 218348 | 146900 | 158924 | 59424 | 5040 |

(VERIFIED_FINITE_RESULT; `standard_procedure.json`. On the GOGAm side the reverse-admissible counts equal the
admissible ones, and SP⁻¹(Y) is Gog for exactly as many Y as SP(X) is GT.)

**So BC reduce the problem to repairing SP on the defect set,** and CB12 does exactly that for right (n,2)
trapezoids with two extra rules. Their general conjecture (CB12 §2.5, Conjecture 1) asks for a Gog → Magog
bijection of triangles that maps (n,k) trapezoids to (n,k) trapezoids for every k, "obtained in two steps,
first by making a modification of a Gog triangle, based on its inversion pattern, then by applying the
Schützenberger involution".

**A second, auxiliary family of conjectures** (BC13, BC14, BC16) replaces the right trapezoids by left
trapezoids, rectangles and pentagons. It is suggested by the fact that the known bijections restrict to these
shapes. The left GOGAm objects are not S-images of Magog trapezoids ("this subset does not have a simple direct
characterization", BC14 §7), so these conjectures do not reduce P06.

## 4. What is solved (explicit bijections) and what we verified

| # | result | source | proof in the source | our exhaustive check |
|---|---|---|---|---|
| S1 | right (n,1): SP is a bijection onto right GOGAm (n,1) | CB12 §3.5.1 | yes (as a special case of CB12) | n ≤ 7: only rules (i),(ii) fire, and CB12 = SP |
| S2 | right (n,2): the CB12 map, then S | CB12 §3 | yes | n ≤ 9, both checkers, and object-by-object agreement with R1's independent implementation for n ≤ 8 (§8) |
| S3 | CB12 preserves x | CB12 §3.5.3 | yes | n ≤ 9 |
| S4 | CB12 preserves b | BC16 §5.1, "verified on a number of examples, but we do not have a proof" | **no** | n ≤ 9, all objects (EXPERIMENTAL_SIGNAL as evidence) |
| S5 | CB12 restricts to (2,l,m,n) pentagons (minimal completions) | BC16 §5.1, BC13 §4.4 | "details … cumbersome", omitted | n ≤ 7, every (l,m) |
| S6 | CB12 restricts to "(n,2,k) trapezoids" | CB12 §3.5.2 | no | **false as printed** (§6 E3); a corrected version holds for n ≤ 7 |
| S7 | left (n,1): identity | BC13 §4.1 | trivial | — |
| S8 | left (n,2): the "sliding" map | BC13 §4.2, BC14 §9.2, BC16 §5.5 | forward yes; inverse "left to the reader" | n ≤ 7 onto the S-based left GOGAm set; n ≤ 9 onto the (9.1)–(9.2) set; the printed inverse has typos (§6 E1) |
| S9 | the left (n,2) map preserves x and the number of inversions on the first diagonal | BC13 §4.2.4, §4.2.6 | yes (x); remark | n ≤ 9 (x), n ≤ 7 (inversions) |
| S10 | the left map restricts to (k,2,m,n) pentagons | BC16 §5.5 | "left to the interested reader" | n ≤ 7 |
| S11 | left and right maps coincide on (n,2,2) rectangles | BC13 §4.4 | "one can check" | n ≤ 7 (7, 28, 72, 150, 275 rectangles, 0 disagreements) |
| S12 | the (3,3,3,n) pentagon table (8 inversion patterns; 7 are SP, one exception) | BC14 §10, BC16 §5.3 | "straightforward, but tedious", omitted | n ≤ 14 (bijection, explicit inverse); the printed Gog/GOGAm characterisations equal the restriction sets for n ≤ 7 |
| S13 | triangles of size ≤ 4: SP plus one exceptional pair; preserves (x, b) | BC16 §5.2.3 | by inspection | yes |
| S14 | Bia18's toy map on the two bottom rows (SP, then S on a 2-row triangle) | Bia18 §4.3 | "left to the reader" | bijection and statistic, n ≤ 12 |
| S15 | (n,3,3,5) "squares" | BC14 §10 | **announced, not printed** | cannot be checked |

**Non-bijective results about inversions** (BC14 §11 = Bia18 §5), all VERIFIED_FINITE_RESULT for n ≤ 7:
* **Thm 11.3.** A Gog triangle with μ inversions and ν coinversions exists iff (μ,ν) ∈ A_n = ∪_k A_{n,k}. At
  each corner (k(k+1)/2, (n−k−1)(n−k)/2) there is exactly one such triangle (the "diamond" of (11.5)–(11.7)),
  with bottom entry n−k.
* **Prop. 11.2** (a determinant from Behrend–Di Francesco–Zinn-Justin) equals the enumerated generating function
  Σ x^ν y^μ.
* **Table 1** (n = 3, 4) is reproduced. The distribution is symmetric, and its antidiagonal is Mahonian.
* **#(−1) = n(n−1)/2 − μ − ν**, and **Σ_{i<k, j>l} A_{ij}A_{kl} = μ + #(−1)** for the ASM A of X.
* **Prop. 11.5** holds in Bia18's corrected "at most" form. The arXiv form is false (§6 E5).

**Other structural claims checked** (n ≤ 6 or 7):
* BC13 Prop. 2.5 and 2.9: the left Gog and left GOGAm minimal completions are the fibre minima, and are
  Gog/GOGAm.
* BC13 Lemma 2.10 (the ones region) and BC13 Prop. 4.3.
* BC16 Prop. 4.2: the pentagon completion is GOGAm, for every pentagon of every GOGAm triangle.
* BC13 (21)–(22) = BC14 (9.1)–(9.2) characterise left GOGAm (n,2) trapezoids (n ≤ 7, against the S-based set).

## 5. Conjectures: statements and our checks

| conjecture | statement | status in the literature | our check |
|---|---|---|---|
| CB12 Conj. 1 | a Gog → Magog bijection of triangles mapping (n,k) trapezoids to (n,k) trapezoids for all k | open as an explicit construction | an abstract such bijection exists by Zeilberger (nested families of equal sizes); the content is the explicit, "natural" map, so there is nothing to count |
| BC13 Conj. 3.2 = BC14 Conj. 7.2 = Bia18 Conj. 4.6 | #left Gog (n,k) = #left GOGAm (n,k) | open for k ≥ 3 (bijective for k ≤ 2) | holds for n ≤ 8, all k |
| BC13 Conj. 4.4 = BC14 Conj. 9.5 = Bia18 Conj. 4.9 | the same, refined by the bottom entry | open for k ≥ 3 | holds for n ≤ 8, all k |
| BC13 Conj. 4.7 | rectangles, Gog vs GOGAm | open | holds for n ≤ 8 (rectangles are the pentagons with m = k+l−1) |
| BC14 Conj. 7.3 = Bia18 Conj. 4.8 | pentagons, unrefined | open (Gangl 2025: "still an open problem") | holds for n ≤ 8 |
| **BC16 Conj. 4.4** | (k,l,m,n) Gog and GOGAm pentagons with bottom entry x are equinumerous | open; BC checked all parameters ≤ 7 | **holds for all 120 parameter sets at n = 8** (TBD s, C helper), and for n ≤ 7 in both implementations; BC16 §4.3's printed samples (5,4,7,7) and (5,3,6,9) are reproduced on both sides |
| **BC14 Conj. 8.1** | α, β, γ are "equienumerated" on Gog, Magog and GOGAm triangles | open | **the α part is false at n = 6** (§6 E6); β and γ hold for n ≤ 8, jointly |
| BC16 Conj. 3.3 | (x, b) jointly on triangles | open; BC checked n ≤ 14 | holds for n ≤ 8; BC16's printed n = 8 table reproduced on both sides |
| BC16 Conj. 3.4 | (x, b) jointly on (n,k) trapezoids | open; BC checked n, k ≤ 14 | holds for n ≤ 8, all k |
| BC16 §5.1 remark | CB12 preserves b | no proof | all objects, n ≤ 9 |

TBD: exact counts/timings.

## 6. Errata and discrepancies found

Each item gives the printed text, the evidence, and what holds instead. E1–E6 matter for anyone reimplementing
BC; E7–E11 are minor.

**E1. The inverse of the left (n,2) map** (BC13 §4.2.5 = BC14 §9.2.5 = BC16 §5.5.2). The printed inverse
step is:
* Y^{(l−1)}_{i,1} = Y^{(l)}_{i,1} for n ≥ i ≥ ι_l+1 and **p ≥ i**;
* Y^{(l−1)}_{i,1} = Y^{(l)}_{i−1,1} for ι_l ≥ i ≥ p;
* Y^{(l−1)}_{i,2} = Y^{(l)}_{i,2} for n ≥ i ≥ ι_l+2 and p−1 ≥ i;
* Y^{(l−1)}_{i,2} = **X^{(l)}_{i,2} − 1** for ι_l+1 ≥ i ≥ p.

The last line must read Y^{(l)}_{i,2} **+ 1**, since the forward step subtracted 1 on that block. The first
range must read **p−1 ≥ i**; as printed it overlaps the second line at i = p. Taken literally (with +1, and
the unchanged part written last), the inverse fails from n = 4. The smallest case: the left (4,2) trapezoid
1 2 / 1 3 / 2 3 / 2 maps to 1 1 / 1 2 / 1 2 / 2, and the literal inverse returns 1 2 / 1 3 / 1 3 / 2. With both
corrections the inverse recovers every object for n ≤ 9. We read p as the smallest index with
Y_{p,2} = Y_{ι_l+1,2}; the printed subscript "il+1" is ambiguous.

**E2. An unprinted case of the CB12 inverse** (CB12 §3.4.1). To separate (iiib) from (ivb), the inverse uses
l = 1 + max{j : v′_{k−j} = n−k} and compares v′_{k−l} + l with u′_k. When v′₁ = … = v′_k = n−k, the entry
v′_{k−l} = v′₀ does not exist. Rule (ivb) always leaves v′_{k−l} = v_k − l > n−k with k−l ≥ 1, so this
configuration can only come from (iiib), and both independent implementations choose (iiib) there (R1:
"v′_{t−l} treated as +∞"). With this convention the inverse is exact for n ≤ 9. CB12's in-proof claims also
hold on every object for n ≤ 9: every intermediate triangle is GT, (iiib) always finds a pair v_j = u_j, and
{i : v_{k−i} ≤ v_k − i} is an initial segment in (ivb). The implementation raises an error otherwise.

**E3. CB12 §3.5.2, "(n,2,k) trapezoids", is false as printed.** The Gog family is defined by X_{j,j} = n for
j ≥ k and X_{j,j−1} = max(X_{k,k−1}, j−1) for j ≥ k; the Magog family by X_{i,j} = 1 for j ≤ k. The paper
claims CB12 restricts to a bijection between them. The two families do not even have the same size:

| n | k = 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| 4, Gog | 1 | 9 | 28 | 35 | | | |
| 4, Magog | 35 | 16 | 4 | 1 | | | |
| 7, Gog | 1 | 27 | 275 | 1525 | 5247 | 11341 | 12935 |
| 7, Magog | 12935 | 6841 | 2341 | 532 | 77 | 7 | 1 |

No re-indexing k ↦ n+1−k matches either. What does hold (n ≤ 7): CB12 maps {right Gog (n,2) : X_{i,j} = j for
j ≤ k} onto {right GOGAm (n,2) : X_{i,j} = 1 for j ≤ k}. Both have #(n−k,2) elements. These are the (n−k,2)
objects padded by k minimal NW–SE diagonals, on which CB12 fires rule (i) k times.

**E4. BC14 Prop. 9.3 is false** ("Let X be a Gog triangle of size n, then the triangle obtained by applying the
standard procedure to X is a GOGAm triangle"). At n = 4, X = 1 2 3 4 / 1 3 4 / 2 3 / 2 gives
SP(X) = 1 1 3 2 / 1 3 2 / 2 2 / 2, which is not GT. BC16 Prop. 5.5 adds the hypothesis "admissible". The proof
shows the zigzag inequalities for every Gog triangle, so the sharp statement is "SP(X) is GOGAm iff SP(X) is
GT". That is consistent with our data: no GT output is outside GOGAm (n ≤ 7), and 3, 193 and 12024
non-admissible triangles at n = 5, 6, 7 still have GOGAm outputs.

**E5. BC14 Prop. 11.5 is false; Bia18 Prop. 5.5 is its correction.** BC14 states that LX has exactly
m−n+k+1 coinversions and RX exactly l−k inversions. At n = 3, X = 1 2 3 / 1 2 / 2 has k = 2 and (μ,ν) = (2,1),
and LX = 1 2 / 1 has ν = 0, not m−n+k+1 = 1. Bia18 states "at most", with the footnote "In the first version of
this paper the statement of this proposition was incorrect". The "at most" form holds for both L and R, n ≤ 7,
and so does Thm 11.3.

**E6. BC14 Conj. 8.1, α part, is false at n = 6.** α_Gog = #{k : X_{k,1} = 1} has the refined-ASM
distribution. α_GOGAm (BC14 §8.1: l := #{i : X_{i,1} = 1}; then l−1 if some inversion (n−l+k, k+1),
1 ≤ k ≤ l−1, exists, else l) does not, on GOGAm = S(Magog):

| n | α on Gog triangles | α on GOGAm triangles |
|---|---|---|
| 6 | 429 1287 2002 2002 1287 429 | 429 **1277 2012** 2002 1287 429 |
| 7 | 7436 26026 47320 56784 47320 26026 7436 | 7436 **25329 47475 57326** 47320 26026 7436 |

* The two agree for n ≤ 5.
* All 72 nearby re-readings we tried also fail by n = 6: shifting the inversion cell by ±1 in either index,
  changing the range of k, or using coinversions (`scratchpad/p06_bc/alpha_variants.py`).
* BC16 drops this statistic. Its Conj. 3.3 keeps only (x, b), which holds for n ≤ 8.
* The finite counterexample is VERIFIED_FINITE_RESULT: S is cross-checked against RSK evacuation, and the
  statistic is implemented twice.

**E7.** Bia18 §5.3.4, right standardization: "X_{n,j} = X_{n−p_j, j+1−p_j} = j+1" should read X_{n−1,j}, as in
BC14 §11.3.4, since X_{n,j} = j. We implement BC14's version, which reproduces the printed example.

**E8.** BC14 §6: "if m ≥ k+l+1 then the pentagon is a rectangle". It should be k+l−1, as in Bia18.

**E9. CB12 Remark 1** says the Gog inversions equal "the number of inversions of its associated ASM, as defined
by Mills, Robbins, Rumsey". Take the usual I(A) = Σ_{i<k, j>l} A_{ij}A_{kl} and let N(A) be the number of −1
entries.
* I(A) = μ(X) + N(A) for every X with n ≤ 7.
* The expansion det_λ = Σ (1+λ)^{N} λ^{μ} Π A^{M} holds symbolically for d ≤ 4 (§2.2). It is the
  Robbins–Rumsey form λ^{I}(1+λ^{−1})^{N} rewritten, since I − N = μ.

So the remark is exact for permutation matrices, and in general for I − N, which is Bia18's i(M). We could not
read MRR83 (see the frozen statement) to see which normalisation it calls "inversions".

**E10. This repo's bibliography.** The frozen statement and the techniques survey conflate arXiv:1401.6516 with
the JCTA paper (§1). The frozen statement's "BC16 §8.2" for the apex statistic is BC14 (arXiv) §8.2.

**E11.** BC16 §5.1 says CB12 "seems" to preserve β, without a proof. It does on every object for n ≤ 9
(EXPERIMENTAL_SIGNAL). A proof would be a small new lemma; we did not attempt one.

## 7. Worked examples

Triangles are written top row first, rows separated by " / ". All examples are recomputed by
`run_examples()` or by the checks named, and they agree with the printed figures.

**7.1 n = 3, the whole bijection (BC16 §5.2.3).** All 7 Gog triangles are admissible, so SP followed by S is a
bijection onto Magog. It preserves (x, b).

| Gog | SP → GOGAm | S → Magog | canonical Magog rows | (x, b) |
|---|---|---|---|---|
| 1 2 3 / 1 2 / 1 | 1 1 1 / 1 1 / 1 | 1 1 1 / 1 1 / 1 | 111 / 11 / 1 | (1,1) |
| 1 2 3 / 1 2 / 2 | 1 1 2 / 1 2 / 2 | 1 1 2 / 1 1 / 1 | 112 / 11 / 1 | (2,1) |
| 1 2 3 / 1 3 / 1 | 1 1 2 / 1 2 / 1 | 1 1 2 / 1 2 / 1 | 122 / 11 / 1 | (1,2) |
| 1 2 3 / 1 3 / 2 | 1 1 3 / 1 3 / 2 | 1 1 3 / 1 2 / 1 | 123 / 11 / 1 | (2,2) |
| 1 2 3 / 1 3 / 3 | 1 1 3 / 1 3 / 3 | 1 1 3 / 1 1 / 1 | 113 / 11 / 1 | (3,3) |
| 1 2 3 / 2 3 / 2 | 1 2 2 / 2 2 / 2 | 1 2 2 / 1 2 / 1 | 122 / 12 / 1 | (2,2) |
| 1 2 3 / 2 3 / 3 | 1 2 3 / 2 3 / 3 | 1 2 3 / 1 2 / 1 | 123 / 12 / 1 | (3,3) |

**7.2 The standard procedure, admissible case (BC16 §5.2.2).** X = 1 2 3 4 / 1 3 4 / 1 3 / 2 has inversions,
in scan order, (2,2), (3,1), (2,1). The three steps give
1 2 3 3 / 1 3 3 / 1 3 / 2, then 1 1 3 3 / 1 3 3 / 1 3 / 2, then 1 1 2 3 / 1 2 3 / 1 3 / 2. The result is GOGAm,
and S sends it to the Magog triangle 1 1 2 3 / 1 2 2 / 1 2 / 1.

**7.3 The first defect, and how CB12 repairs it.** The unique non-admissible Gog triangle of size 4 is
X = 1 2 3 4 / 1 3 4 / 2 3 / 2, with inversions (2,2), (3,1), (1,1).
* The third step gives 1 1 3 2 / 1 3 2 / 2 2 / 2, which is not GT (E4).
* X is the canonical completion of the right (4,2) Gog trapezoid of the canonical Gog trapezoid
  d = 12 / 12 / 23 / 3. CB12 applies rules (ii), (iiia) and (iiib) at steps 1–3. Its output is the right GOGAm
  trapezoid 1 1 2 2 / 1 2 2 / 1 2 / 2, which is BC16's unique non-admissible GOGAm triangle of size 4.
* S gives 1 1 2 2 / 1 1 2 / 1 2 / 1, i.e. canonical Magog c = 1222 / 112.
* So BC16's n = 4 triangle bijection is CB12 on (4,2) trapezoids. It preserves x = 2 and b = 2.

**7.4 A cascade (rule (ivb)), first at n = 6.** d = 12 / 12 / 12 / 23 / 34 / 3.
* In CB12's diagonal coordinates, u = (6,6,6,5,4,4) and v = (·,5,5,5,4,3). The rules at steps 1–5 are
  (ii), (iva), (iiia), (iiib), (ivb).
* The output diagonals are α = (4,4,4,4,4,4) and β = (·,4,4,4,2,1).
* The completed right GOGAm trapezoid is 1 1 1 1 4 4 / 1 1 1 4 4 / 1 1 4 4 / 1 2 4 / 1 4 / 4. Its S-image has
  canonical rows c = 113444 / 11114.
* Plain SP would give the non-GT 1 1 1 1 5 4 / 1 1 1 5 4 / 1 1 5 4 / 1 4 4 / 3 4 / 4.
* x = 4 and b = 3 are preserved.

**7.5 The left (7,2) map (BC13 §4.3 = BC14 §9.3 = BC16 §5.6).** X = 1 2 / 1 2 / 1 4 / 2 4 / 3 4 / 3 4 / 3
(rows (X_{i,1}, X_{i,2}) from i = 7 down). The inversions of the first diagonal are i = 6, 5, 2, 1:

| step | (i_l, m) | trapezoid |
|---|---|---|
| 1 | (6, 7) | 1 1 / 1 2 / 1 4 / 2 4 / 3 4 / 3 4 / 3 |
| 2 | (5, 6) | 1 1 / 1 1 / 1 4 / 2 4 / 3 4 / 3 4 / 3 |
| 3 | (2, 5) | 1 1 / 1 1 / 1 3 / 1 3 / 2 3 / 3 4 / 3 |
| 4 | (1, 2) | 1 1 / 1 1 / 1 3 / 1 3 / 2 3 / 3 3 / 3 |

These are the printed intermediate trapezoids. The corrected inverse (E1) recovers X; the literal one does not.

**7.6 The exceptional pentagon (BC14 §10 = BC16 §5.3).** The size-3 triangle is a d f / b e / c. Take the Gog
pentagon 1 3 4 / 2 3 / 2 at n = 4: e = d and c = b, with b > a, which is pattern 011.
* SP would give the non-GT 1 3 2 / 2 2 / 2.
* The table gives a, d−1, f−2 / a, d−1 / b = 1 2 2 / 1 2 / 2, whose pattern is 110.
* The other seven patterns are SP. Our check confirms this for n ≤ 14: pattern 011 never agrees with SP, and
  all others always do.

**7.7 Bia18's toy map (§4.3).** The bottom two rows (a b / c) of a Gog triangle, 1 ≤ a ≤ c ≤ b ≤ n and a < b,
map to the top-right corner (a′ b′ / c′) of a Magog triangle whose other entries are 1:
(a, b, a+b−c) if a < c, and (a, b−1, b−1) if a = c. It sends c = x to a′+b′−c′. It is literally "SP on the
2-row triangle, then the toggle s₁ = S" (checked, n ≤ 12). This is the smallest instance of the BC strategy.

## 8. The CB12 certificates, both checkers, and agreement with R1

Our CB12 implementation (`cb12_forward_uv`, `cb12_inverse_uv`) was written from CB12 §3.3–3.4. R1's
(`src/p06/synth/r1/cb12.py`) was written independently from the same pages, in different coordinates.
`check_cb12_certificates` writes our certificate in the `p06-gogmagog-bijection-v1` format and checks it three
ways:
* **Python checker** (`gogmagog.check_certificate`): definition-level validity, no repeats, the DP counts, the
  enumerated sets, and our forward and inverse maps evaluated on every pair, in two orders;
* **Rust checker** (`p06_verify check --convention zeilberger`): independent validators and counters;
* **against R1**, where R1's certificate exists (n ≤ 8): a Python object-by-object comparison of the two maps,
  and the Rust `--compare`.

TBD table.

The rule usage agrees with R1's for every n = 3..8:

| n | (i) | (ii) | (iiia) | (iiib) | (iva) | (ivb) |
|---|---|---|---|---|---|---|
| 3 | 3 | 6 | 1 | 0 | 1 | 0 |
| 4 | 13 | 34 | 10 | 1 | 14 | 0 |
| 5 | 72 | 218 | 84 | 13 | 141 | 0 |
| 6 | 473 | 1593 | 710 | 136 | 1296 | 2 |
| 7 | 3522 | 12934 | 6276 | 1372 | 11778 | 58 |
| 8 | 28859 | 113944 | 58338 | 13969 | 109406 | 1089 |
| 9 | 254978 | 1070323 | 568280 | 145460 | 1052388 | 17080 |

The n = 9 row is ours only. Each entry is the number of objects that use the rule at least once.

**Verdict on the two implementations:** TBD.

## 9. Which structures bear on k = 3

BC never attempted right (n,3) trapezoids in print. The only k = 3-flavoured objects they treat are the
(3,3,3,n) pentagons, which are 3-row triangles, and the announced (n,3,3,5) squares. Below, each BC structure is
tested as a constraint on a hypothetical right (n,3) bijection. The companion study of CB12-type repair rules
at k = 3 is `research/P06_SYNTH_R1.md`; its main results are summarised in §9.3 and not repeated.

### 9.1 The standard procedure on right (n,k) trapezoids

VERIFIED_FINITE_RESULT; `sp_right_trapezoids.json`. SP maps the completed part to 1s and the right part only
depends on the right part, so it is a map on right trapezoids. In every case:
* no GT output lies outside GOGAm;
* SP is injective on the GT outputs;
* the GOGAm trapezoids it misses ("holes") are exactly as many as the defects.

| n | k | objects | admissible | SP output GT | defects = holes |
|---|---|---|---|---|---|
| 5 | 2 | 219 | 206 | 208 | 11 |
| 5 | 3 | 387 | 351 | 354 | 33 |
| 5 | 4 | 429 | 392 | 395 | 34 |
| 6 | 2 | 1594 | 1458 | 1490 | 104 |
| 6 | 3 | 4862 | 4041 | 4187 | 675 |
| 6 | 4 | 7007 | 5629 | 5819 | 1188 |
| 7 | 2 | 12935 | 11563 | 11956 | 979 |
| 7 | 3 | 76505 | 58554 | 62798 | 13707 |
| 7 | 4 | 166296 | 114205 | 124176 | 42120 |
| 8 | 2 | 113945 | 99976 | 104457 | 9488 |
| 8 | 3 | 1426308 | 1015837 | 1128985 | 297323 |

For k = 1, SP is a bijection (n ≤ 8). The k = 3 defect counts 1, 33, 675, 13707, 297323 (n = 4..8) reproduce
R1's |D_n| (`P06_SYNTH_R1.md` §4.1) with independent code. The GT counts reproduce `P06_TECHNIQUES.md` §2.2.

**How CB12 uses SP (k = 2).** CB12 agrees with SP on exactly the admissible objects, the ones where every
intermediate triangle in BC's scan order is GT. It does **not** agree with SP on all objects whose final SP
output is GT: on 2, 32, 393 and 4481 such non-admissible objects (n = 5..8) its output differs. So the domain on
which a CB12-type map keeps SP is admissibility, a sequential notion, not "SP(X) is GT". R1's step-level model
(§1 of R1) has this form. R1's "global model" (SP kept on every object with a GT output, §6.5(c) of R1) is
stricter than what CB12 itself does at k = 2, so its window lower bounds apply to that model only. R1 says as
much ("tied to CB12's structural assumption").

### 9.2 Which BC-type features a right (n,3) bijection can preserve simultaneously

Take a set of features f on right Gog (n,k) trapezoids with matching features f′ on right GOGAm (n,k)
trapezoids. A bijection with f′(Φ(X)) = f(X) for all X exists iff the joint distributions of f and f′ agree.
So comparing distributions is an exact test (`check_k_constraints`). The features are the ones CB12 respects at
k = 2:
* **x**: the bottom entry X₁₁ (proved for CB12).
* **b**: BC16's β (CB12, n ≤ 9).
* **e**: the embedded (n,j) objects, j < k, with the last k−j SW–NE diagonals at their minimum (Gog: X_{i,j} = j;
  GOGAm: 1). In canonical coordinates this is the embedding ι of the frozen statement §2.1, so preserving e is
  the count-level shadow of Tier A+ (d).
* **v**: the lower-left blocks {X_{i,j} minimal for j ≤ q}, q = 1..n. This is the corrected (n,2,k) statement,
  E3.
* **p**: for every (k,l,m,n) pentagon shape inside the right (n,k) trapezoid, membership in the set of minimal
  completions. CB12 respects this for k = 2 (S5).

Results (VERIFIED_FINITE_RESULT for n ≤ 7):

| k | n | x, e, v, p jointly | x, b, e, v jointly | any combination containing both b and p |
|---|---|---|---|---|
| 2 | 3..7 | agree | agree | agree (CB12 realises all of them) |
| 3 | 4, 5 | agree | agree | agree |
| 3 | 6 | agree | agree | **differ**: 12 objects misplaced (x+b+p) |
| 3 | 7 | agree | agree | **differ**: 356 misplaced |
| 4 | 5 | agree | agree | agree |
| 4 | 6 | agree | agree | **differ**: 16 misplaced |
| 4 | 7 | agree | agree | **differ**: 812 misplaced |

**The b–p conflict comes from rectangles.** For k = 3, b conflicts with a single pentagon family:
* at n = 6, only (k,l,m) = (3,3,5), with 12 objects misplaced;
* at n = 7, (3,3,5) with 56 and (3,4,6) with 300.

These are the families with m = k+l−1, i.e. rectangles. (3,3,5) is exactly BC14's (n,3,3,5) "square", for which
BC announced a bijection. Hence: **no right (n,3) bijection can both preserve BC16's β and restrict to the
(n,3,3,5) squares via minimal completions, for any n ≥ 6.** At k = 2, CB12 does both.

The same numbers come out of an independent computation (`scratchpad/p06_bc/kcons_crosscheck.py`), which does
not use fibre minima. On the Gog side it takes the least solution of the Gog difference constraints with the
pentagon cells fixed; on the GOGAm side it uses BC16 §4.1's explicit completion.

### 9.3 R1's conclusions, restated in BC terms

These are in `P06_SYNTH_R1.md`, with its labels.
* **Frame.** The right frame with SP is the only viable one: 82.1 % of (7,3) objects land in GOGAm. The left
  frame with minimal completion gets 13.9 %, S applied first 0.3 %, and the co-standard procedure 0 %.
* **U′-imbalance.** Unlike k = 2, the multiset of rightmost diagonals produced by SP differs from that of
  GOGAm(n,3). Any bijection must change that diagonal relative to SP on at least 2, 59 and 1419 objects
  (n = 5, 6, 7). CB12-type repairs, which only touch the second diagonal, cannot work.
* **Searches that failed.** A CP-SAT search over a 1440-action local rule library dies at m = 6. Bounded-window
  repairs need a window that grows with n. Hand-derived "inequality-saturation" rules fail at n = 6.
* **What a repair would need.** The moves raise prefixes of the first-row maxima of the Magog trapezoid, via
  the (I0)/(I1) slacks.

### 9.4 Consistent partial data

Two published maps live inside right (n,3) (`check_k3_partial_maps`; VERIFIED_FINITE_RESULT for n ≤ 7):
* **T**, the (3,3,3,n) pentagon table, lifted to the minimal completions;
* **C**, CB12 on the ι-embedded (n,2) objects, i.e. Tier A+ (d) with Φ⁽²⁾ = CB12.

Both preserve x, b, e, v and every pentagon family. They agree on their overlap, and T ∪ C is injective:

| n | right (n,3) objects | \|T\| | \|C\| | overlap | \|T ∪ C\| |
|---|---|---|---|---|---|
| 4 | 42 | 42 | 35 | 35 | 42 |
| 5 | 387 | 149 | 219 | 107 | 261 |
| 6 | 4862 | 406 | 1594 | 257 | 1743 |
| 7 | 76505 | 938 | 12935 | 532 | 13341 |

T ∪ C is feature-preserving, and x, e, v, p are jointly count-compatible on the whole set (§9.2). So T ∪ C
extends, as far as counting can tell, to a bijection preserving x, e, v and p, for n ≤ 7. Such a map would
extend CB12 through ι and the pentagon table. By §9.2 it would have to give up b from n = 6.

### 9.5 Assessment

* **The reduction survives.** Gog → GOGAm through S, the explicit zigzag inequalities (four families for k = 3),
  and SP as the default move all carry over to k = 3.
* **x is the robust statistic.** It is preserved by every BC map. Its refined equidistribution on right (n,3)
  trapezoids (BC16 Conj. 3.4, α part; right pentagons (3,n,n,n)) holds for n ≤ 8. It is jointly compatible with
  e, v and p for n ≤ 7. A Tier A+ (b) target, i.e. x in P06's naming, therefore meets no counting obstruction
  from BC's structures.
* **Drop b at k = 3,** if pentagon or rectangle compatibility is wanted (§9.2). BC14's α is not even
  equidistributed (E6).
* **Keeping SP on non-defects is not enough.** SP must be kept on admissible objects only, as CB12 does (§9.1),
  and the rightmost diagonal must be repaired too (R1's U′-imbalance).
* **BC's own k = 3 prototype does not show the missing move.** In its exceptional case (pattern 011 → 110,
  §7.6) the (3,3,3,n) table keeps the rightmost SW–NE diagonal (c, e, f) exactly as SP does. It changes only the
  middle one, (X₃₂, X₂₁) = (d, b) ↦ (d−1, a), which slides the first-diagonal inversion from (1,1) up to (2,1),
  as in the left (n,2) map. That is the same kind of repair as CB12's. A 3-row triangle is too small to show the
  U′-imbalance, so the prototype does not exhibit the rightmost-diagonal move that R1 shows is necessary from
  n = 5.
* **Left trapezoids are not a route to P06.** The left (n,3) conjecture holds for n ≤ 8, but left GOGAm
  trapezoids are not S-images of Magog trapezoids, so a left bijection does not give Gog(n,3) → Magog(n,3)
  (frozen §8.4).
* **Not tested:** whether BC14's standardizations L and R respect the trapezoid filtration. They are
  "delete the top row and repair" maps Gog(n) → Gog(n−1) that control (μ,ν); they might serve as the recursive
  step of an (n,3) map, as in candidate R3 of `P06_TECHNIQUES.md`.

## 10. Reproduction

**Environment.**
* Python 3.11.15, numpy (used only by the certificate checker in `gogmagog.py`), gcc for the C helper.
* The Rust checker binary is `verifiers/p06/target/release/p06_verify`, built by the foundation workflow and
  used read-only.
* The shared 4-CPU VM, at `nice -n 5`. At most 2 of our processes were heavy, alongside other agents' jobs.

**Commands** (repository root):

```
export P06_BC_CWORK=<scratch>/p06_bc/cwork  P06_BC_BIGDIR=<scratch>/p06_bc/bigcerts
# process 1: all Python checks (about TBD min)
python3 src/p06/biane_cheballah.py run --out results/P06/bc --logname run_python \
  --only examples,pent3,schutzenberger,gogam_char,standard,sp_right,cb12,cb12_restr,left2,left2_large,left2_char,left2_restr,completions,left,pent3_char,pentagons,stats_tri,stats_trap,invcoinv,k2_constraints,k3_constraints,k4_constraints,k3_partial,cb12_certs \
  --range sp_right=2-8
# process 2: C-backed pentagon checks, the n = 9 sample, n = 8 statistics (about TBD min)
python3 src/p06/biane_cheballah.py run --out results/P06/bc --logname run_c --only pentagons_c,sample_5369,stats_fast
# tests
python3 tests/p06/test_biane_cheballah.py            # default (TBD s); --quick; --slow
```

The default ranges are in `CHECKS` in the module. `python3 src/p06/biane_cheballah.py examples` prints the paper
examples.

**Scratch scripts** (not project code), in `/tmp/claude-0/-home-user-Agentic-maths/6d094af6-1599-512e-8419-5ec7224c083d/scratchpad/p06_bc/`:
* `alpha_variants.py`: E6, the 72 re-readings;
* `kcons_crosscheck.py`: §9.2, the independent recomputation;
* `examples_for_notes.py`: §7.3, §7.4, E4, E5;
* `c2/bc_pent2.c`: the C helper, identical to the embedded source; its first standalone n = 8 run took 659 s.

**Result files** (`results/P06/bc/`, each with a `meta` block: module SHA-256 at import, a flag for edits during
the run, the gogmagog SHA-256, git HEAD, UTC time, command):

TBD file table.
