# P06 frozen statement: an explicit Gog–Magog trapezoid bijection, target k = 3

Frozen 2026-09-26 (about 02:30 UTC) on branch `claude/optimistic-babbage-asvdof` by a phase-1 subagent of the P06
session. The current-status and prior-art record is `research/P06_PRIOR_ART_2026-09-26.md`. That file holds the
openness classification, the sources table with evidence levels, and the query log.

* **Primary sources read in full or in the relevant parts:** Zeilberger 1996 (Z96); Cheballah–Biane 2012 (CB12);
  Biane–Cheballah 2013 and 2016 (BC13, BC16); Bettinelli (Bet16); Krattenthaler's note (Kra); Fischer 2018 (Fis18);
  Ishikawa 2006 (Ish06); Fonseca–Zinn-Justin 2008 (FZJ08); Biane 2018 (Bia18); Gangl 2025 (Gan25);
  Holmlund–Striker 2025 (HS25); Bansal–Striker 2026 (BS26).
* **Not readable:** the original Mills–Robbins–Rumsey paper (MRR86), because ScienceDirect returned 403. Its
  conjectures are quoted through Z96, Ish06, Kra and Fis18.
* **Source files** (PDFs plus `.txt`):
  `/tmp/claude-0/-home-user-Agentic-maths/6d094af6-1599-512e-8419-5ec7224c083d/scratchpad/p06_sources/`.
* **Scratch cross-checks cited as "(chk: file)"** are in that folder's `checks/` subfolder. They are independent of
  `src/p06/`. The canonical project generator is `src/p06/gogmagog.py`, owned by another P06 worker. It uses the
  same conventions and encoding as §1.

Result labels are those of `prompts/00_VERIFICATION_PROTOCOL.md`. Nothing here is a bijection claim or a novelty
claim.

## 1. Canonical definitions (Zeilberger's conventions)

We write (n,k) for Zeilberger's "n × k", with n ≥ k ≥ 1.

**n-Gog triangle** (monotone triangle; Z96, Introduction). It is an array a_{i,j} with 1 ≤ i ≤ n and
1 ≤ j ≤ n−i+1, of positive integers, such that:
* a_{i,j} < a_{i,j+1} (the rows are strictly increasing);
* a_{i,j} ≤ a_{i+1,j} ≤ a_{i,j+1} (interlacing);
* a_{1,j} = j (row 1 is 1, 2, …, n).

These are in bijection with n × n alternating sign matrices (ASMs).

**(n,k) Gog trapezoid** (Z96, Act II). It is an array d_{i,j} with 1 ≤ i ≤ n and 1 ≤ j ≤ L_i := min(k, n+1−i), of
integers, such that:
* (i) d_{i,j} < d_{i,j+1};
* (ii) d_{i,j} ≤ d_{i+1,j};
* (iii) d_{i,j} ≥ d_{i+1,j−1};
* (iv) d_{1,j} = j;
* (v) d_{i,k} ≤ i+k−1.

Z96 notes that these conditions imply 1 ≤ d_{i,j} ≤ n. Equivalently, an (n,k) Gog trapezoid is the first k
**columns** of an n-Gog triangle. Z96 says "chopping off all entries with j > k". We checked for n ≤ 6 and all k
that (i)–(v) give exactly these truncations (chk: `checks1.py`), and the same check is in `tests/p06`. Lower bound
d_{i,j} ≥ j; upper bound d_{i,j} ≤ i+j−1.

**n-Magog triangle** (Z96, Introduction; a bijective encoding of TSSCPPs in a 2n × 2n × 2n box, by MRR86). It is
an array c_{i,j} with 1 ≤ i ≤ n and 1 ≤ j ≤ n−i+1, of integers, such that:
* (i) 1 ≤ c_{i,j} ≤ j;
* (ii) c_{i,j} ≥ c_{i+1,j};
* (iii) c_{i,j} ≤ c_{i,j+1}.

**(n,k) Magog trapezoid** (Z96, Act I). It satisfies the same conditions, for 1 ≤ i ≤ k only, that is, the first k
**rows** of a Magog triangle. Every such array extends to a triangle by rows of 1s.

**Theorem (Z96, Lemma 1; conjectured in MRR86, Conjecture 7).** #Gog(n,k) = #Magog(n,k) for all n ≥ k ≥ 1.
* Z96 says MRR proved it for k = 2.
* Zeilberger's proof is non-bijective (computer-assisted constant-term identities). According to Aigner's 2019 thesis it is the only
  known proof.
* Z96's worked examples are #(5,3) = 387 and #(5,5) = 429.

**Canonical encoding** (frozen; identical to `src/p06/gogmagog.py`):
* **Gog:** a tuple of n rows, where row i = (d_{i,1}, …, d_{i,L_i}).
* **Magog:** a tuple of k rows, where row i = (c_{i,1}, …, c_{i,n+1−i}).
* Both have k(2n−k+1)/2 cells.
* The shapes are **conjugate**. The Gog trapezoid has *column* lengths n, n−1, …, n−k+1, and the Magog trapezoid
  has *row* lengths n, n−1, …, n−k+1.

**Degenerate cases.**
* (n,n−1) trapezoids equal the triangles on both sides: column n of a Gog triangle is the single fixed entry n, and
  row n of a Magog triangle is the single entry 1.
* (n,1): Gog(n,1) = Magog(n,1) as sets. Both are the weakly increasing sequences x_1 ≤ … ≤ x_n with 1 ≤ x_i ≤ i,
  and #(n,1) is the Catalan number C_n.
* So the first proper (n,3) truncation is n = 5 (387 < 429). At n = 4, (4,3) is the full size-4 triangle.

### 1a. Krattenthaler's (m,n,k) generalisation

This is used for statistics and for extension tests. The source is Kra (1996, updated 2016); Fis18 uses the same
definitions. Fix m ≥ 0.

**(m,n,k)-Gog trapezoid.** It is the first k columns of an array a_{i,j} (1 ≤ i ≤ n, 1 ≤ j ≤ n+1−i) of positive
integers such that:
* the rows are strictly increasing;
* the columns are weakly increasing, a_{i,j} ≤ a_{i+1,j};
* the lower-left to upper-right diagonals are weakly increasing, a_{i+1,j} ≤ a_{i,j+1};
* the k-th column is bounded, a_{i,k} ≤ m+k+i−1 (i = 1, …, n+1−k).

There is no first-row condition. For m = 0 this forces a_{1,j} = j, which is exactly Z96.

**(m,n,k)-Magog trapezoid.** It is the first k rows of an array b_{i,j} (1 ≤ i ≤ n, 1 ≤ j ≤ n+1−i) of positive
integers such that:
* the rows are weakly increasing;
* the columns are weakly decreasing;
* the first row is bounded, b_{1,j} ≤ m+j.

For m = 0 this is exactly Z96.

Remark (checked): an (1,n,k) object is the same as a (0,n+1,k) object. On the Gog side, delete the first row
(1, …, k). On the Magog side, delete the first column, which is all 1s. So m is genuinely new only for m ≥ 2.

## 2. Equivalent descriptions that the target may use

1. **Nested (completion) form.** This is MRR's original form, as restated in Ish06, and BC's "canonical completion"
   (CB12 Def. 3 and 5).
   * **Gog:** Gog(n,k) ≅ {n-Gog triangles with a_{i,j} = i+j−1 (the maximum) for all j > k}. The truncation map is
     inverted by filling at the maximum. By the left–right reflection ρ of §3, this is MRR's
     M^k_n = {monotone triangles whose first (row length − k) entries in each row are at their minimum}. We checked
     #M^k_n = #Gog(n,k) for n ≤ 6 (chk: `checks1.py`).
   * **Magog:** Magog(n,k) ≅ {Magog triangles whose rows k+1..n are all 1}.
   * **Filtrations.** Both sides are filtrations by k,
     Gog(n,1) ⊂ Gog(n,2) ⊂ … ⊂ Gog(n,n−1) = Gog(n,n), and likewise for Magog.
   * **The natural embeddings (n,k−1) ↪ (n,k)** are:
     * ι^G: append d_{i,k} := i+k−1 to every row of length ≥ k;
     * ι^M: append the row c_{k,·} := (1, …, 1).

     These are well defined, and their images are exactly the objects with the maximal number of Krattenthaler
     Maxima (on Gog) or Minima (on Magog). See §7.2 (chk: `fibres.py`).
2. **Gelfand–Tsetlin form** (CB12, BC13, BC16, Bia18). Gog and Magog triangles are Gelfand–Tsetlin (GT) triangles.
   **GOGAm** triangles are defined as S(Magog), the image under the Schützenberger involution S on GT patterns,
   given by the Berenstein–Kirillov formula S = ω_1 ω_2 ⋯ ω_{n−1} with ω_j = s_j s_{j−1} ⋯ s_1. So a Gog → GOGAm
   bijection composed with S is a Gog → Magog bijection. (n,k) right GOGAm trapezoids = S((n,k) right Magog
   trapezoids) (BC16 §5).

## 3. Convention dictionary (all maps to the canonical d, c)

In this table:
* ρ is the Gog reflection D_{i,p} ↦ n+1 − D_{i, n+2−i−p}, which reverses each row and complements it. It is BC's
  (3.1)/(8), X̃_{i,j} = n+1 − X_{i,i+1−j}, and it corresponds to the vertical mirror of the ASM.
* "✓ chk" means verified by our scratch code for the stated range. "✓ src" means verified by the other worker's
  `tests/p06` (as stated in `src/p06/README.md`; not re-run here).

| source | Gog side | Magog side | notes / status |
|---|---|---|---|
| **Zeilberger** Z96 | d_{i,j} (canonical) | c_{i,j} (canonical) | Gog = first k columns; Magog = first k rows |
| **Krattenthaler** Kra, m = 0 | a_{i,j} = d_{i,j} | b_{i,j} = c_{i,j} | identical; ✓ chk (counts, and the §4.2 statistics for m ≤ 2, n ≤ 6) |
| **Fischer** Fis18 | drawn as a monotone-triangle picture: Fischer's rows = our rows; NE-diagonal j = our column j; the i-th SE-diagonal is bounded by m+i | prose: n rows, k SE-diagonals, the i-th NE-diagonal bounded by m+i. Rows appear to map to Fischer's SE-diagonals in reverse order (our row 1 = the rightmost SE-diagonal, where Fischer's maxima sit) and our column s to NE-diagonal s | the Gog side is exact. The Magog placement is **read from the prose**, consistent with where Fischer's minima and maxima sit; it was not tested against Fischer's example (1.1), whose extraction is garbled |
| **MRR86 / Ishikawa** Ish06 | M^k_n: monotone triangles m_{i,j}, 1 ≤ i ≤ j ≤ n, with bottom row 1..n and m_{i,j} = j−i+1 for j ≤ n−k. Here m_{i,j} = D_{i,j−i+1}, and M^k_n → Gog(n,k) is ρ followed by taking the first k columns | B^k_n: shifted plane partitions b_{i,j} (1 ≤ i ≤ j ≤ n−1) with the first n−1−k columns at their maximum n | MRR's k runs over 0..n−1, and MRR k = Z96 k. ✓ chk: #M^k_n = #Gog(n,k), n ≤ 6. The B^k_n ↔ Magog(n,k) correspondence is **not** independently checked (the definition of B_n was not available) |
| **Cheballah–Biane / Biane–Cheballah** CB12, BC13, BC16, Bia18 | GT indexing X_{i,j}, n ≥ i ≥ j ≥ 1, with the top row X_{n,j} = j and X_{i,j} = D_{n+1−i,j}. **Left** (n,k) Gog trapezoid (X_{i,j}, j ≤ k) = **our** Gog(n,k) literally. **Right** (n,k) Gog trapezoid (X_{i,j}, i−j ≤ k−1) = the last k entries of each of our rows = MRR form; it maps onto ours by ρ | Magog triangle = GT triangle with X_{j,j} ≤ j, where c_{r,s} = X_{s+r−1,s}. (n,k) (right) Magog trapezoid = X_{i,j} = 1 for i−j ≥ k = **our** Magog(n,k), with no reflection | ✓ chk: ρ(right) = Gog(n,k) for n ≤ 6; Magog ✓ src (brute force n ≤ 5). **Warning.** BC say that right trapezoids "coincide (modulo easy reindexations) with MRR and Zeilberger". For Gog that reindexation includes ρ, which **changes the statistics** (1 ↔ n, minima ↔ maxima). Left GOGAm trapezoids are *not* S-images of Magog trapezoids |
| **Bettinelli** Bet16, (n,2) | g_{r,j} = d_{j,r} (his rows are our columns): g₁ has length n, g₂ has length n−1 | m_{1,j} = c_{2,j} and m_{2,j} = c_{1,j} (the rows are swapped) | ✓ chk: his Φ_n and Ψ_n form a bijection under this dictionary for n = 3..9 (`bettinelli_check.py`); also ✓ src. His (ℓ,n,2) trapezoids are Krattenthaler's (m = ℓ, n, 2) |

## 4. Proved and conjectured statements (exact form, in the canonical coordinates)

### 4.1 Equinumeracy

* Z96 Lemma 1 (§1). **Proved**, non-bijectively.

### 4.2 MRR Conjecture 7′ / Krattenthaler's conjecture (enumerative; **open** as far as we found)

The statistics, for an (m,n,k) Gog trapezoid d:
* **s(d)** = #Maxima = #{i ∈ [1, n+1−k] : d_{i,k} = m+k+i−1}, the entries of column k that equal their bound;
* **t(d)** = #Minima = #{i : d_{i,1} = 1}.

For an (m,n,k) Magog trapezoid c:
* **t′(c)** = #Maxima = #{j : c_{1,j} = m+j}, in the first row;
* **s′(c)** = #Minima = #{j : c_{k,j} = 1}, in the last row k.

**Conjecture** (Kra; Fis18 Conj. 1; Aigner 2019 Conj. 2.2.25; for m = 0 it is MRR86 Conj. 7′):
#{Gog : (s,t) = (p,q)} = #{Magog : (s′,t′) = (p,q)} for all m ≥ 0, n ≥ k ≥ 1, p, q.

* Note the crossing: the Gog **Maxima** in the **last** column match the Magog **Minima** in the **last** row.
* For m = 0 the trivial entries count: d_{1,k} = k is always a Maximum and d_{1,1} = 1 always a Minimum; c_{1,1} = 1
  is always a Maximum and c_{k,1} = 1 always a Minimum. So s, t, s′, t′ ≥ 1. Ishikawa's M^{k,x,y}_n uses x = s−1 and
  y = t−1 (via ρ).
* **Status.** Proved bijectively only for k = 1 (Kra item (4): an involution exchanging #Maxima and #Minima on
  (m,n,1) arrays). Open for every k ≥ 2 as far as we found. The known k = 2 bijections do not preserve (s,t):
  Kra says so for CB12, and Bet16 preserves no statistic. Fis18 gives constant-term formulas "to eventually prove"
  it.
* **Finite checks (EXPERIMENTAL_SIGNAL, one scratch implementation).**
  * Joint (s,t) = (s′,t′) holds for m ∈ {0,1,2}, n ≤ 6, all k (`checks2.py`);
  * and for m = 0 at (7,k) for all k, and at (8,2), (9,2), (8,3) (`kr_n7.py`, `joint_n3.py`, `kr_n8.py`).
  * Tables for k = 3 are in §7.1.

### 4.3 The BC apex statistic

Definitions:
* Gog: β_G(d) := n+1 − d_{n,1}. In BC's right-trapezoid coordinates this is X_{1,1}, the bottom entry, which is
  the position of the 1 in one boundary row of the ASM.
* Magog: β(c) := Σ_j X_{n,j} − Σ_j X_{n−1,j} for the completed Magog GT triangle X (CB12 §3.5.3; BC16 §8.2). In our
  coordinates β(c) = 1 + Σ_{r=1}^{min(k,n−1)} (c_{r,n+1−r} − c_{r,n−r}), which uses the last two entries of each row
  (chk: `beta_closed.py`, n ≤ 7).

Statement: #{d ∈ Gog(n,k) : β_G = ℓ} = #{c ∈ Magog(n,k) : β = ℓ}.
* **Proved** for k = 2 bijectively (CB12).
* **Known** for triangles, k ≥ n−1: this is the refined ASM/TSSCPP enumeration (Bia18: "it is known"; FZJ08 prove
  the doubly refined version).
* For 3 ≤ k ≤ n−2 we found no statement in the literature. Our check: it holds for all k and n ≤ 7
  (`bc_stat.py`; EXPERIMENTAL_SIGNAL).
* Caution: with the unreflected d_{n,1} in place of n+1−d_{n,1}, the statement is **false** (for example (3,1) and
  (4,2)).

### 4.4 Related conjectures (not the P06 target)

These are listed so that they are not "rediscovered".

* **BC Conjecture 1** (CB12). There is a bijection from Gog triangles to Magog triangles that maps (n,k) trapezoids
  to (n,k) trapezoids for all k, i.e. that respects the filtrations of §2.1.
* **BC Conj. 3.2 / 7.2** (left Gog vs left GOGAm, equinumerous). Proved bijectively only for k ≤ 2, with the bottom
  entry refinement BC Conj. 4.4 / 9.5.
* **BC rectangles and pentagons** (BC13 Conj. 4.7; BC16 Conj. 7.3). Proved for the (n,3,3,3) pentagon, and
  announced for (n,3,3,5). Gangl 2023/2025 says the pentagon conjecture is still open.
* **BC Conj. 8.1** (the α, β, γ statistics on Gog, Magog and GOGAm triangles).
* **FZJ08 (proved).** The doubly refined ASM ↔ TSSCPP statement: the positions of the 1s in the first and last rows
  of the ASM match MRR's NILP/TSSCPP statistics.
* **Behrend's conjecture** and Gangl's Magog pentagons (Gan25, Conj. 6.5 and 6.6), for alternating sign pentagons.

## 5. Known explicit bijections (k ≤ 2) and one erratum

* **k = 1.** The identity, since the sets coincide. It maps (s,t) ↦ (s′,t′) = (t,s), i.e. it *swaps* the
  statistics. A statistic-preserving map is Krattenthaler's involution (Kra item (4)).
* **k = 2, Cheballah–Biane (CB12).**
  * It scans the inversions of the Gog trapezoid, applies a modified "standard procedure" that subtracts 1 from the
    entries covered by each inversion, and reaches a right GOGAm trapezoid; it then applies S.
  * It preserves β_G ↔ β and restricts to k = 1.
  * Bettinelli calls it "quite involved".
* **k = 2, Bettinelli (Bet16).** It is written in his coordinates (§3). A *bug* is j ∈ [1, n−2] with
  m_{1,j+1} > m_{2,j}+1. Φ_n(M) has three cases:
  1. there is a smallest bug k;
  2. there is no bug and m_{2,n−1} < m_{2,n};
  3. there is no bug and m_{2,n−1} = m_{2,n}.

  Each case is a "box move" with shifts of +1 and −2. The inverse Ψ_n uses k := max{j ∈ [2, n−1] :
  g_{2,j−1} ≤ g_{1,j+1} + 1}.
  * **Erratum** (arXiv v2, §4): the third case of Ψ_n is printed as "k = n−1 and m_{1,n} = m_{2,n−1}". It must read
    **g_{1,n} = g_{2,n−1}**, the complement of the second case g_{1,n} < g_{2,n−1}. With this reading the maps are
    mutually inverse for n = 3..9 (chk: `bettinelli_check.py`; case sizes at n = 9: 242,862 / 544,322 / 283,140).
  * It preserves none of the statistics of §4. It is **not** compatible with the k = 1 ⊂ k = 2 filtration: for
    n = 3..7 only 3 of the C_n embedded objects ι^M(Magog(n,1)) land in ι^G(Gog(n,1)).
  * Bettinelli: "whenever a third row is present, we cannot slide the boxes of two consecutive rows without breaking
    the rules."
* **Worked example, Bettinelli at n = 3** (Magog → Gog, canonical encoding; all 7 are in cases 2 and 3, since
  bugs need n ≥ 4):

  | Magog | Gog | case |
  |---|---|---|
  | 1 1 1 / 1 1 | 1 2 / 1 2 / 2 | 3 |
  | 1 1 2 / 1 1 | 1 2 / 1 2 / 1 | 2 |
  | 1 1 3 / 1 1 | 1 2 / 1 3 / 1 | 2 |
  | 1 2 2 / 1 1 | 1 2 / 1 3 / 3 | 3 |
  | 1 2 2 / 1 2 | 1 2 / 2 3 / 3 | 3 |
  | 1 2 3 / 1 1 | 1 2 / 1 3 / 2 | 2 |
  | 1 2 3 / 1 2 | 1 2 / 2 3 / 2 | 2 |

  The first case-1 examples appear at n = 4: 1 1 3 3 / 1 1 3 ↦ 1 2 / 1 3 / 1 3 / 1, and 1 1 3 4 / 1 1 3 ↦
  1 2 / 1 3 / 1 4 / 1.

## 6. Count tables and formulas

**Table.** #Gog(n,k) = #Magog(n,k), with n down the rows and k across; the diagonal entry is A005130(n).

| n \ k | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | | | | | | | | | | |
| 2 | 2 | 2 | | | | | | | | | |
| 3 | 5 | 7 | 7 | | | | | | | | |
| 4 | 14 | 35 | 42 | 42 | | | | | | | |
| 5 | 42 | 219 | **387** | 429 | 429 | | | | | | |
| 6 | 132 | 1594 | 4862 | 7007 | 7436 | 7436 | | | | | |
| 7 | 429 | 12935 | 76505 | 166296 | 210912 | 218348 | 218348 | | | | |
| 8 | 1430 | 113945 | 1426308 | 5264844 | 9103432 | 10631868 | 10850216 | 10850216 | | | |
| 9 | 4862 | 1070324 | 30353908 | 208788492 | 552451448 | 814183516 | 900985244 | 911835460 | 911835460 | | |
| 10 | 16796 | 10586856 | 718410140 | 9916854528 | 44137966796 | 91518257980 | 120415918100 | 128622437240 | 129534272700 | 129534272700 | |
| 11 | 58786 | 109259633 | 18554385514 | 546062025229 | 4416541176685 | 14151287172475 | 24453170323315 | 29670867852675 | 30966210579675 | 31095744852375 | 31095744852375 |

**Provenance** (VERIFIED_FINITE_RESULT, a reproduction of known numbers).
* For n ≤ 7 and all k, two independent scratch implementations agree on both families: a Python row-DFS enumerator
  (`gm_defs.py`) and a C memoised row counter (`counts.c`, 128-bit).
* For n = 8..11 the C counter was used on both families, whose code paths are separate, and Gog = Magog in every
  cell.
* The Magog constant-term formula below agrees for k ≤ 3 (n ≤ 11) and k = 4 (n ≤ 9) (`ct_table.py`).
* Published values agree:
  * Z96: 387 and 429;
  * OEIS A000108 (k = 1);
  * A006947, "two-rowed truncated monotone triangles" (k = 2, n = 2..11);
  * A005130 (k ∈ {n−1, n}).
* The k = 3 column (7, 42, 387, 4862, 76505, 1426308, 30353908, 718410140, 18554385514) and the triangle as a whole
  are **not** in the OEIS (searched 2026-09-26).
* The P06 generator `src/p06/gogmagog.py` should reproduce this table. Its count table (`results/P06/counts/`) had
  not yet been written when this was frozen.

**Formulas.**
* k = 1: the Catalan number C_n = binom(2n,n)/(n+1).
* k ∈ {n−1, n}: A_n = ∏_{i=0}^{n−1} (3i+1)!/(n+i)!.
* Otherwise there is **no known simple (product) formula** (Bia18 §4.2).
* **Magog, constant term** (Z96 (MagogTotal); Kra, Theorem, for general m). Our transcription was verified
  numerically for m ≤ 2, n ≤ 6, k ≤ 3 (`ct_magog.py`) and for m = 0 as above:

  #Magog(m,n,k) = CT_{x_1..x_k} [ Φ_k(m;x) / ( ∏_{i=1}^k x_i^{m+n+k−i−1} (1−x_i)^{m+n+k+1} · ∏_{1≤i<j≤k} (1 − x_i x_j) ) ],

  where Φ_k(m;x) = det_{1≤i,j≤k} ( x_j^{k−i} (1−x_j)^{m+k+i−1} − (1−x_j)^{k−i} x_j^{m+k+i−1} ).
  * For m = 0, Φ_k(0;x) = ∏_i (1−2x_i) · ∏_{i<j} (x_j−x_i)(x_i+x_j−1), which is Z96's Δ_k (checked symbolically
    for k ≤ 3).
  * CT means the constant term of the Laurent expansion, with (1−x)^{−1} expanded as a power series.
  * Kra also gives the version with the last entries B_1, …, B_k of the rows fixed. It comes from the
    Lindström–Gessel–Viennot lemma: rows made strict, then nonintersecting paths below the line y = x+k+m.
* **Gog.** Z96 (GogTotal) is a constant term over the hyperoctahedral group W(B_k). It was **not transcribed**,
  because the text extraction is garbled. Fis18 Theorems 7–9 give constant-term formulas with a fixed bottom row and
  with minima and maxima. Use them only by reference.

## 7. Worked example n = 3, and the (n,3) statistics

The notation is canonical. Rows are separated by "/". For Gog, row i = (d_{i,1}, …).

* **(3,1).** Both families are {111, 112, 113, 122, 123}.
* **(3,2).** 7 each. Gog rows are (1 2) / (d_{2,1} d_{2,2}) / (d_{3,1}), with d_{2,1} ∈ {1,2}, d_{2,2} ∈ {2,3} by
  (v) d_{2,2} ≤ 3, d_{2,1} < d_{2,2}, and d_{2,1} ≤ d_{3,1} ≤ d_{2,2}. Magog rows are (c_{1,1} c_{1,2} c_{1,3}) /
  (c_{2,1} c_{2,2}), with c_{1,j} ≤ j and c_{2,j} ≤ c_{1,j}.

  | Gog (3,2) | (s,t) | | Magog (3,2) | (s′,t′) |
  |---|---|---|---|---|
  | 1 2 / 1 2 / 1 | (1,3) | | 1 1 1 / 1 1 | (2,1) |
  | 1 2 / 1 2 / 2 | (1,2) | | 1 1 2 / 1 1 | (2,1) |
  | 1 2 / 1 3 / 1 | (2,3) | | 1 1 3 / 1 1 | (2,2) |
  | 1 2 / 1 3 / 2 | (2,2) | | 1 2 2 / 1 1 | (2,2) |
  | 1 2 / 1 3 / 3 | (2,2) | | 1 2 2 / 1 2 | (1,2) |
  | 1 2 / 2 3 / 2 | (2,1) | | 1 2 3 / 1 1 | (2,3) |
  | 1 2 / 2 3 / 3 | (2,1) | | 1 2 3 / 1 2 | (1,3) |

  The joint (s,t) distribution is {(1,3):1, (1,2):1, (2,3):1, (2,2):2, (2,1):2} on both sides, as §4.2 predicts.
* **(3,3).** This is (3,2) with the fixed entries d_{1,3} = 3 and c_{3,1} = 1 appended. These are the 7 ASMs and
  the 7 TSSCPPs of order 3.

### 7.1 Krattenthaler joint distribution on (n,3), m = 0

The same on Gog and Magog (EXPERIMENTAL_SIGNAL, `joint_n3.py`). Rows are s = 1, …, n−2; columns are t = 1, …, n.

```
(4,3):  s=1: 0 2 3 2            s=2: 7 12 11 5
(5,3):  s=1: 0 7 14 14 7        s=2: 7 28 42 35 14      s=3: 35 63 65 42 14
(6,3):  s=1: 0 42 98 121 91 35  s=2: 42 182 317 333 217 70  s=3: 126 345 487 440 250 72  s=4: 219 403 440 328 162 42
(7,3):  s=1: 0 387 972 1342 1222 720 219   s=2: 387 1746 3286 3906 3164 1659 438
        s=3: 1161 3475 5463 5731 4165 1968 475   s=4: 1720 4095 5542 5156 3376 1465 330
        s=5: 1594 2969 3347 2691 1575 627 132
```

### 7.2 Elementary structure of the s-fibres

The proofs are one line each, and the statements are checked for n ≤ 7 and all k (`fibres.py`).
* **s = 1 fibre.**
  * Gog: s = 1 forces d_{2,k} ≤ k+1, hence row 2 = (1, …, k) = row 1. Deleting row 1 gives a bijection onto
    Gog(n−1,k).
  * Magog: s′ = 1 forces c_{k,2} ≥ 2, hence c_{r,j} ≥ 2 for all j ≥ 2. Deleting column 1 and subtracting 1 gives a
    bijection onto Magog(n−1,k).
* **s = n+1−k (maximal) fibre.** On Gog this is ι^G(Gog(n,k−1)), and on Magog it is ι^M(Magog(n,k−1)).

So a bijection preserving (s,t) on (n,3) restricts to bijections (n−1,3) ↔ (n−1,3) and (n,2) ↔ (n,2) on the extreme
fibres. This gives a recursive consistency condition. It also shows that an (s,t)-preserving **(n,2)** bijection,
which is itself open (§4.2), is a sub-problem of the statistic-preserving (n,3) target.

### 7.3 Incompatibility of the two refinements (EXPERIMENTAL_SIGNAL, `triple.py`, `pairings.py`)

On (n,3) with 3 ≤ n ≤ 7, the triple (s, t, β_G) on Gog is **not** jointly equidistributed with (s′, t′, β) on Magog.
So no bijection preserves both the Krattenthaler pair and the BC statistic. Also for (n,3), n = 5..7:
* (s, β_G) on Gog is equidistributed with (s′, t′) on Magog, and hence with (s, t) on Gog;
* (s′, β) on Magog is **not** equidistributed with (s′, t′);
* hence (s, β_G) on Gog is **not** equidistributed with (s′, β) on Magog. So preserving β, target (b), is
  incompatible even with s ↦ s′ alone for n ≥ 5. At n = 4 the pair is still equidistributed.

For the same n, the four single statistics t, t′, β_G and β have one common marginal distribution.

## 8. TARGET (frozen)

### 8.1 Primary target T3: an explicit uniform (n,3) bijection

Exhibit maps Φ_n : Magog(n,3) → Gog(n,3) and Ψ_n : Gog(n,3) → Magog(n,3) for **all** n ≥ 3, in the canonical
coordinates of §1 (either direction may be primary), such that:

* **(B) Bijectivity.** For every n ≥ 3:
  * Φ_n(c) ∈ Gog(n,3) for all c ∈ Magog(n,3);
  * Ψ_n(d) ∈ Magog(n,3) for all d ∈ Gog(n,3);
  * Ψ_n ∘ Φ_n = id and Φ_n ∘ Ψ_n = id.
* **(U1) Uniformity.** A single algorithm, whose text does not depend on n, takes (n, object) as input. It uses:
  * comparisons and integer arithmetic on entries and indices;
  * a bounded number of rule cases, fixed once for all n;
  * loops whose bodies are such rules. Iterating local moves to a fixed point is allowed if termination within
    poly(n) steps is proved;
  * named standard subroutines: RSK, jeu de taquin, Bender–Knuth and Schützenberger involutions, GT toggles,
    Bettinelli's Φ_n/Ψ_n, and the CB12 (n,2) map.
* **(U2) Efficiency.** The running time is polynomial in n per object.
* **(U3) Non-circularity.** The rule:
  * does not enumerate, count, rank/unrank or sort either family;
  * does not call a SAT/CP/ILP solver or a search at evaluation time;
  * contains no table whose size grows with n or with the number of objects;
  * does not depend on Zeilberger's identity.

  Signed-bijection or involution-principle constructions ("sijections") do **not** meet the target. They may be
  reported separately as partial results.
* **(U4) Explicit inverse.** Ψ is written out separately and satisfies (U1)–(U3). "Invert Φ by search" is not
  allowed.

### 8.2 Tiers

* **Tier A (success for T3).** (B) and (U1)–(U4), plus success criteria C1–C7 (§8.3).
* **Tier A+ (preferred: a "natural" bijection).** Tier A plus at least one of the following:
  * **(a) Krattenthaler statistics:** s(Φ_n(c)) = s′(c) and t(Φ_n(c)) = t′(c). This would give the first proof,
    bijective, of the k = 3 case of MRR Conj. 7′.
  * **(b) BC statistic:** β_G(Φ_n(c)) = β(c).
  * **(c) Extension in m:** the same rule, with the bounds shifted, is a bijection between (m,n,3)-Magog and
    (m,n,3)-Gog trapezoids for all m ≥ 0, as Bet16 §6 does for k = 2.
  * **(d) Filtration compatibility with a published (n,2) bijection:** Φ^{(3)}_n ∘ ι^M = ι^G ∘ Φ^{(2)}_n, with
    Φ^{(2)} = Bettinelli's or CB12's map and the embeddings ι of §2.1.

  Items (a) and (b) are mutually exclusive by §7.3. For n ≥ 5, (b) is even incompatible with preserving s alone.
  Item (a) forces item (d)-type behaviour on the maximal s-fibre, with some (s,t)-preserving (n,2) map in place of
  Bettinelli's (§7.2).
* **Tier B (partial results, reported as such).**
  * **T2★:** an explicit uniform (n,2) bijection preserving Krattenthaler's (s,t) ↦ (s′,t′). This is open as far as
    we found (prior-art file §1 iii), and it would prove the k = 2 case of MRR Conj. 7′ bijectively. It is the
    recommended stepping stone.
  * Explicit uniform bijections between intrinsically defined, equinumerous sub-families of Gog(n,3) and
    Magog(n,3), for all n, that are not already covered by the reductions of §7.2 (the images of (n,2) and (n−1,3))
    or by the subclass results in the prior-art file §2.

### 8.3 Success criteria (all required for Tier A)

* **C1 (freeze before testing).** The rule is fitted on data with n ≤ 7 only. It is then frozen, in two forms:
  1. human-readable pseudocode in the canonical coordinates;
  2. a source file with its SHA-256 recorded.
* **C2 (exhaustive verification, unseen n).** Required for every 3 ≤ n ≤ **N = 9**; N = 10 is the stretch goal.
  * The sizes are |Magog(9,3)| = 30,353,908 and |(10,3)| = 718,410,140.
  * Checks: definition-level validity of every image, Ψ∘Φ = id on all of Magog(n,3), and Φ∘Ψ = id on all of
    Gog(n,3).
  * Enumeration completeness is certified by the §6 counts.
  * Nothing may change after C1.
* **C3 (two implementations).** Two implementations of Φ and Ψ, independently written from the pseudocode (Python
  and C/Rust), agree on every object for n ≤ 8, and at least one passes n ≤ 9.
* **C4 (certificates and live checker).**
  * For n ≤ 8, `p06-gogmagog-bijection-v1` certificates (`src/p06/README.md`) are accepted by
    `check-cert --enumerate --forward … --inverse …`, with their SHA-256 recorded.
  * For n = 9 (10), streaming logs record the counts and hashes.
  * Mutation tests: changing any single rule case or constant must be rejected at some n ≤ 8.
* **C5 (PROOF_DRAFT).** A conventional proof, for all n ≥ 3, of image membership for Φ and Ψ and of both
  compositions being the identity. It is organised by rule case and cross-referenced to the code. It should be
  suitable for expert review. The label rises to INDEPENDENTLY_VERIFIED_CANDIDATE only after an independent
  re-derivation or check.
* **C6 (statistics).** Every Tier A+ claim is verified exhaustively in the C2 range and proved in C5.
* **C7 (gate).** Re-run the openness and novelty gate (prior-art file §6) with the candidate's own construction
  keywords before reporting. Use no novelty language, and use `SOLVED` only after independent mathematical review.

### 8.4 Not acceptable as T3

* A lookup table or a canonical-order matching, including one "compressed" by a learned model with n-dependent
  parameters.
* A map verified only on sampled objects.
* A map for a bounded range of n.
* A bijection between (n,3) objects and some third family, unless it is composed into an explicit Gog ↔ Magog map.
* A bijection for BC's left trapezoids or pentagons (a different conjecture).
* Rediscovery of the k ≤ 2 maps, or of the §7.2 reductions, presented as progress on k = 3.

## 9. Reproduction (scratch checks, not project code)

```
cd /tmp/claude-0/-home-user-Agentic-maths/6d094af6-1599-512e-8419-5ec7224c083d/scratchpad/p06_sources/checks
python3 gm_defs.py 7            # both families, all k, n <= 7
python3 checks1.py              # truncation / reflection / MRR-form checks, n <= 6
python3 checks2.py 6 2          # Krattenthaler joint (s,t), m <= 2, n <= 6
python3 joint_n3.py; python3 kr_n8.py; python3 fibres.py
python3 bc_stat.py 7; python3 beta_closed.py; python3 pairings.py
python3 bettinelli_check.py 9   # Bettinelli's Phi/Psi under the dictionary, n = 3..9
python3 ct_magog.py; python3 ct_table.py
gcc -O2 -o counts counts.c && ./counts 11 25   # about 2.5 min for n = 11
```

Environment: Python 3.11 (sympy for the CT checks), gcc. Runs were at nice 5 on the shared 4-CPU VM on 2026-09-26.
