# P06 verifiers: Gog/Magog trapezoid counter and bijection-certificate checker

P06 asks for an explicit bijection between (n,k) Gog trapezoids and (n,k) Magog trapezoids
(`prompts/P06_GOG_MAGOG_BIJECTION.md`, `research/P06_STATUS.md`). This directory holds an
**independent Rust implementation** (`verifiers/p06/`, no external crates) that

1. counts (n,k) Gog and Magog trapezoids, and Gog/Magog triangles (k = n), with row/column transfer
   counting, cross-checked against naive enumeration, Zeilberger's constant-term formula and closed
   formulas;
2. checks **bijection certificates** (JSONL files of Gog/Magog pairs); and
3. tests itself (hand counts, primary-source examples, mutation tests).

Label of the count table: **VERIFIED_FINITE_RESULT** (a reproduction of known numbers:
Zeilberger's Lemma 1 for n ≤ 18, all k). Nothing here is a bijection claim or a novelty claim.

| path | what |
|---|---|
| `p06/src/defs.rs` | the definitions in both index conventions, conversion, encoding |
| `p06/src/count.rs` | transfer-DP counters, Z96 constant term, closed formulas, `count` command |
| `p06/src/enumerate.rs` | naive enumerator (cell by cell, every definition condition tested literally) |
| `p06/src/cert.rs` | certificate checker (`check` command) |
| `p06/src/bettinelli.rs` | Bettinelli's (n,2) maps Φ_n, Ψ_n (test oracle and `--reference bettinelli`) |
| `p06/src/json.rs`, `p06/src/sha256.rs` | strict JSON parser; SHA-256 |
| `p06/src/gen.rs` | fixture generators, `convert`, `normalize` |
| `p06/src/selftest.rs` | in-process self-tests (`selftest` command) |
| `p06/run_tests.sh` | end-to-end tests through the command line |
| `p06/fixtures/` | Bettinelli's Φ_3 as a certificate, in both conventions |
| `p06/expected_counts_n18.txt` | output of `count --nmax 18 --enum-nmax 8 --ct-kmax 5 --ct-nmax 12` |

## Independence

* The definitions were transcribed from the primary sources, fetched from arXiv on 2026-09-26:
  * **Z96**: D. Zeilberger, *Proof of the alternating sign matrix conjecture*, arXiv:math/9407211v1
    (published Electron. J. Combin. 3(2) (1996) R13). Introduction, Act I (Magog) and Act II (Gog).
    PDF SHA-256 `1b0935199380aeda54e8cc61d70621ab5606a534604e86897e1b3e5fd0dfc8e3`.
  * **Bet16**: J. Bettinelli, *A simple explicit bijection between (n,2) Gog and Magog trapezoids*,
    arXiv:1512.03305v2, Definitions 1–2 and Sections 3–4.
    PDF SHA-256 `804e08b2e7054a70bbcb392985add0db02ba81779c44a17351cd91d64c4f93c4`.
* Nothing under `src/p06/` or `tests/p06/` was read. `research/P06_FROZEN_STATEMENT.md` (prose only) was read to
  learn the project's canonical encoding, so that the checker can read the pipeline's certificates. Its numbers
  were used only as after-the-fact comparisons, and they all agree:
  * its n = 3 Bettinelli table: accepted by `check --convention zeilberger --reference bettinelli`, and equal to
    `fixtures/bettinelli_n3.zeilberger.jsonl`;
  * its k = 3 column;
  * its Bettinelli case sizes at n = 9: 242,862 / 544,322 / 283,140.
* External published data used as test oracles: OEIS A005130 (Robbins numbers), A006947
  ("two-rowed truncated monotone triangles", the (n,2) counts), and the Catalan numbers.
* **Same-LLM caveat.** This implementation and the Python pipeline were written by instances of the same
  model. What is independent is the code, the language and the algorithms, not the author.

## Definitions

We write (n,k) with 1 ≤ k ≤ n. This is Zeilberger's "n × k" and Bettinelli's "(n,k)". All entries are
integers, and all indices below are 1-based.

### Zeilberger's convention (Z96; the project's canonical encoding)

**Gog, d_{i,j}.** The indices run over 1 ≤ i ≤ n and 1 ≤ j ≤ L_i := min(k, n+1−i). There are n rows, and row i
has L_i entries. The conditions are:
* (i) d_{i,j} < d_{i,j+1};
* (ii) d_{i,j} ≤ d_{i+1,j};
* (iii) d_{i,j} ≥ d_{i+1,j−1};
* (iv) d_{1,j} = j;
* (v) d_{i,k} ≤ i+k−1.

Each condition applies wherever both cells exist. This is the first k columns of a monotone triangle whose first
row is 1..n.

**Magog, c_{i,j}.** The indices run over 1 ≤ i ≤ k and 1 ≤ j ≤ n+1−i. There are k rows, of lengths n, n−1, …,
n−k+1. The conditions are:
* (i) 1 ≤ c_{i,j} ≤ j;
* (ii) c_{i,j} ≥ c_{i+1,j};
* (iii) c_{i,j} ≤ c_{i,j+1}.

### Bettinelli's convention (Bet16; default certificate format)

Bet16 states its definitions for k = 2 only. For general k we use the unique extension that agrees with the
dictionary below. For k = 2 it is literally Bet16's Definitions 1 and 2.

**Gog, g_{i,j}.** The indices run over 1 ≤ i ≤ k and 1 ≤ j ≤ n+1−i. There are k rows, of lengths n, n−1, …,
n−k+1. The entries are positive integers with:
* (G1) g_{i,j} ≤ g_{i,j+1};
* (G2) g_{i,j} < g_{i+1,j};
* (G3) g_{k,j} < j+k;
* (G4) g_{i,j+1} ≤ g_{i+1,j}.

(G2) and (G4) are required for 1 ≤ i ≤ k−1 and 1 ≤ j ≤ n−i. For k = 2, (G2) and (G3) together are Bet16
Def. 2(ii), g_{1,j} < g_{2,j} < j+2, and (G4) is Bet16 Def. 2(iii).

**Magog, m_{i,j}.** The indices run over 1 ≤ i ≤ k and 1 ≤ j ≤ n−k+i. There are k rows, of lengths n−k+1, …,
n. The entries are positive integers with:
* (M1) m_{i,j} ≤ m_{i,j+1};
* (M2) m_{i,j} ≤ m_{i+1,j};
* (M3) m_{k,j} ≤ j.

For k = 2 this is Bet16 Def. 1: m_{1,j} ≤ m_{2,j} ≤ j.

### Dictionary (conversion) and why it is exact

```
Gog:    g_{i,j} = d_{j,i}          (transpose: Bettinelli row i = Zeilberger column i)
Magog:  m_{i,j} = c_{k+1-i,j}      (reverse the order of the k rows)
```

* **Gog.** Under the transpose:
  * Z96 (i) becomes (G2), (ii) becomes (G1), (iii) becomes (G4), and (v) becomes (G3).
  * Z96 (iv) follows from (G2), (G3) and positivity: g_{1,1} ≥ 1, the entries g_{i,1} strictly increase in i,
    and g_{k,1} ≤ k, which forces g_{i,1} = i.
  * Conversely, positivity follows from (ii) and (iv).
* **Magog.** Row reversal maps (ii) to (M2) and (iii) to (M1). Z96 (i) is equivalent to (M3) plus positivity,
  because (M2) gives m_{i,j} ≤ m_{k,j}.

The equivalence is also checked by machine:
* **Exhaustive grid.** Every array of the Bettinelli shape is tried, for all k ≤ n ≤ 4, with entries in [0, n+1]
  for n ≤ 3 and in [1, n] for n = 4. The Bettinelli validator and the Zeilberger validator agree on every array,
  and the accepted set equals the enumerated set, whose size equals the DP count.
* **Random perturbations.** 10,800 perturbed valid objects with n = 5..7 are also tested.

**Degenerate shapes.** At k = n, the Gog shapes coincide in the two conventions (rows n, n−1, …, 1), but the
arrays are transposes of each other. At k = 1, the Magog shapes coincide. So a certificate's convention must be
known, and the checker never guesses it.

**Converting a Zeilberger-convention certificate** (e.g. from `src/p06/gogmagog.py`, whose encoding is the
Zeilberger one per `research/P06_FROZEN_STATEMENT.md` §1). Either check it directly with
`--convention zeilberger`, or convert it:

```sh
verifiers/p06/target/release/p06_verify convert --from zeilberger --to bettinelli IN.jsonl > OUT.jsonl
```

or in Python, for arrays given as lists of rows:

```python
def gog_z_to_b(d, n, k):   # d: n rows, row i has min(k, n+1-i) entries
    return [[d[j][i] for j in range(n + 1 - (i + 1))] for i in range(k)]   # g[i][j] = d[j][i]
def magog_z_to_b(c, n, k): # c: k rows, row i has n+1-i entries
    return c[::-1]
```

## Certificate format

A certificate is a **JSONL** file in UTF-8, with one pair per line:

```json
{"n": 3, "k": 2, "convention": "bettinelli", "gog": [[1,1,2],[2,2]], "magog": [[1,1],[1,1,1]]}
```

* **Required keys.**
  * `"n"`, `"k"`: JSON integers with 1 ≤ k ≤ n.
  * `"gog"`, `"magog"`: arrays of arrays of JSON integers. The nested lists are **row-major**: the outer list
    holds the rows in index order, and each inner list is one row, left to right.
* **Optional key `"convention"`**, `"bettinelli"` or `"zeilberger"`. If present, it must equal the checker's
  `--convention`, which defaults to `bettinelli`. A mismatch is MALFORMED, so the two conventions are never mixed
  silently. All other keys (for example `"note"`, `"rule"`, `"case"`) are ignored, but they must still be valid
  JSON.
* **Default layout (Bettinelli convention).**
  * `"gog"` = `[[g_{1,1},…,g_{1,n}], [g_{2,1},…,g_{2,n−1}], …, [g_{k,1},…,g_{k,n+1−k}]]`. There are k rows,
    of lengths n, n−1, …, n−k+1.
  * `"magog"` = `[[m_{1,1},…,m_{1,n−k+1}], …, [m_{k,1},…,m_{k,n}]]`. There are k rows, of lengths n−k+1, …, n.
    The last row is the longest, and it carries the bound m_{k,j} ≤ j.
* **With `--convention zeilberger`.**
  * `"gog"` = `[[d_{1,1},…,d_{1,L_1}], …, [d_{n,1}]]`. There are n rows, of lengths L_i = min(k, n+1−i).
  * `"magog"` = `[[c_{1,1},…,c_{1,n}], …, [c_{k,1},…,c_{k,n+1−k}]]`.
* **Numbers must be integers.** `1.0`, `1e0`, `NaN` and integers outside the signed 64-bit range are MALFORMED,
  and so are duplicate keys, trailing commas and nesting deeper than 64 levels. Blank lines, spaces, tabs and
  CRLF line ends are allowed. The file may mix several (n,k) groups.
* **The direction of the map is irrelevant.** A certificate is a set of pairs, and the pairs of each (n,k) group
  must be the graph of a bijection Gog(n,k) ↔ Magog(n,k).

The same map for n = 3 (Bettinelli's Φ_3) in both conventions is in `p06/fixtures/`:

| Bettinelli convention: gog / magog | Zeilberger convention: gog / magog |
|---|---|
| `[[1,1,2],[2,2]]` / `[[1,1],[1,1,1]]` | `[[1,2],[1,2],[2]]` / `[[1,1,1],[1,1]]` |
| `[[1,1,1],[2,2]]` / `[[1,1],[1,1,2]]` | `[[1,2],[1,2],[1]]` / `[[1,1,2],[1,1]]` |
| `[[1,2,2],[2,3]]` / `[[1,2],[1,2,3]]` | `[[1,2],[2,3],[2]]` / `[[1,2,3],[1,2]]` |

## Acceptance

`check` reports **ACCEPT** only if all of the following hold:

1. Every non-blank line parses and has the schema above.
2. **Validity.** On every line, 1 ≤ k ≤ n ≤ 25, and `gog` and `magog` have the exact shape and satisfy every
   defining inequality in the chosen convention.
3. **Function and injectivity.** Within each (n,k) group, no Magog trapezoid occurs twice, so the pairs define a
   function, and no Gog trapezoid occurs twice, so it is injective. Equality is tested on the canonical
   (Zeilberger) encoding.
4. **Surjectivity.** For each group, the number of pairs equals #Gog(n,k) and #Magog(n,k).
   * Both are computed independently by the transfer DPs, not by enumerating the certificate's own objects.
   * The two counts must agree; a disagreement would contradict Z96 Lemma 1 and is reported as
     INTERNAL_ERROR.
   * Given 2 and 3, a count match means the pairs are a bijection.
5. **With `--reference bettinelli`:** every pair satisfies gog = Φ_n(magog). This needs k = 2 and n ≥ 3.
6. **With `--compare OTHER`:** OTHER is also accepted (read with `--compare-convention`, which defaults to
   `--convention`), and both define the same map.

The first failure is reported with its line number, the violated condition (named as in Z96 or Bet16, with
1-based indices), and the offending array. `--max-errors M` lists up to M failures. For an incomplete
certificate the report names the first missing Magog and Gog trapezoid, found by enumeration when the group has
at most 2·10^7 objects.

`--partial` checks 1–3 and 5 only: validity, no duplicates, and the reference rule. It is for maps on a subset.
Its result line says `ACCEPT (partial: … surjectivity NOT checked)`.

**Important: swapping two images keeps a bijection.** Exchanging the `magog` fields of two lines turns one
bijection into another, so the plain check correctly ACCEPTs it (the map digest changes). A certificate is
compared with a specific rule only by `--reference bettinelli` (k = 2) or by `--compare` against a certificate
regenerated from an independent implementation of the claimed rule. Both reject the swap; this is tested.

**Map digest.** When a certificate is accepted, the checker prints the SHA-256 of its canonical form:
* one line per pair, `{"n":N,"k":K,"gog":G,"magog":M}\n`, with G and M in **Bettinelli** convention;
* compact JSON, no spaces, keys in that order;
* the lines sorted bytewise (as by `LC_ALL=C sort`) and concatenated.

The digest does not depend on line order, on the convention or on extra keys, so two tools agree on a map when
their digests agree. `p06_verify normalize CERT` prints the canonical form. The checker also prints the SHA-256
of the raw file.

Exit codes:

| code | result |
|---|---|
| 0 | ACCEPT |
| 1 | REJECT: well-formed, but it fails the definition, injectivity, completeness or the reference rule |
| 2 | MALFORMED: bad JSON or schema; a convention mismatch; or it cannot be verified (n > 25, count overflow, unreadable file, usage error) |
| 3 | INTERNAL_ERROR: counters disagree, or more distinct valid pairs than counted objects. This would be a bug in this verifier |

## Build and run

```sh
cd verifiers/p06
cargo build --release                        # target/release/p06_verify (target/ is git-ignored)
B=target/release/p06_verify

$B count                                     # table for n <= 14 (about 8 s)
$B count --nmax 18 --enum-nmax 8 --ct-kmax 5 --ct-nmax 12     # about 40 s; = expected_counts_n18.txt
$B check CERT.jsonl                          # Bettinelli convention (default)
$B check CERT.jsonl --convention zeilberger  # project canonical encoding
$B check CERT.jsonl --reference bettinelli   # k = 2 only: also require gog = Phi_n(magog)
$B check A.jsonl --compare B.jsonl [--compare-convention zeilberger]
$B check - < CERT.jsonl                      # stdin
$B check CERT.jsonl --partial | --max-errors 20 | --no-digest
$B selftest [--full]                         # about 12 s (--full: about 50 s)
./run_tests.sh [--full]                      # build + selftest + CLI tests (about 15 s)
$B gen bettinelli 6 > b6.jsonl               # Bettinelli's Phi_6 as a certificate
$B gen sorted 7 3 > s73.jsonl                # i-th Magog <-> i-th Gog: a FIXTURE, not a candidate rule
$B gen identity 6 > id6.jsonl                # k = 1
$B convert --from zeilberger --to bettinelli IN.jsonl > OUT.jsonl
$B normalize CERT.jsonl | sha256sum          # = the printed map digest
```

## Counting algorithms

* **G: the Gog transfer DP.** It builds row i+1 from row i one cell at a time (a profile DP).
  * The profile holds the already-built prefix of row i+1 and the rest of row i.
  * Cell j of row i+1 ranges over max(d_{i,j}, d_{i+1,j−1}+1) ≤ x ≤ d_{i,j+1}, or ≤ i+k in column k.
  * Row 1 is (1, …, k).
* **M: the Magog transfer DP.** It builds column j from column j−1 one cell at a time, with a virtual column 0 of
  1s. Cell i ranges over c_{i,j−1} ≤ x ≤ c_{i−1,j} (or ≤ j when i = 1).

  Both DPs pack profiles 5 bits per entry into a u128, so n ≤ 25, and they use checked u128 counts, so every
  k ≤ n ≤ 18 fits.
* **E: naive enumeration.** It fills cells in row-major order and tries every value in [0, n+1]. A value is kept
  only if every Z96 condition between this cell and the filled cells holds. No derived interval is used.
* **CT: Z96 Sublemma 1.1 (MagogTotal).** Z96 uses x̄ := 1−x, and the formula is

  #Magog(n,k) = CT Δ_k(x) / (∏_i x_i^{n+k−i−1} (1−x_i)^{n+k+1} ∏_{i<j} (1−x_i x_j)),

  with Δ_k = ∏_i (1−2x_i) ∏_{i<j} (x_j−x_i)(x_j+x_i−1). It is evaluated exactly as a power-series coefficient,
  with a small big-integer type.
* **F: closed formulas and OEIS data.**
  * k = 1: the Catalan numbers.
  * k ≥ n−1: A_n = ∏_{j<n} (3j+1)!/(n+j)!, computed by Legendre exponents, and also compared with the OEIS
    A005130 terms.
  * k = 2: OEIS A006947.

## Count table (VERIFIED_FINITE_RESULT, a reproduction of known numbers)

#Gog(n,k) = #Magog(n,k): n down the rows, k = 1, 2, … across. The full n ≤ 18 table is in
`p06/expected_counts_n18.txt`, with per-cell method flags.

```
n= 1: 1
n= 2: 2 2
n= 3: 5 7 7
n= 4: 14 35 42 42
n= 5: 42 219 387 429 429
n= 6: 132 1594 4862 7007 7436 7436
n= 7: 429 12935 76505 166296 210912 218348 218348
n= 8: 1430 113945 1426308 5264844 9103432 10631868 10850216 10850216
n= 9: 4862 1070324 30353908 208788492 552451448 814183516 900985244 911835460 911835460
n=10: 16796 10586856 718410140 9916854528 44137966796 91518257980 120415918100 128622437240 129534272700 129534272700
n=11: 58786 109259633 18554385514 546062025229 4416541176685 14151287172475 24453170323315 29670867852675 30966210579675 31095744852375 31095744852375
n=12: 208012 1168384157 515519378644 34019816919962 533074267207270 2855334338562895 7097758759716600 10687036081911975 12238162921449000 12580216114825125 12611311859677500 12611311859677500
n=13: 742900 12877168147 15240244299855 2353529760873765 75411081403228455 721393192214926425 2790724962524748375 5686284305295501750 7712541338044523625 8475436464121845000 8626772206437975000 8639383518297652500 8639383518297652500
n=14: 2674440 145656436074 475251327156330 178165334447252655 12225131942458869900 220956266894193966000 1422697794777293802750 4239292395309957877500 7383250400870476098000 9251609869306907424000 9874589986192000347000 9986901971929869829500 9995541355448167482000 9995541355448167482000
```

**What was checked.**
* **G = M for every k ≤ n ≤ 18** (171 cells). This is Z96 Lemma 1, reproduced.
* **E** agrees with both DPs for n ≤ 8, all k (36 cells).
* **CT** agrees with the Magog DP for k ≤ 5, n ≤ 12, and for k ≤ 4 at n = 13, 14.
* **Closed formulas and OEIS data:**
  * Catalan for k = 1;
  * the ASM product and OEIS A005130 for k ∈ {n−1, n};
  * A006947 for k = 2, n ≤ 18 in the table and n ≤ 21 in `selftest`.
* **Hand counts, n ≤ 4:** 1; 2, 2; 5, 7, 7; 14, 35, 42, 42. For example, (4,2) = 35 is 16 + 19, summing over the
  Magog first row, and also 14 + 14 + 7, summing over the second Gog row.
* **Z96's worked examples:**
  * #(5,3) = 387 and #(5,5) = 429;
  * the 5-Gog and 5-Magog triangles printed in Z96, and their 5 × 3 truncations, are valid;
  * Gog(n,k) is exactly the set of first-k-column truncations of Gog triangles, and Magog(n,k) the set of
    first-k-row truncations of Magog triangles (n ≤ 6).
* **Timing:** the n ≤ 14 table takes about 8 s and the n ≤ 18 table about 35–40 s, on one core of a shared
  Intel Xeon at 2.10 GHz.

## Test results (2026-09-26)

* **`p06_verify selftest`: 244 passed, 0 failed.** It covers:
  * SHA-256 test vectors;
  * 25 JSON parser cases;
  * the hand counts;
  * Z96's examples, and every Z96 condition (i)–(v) and (i)–(iii) detected by a crafted counterexample;
  * Bet16 Figure 1 (both trapezoids valid; 3 is the only bug) and Figure 2 (Φ_8 and Ψ_8 reproduce all three
    cases);
  * every (G1)–(G4), (M1)–(M3) and positivity condition detected;
  * DP = enumeration (n ≤ 7), CT = DP, and the formulas and OEIS data;
  * the validator-equivalence grids and the truncation property;
  * **Bettinelli's Φ_n and Ψ_n are mutually inverse bijections for n = 3..9** (`--full`: n ≤ 10), with case
    sizes at n = 9 of 242,862 / 544,322 / 283,140 and at n = 10 of 2,573,532 / 5,301,682 / 2,711,642;
  * certificate positives in both conventions:
    * Bettinelli (n,2) certificates, n = 3..7, with and without `--reference`;
    * sorted-order fixtures for (1,1), (2,1), (2,2), (3,1), (3,3), (4,4), (5,3), (5,5), (6,3), (6,4) and (7,3);
    * the k = 1 identity, n ≤ 7;
    * a shuffled multi-group file with CRLF line ends, blank lines and extra keys;
    * a map digest that is invariant under order and convention.
* **Mutation tests.** Each is run on six base certificates:
  * Bettinelli (6,2) in Bettinelli convention and (5,2) in Zeilberger convention;
  * the sorted fixture (5,3) in both conventions;
  * the (4,4) triangle;
  * the identity (6,1).

  The results, all as expected:

  | mutation | result |
  |---|---|
  | drop a pair | REJECT |
  | duplicate a line | REJECT |
  | duplicate an image (magog or gog copied from another line) | REJECT |
  | 200 random single-entry perturbations (±1, ±2, ±3, +n) | none accepted |
  | about 60–120 swaps of two unequal entries within a row | none accepted |
  | **swap two images** | the plain check ACCEPTs (still a bijection; the digest changes); `--compare` with the original and `--reference bettinelli` REJECT |
  | swap the gog and magog fields | not accepted |
  | change n or k | not accepted |
  | eight kinds of shape damage | not accepted |
  | read with the other convention | not accepted |
  | `convention` key contradicting `--convention` | MALFORMED |
  | entries 0, −1, i64::MAX, i64::MIN | REJECT |
  | ten JSON or schema damages | MALFORMED |
  | `--partial` on half the pairs | ACCEPT (partial), and REJECT once a duplicate is added |

  Also: an empty file is REJECTed; k > n is REJECTed; n > 25 is MALFORMED; the missing-object report works; and
  `--max-errors` collects several failures.
* **`run_tests.sh`: 38 passed, 0 failed.** These are the same kinds of checks through the command line, on files:
  * stdin input;
  * the convert round trip, and normalize equal to the digest;
  * the fixtures, and the n ≤ 18 table against `expected_counts_n18.txt`;
  * 14 file mutations;
  * the swap-images trio;
  * partial mode, a missing file, and a usage error.
* **Sabotage test of the verifier itself.** Twelve deliberate bugs were planted one at a time in a scratch copy
  of the source, and `selftest` failed for **12 of 12**. The bugs were:
  * off-by-one bounds in each validator and in each DP;
  * a dropped condition in the validator and in the enumerator;
  * a skipped duplicate test and a skipped completeness test;
  * the Magog conversion not reversing its rows;
  * a wrong shift in Φ;
  * the JSON parser accepting non-integers;
  * the reference rule never being compared.

## Limits and performance

* **Size limits.**
  * n ≤ 25: the profile packing.
  * Counts must fit in u128: every k ≤ n ≤ 18, and more for small k.
  * `gen sorted` works for n ≤ 9, since it enumerates in memory.
* **Checking a 1,070,324-pair certificate** (Bettinelli's Φ_9, 143 MB) takes about 7.5 s and about 430 MB of
  memory with the map digest; with `--no-digest` it takes about 4.4 s and about 270 MB. That is roughly 250–400
  bytes per pair, and the input is streamed.
* **What the checker covers.** It verifies a finite certificate: a map on the listed (n,k) groups. It says
  nothing about whether a *uniform rule* extends to other n. That needs the rule to be regenerated for unseen n
  (for example with `--compare`) and a proof.
* **Bet16 erratum.** Bet16's printed third case of Ψ_n reads "k = n−1 and m_{1,n} = m_{2,n−1}". It must read
  g_{1,n} = g_{2,n−1}, the complement of the second case. This was noticed independently here and is also
  recorded in `research/P06_FROZEN_STATEMENT.md` §5. With this reading, Φ_n and Ψ_n are mutually inverse for
  n = 3..10.

## Reproducibility

* **Source commit.** Built at parent commit `1d2f4b8` on branch `claude/optimistic-babbage-asvdof`. The files
  themselves are uncommitted working-tree additions, per the owning session's instructions.
* **Toolchain.** rustc 1.94.1 (e408947bf 2026-03-25) and cargo 1.94.1. The release profile has
  `overflow-checks = true`, and there are no dependencies.
* **Machine.** A 4-CPU shared VM (Intel Xeon at 2.10 GHz); all runs used `nice -n 5`.
* **Randomness.** Every random test uses a fixed xorshift64* seed, so the results are deterministic.
