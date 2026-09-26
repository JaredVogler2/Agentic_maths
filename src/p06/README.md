# P06 foundation: Gog and Magog trapezoids (`src/p06/gogmagog.py`)

This is the primary exact Python layer for P06. It contains:
* definition-level validators;
* enumerators;
* dynamic-programming counters that do not enumerate;
* canonical encodings;
* a checker for bijection certificates.

It uses only the standard library, plus numpy in the certificate checker, `packed_array` and the constant-term counters.

Tests: `python3 tests/p06/test_gogmagog.py`. The flags `--quick` and `--slow` are also available, and pytest works too.
Count tables: `results/P06/counts/` (`counts.json`, `counts.md`). Every (n,k) with n ≤ 20 is counted by both DPs.
Where k ≤ 4, both constant-term formulas are evaluated too. Where the count is ≤ 2·10⁷, the (n,k) is also fully
enumerated.

Result labels: the count tables are `VERIFIED_FINITE_RESULT`. Nothing here is a bijection claim.

## Definitions (primary source: Zeilberger)

Source: Zeilberger, *Proof of the alternating sign matrix conjecture*, Electron. J. Combin. 3(2) (1996) R13,
[arXiv:math/9407211](https://arxiv.org/abs/math/9407211). The Gog definitions are in the Introduction and Act II,
the Magog definitions in the Introduction and Act I. We write (n, k) for his "n × k", with n ≥ k ≥ 1.

| object | index range | conditions |
|---|---|---|
| n-Gog triangle (monotone triangle) | a_{i,j}, 1 ≤ i ≤ n, 1 ≤ j ≤ n−i+1 | a_{i,j} < a_{i,j+1}; a_{i,j} ≤ a_{i+1,j} ≤ a_{i,j+1}; a_{1,j} = j |
| (n,k) Gog trapezoid | d_{i,j}, 1 ≤ i ≤ n, 1 ≤ j ≤ min(k, n+1−i) | (i) d_{i,j} < d_{i,j+1}; (ii) d_{i,j} ≤ d_{i+1,j}; (iii) d_{i,j} ≥ d_{i+1,j−1}; (iv) d_{1,j} = j; (v) d_{i,k} ≤ i+k−1 |
| n-Magog triangle | c_{i,j}, 1 ≤ i ≤ n, 1 ≤ j ≤ n−i+1 | (i) 1 ≤ c_{i,j} ≤ j; (ii) c_{i,j} ≥ c_{i+1,j}; (iii) c_{i,j} ≤ c_{i,j+1} |
| (n,k) Magog trapezoid | c_{i,j}, 1 ≤ i ≤ k, 1 ≤ j ≤ n−i+1 | the same three conditions |

* A Gog trapezoid is the first k **columns** of an n-Gog triangle (Zeilberger: "chopping off all entries with
  j > k").
* A Magog trapezoid is the first k **rows** of an n-Magog triangle.
* **Lemma 1** (conjectured by Mills–Robbins–Rumsey, proved by Zeilberger): #Gog(n,k) = #Magog(n,k). Zeilberger's
  worked example is #(5,3) = 387.

The tests check that the Act II conditions give exactly the first-k-column truncations of the monotone triangles,
for n ≤ 6 and every k.

### Other conventions in the literature (reconciled and tested)

**Bettinelli** ([arXiv:1512.03305](https://arxiv.org/abs/1512.03305), the (n,2) case). His Gog rows g₁ (length
n) and g₂ (length n−1) are our columns: g_{r,j} = d_{j,r}. His Magog rows are our rows in the opposite order:
m_{2,j} = c_{1,j} and m_{1,j} = c_{2,j}.
* His Definitions 1–2 are coded literally in the tests and agree with ours on all (n,2), n ≤ 7.
* His Figure 1 examples are known positives in the tests.

**Biane–Cheballah** ([arXiv:1209.4799](https://arxiv.org/abs/1209.4799) and the related papers). They index a
Gelfand–Tsetlin triangle X_{i,j}, n ≥ i ≥ j ≥ 1, with the top row X_{n,j} = j.

*Gog.*
* Their Gog triangle is our monotone triangle, with a_{r,j} = X_{n+1−r, j}.
* Our Gog trapezoid (first k columns) is their **left** (n,k) Gog trapezoid, the k leftmost NW–SE diagonals.
* Their **right** (n,k) Gog trapezoid, the k rightmost SW–NE diagonals, consists of the last k entries of each
  of our rows.
* Their involution X̃_{i,j} = n+1 − X_{i,i+1−j} (their eq. (8)) exchanges left and right trapezoids.
  `gog_left_to_right` implements it: each row is reversed and complemented. The tests check it for n ≤ 6: it is
  an involution on Gog triangles, and it maps our (n,k) trapezoids onto the set of right trapezoids.
* BC state that their right trapezoids "coincide (modulo easy reindexations)" with those of MRR and Zeilberger.
  With this involution, the counts are the same whichever side is used.

*Magog.*
* Their Magog triangle is a GT triangle with X_{j,j} ≤ j. It relates to ours by X_{j+i−1, j} = c_{i,j}, so our
  row i is their (i−1)-th SW–NE diagonal from the right. `magog_to_gt` implements this.
* The tests check, by direct enumeration of GT triangles for n ≤ 6, that the images are exactly the BC Magog
  triangles.
* Hence our (n,k) Magog trapezoid is their right (n,k) Magog trapezoid, which is also Bettinelli's.
* We do **not** implement GOGAm here. It is the Schützenberger image of Magog.

**Minimal completions.**
* `gog_min_completion` is the BC Prop. 2.5(2) formula, rewritten in our coordinates:
  a_{r,j} = max_{t=0..j−k} (a_{r+t,k} + j−k−t).
* `magog_min_completion` sets rows k+1..n to all ones.
* The tests check, for n ≤ 6, that each completion is the entrywise minimum of its fibre of triangles. The BC
  example (7) → (11) is reproduced exactly.

### Reconciliation with `research/P06_FROZEN_STATEMENT.md` (read 2026-09-26, about 02:35 UTC)

* **Definitions and encoding (§1 there): identical.** Both use Zeilberger's conventions, the same canonical
  tuples, and the same cell count k(2n−k+1)/2.
* **The convention dictionary (§3 there) agrees with the section above.** It says the same about BC left/right, ρ
  = `gog_left_to_right`, and the BC Magog map `magog_to_gt` (c_{r,s} = X_{s+r−1,s}), and it gives the same
  Bettinelli dictionary.
* **Count table (§6 there, n ≤ 11).** All 66 cells equal `count_gog_dp` / `count_magog_dp`.
  `TestPublishedCounts.test_frozen_statement_table` checks this, and skips if the file or table is absent. The
  frozen table came from separate scratch code (a Python row-DFS and a C memoised counter).
* **Gog constant-term formula.** §6 there says Z96 (GogTotal) "was not transcribed". It is reconstructed here as
  `count_gog_ct` (formula above) and agrees with the DPs for k ≤ 4 and n ≤ 20. The reconstructed (MagogTotal)
  agrees with the m = 0 case of the Krattenthaler form quoted there, since Φ_k(0;x) = Δ_k.
* **Not implemented here:**
  * the refined statistics s, t, s′, t′ and β of §4.2–4.3 there;
  * Krattenthaler's m-generalisation (§1a there);
  * GOGAm and the Schützenberger involution.

  These belong to the statistics and bijection phases.

## Encodings

| name | form |
|---|---|
| canonical | tuple of row tuples of Python `int` (hashable). Gog: n rows of lengths min(k, n+1−i). Magog: k rows of lengths n+1−i |
| flat | row-major concatenation (`flatten` / `unflatten`) |
| packed | `bytes(flat)`, one byte per entry. All entries lie in 1..n, and n ≤ 255 (`pack` / `unpack`) |
| JSON | list of lists (`to_json` / `canonical`). The validators accept lists or tuples, but reject bool, float and str entries |

Every enumerator yields objects in **strictly increasing lexicographic order of the flat encoding**. So
`packed_array(family, n, k)`, an array of shape (count, cells) with dtype uint8, is sorted, and `rank_in_array`
is a binary search.

Gog and Magog trapezoids of the same (n,k) have the same number of cells, k(2n−k+1)/2.

## API (all in `p06.gogmagog`)

* **Shapes:**
  * `gog_shape(n,k)`, `magog_shape(n,k)`, `shape(family,n,k)`, `num_cells(family,n,k)`;
  * `family` is `"gog"` or `"magog"`.
* **Validators** (written from the definitions, independent of everything else):
  * `gog_trapezoid_errors`, `magog_trapezoid_errors` return a list of the violated conditions, tagged `(i)`–`(v)`;
  * `is_gog_trapezoid`, `is_magog_trapezoid`;
  * `gog_triangle_errors` / `is_gog_triangle` use the Introduction's monotone-triangle definition, coded
    separately;
  * `is_magog_triangle`, and the generic `is_valid(family,x,n,k)` and `errors(family,x,n,k)`.
* **Enumerators:**
  * `iter_gog_trapezoids(n,k)`, `iter_magog_trapezoids(n,k)`, `iter_gog_triangles(n)`,
    `iter_magog_triangles(n)`, `iter_family(family,n,k)`;
  * they are streaming generators: a DFS over whole rows, with the successor rows of each row cached;
  * memory is proportional to the number of distinct rows, not to the count.
* **Counters:**
  * `count_gog_dp`, `count_magog_dp`, `count_dp(family,n,k)`;
  * these are cell-by-cell frontier transfers: a row sweep for Gog and a **column** sweep for Magog;
  * they use exact Python ints and share no code with the enumerators;
  * `count_by_enumeration(family,n,k)` counts by enumerating instead.
* **Constant-term counters:**
  * `count_gog_ct(n,k)` evaluates Zeilberger's (GogTotal), with `gog_phi_polynomial(k)` for Φ_k;
    it is practical for k ≤ 4;
  * `count_magog_ct(n,k)` evaluates Zeilberger's (MagogTotal); it is practical for k ≤ 5;
  * this third count path is formula based: truncated multivariate power series in numpy object arrays, with
    no code shared with the DPs or the enumerators. The formulas are written out after this list.
* **Reference numbers:**
  * `a005130(n)`, the product formula;
  * `A005130_OEIS`, OEIS data for n = 0..17;
  * `catalan(n)`;
  * `A006947` and `a006947_n2(n)`: OEIS "Two-rowed truncated monotone triangles", which equals #(n,2) for
    n = 2..21.
* **Encodings:** `flatten`, `unflatten`, `pack`, `unpack`, `canonical`, `to_json`, `format_obj`, `packed_array`,
  `rank_in_array`.
* **Triangles and conversions:** `gog_truncate`, `magog_truncate`, `gog_min_completion`, `magog_min_completion`,
  `gog_left_to_right`, `magog_to_gt`.
* **Certificates:** `write_certificate(path,n,k,pairs,map_name,meta)`, and
  `check_certificate(path, forward=None, inverse=None, enumerate_sets=False)`, which returns a report dict with
  `ok`, `errors`, `sha256`, counts and timings.

### Constant-term formulas (Zeilberger, Sublemmas 1.1 and 1.2)

The arXiv text extraction of these formulas is garbled. We reconstructed them with x̄_i := 1 − x_i. This is the
reflection that generates W(B_k) together with the permutations: Δ_k is anti-invariant under it, and Φ_k is
built by antisymmetrising over W(B_k). We read "CT" of a quotient by monomials as a coefficient extraction in
formal power series. The reconstruction is:

* **Magog.** b_k(n) = [∏ x_i^{n+k−i−1}] Δ_k(x) ∏_i (1−x_i)^{−(n+k+1)} ∏_{i<j} (1−x_i x_j)^{−1}, where
  Δ_k = ∏(1−2x_i) ∏_{i<j}(x_j−x_i)(x_j+x_i−1).
* **Gog.** m_k(n) = [∏ x_i^n] Φ_k(x) ∏_i (1−x_i)^{−(n+i+1)} ∏_{i<j} (1−x_i x_j)^{−1}(1−x̄_i x_j)^{−1}, where
  Φ_k = (−1)^k Σ_{g∈W(B_k)} sgn(g) g[∏ x̄_i^{k−i} x_i^k ∏_{i<j}(1−x_i x̄_j)(1−x̄_i x̄_j)].

The reconstruction is confirmed by exact agreement with both DPs:
* both formulas, for every n ≤ 20 and k ≤ 4 (count tables);
* Magog, also for k = 5 with n = 5, 6, 7 (tests).

Φ_1 = 1 − 2x.

## Bijection certificate format (`p06-gogmagog-bijection-v1`)

The certificate is JSONL. Line 1 is the header:

```json
{"format": "p06-gogmagog-bijection-v1", "n": 7, "k": 3, "count": 76505, "direction": "gog->magog", "map": "<name>", ...}
```

Then come exactly `count` lines of the form `{"gog": [[...],...], "magog": [[...],...]}`, in the canonical JSON
encoding. The pairs claim to be the graph of a bijection Gog(n,k) → Magog(n,k).

`check_certificate` checks the following:
1. The header is well formed, and the number of lines equals `count`.
2. Every side satisfies its definition, using the validators.
3. No Gog appears twice and no Magog appears twice. This is checked with `numpy.unique` over the packed rows.
4. `count` equals `count_gog_dp(n,k)`, and that equals `count_magog_dp(n,k)`.

Together, 2–4 prove that the pairs are a bijection between the **full** sets.

Optional checks:
* `enumerate_sets`: the Gog column equals the enumerated Gog set, and likewise for Magog. This check does not
  depend on the DP counters.
* `forward(n,k,gog)` must equal `magog` on every line.
* `inverse(n,k,magog)` must equal `gog` on every line, so inverse∘map = id. Together with 3–4 this also gives
  map∘inverse = id.
* The hooks are evaluated twice, in certificate order and then in reverse order, and must agree both times.
  A hook whose output depends on its call history (greedy collision repair, or an iterator over an enumeration)
  can reproduce a certificate written in the same order without being a function of its argument.

Memory is about count × cells bytes per side. Throughput is about 2·10⁴ pairs per second. For example, a
rank-matching test certificate for (7,3), with 76,505 pairs and 8.6 MB, is checked in 4.8 s including `enumerate_sets`.

## CLI

```
python3 src/p06/gogmagog.py counts --nmax 20 --enum-limit 20000000 --ct-kmax 4 --out results/P06/counts
python3 src/p06/gogmagog.py check-cert CERT.jsonl [--enumerate] [--forward MOD:FUNC|FILE.py:FUNC] [--inverse ...]
python3 src/p06/gogmagog.py dump gog|magog N K > objects.jsonl
```

`check-cert` exits with 0 if the certificate is accepted and 1 if it is rejected.

## Performance (this VM, 1 core, nice 5)

* **DP**, summed over all k:
  * n = 12: 0.2 s per family;
  * n = 14: about 1.3 s;
  * n = 16: about 6 s;
  * n = 18: about 38 s;
  * it grows by about 6× per +2 in n.
* **Enumeration:**
  * Gog: about 4·10⁶ objects/s (the 10,850,216 8-triangles take 2.7 s);
  * Magog: about 10⁶ objects/s.
* **Validation:** about 13–15 µs per object at (7,3).
