# P06 fibres: can an (n,3) Gog–Magog bijection be built diagonal by diagonal on an (n,2) bijection?

Written 2026-09-26 by a P06 exploration subagent. Results use the labels of
`prompts/00_VERIFICATION_PROTOCOL.md`. Nothing here is a bijection claim or a novelty claim.

* **Conventions:** those of `research/P06_FROZEN_STATEMENT.md` §1 (Zeilberger's d_{i,j}, c_{i,j}, canonical
  encoding), §3 (the Bettinelli and Biane–Cheballah dictionaries) and §6 (count table).
* **Code:** `src/p06/explore/`, which is independent of `src/p06/gogmagog.py` and `src/p06/bettinelli.py`.
* **Data:** `results/P06/fibres/`.
* **Primary sources read for this note:**
  * Bettinelli arXiv:1512.03305 v2 (§§2–5, Definitions 1–2, Φ_n and Ψ_n);
  * Zeilberger arXiv:math/9407211 (the Introduction's Gog and Magog definitions, Lemma 1);
  * Cheballah–Biane arXiv:1105.4986 §2.4 (the toggles s_k and S = ω_1⋯ω_{n−1});
  * Biane–Cheballah arXiv:1401.6516 §§4–5 (right GOGAm trapezoids, Prop. 5.4, Lemma 5.5, and the remark that S
    preserves the "1s for i−j ≥ k" region).

  These were read from the copies that phase 1 fetched into the session scratchpad (`p06_sources/`).

## 0. Answer

**No: in the strict diagonal-by-diagonal (restriction-compatible, "fibred") sense, the route is not viable.**

The strict sense means the following. There are natural restriction maps π_G : Gog(n,3) → B_G and
π_M : Magog(n,3) → B_M, and a bijection Φ₂ : B_M → B_G of the bases, and we ask for an (n,3) bijection Φ₃ with
π_G ∘ Φ₃ = Φ₂ ∘ π_M. For a given Φ₂, such a Φ₃ exists iff |π_M⁻¹(m)| = |π_G⁻¹(Φ₂(m))| for every m. So *some* pair
(Φ₂, Φ₃) exists **iff** the fibre-size multisets {|π_G⁻¹(g)|} and {|π_M⁻¹(m)|} agree; see §2.
We found the following.

1. **Drop the last column / last row, (n,3) → (n,2).** This is the "extend Bettinelli by one diagonal" pair.
   * **PROOF_DRAFT (§4, Lemma 1 and Theorem A):** for **every k ≥ 2 and every n ≥ k+2**, no (n,k) bijection is
     compatible with any (n,k−1) bijection. The reason is a gap. A Gog fibre never has exactly 3 elements, while a
     Magog fibre of size 3 exists for all n ≥ k+2.
   * **VERIFIED_FINITE_RESULT:** the two multisets differ for 5 ≤ n ≤ 14 at k = 3. The check is exhaustive by DP.
     It is cross-checked by full enumeration of all (n,3) objects for n ≤ 8, and the gap is checked for k ≤ 5,
     n ≤ 12.
2. **The same obstruction one level down, (n,2) → (n,1):** no (n,2) bijection whatsoever is compatible with any
   (n,1) bijection for n ≥ 4. So the known k = 2 solution cannot be diagonal by diagonal. Bettinelli's map is in
   fact **transversal** to the (n,1) level, not fibred over it (§5):
   * the pair (Magog row 1, Gog column 1 of the image) determines the object, for n ≤ 9;
   * instead, the map is approximately "crossed": Gog column 2 ≈ Magog row 1 + 1, and Gog column 1 ≈ Magog row 2.
3. **Every other natural restriction pair we tested also fails** (§3). Proofs exist for all n in two more cases
   (Theorems B and C). The pairs are:
   * drop the **first** column / first row, (n,3) → (n−1,2): fails for all n ≥ 4, **PROOF_DRAFT**;
   * drop the **last SW–NE diagonal** / last column, (n,3) → (n−1,3), which is induction on n: fails for all
     n ≥ 4, **PROOF_DRAFT**;
   * the **Schützenberger-conjugated** Magog restriction, i.e. the right-GOGAm truncation of Biane–Cheballah,
     applied as S ∘ trunc ∘ S: fails for n = 4..8 (k = 2) and n = 5..8 (k = 3), **VERIFIED_FINITE_RESULT**;
   * the "middle line" restriction (Gog column 2 vs Magog row 2): fails for n = 4..14, **VERIFIED_FINITE_RESULT**
     (DP);
   * every column-subset vs row-subset restriction with equal target sizes (n ≤ 8, **VERIFIED_FINITE_RESULT**).

   Pre-composing with an involution of the *same* family changes nothing, because fibre multisets are invariant
   under bijections of the source. This covers the reflection ρ and the ASM transpose, which we found preserves
   the completions of Gog(n,k) (§3.5).
4. **Quantitatively the mismatch grows with n.** Consider the best (n,2) base bijection, which matches as many
   fibre sizes as possible. For the (n,3) → (n,2) last restriction it can match only these fractions of the
   (n,2) objects: 0.81, 0.63, 0.49, 0.41, 0.33, 0.26, 0.21, 0.18, 0.15, 0.13 for n = 5, …, 14.
   * Refining by Krattenthaler's statistics lowers this further, to 0.16 at n = 8 (§6).
   * Bettinelli's map does *worse than a uniformly random bijection* at matching fibre sizes, because its fibre
     sizes are negatively correlated (Spearman −0.43 at n = 9).

**Consequence for P06.** An (n,3) construction cannot keep the (n,2) part of its output a function of the (n,2)
part of its input under any of these restrictions. It must let the third row influence the first two Gog columns,
as Bettinelli's box moves already do one level down. Two structures survive:
* the **crossed** pairing that the gap lemma points to (Magog rows 1, 2, 3 ↔ Gog columns 3, 2, 1, with a
  (k−1)-box length transfer; §7);
* filtration compatibility via the **embeddings** ι of FROZEN §2.1 (BC Conjecture 1 / Tier A+(d)), which counting
  does not obstruct.

## 1. Objects, generators and restriction maps

* **Generators.** `gm.gen_gog(n,k)` and `gm.gen_magog(n,k)` are DFS over whole rows, written from Zeilberger's
  conditions (i)–(v) and (i)–(iii).
* **Validators.** `gm.is_gog` and `gm.is_magog` are separate definition-level validators.
* **Self-checks.** `src/p06/explore/selfcheck.py` passes 144 checks (log: `results/P06/fibres/selfcheck.log`).
  These are all **VERIFIED_FINITE_RESULT**:

| check | range |
|---|---|
| #Gog(n,k) = #Magog(n,k) = FROZEN §6 table; every object valid; no duplicates | k ≤ n, n ≤ 6; k ≤ 3, n ≤ 8 |
| Gog(n,k) = the set of first-k-column truncations of an independently generated monotone-triangle list | n ≤ 6, all k |
| Magog(n,k) = brute force over all arrays (validator filter) | n ≤ 6, k ≤ 4 |
| Bettinelli Φ_n, Ψ_n (my implementation from the paper): Φ_n(Magog) ⊆ Gog, injective, Ψ_n∘Φ_n = id, Φ_n∘Ψ_n = id; the three worked examples of FROZEN §5 | 3 ≤ n ≤ 8 |
| S = ω_1⋯ω_{n−1} with the toggles s_k of CB12 equals RSK evacuation of the reversed complemented reading word, and S² = id | all Magog and Gog triangles, n ≤ 6 |
| DP fibre counts equal the enumerated fibres, for the last and first restrictions, k = 2, 3 | n ≤ 7 here; n ≤ 8 in `fibres_run.py` §E |

**Bettinelli.** I used the erratum reading of the third case of Ψ_n, g_{1,n} = g_{2,n−1}, which is the complement
of case 2. With it the maps are mutually inverse. The printed "m_{1,n} = m_{2,n−1}" refers to the output array m instead of the input g. This
agrees with FROZEN §5.

**Counts.**
* #(n,2) for n = 3..14, from the middle-line DP (§2): 7, 35, 219, 1594, 12935, 113945, 1070324, 10586856,
  109259633, 1168384157, 12877168147, 145656436074. These equal OEIS A006947, fetched by me on 2026-09-26.
* #(n,3) for n ≤ 11 equals the FROZEN §6 table.
* The DP also gives #(12,3) = 515519378644, #(13,3) = 15240244299855 and #(14,3) = 475251327156330. These are
  one computation only, not independently confirmed.

### 1.1 The restriction maps and why their images are valid

Write the lines as follows:
* the Gog columns are x = (d_{i,1})_{i≤n}, y = (d_{i,2})_{i≤n−1} and w = (d_{i,3})_{i≤n−2};
* the Magog rows are a = c_{1,·} (length n), b = c_{2,·} (length n−1) and c = c_{3,·} (length n−2).

| name | Gog map | Magog map | target |
|---|---|---|---|
| **A (last)** | drop column k | drop row k | (n,k−1) |
| **B (first)** | drop column 1, subtract 1 from all entries (row n disappears) | drop row 1 | (n−1,k−1) |
| **C (size)** | drop the cells with i+j−1 = n (the last SW–NE diagonal) | drop the last entry of each row | (n−1,k) |
| **D (GOGAm)** | as A | m ↦ S(trunc_{k−1}(S(completion(m)))), with trunc = set the diagonal i−j = k−1 of the GT triangle to 1 | (n,k−1) |
| **D′** | as B | m ↦ S(drop the rightmost diagonal X_{i,i} of S(completion(m)))) | (n−1,k−1) |
| **Mid** | keep column 2 only | keep row 2 only | C_{n−1} Catalan words |
| **Sub** | keep a column subset S ⊆ {1,2,3} | keep a row subset T | whenever the image sizes agree |

**Validity.**
* **A, Gog.** Conditions (i)–(iv) are inherited. Condition (v) for k−1 follows from
  d_{i,k−1} < d_{i,k} ≤ i+k−1 for the rows of length k. On the row of length k−1 it follows from (iii):
  d_{n+2−k,k−1} ≤ d_{n+1−k,k} ≤ n.
* **A, Magog.** Trivial.
* **B, Gog.** Row 1 becomes (2..k) − 1 = (1..k−1). Conditions (i)–(iii) are shift invariant. Condition (v)
  becomes d_{i,k} − 1 ≤ i + (k−1) − 1.
* **B, Magog.** Row 2 obeys c_{2,j} ≤ c_{1,j} ≤ j.
* **C.** The rows keep their conditions, and the bounds for n−1 are implied. This is the monotone-triangle
  "drop the last entry of each row" operation, restricted to the trapezoid.
* **D.** This is BC 1401.6516 Lemma 5.5(i) together with their remark that S preserves "X_{ij} = 1 for i−j ≥ k".
* **D′.** No proof; the exhaustive check below is the only evidence.

All of these were also checked **exhaustively**: every image is valid and every map is surjective, for all n ≤ 8
(A, B, D, D′ for k = 2, 3; C and Sub for k = 3). See `enumeration_checks.json` and
`schutzenberger_restrictions.json`.

## 2. Fibre formulas, and why multisets decide the question

**Why multisets decide.** Suppose Φ₃ and Φ₂ are bijections with π_G∘Φ₃ = Φ₂∘π_M.
* Then Φ₃(π_M⁻¹(m)) ⊆ π_G⁻¹(Φ₂(m)).
* Conversely, if Φ₃(m′) lies in that fibre, then Φ₂(π_M(m′)) = Φ₂(m), so π_M(m′) = m.
* Hence |π_M⁻¹(m)| = |π_G⁻¹(Φ₂(m))| for every m, and the multisets agree.
* Conversely, equal multisets let us choose Φ₂ matching the sizes and then any bijections between the fibres.

So equal fibre multisets are **necessary and sufficient** for the existence of *some* compatible pair, whatever
the (n,2) bijection is.

**Fibre formulas.** Write W(ℓ,u) for the number of weakly increasing integer sequences z with ℓ_i ≤ z_i ≤ u_i.
Each fibre depends on one adjacent line only:

* **A, Gog:** f_G = W(ℓ, u) with ℓ_i = max(d_{i,k−1}+1, d_{i+1,k−1}) and u_i = i+k−1, for i = 1..n+1−k. The upper
  boundary is a slope-1 staircase, and z_1 = k is forced.
* **A, Magog:** f_M = W(1, c_{k−1,1..n+1−k}). The lower boundary is constant, and the upper boundary is the
  previous row.
* **B, Gog:** f = #{x : x_1 = 1, 1 ≤ x_i ≤ h_i}, with h_i = min(y_i−1, y_{i−1}) for 2 ≤ i ≤ n−1 and h_n = y_{n−1}.
* **B, Magog:** f = W((b, 1), (1, 2, …, n)). This counts the new row 1 between row 2 and the staircase.
* **C, Magog:** f = (n − a_{n−1} + 1)(a_{n−1} − b_{n−2} + 1)(b_{n−2} − c_{n−3} + 1). The three new cells are
  independent.
* **C, Gog:** a chain of three new cells e_{n−2} ≥ e_{n−1} ≥ e_n, with bounds from the old cells.

**Middle-line joint data (used for A, B and Mid at large n).**
* For each Gog middle column y (C_{n−1} words), let #x(y) and #w(y) be the numbers of compatible first and third
  columns.
* For each Magog middle row b, let #a(b) and #c(b) be the analogous counts.
* Then:
  * (n,3) → (n,2) A-multiset = Σ_y #x(y)·[#w(y)];
  * B-multiset = Σ_y #w(y)·[#x(y)];
  * Mid-multiset = {#x(y)#w(y)};
  * likewise on Magog.

This avoids enumeration and reaches n = 14. It agrees exactly with the enumerated fibres for n ≤ 8
(`J_consistent` in `enumeration_checks.json`).

## 3. Results

### 3.1 Restriction A (last) and B (first), k = 3, and the one-step-down analogues A2 and B2

These are exhaustive (DP), from `middle_line_multisets.json`.
* "Matchable" is the maximal fraction of base objects that any base bijection can send to a base object with an
  equal fibre size, i.e. Σ_v min(#Gog fibres of size v, #Magog fibres of size v) / #bases.
* "Weighted" is the same, weighted by fibre size, i.e. as a fraction of the (n,3) objects.
* All targets have equal size by construction.

| n | #(n,2) | #(n,3) | A equal? | # Magog fibres of size 3 (Gog: always 0) | A matchable | A weighted | A2 ((n,2)→(n,1)) equal? | A2 matchable | B equal? | B matchable | Mid equal? |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 3 | 7 | 7 | yes | 0 | 1 | 1 | yes | 1 | yes | 1 | yes |
| 4 | 35 | 42 | **yes** (degenerate: (4,3) = triangle) | 0 | 1 | 1 | **no** | 0.643 | **no** | 0.714 | no |
| 5 | 219 | 387 | **no** | 42 | 0.808 | 0.674 | no | 0.524 | no | 0.400 | no |
| 6 | 1594 | 4862 | no | 368 | 0.629 | 0.462 | no | 0.455 | no | 0.224 | no |
| 7 | 12935 | 76505 | no | 2088 | 0.492 | 0.371 | no | 0.361 | no | 0.192 | no |
| 8 | 113945 | 1426308 | no | 9938 | 0.409 | 0.322 | no | 0.243 | no | 0.157 | no |
| 9 | 1070324 | 30353908 | no | 43538 | 0.328 | 0.224 | no | 0.206 | no | 0.112 | no |
| 10 | 10586856 | 718410140 | no | 182986 | 0.265 | 0.170 | no | 0.165 | no | 0.095 | no |
| 11 | 109259633 | 18554385514 | no | 752479 | 0.214 | 0.136 | no | 0.150 | no | 0.084 | no |
| 12 | 1168384157 | 515519378644 | no | 3056810 | 0.180 | 0.122 | no | 0.132 | no | 0.078 | no |
| 13 | 12877168147 | 15240244299855 | no | 12326576 | 0.155 | 0.111 | no | 0.120 | no | 0.076 | no |
| 14 | 145656436074 | 475251327156330 | no | 49469496 | 0.134 | 0.099 | no | 0.108 | no | 0.073 | no |

**Minimal L1 cost.** The minimum over all base bijections of Σ |f_M(m) − f_G(Φ₂(m))| is attained by sorting both
multisets. Its values are 56, 978, 20328, 447396 and 11072272 for n = 5..9. Bettinelli's map costs about 3.9–4.9× this (4.93, 4.92, 4.45, 4.21, 3.91 for n = 5..9)
(§5).

**The multisets in full at n = 5**, as fibre size: multiplicity.

| restriction | Gog | Magog |
|---|---|---|
| A (5,3)→(5,2) | 1:128, 2:56, 4:28, 5:7 | 1:114, 2:56, **3:42**, 5:7 |
| A2 (5,2)→(5,1) | 1:8, 2:10, 4:6, 5:4, 8:5, 10:4, 13:3, 14:2 | 1:5, 2:4, **3:7**, 4:6, 5:3, 6:3, 7:5, 9:5, 10:2, 14:2 |
| B (5,3)→(4,2) | 2:5, 5:5, 7:8, 9:4, 14:5, 19:4, 23:2, 26:1, 42:1 | 2:5, **4:6**, 5:5, 8:2, 10:7, 14:3, 20:2, 25:1, 28:2, 37:1, 42:1 |
| Mid (5,3)→C_4 | 10:1, 14:1, 18:2, 23:2, 25:1, 26:1, 28:2, 38:2, 42:1, 56:1 | 10:2, 12:2, 16:1, 25:2, 30:2, 37:1, 40:1, 42:2, 56:1 |

Across n = 3..14 the joint middle-line distributions {(#x,#w)} and {(#a,#c)} are equal only at n = 3. They are
also never equal in crossed form (#x,#w) ↔ (#c,#a).

### 3.2 Restriction C (size, (n,3) → (n−1,3)), by enumeration

| n | equal? | smallest Gog fibres | smallest Magog fibres | matchable |
|---|---|---|---|---|
| 4 | no | 2:2, 5:2, 7:2 | 4:1, 6:5, 8:1 | 0.000 |
| 5 | no | 2:7, 5:7, 7:12 | 4:1, 5:1, 6:5 | 0.071 |
| 6 | no | 2:42, 5:42, 7:91 | 4:4, 5:4, 6:21 | 0.106 |
| 7 | no | 2:387, 5:387, 7:930 | 4:30, 5:30, 6:160 | 0.149 |
| 8 | no | 2:4862, 5:4862, 7:12285 | 4:330, 5:330, 6:1775 | 0.174 |

The multiplicity of Gog fibre size 2 equals #(n−2,3), which is EXPERIMENTAL_SIGNAL only.

### 3.3 Restriction D (Schützenberger-conjugated, GOGAm), by enumeration

`schutzenberger_restrictions.json`. All images are valid and all maps are surjective, n ≤ 8.

| n | D, k=3: equal? | GOGAm fibres of size 3 | matchable | D, k=2: equal? | size-3 fibres | D′, k=3: equal? | D′ matchable |
|---|---|---|---|---|---|---|---|
| 4 | yes (degenerate) | 0 | 1 | no | 1 | no | 0.714 |
| 5 | no | 14 | 0.872 | no | 2 | no | 0.400 |
| 6 | no | 125 | 0.843 | no | 3 | no | 0.342 |
| 7 | no | 741 | 0.794 | no | 4 | no | 0.301 |
| 8 | no | 3709 | 0.743 | no | 5 | no | 0.300 |

The GOGAm truncation is visibly *closer* to the Gog truncation than the plain Magog one: 0.74 vs 0.41 matchable
at n = 8. This fits BC's idea that Gog and GOGAm are the right pair to compare. It still has size-3 fibres, which
no Gog fibre has, so Theorem A's argument kills it for n = 5..8. A proof for all n would need a size-3 GOGAm fibre
for every n. We did not construct one.

### 3.4 Column-subset vs row-subset restrictions (n ≤ 8, enumeration)

We tested every pair (Gog columns S, Magog rows T), with S and T nonempty proper subsets of {1,2,3}, whose image
sets have equal size.
* The fibre multisets are equal only in the degenerate cases: n = 3, and n = 4 with S = T = {3} or {1,2}.
* For 5 ≤ n ≤ 8 they are never equal.
* For n ≥ 4, image sizes coincide only when S = T. For S = T = {1,3} they coincide only at n = 4 and 5 (19 and 99
  images), and there the multisets differ.

### 3.5 Involutions applied first

Pre-composing π with a bijection of its source leaves the fibre multiset unchanged, so involutions *of the same
family* give nothing new.
* The reflection ρ exchanges left and right Gog trapezoids and commutes with the restriction.
* Among the eight ASM symmetries, applied to the max and to the min completion of Gog(n,k), only the transpose
  preserves the set, for n ≤ 6 and k = 2, 3 (`asm_symmetry_check.py`). The exception is the degenerate
  (4,3) = triangle case, where all eight do. So the transpose too gives nothing new.
* S applied to Gog does **not** preserve the trapezoid structure whenever k ≤ n−2. The NW part of S(right
  completion) is not constant; for example there are 8 patterns at (6,3) (`schutz_gog_check.py`, n ≤ 6). So there
  is no "S(Gog)" trapezoid family to restrict.
* The only genuinely different restriction obtained this way is D/D′ (Magog → GOGAm), in §3.3.

## 4. Proofs for all n (PROOF_DRAFT; each lemma is also machine-checked as stated)

**Lemma 1 (staircase gap).** Let m ≥ 1 and u_i = c+i (i = 1..m), and let ℓ_1, …, ℓ_m be integers with ℓ_i ≤ u_i
and ℓ_1 = u_1. Then N := W(ℓ,u) ∈ {1, 2} ∪ {4, 5, 6, …}. In particular N ≠ 3.

*Proof.*
1. Replace ℓ_i by ℓ*_i = max_{j≤i} ℓ_j. This does not change N, since z is weakly increasing, and still
   ℓ*_i ≤ u_i. Call i *forced* if ℓ*_i = u_i.
2. If every i is forced, then N = 1.
3. Otherwise let i be the least unforced index. Then i ≥ 2, and u_i − 1 = u_{i−1} = ℓ*_{i−1} ≤ ℓ*_i < u_i, so
   ℓ*_i = u_i − 1. Every valid z has z_j = u_j for j < i and z_i ∈ {u_i − 1, u_i}.
4. Let A and B be the numbers of valid z with z_i = u_i and with z_i = u_i − 1.
   * A ≥ 1, since z = u is valid.
   * Lowering z_i by 1 injects the A-set into the B-set, so B ≥ A.
5. If A ≥ 2 then N = A + B ≥ 4.
6. If A = 1, take z in the B-set and define z′_j = max(z_j, u_i) for j ≥ i, and z′_j = u_j for j < i. Then z′ is
   in the A-set, so z′ = u. Since u_j > u_i for j > i, this gives z_j = u_j for all j > i. So B = 1 and N = 2. ∎

**Theorem A.** For all k ≥ 2 and n ≥ k+2 there are no bijections Φ_k : Magog(n,k) → Gog(n,k) and
Φ_{k−1} : Magog(n,k−1) → Gog(n,k−1) with π_G∘Φ_k = Φ_{k−1}∘π_M (π = drop the last column or row).

*Proof.*
* **No Gog fibre has size 3.** In the Gog fibre, u_i = i+k−1 and ℓ_1 = max(k, d_{2,k−1}) = k, because
  d_{2,k−1} ≤ k by (v). So Lemma 1 applies and f_G ≠ 3 always.
* **Some Magog fibre has size 3.** Let every row of an (n,k−1) Magog trapezoid be (1, …, 1, 2, …, 2), with the 2s
  from position n−k on. This is valid because n−k ≥ 2. The new row lies under (1, …, 1, 2, 2) (length n+1−k), so
  f_M = 3.
* By §2 a compatible pair would force f_M(m) = f_G(Φ_{k−1}(m)). ∎

Machine checks:
* `lemma_checks.json`: f_G ≠ 3 for k = 2..5 and n ≤ 12;
* `selfcheck.py`: the witness f_M = 3 for k = 2, 3, 4 and n ≤ 12.

For k = 3 the theorem covers n ≥ 5. At n = 4 = k+1 the multisets are equal, since every fibre has size 1 or 2.
For k = 2 it covers n ≥ 4: this is the one-step-down statement.

**Theorem B (first restriction).** For all k ≥ 2 and n ≥ 4 there is no compatible pair for π = (drop column 1,
subtract 1) and (drop row 1).

*Proof.*
1. **The Gog fibre depends only on y**, and every prefix (x_1..x_{n−1}) has h_n − x_{n−1} + 1 ≥ 2 completions,
   because h_{n−1} ≤ y_{n−1} − 1 = h_n − 1.
2. **If y_{n−1} = 2:** then h_{n−1} = 1, the only prefix is all ones, and f = h_n = 2.
3. **Otherwise:** h_{n−1} ≥ 2, so the prefixes (1, …, 1) and (1, …, 1, 2) contribute
   h_n + (h_n − 1) ≥ 3 + 2 = 5.

   So f_G ∈ {2} ∪ [5, ∞).
4. **The Magog side has a fibre of size 4.** Take row 2 = (1, 2, …, n−3, n−3, n−1) of length n−1 (valid for
   n ≥ 4), with all-ones rows below it. The new row 1 has a_{n−2} ∈ {n−3, n−2} and a_n ∈ {n−1, n}, and every other
   entry is forced. So the fibre has size 4. ∎

Machine checks: `lemma_checks.json` (n ≤ 12) and the `selfcheck.py` witnesses.

**Theorem C (size restriction, k = 3).** For n ≥ 4 there is no compatible pair for Gog(n,3) → Gog(n−1,3) (drop
the last diagonal) and Magog(n,3) → Magog(n−1,3) (drop the last column).

*Proof.* Write the Magog fibre as F = (n−α+1)(α−β+1)(β−γ+1), with α = c_{1,n−1} ≤ n−1, β = c_{2,n−2} ≤ n−2,
β ≤ α, and γ = c_{3,n−3} ≤ n−3, γ ≤ β. We show F ≥ 4:
* if α = n−1, then the first factor is 2 and the second is n−β ≥ 2;
* if α = n−2, then either β < α, or β = α = n−2 > γ; either way one more factor is ≥ 2, and the first factor is 3,
  so F ≥ 6;
* if α ≤ n−3, then the first factor is already ≥ 4.

On the Gog side, the all-maximal (n−1,3) trapezoid d_{i,j} = i+j−1 has new cells forced to n, n, {n−1, n}, so its
fibre has size 2. ∎

Machine check: the witness was enumerated for n ≤ 7.

Theorems A–C are PROOF_DRAFT. Each is a few lines and elementary. They should still be read by a second party
before being relied on. The finite versions are VERIFIED_FINITE_RESULT (exhaustive, two code paths: DP and
enumeration).

## 5. Bettinelli's map against the fibre structure (tasks 3–4)

**Task 3: (n,3) over (n,2).** No fibre-preserving (n,2) bijection exists for n ≥ 5 (Theorem A), so the question of
how far Bettinelli's map is from one reduces to measurement.

`bettinelli_fibres.json` compares the Magog fibre f_M(m), the number of third rows, with the Gog fibre
f_G(Φ_n(m)), the number of third columns, over all m ∈ Magog(n,2):

| n | #(n,2) | f_M(m) = f_G(Φ(m)) | expected for a uniformly random bijection | max possible (optimal base bijection) | L1 (Bettinelli) | min L1 | Spearman ρ(f_M, f_G∘Φ) |
|---|---|---|---|---|---|---|---|
| 4 | 35 | 21 | 23.8 | 35 | 14 | 0 | −0.25 |
| 5 | 219 | 67 | 81.2 | 177 | 276 | 56 | −0.32 |
| 6 | 1594 | 218 | 291.5 | 1002 | 4814 | 978 | −0.38 |
| 7 | 12935 | 837 | 1139.4 | 6360 | 90366 | 20328 | −0.41 |
| 8 | 113945 | 3246 | 4642.3 | 46558 | 1883598 | 447396 | −0.42 |
| 9 | 1070324 | 15075 | 20435.8 | 350573 | 43291276 | 11072272 | −0.43 |

* **The one degenerate equal case, n = 4.** Here a fibre-preserving bijection exists. Bettinelli sends **none** of
  the 7 Magog objects with fibre 2 to a Gog object with fibre 2, since 21 = 28 − 7.
* **Why the correlation is negative.** A large Magog fibre means a large row 2. Row 2 becomes Gog column 1, which
  pushes up column 2 and so shrinks the Gog fibre.
* **Case breakdown at n = 9** (agreements / objects):
  * case 1 (bug): 2545 / 242862;
  * case 2: 8214 / 544322;
  * case 3: 4316 / 283140.
* **No small modification of Bettinelli's map** can be fibre preserving, because none exists at all for n ≥ 5.

**Task 4: (n,2) over (n,1).**
* By Theorem A (k = 2), no (n,2) bijection is fibred over any (n,1) bijection for n ≥ 4. The multisets differ,
  e.g. the Magog side has size-3 fibres and the Gog side never does.
* So the known k = 2 bijection *cannot* have the diagonal-by-diagonal structure.

What it does have (`bettinelli_lines.log`, n ≤ 8; `bettinelli_fibres.json`, n ≤ 9; VERIFIED_FINITE_RESULT):

| relation under Φ_n | n = 5 | n = 7 | n = 9 |
|---|---|---|---|
| Gog col 1 a function of Magog row 1 (fibred)? | no: 42 classes → 219 pairs | no: 429 → 12935 | no: 4862 → 1070324 |
| **(Magog row 1, Gog col 1) determines the object** (transversal) | yes | yes | yes |
| Gog col 2 given Magog row 1 (crossed) | 42 → 56 pairs | 429 → 759 | 4862 → 10868 |
| Magog row 2 given Gog col 1 (crossed) | 42 → 49 pairs | 429 → 594 | 4862 → 7865 |
| Gog col 1 given the GOGAm restriction (D) | 42 → 152 | 429 → 4507 | — |
| bug-free objects (cases 2 and 3), where x[:n−1] = b and y[:n−2] = a[:n−2]+1 hold exactly | 195/219 | 10578/12935 | 827462/1070324 |

**Reading.** Bettinelli's map is *transversal* to the (n,1) level, not fibred over it.
* **Transversal means:** each Magog fibre over a row 1 meets every Gog column-1 class at most once. This holds for
  every n ≤ 9.
* **Crossed:** it is close to the crossed identity (Magog row 1 → Gog column 2, Magog row 2 → Gog column 1). This
  holds exactly on the bug-free objects (77% at n = 9). The box move handles the length mismatch and the bugs.

## 6. Finer fibre invariants

Result: finer invariants only make the mismatch worse. The data is in `refined_fibre_invariants.json`.

We refined the last restriction by Krattenthaler's statistics (FROZEN §4.2), with the crossing (s,t) ↔ (s′,t′):
* t (Gog column-1 minima) and t′ (Magog row-1 maxima) are **constant on fibres**;
* s (maxima of the new Gog column) and s′ (1s in the new Magog row) vary within a fibre.

For each base object we record its fibre size, (t, size), the fibre's s-polynomial Σ q^s, and (t, s-polynomial).
The table gives the maximal matchable fraction of base objects:

| (n,k) | size | (t, size) | s-polynomial | (t, s-polynomial) | aggregate (s,t) over all objects equal? |
|---|---|---|---|---|---|
| (4,3) | 1 | 1 | 1 | 1 (all equal) | yes |
| (5,3) | 0.808 | 0.795 | 0.808 | 0.795 | yes |
| (6,3) | 0.629 | 0.627 | 0.526 | 0.525 | yes |
| (7,3) | 0.492 | 0.488 | 0.309 | 0.301 | yes |
| (8,3) | 0.409 | 0.399 | 0.163 | 0.159 | yes |
| (5,2) | 0.524 | 0.429 | 0.333 | 0.310 | yes |
| (8,2) | 0.243 | 0.201 | 0.024 | 0.024 | yes |

* **The aggregate column** reconfirms the MRR/Krattenthaler joint (s,t) equidistribution for n ≤ 8 and k = 2, 3
  with an independent code path. This is EXPERIMENTAL_SIGNAL for the conjecture, consistent with FROZEN §4.2.
* **So the equidistribution is global.** No statistic-preserving bijection can respect the fibres.
* **The degenerate (4,3)/(4,2) case** matches at every refinement level: fibre sizes 1 and 2, with polynomials q²
  and q + q² on both sides. So a canonical fibred matching exists there, and only there.

## 7. What this leaves open, and what it suggests (EXPERIMENTAL_SIGNAL, not claims)

* **The gap lemma pairs lines crossed, not straight.**
  * Gog **column k** fibres are "paths between a variable lower boundary and a slope-1 staircase", which is Lemma
    1's shape. Magog **row 1** fibres have the same shape.
  * Gog **column 1** fibres are "paths above 1 under a variable ceiling". Magog **row k** fibres have the same
    shape.
  * The small fibre values agree accordingly. At n = 12, Gog last-fibre values ≤ 12 are {1, 2, 4, 5, 8, 10} and
    Magog first-fibre values ≤ 12 are {2, 4, 5, 8, 10}.
  * This is the same crossing as Bettinelli's bug-free identity.
  * For k = 3 the naive crossed identity is c ↦ x, b+1 ↦ y, a+2 ↦ w.
    * Derived by hand from the definitions (not machine-checked): Gog's interlacing conditions become exactly
      "no bug" conditions, b_{j+1} ≤ a_j + 1 and c_{j+1} ≤ b_j + 1.
    * But the lengths are reversed (n−2 vs n), so two boxes must be transferred from row 1 to the end of column 1.
      This is Bettinelli's "cannot slide the boxes of two consecutive rows" remark, made quantitative.
    * The doubly bug-free Magog(n,3) are 334/387, 3733/4862, 52462/76505 and 883900/1426308 for n = 5..8
      (`bugfree_counts.py`). For comparison, k = 2 gives 0.89 → 0.77 bug-free for n = 5..9.
  * **Suggested next test** (not done here): a 2-box transfer rule on doubly bug-free objects, with Bettinelli's
    case split applied per consecutive row pair.
* **The embedding (sub-object) version is not obstructed by counting.** The filtration requirement
  Φ₃∘ι^M = ι^G∘Φ₂ (FROZEN §8.2 A+(d), BC Conjecture 1) only needs equal complements. So "diagonal by diagonal" in
  the *sub-object* sense remains open, while the *quotient* sense is closed.
* **The GOGAm truncation (D)** is the least bad quotient pair found: 74% matchable at n = 8. If someone wants a
  near-fibred construction, it is the pair to perturb. Size-3 fibres still rule out exactness for n = 5..8.

## 8. Reproduction

Environment: Python 3.11.15, standard library only. The machine is the shared 4-CPU VM, run at `nice -n 5` on
2026-09-26 from repo commit `b9d996c` plus the uncommitted working tree. Run from the repo root:

```
nice -n 5 python3 src/p06/explore/selfcheck.py                 # 144 checks, ~1 min
nice -n 5 python3 src/p06/explore/fibres_run.py --enum-nmax 8 --dp-nmax 14 --bett-nmax 9 \
      --schutz-nmax 7 --lemma-nmax 12 --out results/P06/fibres           # ~4.5 min
nice -n 5 python3 src/p06/explore/fibres_run.py --only D --schutz-nmax 8 --out results/P06/fibres   # ~3 min
nice -n 5 python3 src/p06/explore/fibre_refined.py 8 --out results/P06/fibres
nice -n 5 python3 src/p06/explore/bettinelli_lines.py 8 > results/P06/fibres/bettinelli_lines.log
nice -n 5 python3 src/p06/explore/bettinelli_fibre_corr.py 9
python3 src/p06/explore/bugfree_counts.py; python3 src/p06/explore/asm_symmetry_check.py
python3 src/p06/explore/schutz_gog_check.py
```

**Output files** (SHA-256 at the time of writing):

| file | SHA-256 |
|---|---|
| `middle_line_multisets.json` | `cc122f3c960d712755ed0001f9fd9ed7a017e416ae4435949fcee21adee55ffb` |
| `enumeration_checks.json` | `24daad4392a95c2244abc23e4d796d887b64923428109950bcef7a86323f9f7a` |
| `lemma_checks.json` | `1ff3159e4c8dac52bc9c9696d6e53621928f3e1680625513949bf9b7e2a618a7` |
| `schutzenberger_restrictions.json` (n ≤ 8) | `d79e0b5227333900456173b3464153a7557e09edb12056741d002d2566ebe9ce` |
| `bettinelli_fibres.json` | `55620bd82a84cf24cb41b2e1f6ca7a5475998729fc5026be4117199a4e83a30e` |
| `refined_fibre_invariants.json` | `5c569c5d7023ee724c6100a97212f20982347febbb4ff8e0b135a292425a4d0b` |

The JSON files embed their command lines. `middle_line_multisets.json` is 80 MB, because it holds the full
multisets up to n = 14. The checkpoint stores it as `middle_line_multisets.json.gz`, which decompresses to the same
SHA-256.

## Cross-check (2026-09-26)
An independent checker re-derived this note's results with its own code: generators, restriction maps, DPs, and
Bettinelli's Φ/Ψ and CB12 written from the papers. Every fibre multiset and derived number matches. A second reader
of the proofs of Lemma 1 and Theorems A–C found no gap; each also carries exhaustive machine checks.

Corrections made:
* The n = 8 "B matchable" entry is 2037/12935 = 0.157, not 0.158.
* Bettinelli's L1 cost ratio is 3.9–4.9×, not 4–5×.
* §3.5, "only the transpose preserves": this is convention-dependent. It holds for the top-partial-sum ASM
  correspondence. Under BC16 §3's bottom-sum correspondence the preserving symmetry is the anti-transpose. The sets
  meant are the max- and min-completions, not Gog(n,k) itself.
* The summary sentence "for no natural restriction pair can an (n,3) bijection be made compatible with any (n,2)
  bijection" is stronger than what was shown. Precisely:
  * only 7 restriction families were tested;
  * B, C and Mid map to (n−1,2), (n−1,3) and Catalan words respectively, not to (n,2);
  * proofs for all n exist only for A, B and C;
  * D, D′, Mid and Sub are finite results (n ≤ 8, or n ≤ 14 for Mid).
