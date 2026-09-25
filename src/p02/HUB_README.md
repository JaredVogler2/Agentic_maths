# P02 hub search (`hub.py`, `hubsieve.c`)

The hub search takes one rational Diophantine triple T = {a, b, c} (the *hub*) and lists **every** sextuple,
almost-septuple and septuple that contains T and whose other elements have canonical height ≤ B on the curve
E_T. It needs one Mordell–Weil computation per hub. A coverage claim is made only when the rank is certified
and the enumeration is complete, with the same semantics as `extend.py`.

| file | role |
|---|---|
| `src/p02/hub.py` | the hub search (`run_hub`), per-hub records and corpus append (`process_hub`), the hub-selection helper (`select_hubs`), the resumable driver (`Driver`), the benchmark (`bench`) and the CLI |
| `src/p02/hubsieve.c` | the pair sieve in C: all pairs whose test integer is 0 or a quadratic residue modulo 48 primes; bitsets, early exit, 1 or 2 threads, a built-in self-test |
| `tests/p02/test_hub.py` | 26 tests (`python3 tests/p02/test_hub.py`, about 70 s) |
| `results/P02/hub/` | hub lists, driver runs (state, per-hub JSON, logs), benchmarks, code archive |

Reused and not reimplemented: `mw.TripleMW` (the curve and its model, rank certification with ellrank, the isogeny class and
known points, torsion, ellsaturation, the φ-rank 2-saturation check, height pairing, and the ellipsoid coset enumerator with all
torsion translates), and `corpus.py` (canonical keys, both verifiers, novelty against `known.py`, the verified
append-only stores, septuple-candidate files). Dependencies: PARI 2.15 through cypari2, gmpy2, numpy, and gcc with GMP
(verifier B). `hubsieve` needs only libc and pthreads.

## 1. Mathematics

**Criterion** (proof in the docstring of `mw.py`, section 1). Let E_T : y² = (ax+1)(bx+1)(cx+1) and S = (0, 1). With
0 = 0² counted as a square, and including the 2-torsion points:

    x ≠ 0 extends T  (ax+1, bx+1, cx+1 all squares)   ⇔   x = x(P) for some P ∈ S + 2E_T(Q).

**Hub graph.** Take as vertices the distinct values x(P) ≠ 0, x ∉ T, for P in the coset (x(P) = x(−P), so each pair ±P
gives one vertex). Join u and v when uv + 1 is a rational square. Then:

* a set T ∪ {u₁, …, u_k} with distinct values is a Diophantine (k+3)-tuple ⇔ {u₁, …, u_k} is a clique. The 3 pairs inside T
  hold because T is a triple, the 3k pairs (t, uᵢ) because each uᵢ is a coset point, and the pairs (uᵢ, uⱼ) are the edges;
* **K3** {u, v, w} ⇔ the sextuple T ∪ {u, v, w};
* **K4 minus the edge {uᵢ, uⱼ}** ⇔ the almost-septuple (Q = T ∪ {u_k, u_l}; x = uᵢ, y = uⱼ). Q is a quintuple, uᵢ and uⱼ
  both extend Q, and uᵢuⱼ + 1 is not a square: exactly 20 of the 21 conditions hold;
* **K4** ⇔ a septuple T ∪ {u₁, …, u₄};
* an edge {u_k, u_l} with ≥ 3 common neighbours W ⇔ the quintuple T ∪ {u_k, u_l} with the |W| sextuple extensions W
  (stored as a `quintuple_multi` record).

**R-edges.** R = (1/abc, rst/abc) lies in 2E_T(Q) (r, s, t are the roots of ab+1, ac+1, bc+1), and for every coset point P,
{x(P+R), x(P−R)} = {e₊, e₋}(T ∪ {x(P)}), the regular quintuple extensions (`research/P02_STRUCTURE.md` §1.2). So
{x(P), x(P±R)} is always an edge, one regular quintuple T ∪ {x(P), x(P±R)} per edge. These are the *R-edges*. The hub predicts
them from the lattice coordinates of P and R alone, with no arithmetic on x, and reports every other edge as `other`. If R has
order 3 (the DKMS curves with torsion Z/2×Z/6), every point lies on a K3 of R-edges, the DKMS 3-cycle, flagged
`order3_R_cycle`.

**Coverage.** `mw.TripleMW.enumerate_coset("ellipsoid", B)` visits a superset of the coset points P = Σ vᵢGᵢ + t with
v ≡ p (mod 2), t ∈ t_P + 2E_tors (every torsion translate: 1, 2, 3 or 4 of them) and ĥ(P) = vᵀHv ≤ B, one of each pair ±P
(Fincke–Pohst, 256-bit heights, margins 10⁻⁹). Suppose (A1) the rank is certified and the enumeration is complete. Then every
x that extends T and whose point has ĥ ≤ B is a vertex, **so every object above whose non-hub elements all have ĥ ≤ B on E_T
is found**, under the assumptions:

1. **(A1)** the rank is certified (PARI's 2-descent upper bounds are trusted; `mw.py` §2a);
2. **(A2)** ⟨G, E_tors⟩ = E(Q): ellsaturation proves this at primes < Bsat (default 1000, recorded), and the φ-rank proves it
   again at 2. Larger index primes are not excluded, since no index bound is computed (`EXTEND_README.md`, open issues);
3. **(A3)** PARI heights are accurate at 256 bits;
4. **(A4)** the pair sieve is sound. Mathematically this holds (§2). The implementation is checked at run time (§3) and by the tests.

Otherwise there is **no coverage claim**: `coverage_radius` is `None` and the statement begins `NO COVERAGE CLAIM (rank not
certified … / enumeration incomplete)`. A rank-0 hub has a finite coset, so the radius is ∞ when the rank is certified. These
are exactly the semantics of `extend.py` (tested: `TestCoverage`). Heights on different curves are not comparable, and the
claim is per hub curve.

**Point budget.** With `--points N`, B is estimated from the lattice-point count |C|·V_r·B^{r/2} / (2^{r+1}√Reg) (with an
8% overshoot), capped by `--height-cap`, and the ellipsoid is enumerated completely. There is a safety cap of 3N + 1000 visited
points; if it is hit, B is lowered and the enumeration repeated. If more than N points were kept, the hub keeps exactly the
points of height < h₍N+1₎ (never splitting equal heights), and the claimed radius becomes min(B, h₍N+1₎·(1 − 10⁻⁹)). The margin
covers the float error of vᵀHv (about 10⁻¹² relative), so every coset point of true height ≤ the claimed radius is kept (test
`test_point_budget_truncation`).

## 2. The pair sieve (`hubsieve.c`)

For u = p_u/q_u and v = p_v/q_v in lowest terms (q > 0), uv + 1 = Z/(q_u q_v)² with **Z = (p_u p_v + q_u q_v)·q_u q_v**. So
uv + 1 is a rational square ⇔ the integer Z is a perfect square. A perfect square is 0 or a quadratic residue modulo every prime
ℓ. The sieve therefore keeps a pair iff Z mod ℓ is 0 or a QR for each of K = 48 odd primes < 256. **It can keep too much, but
it never drops a true pair.**

Residues are computed in Python: r = p·q⁻¹ mod ℓ, or r = ℓ ("∞") when ℓ | q. The rule at ℓ depends only on the classes
(r_u, r_v):

* ∞ on either side: ℓ | q_u q_v, so Z ≡ 0, and the pair **passes**;
* otherwise Z ≡ (q_u q_v)²·(r_u r_v + 1), and the pair passes iff r_u r_v + 1 is 0 or a QR. So r = 0 always passes, and
  ℓ | p_u p_v + q_u q_v passes.

The primes are the 48 most selective of the 53 odd primes < 256. Selectivity is measured on 20,000 random pairs of the hub's
points (seeded by the hub id), and the most selective prime comes first. The order changes only the speed.

Algorithm. For each prime and each class s ∈ 1..ℓ−1 that occurs, one bitset over all N points marks the points that pass
against s. For a point i, the candidates j > i are the AND of the bitsets of its classes, one 64-bit word (64 candidates) at a
time, stopping when the word is 0. Each word dies after about 7–9 primes. The j run in blocks of 256 words, so the bitsets of a
block stay in cache, and 1 or 2 threads split the i. The work is O(N²/64 × primes per word). There is no big-number
arithmetic in C. Every survivor is decided exactly in Python: Z ≥ 0 and `gmpy2.is_square(Z)`.

Build: `hub.py` builds it on first use into `$TMPDIR/p02_hubsieve_<sha16 of the source>`, like verifier B. `P02_HUBSIEVE`
overrides the path. By hand:

    gcc -O3 -march=native -std=gnu99 -pthread -o hubsieve src/p02/hubsieve.c     # (-O2 without -march works too)
    ./hubsieve --selftest              # bitset sieve = direct per-pair rule on random tables (exit 0)
    ./hubsieve IN OUT [--threads 2]    # file formats in the header comment of hubsieve.c

## 3. Run-time checks (every hub; recorded under `checks`)

* **R-pairs.** Every pair {x(P), x(P±R)} with both ends among the points is predicted from the lattice, and each one must be a
  confirmed edge. A missing one raises an error: it would mean either that the sieve dropped a true pair, or a wrong R. This
  checks the sieve on about N true pairs per hub. In the production run all PRODUCTION_R_PAIRS predicted R-pairs were confirmed (§7).
* **Random sample.** 20,000 random pairs are decided exactly and compared with the sieve.
* **2-descent.** Every 64th point is re-tested against the three triple conditions exactly, as `extend.py` does.
* **Objects.** Every object is re-verified by both verifiers before it is stored (§4).

## 4. Objects, verification, novelty, corpus

Each K3, K4 minus an edge, K4 and `quintuple_multi` is assembled with T and checked by **both** repository verifiers:
`verifiers/p02_verify.py` in process, and `verifiers/p02_verify.c` in one `--stream` batch per hub. The expected verdicts are:

| object | certificate | expected verdict |
|---|---|---|
| sextuple | the 6-set | ACCEPT (or ACCEPT_ZERO_SQUARE, flagged) |
| almost-septuple | Q + [x, y] | REJECT, NOT_SQUARE at exactly (6, 7) |
| septuple | the 7-set | ACCEPT |
| quintuple_multi | Q, Q + [x], and every pair [x, y] | accept, accept, and accept iff the pair is an edge |

The keys are canonical (`corpus.key_of`, `canonical_almost`, `canonical_with_extensions`). Novelty is recorded twice:
`known_as` (the `known.py` index) and `in_corpus` (the verified corpus stores, read before the hub runs). Unless `--no-corpus`
is given, objects that are verified and not yet in the corpus are appended through `corpus.Corpus`. Records carry the source
`hub` and a provenance: hub, rank, certified, coverage radius, number of points, graph shape, vertices, and a run id registered
in `results/P02/runs.jsonl`. The Corpus, and so its runs line, is created only when something is to be written. Objects with an
element longer than 300 characters stay in the per-hub JSON only. These are for instance the DKMS 3-cycles of a rank-1
Z/2×Z/6 hub up to height 3000, whose elements have ~1300 digits.

A **K4 is a SEPTUPLE CANDIDATE**. It is saved with the full output of both verifiers, default and `--strict`, by
`Corpus.save_septuple_candidate`. The file is `results/P02/candidates/SEPTUPLE_CANDIDATE_<id>.json` if both accept, and
`FLAGGED_REJECTED_<id>.json` otherwise. `hub one` then exits with status 2, and the driver stops. A K4 that the verifiers reject
is never reported as a septuple (test `test_fake_k4_rejected_is_not_a_septuple`).

At most `max_objects` (2000) objects of each kind are assembled per hub, lowest height first, and the counts are always
complete (`checks.objects_omitted`). Septuple candidates are never omitted.

## 5. Commands (repository root)

```
python3 -m src.p02.hub one 243/560 1147/5040 7820/567 --height 20 --no-corpus     # one hub, height bound B
python3 -m src.p02.hub one -7/6 -15/14 16/21 --points 20000 --json OUT.json        # point budget N (negatives are fine)
python3 -m src.p02.hub select --out results/P02/hub/hubs_tier01.jsonl --sources almost,known_sextuple
python3 -m src.p02.hub select --out results/P02/hub/hubs_corpus.jsonl --sources corpus_sextuple --compute-budget 2400
nice -n 5 python3 -m src.p02.hub run --run-id tier01 --hubs results/P02/hub/hubs_tier01_run.jsonl \
      --points 50000 --height-cap 3000 --hub-seconds 600 --budget-seconds 10800
nice -n 5 python3 -m src.p02.hub run --run-id tier01 --resume --budget-seconds 3600      # after a VM restart
python3 -m src.p02.hub status --run-id tier01
python3 -m src.p02.hub bench --hub 243/560 1147/5040 7820/567 --sizes 10000 50000 100000 --json OUT.json
python3 tests/p02/test_hub.py -v
```

Options of `one`/`run`: `--threads 1|2` (sieve), `--nprimes` (48), `--saturation` (Bsat, 1000), `--max-effort` (ellrank, 3),
`--no-isogeny`, `--strict` (drop zero squares), `--no-corpus`, and `--save-graph`. The last writes `<hub>.graph.json.gz` with
every point as lattice coordinates [v, t, ĥ] and every edge as [i, j, zero_square, R-edge]. `one` also takes
`--sieve c|python|none` (the last two are for small N) and `--archive-root DIR`.

**Hub selection** (`select`). The candidates are:

* tier 0: the sub-triples of the 5 known almost-septuples, 30 per object, i.e. every triple that does not contain both x and y;
* tier 1: the sub-triples of the 21 `known.py` sextuples;
* tier 2: the sub-triples of the corpus sextuples;
* tier 3 (optional): the order-4 triples of `structure.order4_family`.

Candidates are deduplicated up to sign. The rank data come from the miner's TripleMW cache
`results/P02/miner_state/curves.jsonl` (read only), or else from a TripleMW at ellrank effort 0 without the isogeny search, with
at most 20 s per curve and elements of at most 40 digits. The score is **B_ref**, the height radius at which the hub has about
10⁴ coset points: B_ref = (10⁴·2^{r+1}·√Reg / (|C|·V_r))^{2/r}. It combines the rank and the regulator: a smaller B_ref means
more low-height points. The list order is: certified rank in [4, 7] first, then tier, then B_ref. It is written as JSONL (one hub
per line, after a meta line).

**Driver** (`run`). A lock file allows one driver per run. It runs one subprocess per hub (`hub one … --json`), in its own
process group, so a timeout
(`--hub-seconds`) kills the hub together with its hubsieve and verifier children. There is one checkpoint per hub:
`results/P02/hub/runs/<run>/state.json` (atomic), `hubs/<hub_id>.json` (atomic), `hub_logs/<hub_id>.log` and `driver.log`.
With `--resume`, done hubs are skipped. The hub that was interrupted by a restart, the budget or a signal is repeated. A
timed-out or failed hub is skipped unless `--retry-failed` is given, and a done hub whose file is missing is redone (tests:
`TestDriver`). The parameters are fixed when the run is created. The code is archived under
`results/P02/hub/code_archive/<sha16>/`, and every per-hub JSON records the SHA-256 prefixes of all code files, the git commit
and the versions.

## 6. Throughput (`bench`; 4 shared CPUs, Xeon 2.1 GHz, load ≈ 3 from other jobs; one process, one sieve thread)

Hub {243/560, 1147/5040, 7820/567}: seed 1's {a1, a2, a4}, rank 4, regulator 84.3, torsion Z/2×Z/2
(`results/P02/hub/bench/bench_rank4_seed1_a1a2a4.json`):

| N | radius B | largest numerator (digits) | enumeration points/s | end-to-end points/s | pairs | sieve scan pairs/s | survivors | edges | total s |
|---|---|---|---|---|---|---|---|---|---|
| 10,000 | 771.3 | 334 | 8,991 | 7,738 | 5.0·10⁷ | 2.71·10⁹ | 8,958 | 8,958 | 1.6 |
| 50,000 | 1,725.3 | 749 | 4,127 | 3,711 | 1.25·10⁹ | 2.77·10⁹ | 46,502 | 46,501 | 14.9 |
| 100,000 | 2,440.3 | 1,059 | 2,841 | 2,568 | 5.0·10⁹ | 2.87·10⁹ | 94,107 | 94,100 | 43.3 |

Hub {243/560, 7820/567, 95/112}: seed 1's {a1, a4, a5}, rank 6, regulator 584.9, torsion Z/2×Z/2
(`results/P02/hub/bench/bench_rank6_seed1_a1a4a5.json`):

| N | radius B | largest numerator (digits) | enumeration points/s | end-to-end points/s | pairs | sieve scan pairs/s | survivors | edges | total s |
|---|---|---|---|---|---|---|---|---|---|
| 10,000 | 181.8 | 79 | 25,281 | 19,784 | 5.0·10⁷ | 2.37·10⁹ | 7,606 | 7,606 | 0.7 |
| 50,000 | 310.6 | 135 | 17,263 | 14,589 | 1.25·10⁹ | 2.79·10⁹ | 40,717 | 40,716 | 4.3 |
| 100,000 | 391.3 | 170 | 14,611 | 12,433 | 5.0·10⁹ | 2.81·10⁹ | 83,466 | 83,462 | 10.9 |

* Columns: "enumeration points/s" counts the coset points visited by the enumerator per second; "end-to-end" counts the points kept per second of enumeration plus residue computation; "sieve scan" is the C scan alone (the bitset build adds 1–4%); the total includes the MW data, the exact confirmation, the run-time checks, the graph search and both verifiers.
* The time goes into exact point arithmetic (one PARI `elladd` per point on ~ĥ/2.3-digit rationals; ~90%) and grows with
  the height. The sieve is not a bottleneck: at N = 10⁵ it takes 1.8 s, and the exact confirmation of the survivors 1.5 s.
* The sieve's false positives are almost nil (7 of 5·10⁹ pairs at N = 10⁵), because the primes are ordered by
  selectivity on the hub's own points.
* On random residue tables, which are the worst case with all classes present, the C sieve scans 2.8·10⁹ pairs/s with one
  thread and 4.4·10⁹ with two. At N = 2·10⁵ that is 7.2 s for 2·10¹⁰ pairs (4.6 s with 2 threads), with 121 MB of bitsets.

## 7. Production run

PRODUCTION_RUN_SECTION

## 8. Caveats

* Every coverage claim is per hub curve and conditional on (A1)–(A4) and on Bsat. No index bound is computed (see
  `EXTEND_README.md`). Heights on different curves are not comparable.
* The hub search finds objects **containing the hub T**. A septuple that contains none of the hubs tried is not covered,
  whatever its height.
* The selection's B_ref is a heuristic (the lattice-point count formula), and so is the claim that "low height is where
  objects are": all known objects have ĥ ≤ 31 on their hub curves.
* Novelty is relative to `known.py` and the corpus only. A web-enabled prior-art check is required before any object is called
  new (frozen statement §6).
* Hubs whose curve data cannot be computed in 20 s at effort 0 (ellrank needs the factorisation of the discriminant), or
  whose elements have more than 40 digits, are not selected. In the tier-0/1 list these are 46 sub-triples of the DKMS family
  sextuples with huge elements.
