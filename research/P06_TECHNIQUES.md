# P06 techniques survey: bijective methods for Gog–Magog subclasses, and a candidate menu for (n,3)

**Provenance.** Written 2026-09-26, about 02:25–03:15 UTC, by a P06 workflow subagent. The user has stopped work on
P02 and directed all resources to P06.

**Scope.** This file surveys the explicit bijective techniques that work for subclasses of the ASM–TSSCPP and
Gog–Magog correspondence. For each technique it records what the technique needs in order to reach (n,3)
trapezoids.

**Conventions and targets.** These are fixed in `research/P06_FROZEN_STATEMENT.md`:
* the canonical Zeilberger coordinates are d (Gog) and c (Magog), and (n,k) means Zeilberger's n × k;
* the statistics (s,t), (s′,t′) and β are defined in §4 of that file.

This file does not repeat the openness and prior-art gate. That gate is `research/P06_PRIOR_ART_2026-09-26.md`, and
it classifies the (n,3) problem as **OPEN_CONFIRMED_AS_OF_2026-09-26**.

**Labels.** Only these labels are used: EXPERIMENTAL_SIGNAL, VERIFIED_FINITE_RESULT, CANDIDATE_CONSTRUCTION and
PROOF_DRAFT. This file makes **no novelty claims**. Any reformulation below may already be in the literature.

**Scratch location.** Scripts, fetched PDFs and extracted text are in
`/tmp/claude-0/-home-user-Agentic-maths/6d094af6-1599-512e-8419-5ec7224c083d/scratchpad/p06_lit/`. Its `README.md`
indexes every check cited below as "(lit: script)". The PDFs already fetched by the foundation workflow are in
`../p06_sources/`; they were read, not rewritten. **No project path other than this file was written.**

**Evidence levels.** Every source is tagged with one of these levels; §7 lists all of them.
* **P** — fetched primary source, relevant parts read.
* **Pa** — fetched primary source, abstract or intro only.
* **S** — search snippet only.
* **M** — memory.
* **X** — not reachable.

---

## 0. Executive summary

1. **Two k=2 bijections are in print, and they run in different coordinate frames.** They are the only bijections
   known.
   * **Cheballah–Biane (CB12).** It is a sequential "subtract along inversions" algorithm in the Gelfand–Tsetlin
     frame, with two repair rules. It is followed by the Schützenberger involution S.
   * **Bettinelli (Bet16).** It is a row swap with a first-conflict tail swap in the "conjugate" frame, and it has
     three cases.

   We reimplemented CB12 from the text. It is a bijection Gog(n,2) → GOGAm(n,2) for n = 3..8, and it preserves X₁₁
   (EXPERIMENTAL_SIGNAL; lit: `cb12.py`).
2. **The plain BC standard procedure is already a large partial injection on (n,3).** The procedure is
   Y = X − (number of inversions covering each entry).
   * On right (n,3) Gog trapezoids, Y is a Gelfand–Tsetlin (GT) pattern for 91.5% of objects at n=5, 86.1% at n=6
     and 82.1% at n=7.
   * Whenever Y is GT, it lies in GOGAm(n,3), and X ↦ Y is injective there. So S(Y) ∈ Magog(n,3). The defect set has
     13707 objects at n=7.
   * The first failures occur on only 4 of the 8 inversion patterns of a newly added diagonal. For k=2 only one
     pattern fails, and it is exactly CB12's repair case (iiib).

   (EXPERIMENTAL_SIGNAL; lit: `stdproc2.py`, `stdproc4.py`.) This makes the "CB12 with more repairs" family the
   best-supported candidate (§5, R1).
3. **Two common frames, verified for all k ≤ n ≤ 7** (lit: `frame.py`, `frame1.py`; VERIFIED_FINITE_RESULT,
   scratch). F1 turns the Gog/Magog difference into a reversal of the relation between rows; F2 turns it into a
   single inequality:
   * **F1 (conjugate frame).** Magog is k weakly increasing "ballot" rows that decrease downwards. Gog, after
     transposing and shifting column j by j−1, is the same rows increasing downwards, with the extra condition
     x_{r,s+1} ≤ x_{r+1,s}+1.
   * **F2 (Striker frame).** Both families are strict-row triangles with bottom row 1..n and
     y_{r+1,p} ≤ y_{r,p}. Gog needs the slack e = y_{r+1,p+1} − y_{r,p} to satisfy e ≥ 0. Magog needs e ≤ 1 and
     y ≤ n.
4. **Hard constraints for any (n,3) rule,** from exhaustive scratch checks:
   * **(C1)** No bijection Gog(n,3) → Magog(n,3) commutes with truncation to k=2, for n = 5, 6, 7. The fibre-size
     distributions differ (VERIFIED_FINITE_RESULT, scratch; lit: `fibres_proj.py`). Any (n,3) rule must therefore
     rewrite the "k=2 part" depending on the third row.
   * **(C2)** No 3-row intermediate class that mixes a Gog-type and a Magog-type row relation is equinumerous with
     (n,3), among 21168 classes (row-length orders, bound offsets, relation types, alignments). An example is
     Gog-between-rows-1,2 with Magog-between-rows-2,3: it has 236838 objects at n=7, against 76505 (corrected 2026-09-26 by the scouting cross-check; the 312381 figure belongs to the reverse class Magog-1,2 / Gog-2,3). This makes
     precise Bettinelli's stated obstacle to iterating his 2-row move (lit: `mixed.py`, `census2.py`).
   * **(C3)** Zeilberger's refinement vectors (the Gog hypotenuse and the Magog right border) are not
     equidistributed (lit: `borders.py`).
   * **(C4)** From the frozen statement: (s,t) and β cannot be preserved together.
5. **Every other known partial bijection concerns triangles and subclasses, not trapezoids with k ≥ 3.** These
   are:
   * permutations (Striker 2018);
   * gapless triangles (ACG11);
   * reduced 1432-avoiding pipe dreams (Huang–Striker 2024);
   * BC's left trapezoids and the (n,3,3,3) pentagons (a different conjecture).

   Magog matrices (Holmlund–Striker 2025; Bansal–Striker 2026) are a model of TSSCPPs, not a bijection.
   Fischer–Konvalinka sijections are signed, and they cover ASM/DPP, not TSSCPP.
6. **No 2015–2026 source claims k ≥ 3,** consistent with the prior-art gate. The newest status statement is
   Bansal–Striker (April 2026): "no satisfying explicit bijection … is known".
7. **The ranked candidate menu is in §5.** In order:
   * R1: CB12-style diagonal insertion plus learned repairs, then S;
   * R2: an osculating ↔ vicious 3-row tail-swap program in F1;
   * R3: a slack-deletion recursion that preserves (s,t);
   * R4: gap/negative-slack exchange in F2 that fixes the gapless intersection;
   * R5: the pipe-dream / boolean-triangle route;
   * R6: toggle-group / orbit matching;
   * R7 (fallback, not T3): sijection compilation.

---

## 1. Coordinate frames

The known techniques live in different coordinates. Choosing the frame is the first design decision for any
(n,3) search. Every frame statement below was checked as an **equality of sets** (not just of counts) for all
1 ≤ k ≤ n ≤ 7 (VERIFIED_FINITE_RESULT, scratch, one implementation).

**F0: canonical (Zeilberger).** Gog(n,k) is the first k columns d_{i,j} of a monotone triangle with row 1 equal to
(1..n). Magog(n,k) is the first k rows c_{i,j} of a Magog triangle, with c_{i,j} ≤ j. The shapes are conjugate. For
k=1 the two sets coincide.

**F1: conjugate frame** (lit: `frame1.py`). Put x_{r,s} := d_{s,r} − (r−1) for Gog and x_{r,s} := c_{r,s} for Magog.
Both then have k rows, row r of length n+1−r, with 1 ≤ x_{r,s} ≤ s and weakly increasing rows.
* **Magog:** x_{r+1,s} ≤ x_{r,s}.
* **Gog:** x_{r,s} ≤ x_{r+1,s} and x_{r,s+1} ≤ x_{r+1,s} + 1.
* **Reading:** Gog is "ascending, with no jump of 2 across the diagonal"; Magog is "descending". Bettinelli's
  conditions (Bet16, Defs 1–2) are this frame for k=2, with his Gog row g₂ shifted by 1. For k ≥ 2 the F1
  intersection has 2^{n−1} elements (all rows equal, with steps ≤ 1).
* **Krattenthaler's m.** Replace s by s+m in the bound. `mixed.py` confirms that the m=1 counts equal the m=0
  counts at n+1.

**F2: Striker frame** (lit: `frame.py`). It uses a triangle y with rows r = 1..n, row r having r entries, and bottom
row y_{n,·} = (1,…,n).
* **Maps into the frame.**
  * Gog: complete d by the maximum, d_{i,j} = i+j−1 for j > k. Set x_{r,p} = d_{n+1−r,p}, then apply BC's
    reflection ρ: y_{r,p} = n+1 − x_{r,r+1−p}.
  * Magog: y_{i,p} = c_{i+1−p, n+1−i} + p − 1, with c ≡ 1 in rows > k.
* **Common conditions:** the rows are strictly increasing, y_{r+1,p} ≤ y_{r,p}, and y_{r,p} = p for p ≤ r−k (only
  the k rightmost entries of each row are free).
* **Gog:** y_{r,p} ≤ y_{r+1,p+1}, i.e. the slack e_{r,p} := y_{r+1,p+1} − y_{r,p} is ≥ 0.
* **Magog:** y_{r+1,p+1} ≤ y_{r,p}+1, i.e. e ≤ 1, together with y ≤ n.
* **What the frame is.** This is Striker's Definition 2.9 magog triangle (fetched 1508.02975). It matches
  Holmlund–Striker's remark that monotone ∩ magog triangles are the "gapless" triangles. The G-frame triangle is
  literally BC's canonical completion of the right Gog trapezoid, so F2 on the Gog side coincides with F3.
* **Intersection G∩M** (the gapless trapezoids, e ∈ {0,1}):

  | k | n = 3..7 |
  |---|---|
  | 1 | 2^{n−1} |
  | 2 | C(2n−2,n−1) |
  | 3 | 6, 26, 136, 784, 4800 (not in the OEIS) |
  | triangle | 6, 26, 162, 1450, 18626 = OEIS A180349 "Gog words avoiding 312" (P, JSON fetched) |

* **Striker's poset form.** Striker's tetrahedral-poset result (1408.5391, Thm 2.9 and §5; P) is the poset form of
  the same picture. ASMs are the order ideals of T_n({b,y,o,g}) and TSSCPPs those of T_n({r,g,o,(y)}): the two
  4-colour subposets differ in one colour class of covering relations. The colour-to-inequality dictionary is
  garbled in our extraction and was not transcribed.

**F3: GT / GOGAm frame** (CB12, BC13, BC16).
* **Coordinates.** X_{i,j} with n ≥ i ≥ j ≥ 1, X_{i+1,j} ≤ X_{i,j} ≤ X_{i+1,j+1}, and top row X_{n,·}. The right
  (n,k) Gog trapezoid, completed by X_{ij} = j for i−j ≥ k, is exactly the F2 G-triangle (y = X).
* **Magog is not F2 here.** BC's Magog is a *weak* GT triangle with X_{jj} ≤ j, and c_{r,s} = X_{s+r−1,s}.
* **GOGAm** is S(Magog), where S = ω₁ω₂⋯ω_{n−1}, ω_j = s_j s_{j−1}⋯s₁, and s_k is the Berenstein–Kirillov (BK)
  piecewise-linear involution on row k:
  X_{k,j} ↦ max(X_{k+1,j}, X_{k−1,j−1}) + min(X_{k+1,j+1}, X_{k−1,j}) − X_{k,j}.
* **Checks** (lit: `stdproc.py`): our implementation of S is an involution, and it maps Magog(n,k) completions
  injectively (n ≤ 6, k ≤ 4 and triangles).
* **GOGAm inequalities** (CB12, Prop. 1): X_nn ≤ n, and
  Σ_{i=0}^{n−k−1} (X_{j_i+i,j_i} − X_{j_{i+1}+i,j_{i+1}}) + X_{j_{n−k}+n−k,j_{n−k}} ≤ k
  for all chains n = j₀ > j₁ > … > j_{n−k} ≥ 1.

**F4: corner-sum / sign-matrix frame** (HS25, BS26; P). ASMs and magog matrices are both "square sign matrices".
* **Square sign matrices:** column partial sums are in {0,1} and row partial sums are ≥ 0. There are 2^{C(n,2)} of
  them (Aval).
* **ASM:** row partial sums are ≤ 1.
* **Magog matrix:** the "special inequality" holds.
* **In corner sums** (BS26, Def. 4.2):
  * both families: c_{i,j} − c_{i,j−1} ∈ {0,1} and c_{i,j} ≥ c_{i−1,j};
  * ASM additionally: column increments ∈ {0,1};
  * Magog additionally: c_{i+1,j+1} + c_{i,j−1} ≥ 2c_{i,j}.
* **Trapezoids in this frame.** On the Gog side, by Gangl's remark (Gan25 §6; P), Gog(n,k) ≅ ASMs with at least
  n−1−k all-zero diagonals at a fixed corner (his TR statistic). The Magog-trapezoid subset of magog matrices was
  not identified (open TODO).

---

## 2. Technique catalogue (exact scope, moves, preserved statistics, extension to (n,3))

### 2.1 Krattenthaler's k=1 involution κ (Kra, item (4); P from the DVI, reconstructed)

* **Scope.** Arrays a₁ ≤ … ≤ a_n with a_i ≤ m+i: the (m,n,1)-Gog and Magog trapezoids, which coincide as sets.
* **Move** (reconstructed from the garbled DVI worked example, then checked):
  * While the array is nonempty, with current length ℓ, give its entries the right-aligned bounds
    m+n−ℓ+1, …, m+n.
  * Delete the **leftmost entry of minimal slack** (bound − value), and output slack + 1.
  * The output sequence is the image.
  * The note's example is (m,n) = (1,6): 1 3 3 5 5 6 ↦ 1 1 2 2 5 7, and our reconstruction reproduces it.
* **Checked** (lit: `kratt_k1.py`): κ is an involution on (m,n,1) arrays for m ≤ 3 and n ≤ 9. It maps #Maxima to
  #Minima and #Minima to #Maxima (EXPERIMENTAL_SIGNAL).
* **Preserves:** it swaps (Maxima, Minima). Composed with the identity Gog(n,1) = Magog(n,1), it proves MRR
  Conj. 7′ and Krattenthaler's conjecture for k=1, bijectively.
* **Extension to k ≥ 2.** None is published. Krattenthaler (2016 update) lists only k=1,2 as solved, and neither
  k=2 bijection preserves (s,t).
* **Our check** (lit: `t2star_try.py`). Applying κ row by row in F1 breaks the inter-row relation in all but
  2^{n−1} cases, so the naive compositions with Bettinelli fail.
* **Obstacle** (ours): κ uses only the row's own bounds, but for k ≥ 2 the Maxima (last Gog column) and Minima
  (first Gog column) sit in different rows or columns.

### 2.2 Cheballah–Biane (n,2) right trapezoids (CB12 = arXiv:1105.4986, SLC 66; P, full)

* **Scope.** A bijection from right (n,2) Gog trapezoids to right (n,2) GOGAm trapezoids; composing with S gives
  Magog(n,2).
* **Restrictions.** It restricts to (n,1) (only rules (i) and (ii) fire), and to CB12's "(n,2,k)" sub-trapezoids:
  * Gog: X_jj = n for j ≥ k, and X_{j,j−1} = max(X_{k,k−1}, j−1);
  * Magog: X_ij = 1 for j ≤ k.

**Key notions (CB12 §3.1).**
* An **inversion** of a Gog triangle is (i,j) with X_{i,j} = X_{i+1,j}. Their number equals the ASM inversion
  number (MRR83).
* (i,j) is **covered** by inversion (k,l) if (i,j) = (k+p, l+p) for some p ≥ 1, i.e. it lies up-right on the same
  SW-NE diagonal.
* The **standard procedure** subtracts 1 from every entry covered by an inversion.
  * For (n,1) it is a bijection outright.
  * BC16 Prop. 9.4: permutation triangles are "admissible", meaning every intermediate triangle is GT.

**Algorithm (CB12 §3.3).**
* **Build order.** Build the output NW-SE diagonal by diagonal (fixed j, from j = n down to 1).
* **State after step k.** u_i = X_{n−i,n−i} (SW-NE diagonal 0), v_i = X_{n−i+1,n−i} (diagonal 1), and all fixed
  entries equal to n−k+1.
* **Adding diagonal j = n−k** with new (u_k, v_k) = (a_k, b_k):
  * **(i)** v_k = u_k = n−k: subtract 1 from all previous u_i and v_i.
  * **(ii)** v_k = n−k < u_k: subtract 1 from the previous v_i.
  * **(iii)** n−k < v_k = u_k: subtract 1 from the previous u_i. Then:
    * **(iiia)** if the result is GT, keep it;
    * **(iiib)** otherwise also subtract 1 from the previous v_i, and set v_k := n−k.
  * **(iv)** n−k < v_k < u_k:
    * **(iva)** if v_k ≤ v_{k−1}, do nothing;
    * **(ivb)** otherwise let l = max{i : v_{k−i} ≤ v_k − i}, set v_k = … = v_{k−l+1} := n−k and
      v_{k−l} := v_k − l.
  * In every case u_k is kept.
* **Inverse.** The rule applied at each step is read off the new leftmost diagonal. Rules (ii), (iiib) and (ivb)
  are separated by CB12's Lemma 7:
  * l := 1 + max{i : v′_{k−i} = n−k};
  * v′_{k−l} + l < u′_k ⇔ rule (ivb) was applied.

**Our reconstruction** (lit: `cb12.py`; EXPERIMENTAL_SIGNAL).
* It is a bijection onto GOGAm(n,2) for n = 3..8 (113945 objects at n=8), and it preserves X₁₁.
* It equals the plain standard procedure exactly on the objects where neither (iiib) nor (ivb) fires: 11563 of
  12935 at n=7. These are exactly the admissible objects in BC's scan order; the three sets are equal for
  n = 4..8 (lit: `cb12_vs_adm.py`).
* Rule usage at n=8, as the number of objects using each rule: (i) 28859, (ii) 113944, (iiia) 58338,
  (iiib) 13969, (iva) 109406, (ivb) 1089.

**Preserves.**
* The bottom entry X₁₁ = β_G. It corresponds to β on Magog through CB12 Lemma 1, the explicit formula for the
  right diagonal of S(X).
* Not (s,t) (Krattenthaler says so).

**Extension to (n,3)** (our data; lit: `stdproc2.py`, `stdproc4.py`, `stdproc3.py`).
* On right (n,3) trapezoids the plain procedure's output Y is GT for:

  | n | GT / total | % |
  |---|---|---|
  | 5 | 354 / 387 | 91.5 |
  | 6 | 4187 / 4862 | 86.1 |
  | 7 | 62798 / 76505 | 82.1 |

  For comparison, at n=7: (7,2) gives 92.4% and (7,4) gives 74.7%.
* Whenever Y is GT it lies in GOGAm(n,3) and is injective. The unmatched GOGAm objects are exactly as many as the
  failures.
* **Scanning in BC's order** (NW-SE diagonals from the right; within a diagonal from NW to SE), the admissible
  counts are 351, 4041 and 58554 for n = 5, 6, 7.
* **First-failing pattern.** At the diagonal where the partial triangle first fails to be GT, the new diagonal's
  inversion pattern ([u=v], [v=w], [w=fixed]) is always one of (0,1,0), (1,0,0), (1,0,1) or (1,1,0). At n=7 the
  counts are 7761, 3106, 5214 and 1870. The patterns (0,0,0), (0,0,1), (0,1,1) and (1,1,1) never fail first.
* **k=2 control.** The only first-failing pattern is (1,0), which is CB12 case (iii) → (iiib). At n=7 it occurs
  1372 times, which is exactly the number of objects using (iiib).
* **Violations** are always of the form Y_{i+1,j} > Y_{i,j} (the lower-left neighbour exceeds the entry). They
  lie only on SW-NE diagonals d = 0 and 1 (none on d = 2).
* **Inversion sets.** In general Y has different inversions from X: only 4015 of 62798 keep them at n=7. The
  admissible-case inverse ("add back along Y's inversions") therefore does not invert the non-admissible
  successes.
* **Authors' obstacle.** BC write that the procedure "does not work for (n,k) trapezoids with k > 1 but, by making
  some adequate adaptations, we will obtain a bijection for (n,2)". They printed no k=3 attempt for right
  trapezoids. The chaining of (ivb) cascades (CB12 Lemmas 3–6) is where the proof effort goes.

### 2.3 Biane–Cheballah: left trapezoids, pentagons, inversions and coinversions (BC13 = arXiv:1209.4799, FPSAC 2013; BC16 = arXiv:1401.6516, JCTA 138 (2016) as "Gog and GOGAm pentagons"; P, full)

* **Scope.**
  * *Left* (n,k) Gog trapezoids against *left* GOGAm trapezoids (the k leftmost NW-SE diagonals): a bijection for
    k ≤ 2.
  * Pentagons (n,3,3,3), which are really 3-row GT triangles: a bijection.
  * (n,3,3,5) is announced "along the same lines", unprinted.
  * These are a different conjecture (BC Conj. 3.2/7.2) from P06. Gangl 2025 says the pentagon conjecture is still
    open.
* **Moves for the left (n,2) case.**
  * Scan the inversions i₁ > … > i_k of the leftmost diagonal from NW.
  * At each one, find m = the largest index with Y_{m,2} = Y_{i_{l+1}+1,2}.
  * Shift a block of the first diagonal down by one position (Y_{i,1} := Y_{i+1,1}) and subtract 1 from a block of
    the second diagonal.
  * This is a "sliding" version of the standard procedure. The number of inversions in the leftmost diagonal is
    preserved; their positions are not.
* **Pentagon (n,3,3,3).**
  * Entries a…f, with the Gog conditions a < d < f, b < e, f ≤ n.
  * GOGAm conditions: f ≤ n, f−e+d ≤ n−1, f−c+b ≤ n−1, f−e+d−b+a ≤ n−2.
  * There are 2³ = 8 inversion patterns. Seven are admissible and use the standard procedure; one exceptional case
    gets a special image.
  * **This is the only printed "k=3-flavoured" bijection** (three diagonals, 8 patterns, one repair). It is the
    closest precedent for R1.
* **Standardizations** (BC16 §11). These are maps from Gog triangles of size n to size n−1:
  * the projection P deletes the top row;
  * left standardization L decrements the entries on the "tails" m_j;
  * right standardization R is L conjugated by ρ.
  * They control (inversions, coinversions) = (µ, ν): the pairs (µ,ν) that occur are characterized
    (Thm 11.3), and n(n−1)/2 − µ − ν is the number of −1s in the ASM.
  * Use for P06: a template for recursive "delete one row and repair" maps (see R3).
* **Statistics** (BC16 §8, Conj. 8.1, triangles only):
  * α (Gog: #{k : X_{k,1} = 1}, the 1 in the leftmost ASM column);
  * β (Gog: X₁₁; Magog: Σ X_{n,i} − Σ X_{n−1,i});
  * γ (Gog: #{k : X_{k,k} = n}; Magog: a path-defined statistic).
  * They are conjectured equidistributed across Gog, Magog and GOGAm. Left trapezoids come with the refined
    X₁₁ Conj. 4.4/9.5.
* **Extension to (n,3) right trapezoids.** It is not attempted. BC remark that the S-image of left GOGAm
  trapezoids "does not have a simple direct characterization" on the Magog side.

### 2.4 Bettinelli (n,2) (Bet16 = arXiv:1512.03305 v2, SLC 75 B75e; P, full)

* **Scope.** A bijection Magog(n,2) → Gog(n,2) with an explicit inverse. It extends *verbatim* to
  Krattenthaler's (ℓ,n,2) for all ℓ ≥ 0, by adding ℓ to the bounds.

**Mechanism in his coordinates.**
* Magog rows m₁ (length n−1) and m₂ (length n), with m_{1,j} ≤ m_{2,j} ≤ j.
* Gog rows g₁ (length n) and g₂ (length n−1), with g_{1,j} < g_{2,j} < j+2 and g_{1,j+1} ≤ g_{2,j}.
* A **bug** is j ∈ [1,n−2] with m_{1,j+1} > m_{2,j}+1.
* **Case 1** (smallest bug k):
  * g₂ = (m_{2,1}+1, …, m_{2,k−1}+1, m_{2,k+1}, …, m_{2,n});
  * g₁ = (m_{1,1}, …, m_{1,k}, m_{2,k}, m_{1,k+1}−2, …, m_{1,n−1}−2).
* **Case 2** (no bug, m_{2,n−1} < m_{2,n}): g₂ = (m₂+1 on 1..n−2, then m_{2,n}), and g₁ = (m₁, m_{2,n−1}).
* **Case 3** (no bug, m_{2,n−1} = m_{2,n}): g₂ = m₂+1 on 1..n−1, and g₁ = (m₁, m_{2,n}+1).
* **Inverse.** k := max{j ∈ [2,n−1] : g_{2,j−1} ≤ g_{1,j+1}+1}, with three mirrored cases. The printed third case
  has a typo; it must read g_{1,n} = g_{2,n−1} (frozen statement §5, checked for n = 3..9).

**Reading in F1** (our interpretation, not the author's words).
* Magog is two descending ballot rows and Gog is two ascending rows with the no-jump condition.
* In cases 2 and 3, Φ *swaps the two rows* (the long Magog row becomes the short Gog row, shifted by +1) and
  repairs the length mismatch at the right end. The no-bug condition is exactly the Gog no-jump condition for the
  swapped rows.
* In case 1, at the first bug, the row tails are exchanged with shifts (+1 on one side, −2 on the other) and a
  one-position index shift. This is a Lindström–Gessel–Viennot style *first-conflict tail swap*.
* In path language: Magog is a vicious (nested) pair and Gog an osculating pair, and Φ converts one into the
  other.
* Bettinelli notes a similarity with Krattenthaler's q-log-concavity injection (Kra89, §2). That injection moves
  one chosen entry of one strictly increasing row into another after adding a constant.

**Preserves.** None of the MRR/Krattenthaler statistics, nor β.
* It is not compatible with the k=1 ⊂ k=2 embedding: only 3 of C_n embedded objects map to embedded objects
  (frozen statement §5).
* In F2 it is highly non-local: it fixes 0–10 gapless objects out of C(2n−2,n−1), and at n=8 it changes
  typically 7–13 of the 36 frame entries (lit: `bett_frame.py`).

**Authors' obstacle for (n,3)** (verbatim): "we did not manage to extend this bijection to (n,3) trapezoids … Φ_n
exchanges the sizes of two consecutive rows so that one could think that … we would need to apply a similar
operation several times … whenever a third row is present, we cannot slide the boxes of two consecutive rows
without breaking the rules."

**Our quantification** (lit: `mixed.py`, `census2.py`; EXPERIMENTAL_SIGNAL).
* In F1 with the natural row lengths, the mixed classes are much larger than (n,3):

  | class | n=4 | n=5 | n=7 | n=9 |
  |---|---|---|---|---|
  | "Gog relation between rows 1–2, Magog between 2–3" | 56 | 701 | 236838 | 146547935 |
  | the reverse mixed class (Magog 1–2, Gog 2–3) | 59 | 796 | 312381 | 221254727 |
  | (n,3) | 42 | 387 | 76505 | 30353908 |

* **Census.** We also tried every 3-row class with:
  * any order of the row lengths (n, n−1, n−2);
  * per-row bound offsets in {0,1};
  * seven relation types per adjacent pair: ≤, ≤+1, <, Gog-type, "≥ only", "no-jump only", ">";
  * alignment shifts in {−1,0,1}.

  That is 21168 classes. The only ones with counts 42, 387, 4862, 76505 (n = 4..7) are:
  * Gog and Magog themselves;
  * their redundant-bound or reversed-order variants;
  * one lengths-(n−2, n, n−1) class, which we proved to be Magog re-encoded (lit: `census_x_check.py`, n ≤ 7).

  No class mixes a Gog-type with a Magog-type relation.
* The k=2 census found only the trivial variants (lit: `census_k2.py`).
* **Conclusion.** A k=3 Bettinelli-type rule cannot be a composition of adjacent 2-row moves through intermediate
  trapezoid classes defined by local inequalities. It must act on three rows at once, or carry non-local state
  (for example a bug position).

### 2.5 Schützenberger involution and BK toggles (Berenstein–Kirillov 1995, via CB12/BC16; P for the formulas; the original is M)

* **Moves.** s_k reflects every entry of row k inside its interlacing interval. S = ω₁⋯ω_{n−1} is the
  Schützenberger involution transported from SSYT. The s_k do not satisfy the braid relations.
* **Formula** (CB12 Lemma 1): Y_nn = X_nn, and the right diagonal of Y = SX is an explicit max over chains. This
  gives the GOGAm inequalities and the β identity.
* **Scope.** S is a bijection between Magog and GOGAm for every k. The right-trapezoid shape is preserved: entries
  equal to 1 for i−j ≥ k stay 1 (BC16 §5).
* **Use for (n,3).** S is the second half of R1. The Gog → GOGAm half is the open part.
* **Striker–Williams toggles.** Their order-ideal toggles are the same kind of operation (piecewise-linear toggles
  on GT patterns specialize BK). R6 uses them.

### 2.6 Striker and coauthors

**(a) Tetrahedral poset** (Striker 2011, Adv. Appl. Math. 46; arXiv:1408.5391; P, §§2, 4–6).
* **Construction.** ASMs, TSSCPPs, SSYT of staircase shape, tournaments, Catalan objects and TSPPs are the order
  ideals of colour-restricted subposets T_n(S) of a single tetrahedral poset.
* **ASM against TSSCPP.** They are the 4-colour sets {b,y,o,g} and {r,g,o,(y)}. In array form X_n(S) they are
  staircase arrays with 0 ≤ x_{i,j} ≤ j plus one inequality per colour, and they differ in one colour class.
* **Common supersets.** Both sit inside the 3-colour "tournament" and "SSYT" posets, with 2^{C(n,2)} ideals.
  Tournaments ↔ SSYT uses Sundquist's jeu de taquin with column deletion. ASMs map into tournaments through
  Hamel–King's primed-tableaux jeu de taquin (2-enumeration). TSSCPPs are the tournaments satisfying an explicit
  upset-count condition (Thm 6.6).
* **Striker's verdict:** "viewing both ASMs and TSSCPPs as subsets of tournaments (or SSYT) has not produced the
  elusive bijection."
* **The 5-colour intersections** ASM ∩ TSSCPP have no product formula.
* **Trapezoids** are not discussed.

**(b) Permutation TSSCPPs** (Striker 2018, Ann. Comb. 22; arXiv:1508.02975; P, §§2–3).
* **Encoding chain.** TSSCPP → Doran/Di Francesco nest of non-intersecting paths with vertical and diagonal steps
  → **boolean triangle** b_{i,j} ∈ {0,1}. The partial-sum condition is
  1 + Σ_{k=j+1}^{i′} b_{k,n−j−1} ≥ Σ_{k=j}^{i′} b_{k,n−j}.
* **The class.** Permutation TSSCPPs are those whose boolean triangle has weakly decreasing rows; there are n! of
  them.
* **Bijection.** The monotone triangle is a_{i,j} = a_{i+1,j} if b_{i,j} = 0 and a_{i+1,j−1} if b_{i,j} = 1.
  Each entry copies one of its two lower neighbours, which forces an ASM with no −1s.
* **Preserves:**
  * inversion number ↔ number of 0s;
  * position of the 1 in the last ASM row ↔ number of 0s in the last boolean row;
  * position of the 1 in the last column ↔ lowest 1 in diagonal n−1.
* **Outlook stated by Striker** (§3.3):
  * no global TSSCPP statistic for inversions is known, since the number of zeros is not equidistributed with
    inversions;
  * the guess "−1s ↔ '01' patterns in boolean rows" holds for n ≤ 4 and fails for n ≥ 5.
  * Proposed start: determine row n−1 of the monotone triangle from the bottom boolean row by left-justifying, then
    proceed as in the permutation case — "after that, though, it is unclear how to proceed."
* **Trapezoid localisation.** Where Magog(n,k) sits in the boolean triangle is not stated. It is an implementation
  TODO for R5.

**(c) Promotion, rowmotion and gyration** (Striker–Williams 2012, EJC; arXiv:1108.1172; P, §8).
* Wieland's FPL gyration equals rowmotion on J(A_n), up to conjugacy in the toggle group.
* ASM "superpromotion" and TSSCPP rowmotion both have order divisible by 3n−2.
* They propose an Armstrong–Stump–Thomas style orbit-matching bijection. They state that it **fails**: "not every
  orbit contains such an element" (from the (n−1) embedding). It is usable only for data gathering.

**(d) Toggle group and Razumov–Stroganov** (Striker 2015, arXiv:1503.08898; Pa). There is no TSSCPP content;
recorded only as background for R6.

**(e) Magog matrices** (Holmlund–Striker, Ann. Comb. 29 (2025), arXiv:2312.03564; P, §§1–3.1).
* **Model.** TSSCPP ↔ {0,±1} "magog matrices": square sign matrices satisfying the special inequality. The map to
  magog triangles is the ASM ↔ monotone triangle map (partial column sums, then the positions of the 1s).
* **Properties.** Magog matrices without −1s are the 132-avoiding permutation matrices. The paper gives refined
  enumerations by boundary 1s and by inversion number.
* It is **not** an ASM bijection. Its use for P06 is frame F4.

**(f) The Many Faces of Magog Matrices** (Bansal–Striker, arXiv:2605.00079, 30 Apr 2026; P). It gives magog
analogues of corner-sum matrices, height functions, FPLs and vertex models, all in explicit bijection with each
other. There is no ASM–TSSCPP bijection. It states that "no satisfying explicit bijection … is known".

**(g) Pipe dreams** (Huang–Striker, Forum Math. Sigma 12 (2024) e17; arXiv:2303.10463; P, §§1–3, 6). This is the
paper for the task's "reduced/pattern-avoiding case"; that result is Huang–Striker, not Holmlund–Striker.
* **Chain.** TSSCPP → boolean triangle, flipped → pipe dream (1 = cross, 0 = elbow). TSSCPPs are exactly the
  "pseudo-Yamanouchi" pipe dreams: bounded compatible sequences with 1 + count(k,j) ≥ count(k,j+1).
* Gao–Huang's bijection sends reduced pipe dreams to reduced bumpless pipe dreams (BPDs). BPDs ↔ ASMs (Weigandt, cited as [Wei21] in HuS24).
* **Result.** A weight-preserving injection TSSCPP_red(π) → ASM_red(π) (Thm 1.1), which is a bijection when π
  avoids 1432.
  * The weight is: ones in row k of the boolean triangle ↔ NW-zeros (positive inversions) in row k of the ASM.
* There is also a poset-preserving bijection for π avoiding 1432 and 2143, via slide/droop moves.
* **Coverage** at n = 1..7 (Table 1; P):

  | class | n=1..7 |
  |---|---|
  | two-diagonal (= #(n,2)) | 1, 2, 7, 35, 219, 1594, 12935 |
  | 1432-avoiding bijection | 1, 2, 7, 36, 246, 2135, 23067 |
  | reduced injection | 1, 2, 7, 40, 362, 5125, 112941 |
  | all ASMs | 1, 2, 7, 42, 429, 7436, 218348 |

* **Obstacle** (§6): non-reduced pipe dreams, and permutations containing 1432, have no natural partner. Two
  TSSCPPs at n=4 are already unmatched.
* **Trapezoids:** not considered.

### 2.7 Ayyer–Cori–Gouyou-Beauchamps: gapless triangles (EJC 18(2) P26, 2011; arXiv:1101.1666; Pa)

* **Scope.** A "natural simple bijection" between gapless monotone triangles (column differences in {0,1}) and
  gapless Magog triangles.
* **In F2** both are literally the intersection G∩M, so the natural map is the identity in that frame (our
  reading).
* Among permutations, gapless ↔ 312-avoiding. Gog words give pattern-avoidance characterizations.
* **Counts:** A180349. The trapezoid version is our F2 intersection (§1).
* **Extension:** nothing beyond the intersection. The whole difficulty lies in G\M ↔ M\G (R4).

### 2.8 Fischer–Konvalinka sijections (FK20 Part I = arXiv:1910.04198, EJC 27(3) P3.35, P for the intro and §6; Part II = arXiv:1912.01354, IMRN 2020, Pa for the intro and conclusion; AofA 2020 and PNAS 2020 surveys, S)

* **Scope.** A bijective proof, with signs, of the operator formula for monotone triangles with an arbitrary
  bottom row. It yields the ASM product formula and ASM ~ DPP, including the refinement by the top-row 1. It says
  nothing on TSSCPP; ASTs ~ TSSCPP is only listed as future work.
* **Why signed** (their §1):
  * the operator ∏(E_{k_p} + E^{−1}_{k_q} − E_{k_p}E^{−1}_{k_q}) expands into signed monomials, an
    inclusion–exclusion over the strictness cases l_{i−1} < k_i ≤ l_i and l_{i−1} ≤ k_i < l_i;
  * the arrow patterns deform the bottom row into non-increasing sequences, which need Fischer's signed
    extension of GT patterns to arbitrary integer rows.
* **Their assessment:** "After the above simplifications, it seems that signs seem to be unavoidable". Is there a
  sign-free bijective proof? "Such a proof has also not been found so far."
* **Composition** is by a Garsia–Milne-type involution principle.
* **Their speculation** (Part II, conclusion): the ASM–plane-partition bijections "will involve some sort of jeu de
  taquin".
* **Pieces that restrict to trapezoids.**
  * The Gog side of Zeilberger's identity *is* a truncated monotone triangle count. Fischer's operator formula for
    truncated monotone triangles (Fis11, cited in Fis18) and the CT formulas of Fis18, which include the inversion
    numbers inv and inv′, would be the input.
  * The Magog side is a positive LGV determinant (Krattenthaler's proof). The Gessel–Viennot involution is itself a
    sijection.
  * The missing piece is the CT symmetrization identity (Zeilberger's W(B_k) step), which has no known
    combinatorial proof.
* **Status for P06.** Frozen §8.1 excludes sijections from T3. A sijection compiled by the involution principle
  would be reportable only separately (R7).

### 2.9 Refined enumerations (these give the statistics a bijection is expected to carry)

* **MRR86** (X; restated by Ishikawa 2006, P, intro):
  * **Conj. 2:** for each r = 1..n the statistic U_r on TSSCPPs (shifted-plane-partition form B_n) is
    distributed like the position of the 1 in the ASM top row.
  * **Conj. 3:** the pair (U₁, U₂) is distributed like the (top, bottom) positions.
  * **Conj. 7:** #B^k_n = #M^k_n, i.e. trapezoids. **Conj. 7′** adds the pair of statistics.
  * Ishikawa gives Pfaffian and CT expressions for Conj. 2, 3 and 7. He writes that their "evaluation problem …
    [is] still difficult".
* **Fonseca–Zinn-Justin 2008** (P): proves MRR Conj. 3, the doubly refined triangle case, non-bijectively.
* **Ayyer–Romik 2013** (Adv. Math. 235; Pa): top-left-bottom and top-left-bottom-right refined ASM enumerations
  (the full boundary correlation). No TSSCPP counterpart is given.
  * Karklinsky–Romik and Fischer–Romik: top-top (the first two ASM rows) (S, via AR13 §1).
  * Stroganov: a top-bottom formula (S).
* **Fischer 2018** (JCTA 158; P, intro and §5). CT formulas for refined Gog trapezoids:
  * Krattenthaler's Minima and Maxima;
  * BC pentagons with a fixed bottom entry;
  * inv and inv′, with the "v = 1−u" independence;
  * Magog LGV/CT versions.

  §5 lists the tools for relating Gog-type CTs, ∏(x_j − x_i)(1 + x_j + x_i x_j), to Magog-type CTs,
  ∏(x_j − x_i)/(1 − x_i x_j), namely the Zeilberger/FZJ symmetrizer identities.
* **Fischer–Höngesberg 2025** (arXiv:2502.09343; Pa): an operator formula for monotone *trapezoids* (top rows cut
  off, free top row) with a "hidden operator". This is a different truncation from Gog trapezoids. It is an
  enumerative tool only.
* **Gangl 2025** (Adv. Math. 474; P, §§2, 6):
  * alternating sign pentagons (n,l,r) with statistic ρ ~ (0, n, r+2−n, r−l)-Magog pentagons with MRR's τ;
  * **Cor. 6.2–6.3:** #Magog(n,k) with τ = p equals #(n,0,n+k−2)-ASPs with ρ = p. Combined with Zeilberger this
    gives part of Behrend's conjecture.
  * **Remark:** #Gog(n,k) = #ASMs with n−1−k all-zero corner SE-diagonals (TR). Gangl writes "TR(M) = r". We read
    it as TR ≥ r, the only reading under which k = n−1 gives all ASMs.
  * The proofs are not bijective. The paper says "finding bijective proofs in this area is very hard, some say even
    impossible".
* **Aigner 2019 thesis** (P, via the prior-art file): Krattenthaler's conjecture is still Conj. 2.2.25.

### 2.10 Other encodings (background; no trapezoid bijection)

* **Doran 1993 and Di Francesco 2006** (M/S): TSSCPP ↔ nests of non-intersecting paths with vertical and
  diagonal steps (the source of the boolean triangles).
* **Beveridge–Calaway–Heysse** (arXiv:1912.12319; Pa):
  * Magog triangles ↔ minimal refinements of the de Finetti lattice F_{n,2};
  * ASM row reversal ↔ a natural involution on Gog triangles.
* **Beveridge–Calaway** (arXiv:2601.14835, Jan 2026; Pa): approval ballot triangles (binary triangles with a row
  compatibility condition) ↔ TSSCPP.
* **Hamaker–Reiner weak order on monotone triangles; Escobar–Klein–Weigandt** (arXiv:2606.13518, Jun 2026; Pa via
  WebFetch): explicit weak-order covering moves on monotone triangles, ASMs and BPDs. This is a possible source of
  Gog-side local moves (R6).
* **Fischer's slides "Where are the bijections?"** (P): restate MRR's refined conjecture as "Where is the bijection
  that switches the number of maxima and minima?" They note "so far there is not even a 'computational' proof of
  this conjecture". They also say that every arithmetic operation except division can be modelled by sijections
  (paraphrase).

### 2.11 Claims 2020–2026 on k ≥ 3 or on the general problem

* **None found.**
* The only nearby bijection claim, Schlosser (arXiv:2606.13653), concerns ASM–DPP and was **withdrawn** on
  19 Jun 2026 (per the prior-art file).
* This task's extra searches found nothing further (§7 query log):
  * technique keywords: Schützenberger/GT/Magog 2025–26, sijection/AST/TSSCPP, trapezoid k=3;
  * the 2025–26 items Fischer–Höngesberg, Gangl, Bansal–Striker, Beveridge–Calaway and Escobar–Klein–Weigandt.
* **Cheballah's thesis** (Paris 13, 2011) is not reachable: the URL cited in BC16,
  www-lipn.univ-paris13.fr/~cheballah/memoires/these.pdf, returns HTTP 404 on both the http and https variants.
  Only the theses.fr abstract exists (prior-art file).

---

## 3. Scratch computations made for this survey (summary)

All of these use one scratch implementation, and all enumerations are exhaustive. Commands are in §8.

| # | result | label |
|---|---|---|
| E1 | Frames F1 and F2 are exact (set equality, inverse maps) for all 1 ≤ k ≤ n ≤ 7 | VERIFIED_FINITE_RESULT (scratch) |
| E2 | Krattenthaler's κ, as reconstructed, is an involution swapping #Max and #Min (m ≤ 3, n ≤ 9) | EXPERIMENTAL_SIGNAL |
| E3 | The CB12 reconstruction is a bijection Gog(n,2)→GOGAm(n,2) preserving X₁₁, n ≤ 8; it agrees with the standard procedure off the (iiib)/(ivb) set | EXPERIMENTAL_SIGNAL |
| E4 | The standard procedure on (n,3) is injective where GT; it covers 82.1% at n=7; images lie in GOGAm(n,3) | EXPERIMENTAL_SIGNAL |
| E5 | First failures at k=3 occur only for the patterns (0,1,0), (1,0,0), (1,0,1), (1,1,0); violations are Y_{i+1,j} > Y_{i,j} on d ∈ {0,1} | EXPERIMENTAL_SIGNAL |
| E6 | No bijection commutes with truncation (n,3)→(n,2), for n = 5,6,7 (fibre-size multisets differ) | VERIFIED_FINITE_RESULT (scratch) |
| E7 | No mixed-relation 3-row class among 21168 is equinumerous with (n,3) for n = 4..7 | EXPERIMENTAL_SIGNAL |
| E8 | Zeilberger's refinement vectors and simple F2 statistics are not equidistributed | EXPERIMENTAL_SIGNAL |
| E9 | Bettinelli's map is non-local in F2 | EXPERIMENTAL_SIGNAL |

Remark on BC16 Prop. 9.3, which states that the standard procedure always gives a GOGAm triangle:
* its proof checks only the GOGAm inequality (5.1);
* our data (E4) shows Y is often **not GT** (13707 of 76505 at (7,3); 1222 of 7436 for triangles at n=6);
* whenever Y is GT, it is in GOGAm, which is consistent with the proposition read as "if GT, then GOGAm".

Also, admissible triangles strictly contain the permutation triangles: 392 admissible against 5! = 120 at n=5,
with BC's scan order.

---

## 4. Statistics an (n,3) bijection is expected to preserve (literature)

| # | statistic pair | status | source | notes for (n,3) |
|---|---|---|---|---|
| S1 | Gog (s = #Maxima in the last column, t = #Minima in the first column) ↦ Magog (s′ = #Minima in the last row, t′ = #Maxima in the first row); all m | **conjectured** (MRR Conj. 7′ for m=0; Krattenthaler for all m). Bijective only for k=1 (κ); open for k=2 (T2★) | Kra; MRR86 via Ish06; Fis18 Conj. 1; Aigner Conj. 2.2.25; Fischer slides | Holds numerically for (n,3), n ≤ 8 with m=0, and for n ≤ 6 with m ≤ 2 (frozen §4.2, §7.1). The s=1 fibre ≅ (n−1,3) and the s-max fibre ≅ (n,2) (frozen §7.2). Target A+(a) |
| S2 | β: Gog X₁₁ (position of the 1 in the ASM bottom row, right-trapezoid coordinates) ↦ Magog Σ X_{n,i} − Σ X_{n−1,i} (= MRR's τ/U-type statistic) | proved bijectively for k=2 (CB12). Known for triangles, non-bijectively: CB12 cite FZJ08, which proves MRR Conj. 3 and hence the single refinement. For 3 ≤ k ≤ n−2 no statement in print | CB12 §3.5.3; BC16 §8; FZJ08; Gangl τ | Holds numerically n ≤ 7 (frozen §4.3). **Incompatible with S1** on (n,3), n ≥ 5 (frozen §7.3). Target A+(b). R1 keeps it automatically |
| S3 | Filtration compatibility: the (n,k) ⊂ (n,k+1) embeddings ι (maximal completion) are respected for all k | conjectured (BC Conj. 1; also "a similar conjecture by Krattenthaler") | CB12 §2.5 | Consistent with counts. Our E6 excludes *truncation* (projection) compatibility, not embedding compatibility. Target A+(d) |
| S4 | m-extension: the same rule works for (m,n,3) for all m | Bettinelli's k=2 map has it; κ has it | Bet16 §6; Kra | A strong, cheap falsification filter. Use m = 2, 3: (1,n,3) objects coincide with (0,n+1,3) objects after deleting a trivial row or column (frozen §1a). Target A+(c) |
| S5 | Triangle-level refinements (k ≥ n−1 only): U_r for all r; (U₁,U₂) ↔ (top, bottom) ASM 1-positions; BC's α, β, γ | Conj. 2 open in general (Pfaffians known); Conj. 3 proved (FZJ08); BC Conj. 8.1 open | Ish06; FZJ08; BC16 | Relevant only through the degenerate (n,n−1) = triangle case; a uniform rule should not contradict them |
| S6 | Restricted (n,2,k) sub-trapezoids (Gog: X_jj = n for j ≥ k, …; Magog: X_ij = 1 for j ≤ k) | proved for k=2 (CB12 3.5.2) | CB12 | A natural "row-3 analogue" constraint for R1 |
| S7 | Row-refined positive inversions ↔ row-refined ones of the boolean triangle; inversion number ↔ zeros | holds only on subclasses (reduced pipe dreams; permutations); **not** equidistributed globally | HuS24; Str18 §3.3 | Do **not** impose. At most a tie-breaker |
| S8 | Inversion number and #(−1) of the ASM (inv, inv′ in Fis18) | no TSSCPP counterpart known; Striker's "01-pattern" guess fails for n ≥ 5 | Str18; Fis18; HS25 | Do not impose |

---

## 5. Ranked candidate rule families for an (n,3) bijection

**Common harness** for every family:
* train on n ≤ 6 or 7 (frozen C1);
* require exact bijectivity and an explicit inverse;
* test on unseen n ≤ 9;
* filter by constraints E6/C1 (no truncation compatibility) and E7/C2 (no mixed intermediates);
* add the extra constraints listed per family.

Sizes: |Gog(n,3)| is 387, 4862, 76505, 1426308 and 30353908 for n = 5..9.

### R1 (rank 1): CB-DIAG — diagonal insertion with standard subtraction plus a learned repair table, then S

* **Frame:** F3. Input is the right Gog trapezoid X (= F2 G-triangle). The target is GOGAm(n,3). Finally apply S,
  and convert c_{r,s} = X_{s+r−1,s}.

**State.** Process NW-SE diagonals j = n, n−1, …, 1 in turn (step k = n−j). Keep three sequences:
* u_i = X_{n−i,n−i} (SW-NE diagonal d=0);
* v_i = X_{n−i+1,n−i} (d=1);
* w_i = X_{n−i+2,n−i} (d=2);
* plus the fixed value f = n−k+1 on d ≥ 3.

**Step.** The new triple is (u_k, v_k, w_k), and the pattern is P = ([u_k=v_k], [v_k=w_k], [w_k=n−k]).
* **Default action** (the standard procedure, i.e. CB12 rules (i), (ii), (iiia), (iva)): for each set bit, subtract
  1 from all previous entries on the matching diagonal. The bits map as [w=f] → d=2, [v=w] → d=1, [u=v] → d=0.

**Repair grammar**, fired when the default result is not GT, or on a monotonicity break against the previous
step:
* **(a) extend-subtract:** also subtract 1 on one or two further diagonals, and reset the new entry of that
  diagonal to n−k. This generalizes (iiib).
* **(b) cascade on diagonal d:** l := max{i : z_{k−i} ≤ z_k − i}; set z_k = … = z_{k−l+1} := n−k and
  z_{k−l} := z_k − l. This generalizes (ivb). The variants are z ∈ {u,v,w}, plus a "coupled" cascade that moves
  both v and w.
* **(c) a trigger table** from the 4 observed failing patterns (plus downstream "no-inversion but monotonicity
  break" events) to repair programs, with a fixed priority order.
* **Size:** 4 patterns × about 15 repair programs each ≈ 5×10⁴ tables; each is evaluated at n ≤ 7 in seconds.

**Inverse requirement.** The applied rule must be identifiable from the new leftmost diagonal of the output, as in
CB12 Lemma 7. Encode this as a search constraint: the map from (output diagonal, previous state) to the rule must be
single-valued.

**Constraints.**
* When restricted to the ι-embedded (n,2) objects (the d=2 diagonal at its fixed minimal values in F3, which is
  GOGAm(n,2) ⊂ GOGAm(n,3) on the target side) it must equal CB12. A reference implementation is `cb12.py`.
* It must restrict to CB12's (n,2,k) analogues.
* X₁₁ is untouched at the last step, so β is preserved automatically (Tier A+(b)).

**Evidence.**
* CB12 at k=2 has 2 repairs.
* The BC16 (n,3,3,3) pentagon has 8 patterns and 1 exception.
* E4/E5: 82% plain coverage at n=7; failures concentrated on 4 patterns and on d ∈ {0,1}.

**Known obstacles.**
* Cascades chain (CB12 Lemmas 3–6). At k=3 a (iiib)-type repair on d=0 can trigger cascades on both d=1 and d=2.
* BC gave no right-trapezoid k=3 algorithm.
* R1 cannot give A+(a) (C4).

**Cheap first experiment.**
* Run the sequential procedure with an "oracle repair": at each failing step, enumerate all ≤ 2-diagonal
  subtract/cascade actions that restore GT.
* Record which action keeps the overall map injective on n ≤ 6.
* Check whether one action per pattern suffices.

### R2 (rank 2): OSC-VIC — simultaneous 3-row tail-swap programs (Bettinelli generalized) in F1

* **Frame:** F1. Magog = rows (c₁, c₂, c₃), descending. Gog = rows (x₁, x₂, x₃), ascending with the no-jump
  condition, lengths n, n−1, n−2.

**Program space.**
* **Row assignment** σ ∈ S₃ from Magog rows to Gog rows. The prior is reversal (c₃→x₁, c₂→x₂, c₁→x₃). Because the
  row lengths differ, reversal needs two entries moved from c₁ to c₃.
* **Conflict predicates** for each ordered pair (a,b) and offset δ ∈ {0,1,2}:
  bug_{ab,δ}(j) := x_{a,j+1} > x_{b,j} + δ. Here δ = 1 is Bettinelli's bug; δ = 2 is the natural rows-1–3 analogue.
* **Case split** on (existence, relative order) of the first-bug positions (j₁₂, j₂₃, j₁₃). There are at most 13
  orderings, plus end cases on last-entry equalities, as in Bettinelli's cases 2 and 3.
* **Per case,** each output row is a concatenation of ≤ 3 segments of input rows, cut at bug positions ±1, with
  constant shifts in {−3,…,+3} and index shifts in {−2,…,+2}.
* **Inverse.** It is found by the mirrored "max" scan, as in Bettinelli's k := max{…}. Require that the inverse
  program is in the same grammar.

**Filters, in order of cost:**
1. valid images at n = 4, 5;
2. injectivity;
3. the m-extension, i.e. the same program for (m,n,3) with m = 2, 3 (S4; Bettinelli's hallmark);
4. restriction to Bettinelli's Φ on the embedded (n,2) objects (optional, A+(d)).

**Evidence.**
* k=2 is the simplest known bijection. It only swaps and repairs at the first conflict.
* In path terms it converts a vicious pair into an osculating pair.

**Obstacles.**
* Bettinelli's own statement (§2.4).
* E7: no local intermediate class exists, so the program must be simultaneous in three rows.
* E6: the first two Gog columns must depend on c₃.

**Cheap first experiment.** Enumerate σ, the offsets, and a single-cut-point case split (≈ 10⁵ programs). Test on
(5,3) and (6,3) with early rejection.

### R3 (rank 3): KRAT-SLACK — recursive slack-deletion maps aiming at (s,t) ↦ (s′,t′)

* **Frame:** F0 or F1.
* **Idea.** Generalize κ: repeatedly delete one cell of the current object, chosen by a slack rule, and record
  (slack+1, row or column index). Then rebuild on the other side by inserting in reverse order. κ is its own
  inverse, and one hopes for the same involutive structure.

**Parameters.**
* The slack notion: to the upper bound, to the lower bound, or to a neighbour.
* The cell order: leftmost minimal slack, or per-row round robin.
* Bound re-alignment after deletion: right-aligned as in κ, or left-aligned.
* Which side's bounds are used: Gog i+j−1 against Magog j.
* The insertion rule on the target side.

**Stepping stone.** First search for T2★, an (s,t)-preserving (n,2) map (Tier B, open). The frozen §7.2 fibre
structure is a recursion filter:
* the s=1 fibre must be conjugate to the (n−1,k) map;
* the s-max fibre must be conjugate to the (n,k−1) map.

**Filters.** (s,t) preservation on (n,2), n ≤ 8; the m-extension; then (n,3).

**Evidence.** κ is the only statistic-preserving bijection known. BC16's standardizations L and R are row-deletion
maps with controlled statistics.

**Obstacles.**
* The Maxima (last Gog column) and Minima (first Gog column) live in different columns. Row-wise κ breaks the
  relations between rows (our check).
* (s,t) is incompatible with β.

### R4 (rank 4): GAP-SWAP — identity on the gapless intersection plus local gap ↔ negative-slack exchanges in F2

* **Frame:** F2. G\M is the Gog triangles with some e ≥ 2 ("gaps"). M\G is the Magog triangles with some e ≤ −1.
  Both have 76505 − 4800 = 71705 elements at (7,3).

**Program space.**
* A canonical scan order over the entries (r,p): by SW-NE diagonal d = r−p, then by r.
* A move grammar on windows of ≤ 3 × 3 entries that converts the first gap into negative slack. Examples:
  * decrease a maximal run along row r by the gap size;
  * shift a NE-diagonal run by ±1;
  * swap the roles of y_{r,p} and y_{r+1,p+1} with a correction.
* The inverse is the reverse scan on the Magog side.

**Filters.** Well-definedness on n ≤ 5, injectivity, and consistency with k=1. Even k=1 needs a non-identity map in
F2, because G(n,1) ≠ M(n,1) in this frame (intersection 2^{n−1}). Solve k=1 first as a sanity case: the
F2-image of κ or of the canonical identity must be representable in the grammar.

**Evidence.**
* The two families differ in exactly one inequality in F2, which matches Striker's one-colour difference.
* ACG11: the identity on the intersection.

**Negative signals.**
* E8: no simple F2 statistic is preserved.
* E9: Bettinelli is far from local in F2.
* The intersection is small (6.3% at n=7).

### R5 (rank 5): PIPE — the boolean-triangle / pipe-dream route restricted to trapezoids

**Steps.**
1. Implement Striker's TSSCPP → boolean triangle map via Di Francesco's paths. Locate Magog(n,3) inside it.
2. Implement HuS24's pseudo-Yamanouchi pipe dreams and Gao–Huang PD → BPD, then BPD → ASM. Locate Gog(n,3) as the
   ASMs with at least n−4 zero corner diagonals (Gangl's TR).
3. Test whether Striker's permutation bijection and the HuS24 injection send trapezoids to trapezoids.
4. If they do, the candidate is "HuS24 on reduced/1432-avoiding, plus an R1- or R2-type correction on the rest".

**Evidence.** This is the largest known partial ASM–TSSCPP correspondence for triangles (51.7% at n=7).

**Obstacles.**
* HuS24 §6: non-reduced and 1432-containing cases.
* Where trapezoids sit is unknown.
* Heavy machinery, so a poor fit for U1 uniformity unless restricted.

### R6 (rank 6): TOGGLE — toggle-group words and orbit matching

**Program space.**
* Words in BK involutions and single-entry piecewise-linear toggles on F2 or F3 (Gog-interval toggles followed by
  Magog-interval toggles), composed with the standard procedure.
* Alternatively, Armstrong–Stump–Thomas orbit matching between rowmotion/promotion orbits on the posets whose
  ideals are Gog(n,3) and Magog(n,3). These are Striker's tetrahedral subposets restricted to the trapezoid
  layers.

**Obstacles.**
* Pure toggles on GT patterns fix the top row, while Gog and GOGAm top rows differ, so toggles alone cannot work in
  F3.
* Striker–Williams report that orbit matching fails for triangles.
* This is useful mainly as a data generator.

### R7 (fallback, not T3): SIJ — sijection compilation

Build signed bijections along Zeilberger's proof:
* the Magog LGV side, with the Gessel–Viennot involution;
* the Gog side from the truncated-monotone-triangle operator formula (FK-style);
* the CT symmetrization.

Compile by the involution principle. The output is an honest bijection but not a local rule, and it is excluded
from T3 (frozen §8.1). It is listed only because FK are the sole authors with a general bijective machinery here.
Report it separately if it is ever built.

**Recommended order.** Run R1 and R2 in parallel, since they share the harness and use different frames. Run R3's
T2★ sub-search as a Tier B hedge. Treat R4–R6 as cheap probes; R7 is last.

---

## 6. Open implementation TODOs surfaced by this survey

1. Write down the exact (n,3) GOGAm right-trapezoid inequalities: specialize CB12 Prop. 1 to three free SW-NE
   diagonals, as CB12 did for k=2 in (3.1)–(3.3). This gives a fast membership test for R1 without computing S.
2. Locate Magog(n,k) inside Striker's boolean triangles and inside the magog corner-sum frame (F4). Locate Gog(n,k)
   inside BPDs.
3. Decode Krattenthaler's DVI table for κ fully. Our reconstruction reproduces its example and passes all checks,
   but the garbled intermediate lines were not matched line by line.
4. Recover the Hamaker–Reiner weak-order moves on monotone triangles (primary source not fetched) if R6 is
   pursued.

---

## 7. Sources (evidence levels) and query log

**Fetched and read by this task** (in `p06_lit/`):

| source | level | used for |
|---|---|---|
| J. Striker, "Permutation totally symmetric self-complementary plane partitions", Ann. Comb. 22 (2018); arXiv:1508.02975 | P (§§1–3.3) | boolean triangles, permutation bijection, outlook §3.3 |
| J. Striker, "A unifying poset perspective on ASMs, plane partitions, Catalan objects, tournaments, and tableaux", Adv. Appl. Math. 46 (2011); arXiv:1408.5391 | P (§§2, 4–6) | tetrahedral poset; tournaments; Sundquist and Hamel–King jeu de taquin |
| J. Striker, N. Williams, "Promotion and rowmotion", EJC 33 (2012); arXiv:1108.1172 | P (§8) | gyration = rowmotion; failure of orbit matching |
| J. Striker, "The toggle group, homomesy and the Razumov–Stroganov correspondence", arXiv:1503.08898 | Pa | background |
| A. Ayyer, D. Romik, "New enumeration formulas for ASMs and square ice partition functions", Adv. Math. 235 (2013); arXiv:1202.3651 | Pa (intro) | boundary refinements; top-top, top-bottom |
| I. Fischer, M. Konvalinka, "A bijective proof of the ASM theorem, Part II", IMRN (2020); arXiv:1912.01354 | Pa (intro and conclusion) | "jeu de taquin" speculation; scope |
| A. Beveridge, I. Calaway, "Approval ballot triangles and strict-sense ballots", arXiv:2601.14835 (2026) | Pa | TSSCPP encoding |
| A. Beveridge, I. Calaway, K. Heysse, "de Finetti lattices and Magog triangles", arXiv:1912.12319 | Pa | Magog encoding; Gog involution |
| I. Fischer, H. Höngesberg, "The number of monotone trapezoids with prescribed bottom row", arXiv:2502.09343 (2025) | Pa | enumerative tool (different truncation) |
| I. Fischer, "Enumeration of alternating sign triangles using a constant term approach", arXiv:1804.03630 | Pa | AST refined count via the operator formula |
| I. Fischer, slides "Where are the bijections? Plane partitions and ASMs", mat.univie.ac.at/~ifischer/papers/idaccr.pdf | P | sijection philosophy; conjecture statements |
| L. Escobar, P. Klein, A. Weigandt, "Weak order: ASMs, monotone triangles, and BPDs", arXiv:2606.13518 (Jun 2026) | Pa (WebFetch of the abstract) | weak-order moves (R6) |
| OEIS A180349 (JSON) | P | gapless counts |

**Fetched by the foundation workflow** (`../p06_sources/`) **and read here:**

| source | level | used for |
|---|---|---|
| Bettinelli, arXiv:1512.03305 v2 / SLC 75 B75e | P (full) | §2.4 |
| Cheballah–Biane, arXiv:1105.4986 / SLC 66 B66d | P (full) | §2.2; reconstruction |
| Biane–Cheballah, arXiv:1209.4799 (FPSAC 2013) | P (full) | §2.3 |
| Biane–Cheballah, arXiv:1401.6516 (= JCTA 138 (2016) 133–154) | P (full arXiv version) | §2.3 pentagons; standard procedure; statistics |
| Krattenthaler, "A Gog-Magog conjecture" (magog.dvi, updated 2016) | P (DVI text, math garbled) | §2.1 κ; LGV Magog formula |
| Fischer, JCTA 158 (2018); arXiv:1804.07054 | P (§1, §5, App. A) | §2.9 |
| Fischer–Konvalinka Part I, arXiv:1910.04198 | P (§1, §6) | §2.8 |
| Huang–Striker, arXiv:2303.10463 (FMS 2024) | P (§§1–3, 6, Table 1) | §2.6(g) |
| Holmlund–Striker, arXiv:2312.03564 (Ann. Comb. 2025) | P (§§1–3.1) | §2.6(e) |
| Bansal–Striker, arXiv:2605.00079 (2026) | P (§§1–4.2) | §2.6(f), F4 |
| Ayyer–Cori–Gouyou-Beauchamps, arXiv:1101.1666 | Pa | §2.7 |
| Gangl, arXiv:2309.15043 (Adv. Math. 2025) | P (§2, §6) | §2.9 |
| Ishikawa, arXiv:math/0602068 | P (intro) | MRR Conj. 2, 3, 7 |
| Zeilberger, arXiv:math/9407211 | P (Lemma 1; Act I/II refinements) | C3 (border vectors) |
| Fonseca–Zinn-Justin, arXiv:0803.1595 | P (via the prior-art file) | S2, S5 |

**Snippet or memory only:**
* Berenstein–Kirillov 1995 (M; its formulas are quoted via CB12, P).
* Gao–Huang (S, via HuS24).
* Doran 1993 and Di Francesco 2006 (M/S, via Str18).
* Wieland and Cantini–Sportiello (S, via Striker–Williams and FK20).
* Karklinsky–Romik, Fischer–Romik and Stroganov (S, via AR13).
* Krattenthaler 1989, q-log-concavity (S, via Bet16).
* Hamaker–Reiner (S, via Escobar–Klein–Weigandt).
* Sundquist and Hamel–King (S, via Striker 2011).
* Fischer–Konvalinka AofA 2020 and PNAS 2020 (S).

**Not reachable (X):**
* Cheballah's 2011 thesis PDF: LIPN URL 404 (http and https; also lipn.univ-paris13.fr).
* MRR86 and the BC16 journal version: ScienceDirect, per the prior-art file; not retried.

**WebSearch queries run by this task** (2026-09-26):
1. `Gog Magog trapezoids bijection k=3 2024 2025 2026` → no k=3 result.
2. `"totally symmetric self-complementary" bijection "alternating sign" 2025 arXiv new partial bijection` → HS25,
   HuS24, Str18.
3. `Striker permutation totally symmetric self-complementary plane partitions bijection permutation matrices arXiv
   1508.02975` → Str18.
4. `Striker "A unifying poset perspective …" arXiv` → 1408.5391.
5. `gyration toggles totally symmetric self-complementary plane partitions order ideals tetrahedral poset Striker
   Williams promotion rowmotion` → 1108.1172.
6. `sijection alternating sign triangles totally symmetric self-complementary plane partitions Fischer Konvalinka
   bijective proof` → FK and surveys; no TSSCPP sijection.
7. `Magog trapezoids alternating sign triangles Fischer 2019 "Magog" operator formula ASTs bijection` → 2502.09343,
   1804.03630, Gan25.
8. `"Gelfand-Tsetlin" "Magog" bijection 2025 OR 2026` → BS26, Gan25, 2605.21151 (a twenty-vertex GT probabilistic
   bijection, not relevant).
9. `arXiv 2026 alternating sign matrices TSSCPP explicit bijection "monotone triangles" "magog triangles" new` →
   2606.13518 (weak order).

No query returned a k ≥ 3 or general Gog–Magog bijection claim.

---

## 8. Reproduction

```
cd /tmp/claude-0/-home-user-Agentic-maths/6d094af6-1599-512e-8419-5ec7224c083d/scratchpad/p06_lit
nice -n 5 python3 frame.py 7          # E1: F2 frame, all k<=n<=7 (~1 min)
nice -n 5 python3 frame1.py 7         # E1: F1 frame
nice -n 5 python3 kratt_k1.py 9       # E2: Krattenthaler kappa
nice -n 5 python3 cb12.py 8           # E3: CB12 reconstruction (~2 min)
nice -n 5 python3 cb12_vs_adm.py      # E3: no-repair set = admissible set = agreement set, n=4..8
nice -n 5 python3 stdproc2.py 7 1,2,3,4   # E4
nice -n 5 python3 stdproc4.py 7 3; nice -n 5 python3 stdproc3.py 7 3   # E5
nice -n 5 python3 fibres_proj.py 7    # E6
nice -n 5 python3 mixed.py 9 3; nice -n 5 python3 census2.py; nice -n 5 python3 census_x_check.py   # E7
nice -n 5 python3 borders.py 7; nice -n 5 python3 framestats.py 7 2,3,4   # E8
nice -n 5 python3 bett_frame.py 8     # E9
```

The environment was Python 3.11 with pdfminer used only by `pdf2txt.py`. Runs used at most one heavy process at a
time, at nice 5, on the shared 4-CPU VM.

## Cross-check corrections (2026-09-26)
The independent cross-check of this survey and of `research/P06_FIBRES.md` confirmed 22 of 23 checked claims. It
refuted one: §0 item 4 (C2) and the §2.4 table had swapped the two representative mixed classes. The class
"Gog between rows 1–2, Magog between rows 2–3" has 56 / 701 / 236838 / 146547935 objects at n = 4 / 5 / 7 / 9, and
the reverse class has 59 / 796 / 312381 / 221254727. This was checked by brute force at n = 4, 5, by an independent
column DP, and by the scout's own `mixed.py`.

The swap is fixed above. Neither class is equinumerous with (n,3), so the constraint C2 is unchanged.

Two further notes:
* The date "updated 2016" for Krattenthaler's note cannot be confirmed. The DVI served is TeX output 2017-08-04.
* The full 21168-class census (E7), E8/E9, frame F4, the Magog-matrix claims and the Striker,
  Fischer–Konvalinka and Striker–Williams quotes were not independently re-checked.
