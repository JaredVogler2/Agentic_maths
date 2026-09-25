# P02 seed generators (`generators.py`)

`src/p02/generators.py` produces rational Diophantine sextuples to seed the miner. It has three
generators. Each is deterministic, resumable through a small state file, and bounded by a
wall-clock budget. Every sextuple passes **both** repository verifiers before its line is written.
The measured runs are in `results/P02/seeds/`. Tests: `tests/p02/test_generators.py`.

No septuple candidate appeared. No new almost-septuple appeared either (section 5).

## 1. Interface for the miner

One JSONL file per run, `results/P02/seeds/<name>.jsonl`, with one object per line:

```
{"type": "sextuple", "elements": ["p/q", ...6], "key": "<canonical key>",
 "provenance": {"generator": "dkms|gibbs|order3", "generator_version": "1.0", "params": {...}},
 "structure": {"regular_triples": [[i,j,k],...], "regular_quadruples": [...], "regular_quintuples": [...]},
 "zero_square": false, "known": null | "<source in known.py>",
 "verification": {"A": "ACCEPT", "B": "ACCEPT", "options": "--stream --size 6"}}
```

* `elements` are in construction order, for example (a, b, c, d, e₊, e₋). The `structure` indices
  refer to that order.
* `key` is the canonical form min(sorted(S), sorted(−S)), written "p/q,...". It uses the same
  convention as `src/p02/corpus.py`, since {aᵢ} and {−aᵢ} are the same tuple.
* Each line is itself a verifier certificate: the verifiers read only `"elements"`. So
  `python3 verifiers/p02_verify.py --stream --size 6 <name>.jsonl` checks a whole file.
* `params` holds everything needed to rebuild the object. For `dkms` and `order3` that is the hub,
  its rank data and the coset coordinates of d. For `gibbs` it is the triple, d, e, f, how f was
  found, and f's regular relations.

Other files of a run `<name>`:

| file | content |
|---|---|
| `<name>.units.jsonl` | one line per work unit (a t, a Kubert u, or a triple): status, rank data, the certified census (gibbs), the base keys used, and timings. Negative results are recorded here |
| `<name>.pairs.jsonl` | almost-septuples found by pairing this run's sextuples with each other and with `known.py`'s. Each is checked by both verifiers, which must REJECT it at exactly the pair (6, 7). Every measured run left it empty (no such file was written) |
| `<name>.state.json` | the state: generator, parameters, next unit, counters, cumulative CPU and wall time |
| `<name>.runs.jsonl` | one line per invocation: argv, git commit, the SHA-256 of the 7 code files, library versions, host, start and end, CPU, units and stop reason |
| `<name>.log` | console log of the measured run |

## 2. The generators

### (a) `dkms`: the DKMS-type family (frozen statement §4)

* **Hubs.** T(t) = {(1−2t²)/(2t), 2t(t²−1)/(1−2t²), (1−4t²)/(2t(1−2t²))}, for t = p/q > 0 in
  order of height max(p, q). T(−t) = −T(t), and T(1/(2t)) is T(t) up to sign, so repeated hubs
  are skipped by key.
* **Rank.** From `mw.TripleMW` (ellrank, isogeny-class search, saturation to 1000, φ-rank check).
  It is certified when the number of points found reaches PARI's upper bound.
* **Mechanism.** On E_T(t) the point R = (1/abc, rst/abc) has order 3; the generator re-checks
  this by the exact group law. So for every coset point P ∈ S + 2E(Q), the values
  {x(P), x(P+R), x(P+2R)} = {d, e₊, e₋} complete T(t) to the sextuple {a, b, c, d, e₊, e₋},
  provided the six values are distinct and nonzero.
* **Enumeration.** The coset points come from `TripleMW.enumerate_coset` (ellipsoid), in order of
  increasing canonical height. The radius starts at `height0` = 50 and is multiplied by 4 up to
  `height_max` = 300, until `per_hub` = 2 sextuples are found.
* **Parameters recorded:** t, hub, rank, rank bounds, certified flag, torsion, generator heights,
  the points added by the isogeny search, coset coordinates v and the torsion index, ĥ, d, e₊
  and e₋.

### (b) `gibbs`: regular quintuples plus the certified engine

* **Base triples.** Every Diophantine triple whose elements have naive height ≤ `triple_height`
  = 40, one per ±-class. The list is exhaustive (the test compares it with a brute force at H = 7)
  and sorted by height: 1,861 triples at H = 40.
* **Base quintuples.** For each triple T: d = d±(T) (regular quadruple), then e = the nonzero
  one of e±(T ∪ {d}), giving the regular quintuple R = T ∪ {d, e}.
* **Sixth element f**, found two ways:
  * `extend.extend(R, height=B)` with B = `height` = 100, a certified run on the engine's
    default triple;
  * the regular closure of R: d± of its 10 sub-triples and e± of its 5 sub-quadruples, each
    tested exactly.
* **Records.** Each f is written with the regular relations it has to R (R3, R4 and R5 index
  lists) and `f_irregular`. The unit line keeps the engine's full certified census of every R,
  even when it is empty.
* **Coset variant** (`--quad-mode coset`, run `gibbs_coset`). Here d runs over the
  `quad_per_triple` = 4 smallest-height coset points of E_T with ĥ ≤ `quad_height` = 30, so the
  quadruple T ∪ {d} is in general irregular. This is the shape of the regular quintuples inside
  the known sextuples (research/P02_STRUCTURE.md §3.1). The test shows that this variant rebuilds
  the Gibbs 1999 sextuple from its triple {a1, a2, a3}: d = a4, e = a6, and f = a5 comes from the
  regular closure.

### (c) `order3`: irregular hubs with R of order 3 (the third mechanism)

**Justification.** research/P02_STRUCTURE.md §1.2 shows that R has order 3 on E_abc iff
(C+3A)² = (A²+1)(C²−4B−3), for *any* triple. The DKMS 3-cycle {d, e₊, e₋} then works exactly as
in (a). §1.3 shows where such triples come from:
* a curve E with torsion Z/2×Z/6;
* its order-3 point R, which always lies in 2E(Q);
* a point S ∈ E(Q) with X(R) − X(S) a nonzero square.

On Y² = (X−e₁)(X−e₂)(X−e₃), put λ² = 1/(X(R)−X(S)). Then

    bc, ac, ab = λ²(X(S)−e₁), λ²(X(S)−e₂), λ²(X(S)−e₃),   abc = λ³·Y(S).

The regular triples T(t) are the case where S has order 6. The census's grid search found no
irregular example.

**Method.**
* Run through Kubert's Z/2×Z/6 family y² + (1−c)xy − by = x³ − bx², with b = c + c² and
  c = (10−2u)/(u²−9), for u = ±p/q in order of height.
* Take the generators from ellrank, LLL-reduced (effort 1, raised to 3 if needed).
* Try every S = Σnᵢ Gᵢ + T with |nᵢ| ≤ `s_box` = 2 and T running over all 12 torsion points.
* Build the triple when X(R) − X(S) is a nonzero square.
* Re-check every hub exactly: it is Diophantine, R has order 3 by the group law, the identity
  above holds, and PARI gives torsion [6, 2] on E_hub.
* Keep up to `max_hubs_per_curve` = 4 hubs per curve. Regular hubs belong to (a) and are skipped
  unless `--include-regular` is given.
* Produce the sextuples of each hub exactly as in (a), using `mw.TripleMW` for the rank.

**Result.** Irregular order-3 hubs are plentiful. For example, u = 2/3 gives the hub
{−39/2, −448/39, −3/104}, with rank 1, ab+1 = 15², ac+1 = (5/4)², bc+1 = (15/13)², and d± both
nonzero. It is hand-checked in the test. The smallest seed of this kind is
{−289/252, −108/119, 49/68, 17204/105903, 97812/114359, −455/612} (u = 13/6).

**Relation to the census.** These sextuples have census type R3:0 R4:0 R5:3. The census's §3.1
anticipated this type ("irregular order-3 triples would give 3", i.e. δ_opt = 3).

**Novelty.** The DKMS paper (IMRN 2017) is recalled as working with triples whose curve has
torsion Z/2×Z/6. It may therefore contain these hubs. This is not checked offline.

## 3. Verification, determinism, resume, septuple rule

* **Gate.** A candidate is dropped if its key was already seen (in the file or in the unit). It is
  rejected if it fails the exact pre-check (6 distinct nonzero values, every product plus 1 a
  square, 0 accepted). The remaining lines of a unit go through **both** verifiers as
  subprocesses, on the exact bytes to be written: `p02_verify.py --stream --size 6 --quiet -` and
  the C+GMP binary (built from the repository source into `$TMPDIR/p02_verify_<sha16>`, the same
  convention as `corpus.py`). A line is written only if both return ACCEPT (the strict definition
  holds) or both return ACCEPT_ZERO_SQUARE (then `zero_square` is true). Rejections are listed in
  the unit line. The measured runs had 0 rejections and 0 zero squares.
* **Determinism.** Units come in a fixed order, and `setrand(rand_seed)` precedes every
  randomised PARI call (in `TripleMW` and in the Kubert rank step). Seed lines contain no
  timestamps. The test runs dkms and order3 twice and compares the seed files byte for byte and
  the unit lines apart from their timings. `results/P02/seeds/reproduce_prefix.py` re-runs a
  prefix of every stored run with the current code and compares it the same way (section 5).
* **Resume.** The writes of a unit happen in this order: seed lines (fsync), then the unit line
  (fsync), then the state (atomic rename).
  * On start, the store truncates any partial last line.
  * It rebuilds the seen keys from the seed file.
  * It keeps the longest prefix of the unit ledger whose sextuples are all in the seed file.
    Units after it are redone, and their sextuples are deduplicated by key.
  * Parameters are checked against both the state file and a hash in every unit line.
    A mismatch is refused.

  The test covers three kinds of interruption, each giving the same seed file as an uninterrupted
  run: a stop by `max_units` (twice); a partial last seed line; and lost unit lines together with
  a lost state file. A unit that hits `--unit-timeout` (a cysignals alarm) is recorded as
  `timeout`, and only such a unit can make two runs differ. The measured runs had no timeouts.
* **Septuple rule.** Every new sextuple's six 5-subsets are indexed, together with those of
  `known.py`'s 21 sextuples. Two sextuples that share five elements give (Q; x, y):
  * if x·y+1 is a square (0 included), both verifiers' full outputs, default and `--strict`, are
    saved to `results/P02/candidates/SEPTUPLE_CANDIDATE_generators_<hash>.json`,
    `SEPTUPLE CANDIDATE` is printed, and the run stops with exit status 2;
  * otherwise the almost-septuple is verified (REJECT at exactly (6, 7)) and written to
    `<name>.pairs.jsonl`.

  `report` repeats the scan across all seed files and `known.py`.

## 4. Commands

```
nice -n 5 python3 -u -m src.p02.generators run dkms   --budget-seconds 840 --unit-timeout 120
nice -n 5 python3 -u -m src.p02.generators run order3 --budget-seconds 840 --unit-timeout 120
nice -n 5 python3 -u -m src.p02.generators run gibbs  --budget-seconds 600 --unit-timeout 120
nice -n 5 python3 -u -m src.p02.generators run gibbs --name gibbs_coset --quad-mode coset \
      --budget-seconds 300 --unit-timeout 120
python3 -m src.p02.generators report --json results/P02/seeds/REPORT.json   # yields, overlaps, cross-scan
python3 -m src.p02.generators audit      # both verifiers on every line of every seed file
python3 tests/p02/test_generators.py -v
```

Re-running a `run` command resumes where the previous run stopped. A larger `--budget-seconds`
extends a run. Changing a parameter needs a new `--name`. Every generator parameter is a flag:
`python3 -m src.p02.generators run dkms --help`. Examples: `--t-list 3/2,4`, `--u-list 2/3`,
`--triples "1,3,8;2,4,12"`, `--per-hub`, `--height-max`, `--s-box`, `--include-regular`,
`--quad-mode`, `--height`.

## 5. Measured yields (2026-09-25, shared 4-CPU VM, load 3–4, two runs at a time, nice 5)

CPU time is process plus children, so verifier time is included. The source is
`results/P02/seeds/REPORT.json` (written by `report`). Each generator stayed within 15 CPU-minutes:
dkms 9.85 + 2.29, order3 9.69, gibbs 7.60 + 3.40.

| run | CPU min | units | sextuples (all distinct) | per CPU-min | hubs / base quintuples | overlap with known.py | largest element |
|---|---|---|---|---|---|---|---|
| `dkms` (spec defaults: max effort 3, isogeny search) | 9.85 | 460 t (h(t) ≤ 28) | 201 | 20.4 | 125 hubs | **all 10** family sextuples | 264 digits (median 78) |
| `dkms_fast` (`--max-effort 1 --no-isogeny-search`) | 2.29 | 1,009 t (h(t) ≤ 41) | 304 | 133.0 | 190 hubs | **all 10** | 266 digits (median 78) |
| `order3` | 9.69 | 5,230 u (h(u) ≤ 65) | 1,294 | 133.6 | 647 irregular hubs | 0 | 257 digits (median 43) |
| `gibbs` (regular quintuples, B = 100) | 7.60 | 530 triples (h ≤ 26 of the 40 list) | **0** | 0 | 529 quintuples, all certified | 0 | – |
| `gibbs_coset` (coset variant, B = 100) | 3.40 | 46 triples (h ≤ 12) | **0** | 0 | 101 quintuples, all certified | 0 | – |

**Across the runs.**
* dkms and dkms_fast share 185 keys. The 16 found only by dkms come from hubs whose rank needed
  effort ≥ 2 or the isogeny search.
* No other pair of runs shares a key. The union has **1,614 distinct sextuples**, 10 of them known.
* The cross-scan covered 1,799 records plus `known.py`: **no almost-septuple and no septuple
  candidate**.
* `audit` (both verifiers on every line): 1,799 lines, all ACCEPT/ACCEPT, no zero squares.
  `AUDIT.json` has the hashes of the files.
* `reproduce_prefix.py` re-ran with the final `generators.py` the first 120 units of dkms, 300 of
  dkms_fast, 1,500 of order3, 150 of gibbs and 12 of gibbs_coset. Every seed file was
  byte-identical, and every unit line identical apart from timings (`reproduce_prefix.log`;
  final `generators.py` SHA-256 `456408b97b10…`). So
  the stored seeds match the final code, although the runs themselves recorded earlier SHA-256s
  of `generators.py` in `*.runs.jsonl`. The changes since then are in provenance, reporting and
  the septuple-candidate path, not in generation.

**Where the time goes.**
* `dkms`, 460 units:
  * 151 were repeated hubs and 2 were degenerate t.
  * 699 of the 838 s went to the 66 hubs whose rank stayed uncertified: rank bounds [0, 2] or
    [1, 1] with no point found. ellrank ran to effort 3 there, and then the isogeny-class search.
  * The 137 hubs with a point of infinite order took 156 s.
  * dkms_fast skips that work and is 6.5× faster per CPU-minute. It loses the hubs whose
    generators need effort ≥ 2 or an isogenous curve: 16 of dkms's 201 sextuples.
  * For seeding, dkms_fast is the better default. dkms is the certified-rank reference.
* `order3`, 5,225 curves:
  * 2,834 had positive rank and a point found.
  * They gave 737 order-3 hubs (660 irregular, 77 regular).
  * 647 hubs were used: 348 of rank 1, 287 of rank 2, 12 of rank 3, all certified. Each gave its
    2 sextuples.
  * Per record: median ĥ(d) = 39.7, median largest element 43 digits.
  * Every record has the three regular quintuples T ∪ {d, e₊}, T ∪ {d, e₋} and T ∪ {e₊, e₋}.
    1,290 records have no other regular sub-structure, which is census type R3:0 R4:0 R5:3.
  * Four records carry an extra relation, which gives them a different type:
    * three contain a regular triple formed by two hub elements and one of d, e±;
    * one contains a regular quadruple {t₁, t₂, d, e₋}.

    The `structure` field flags these four for the miner.
  * All 505 dkms/dkms_fast records have exactly the family type: R3 {t₁, t₂, t₃} and the three
    R5.
* `gibbs`: 529 regular quintuples T ∪ {d±(T), e}, each with a certified engine census at
  B = 100. The engine used a curve of rank 1 (225 times), 2 (298) or 3 (6). It visited 10,372 coset
  points in all, a median of 20 per quintuple, at a median of 0.73 s per quintuple.
  * 335 of the 530 triples are regular (Euler-type).
  * No census found an extension, and the regular closure found none.
  * So, conditional on (A1)–(A3) of the engine, no quintuple T ∪ {d, e} built from a triple of
    height ≤ 26 has a sixth element of canonical height ≤ 100 on the chosen curve. The censuses
    are in `gibbs.units.jsonl`.
  * The coset variant: 101 quintuples over irregular quadruples, with d among the 4 smallest coset
    points of ĥ ≤ 30. Also no extension. Its median time was 1.1 s per quintuple, but up to 32 s.

## 6. Tests (`python3 tests/p02/test_generators.py`, 21 tests, about 40 s)

All 21 pass. They cover:
* the helpers, checked with this file's own Fraction/isqrt code: the triple list against a
  brute force, the order-3 identity against the group law, the regular closure, and
  triple_from_points;
* reproduction:
  * dkms gives exactly the 10 known family sextuples for t ∈ {3/2, 4/3, 3, 5/2, 4}, and a
    certified rank 0 for t = 2;
  * gibbs builds Euler's quintuple from {1, 3, 8}, with an empty certified census up to 60;
  * gibbs in the coset variant rebuilds the Gibbs 1999 sextuple from {a1, a2, a3};
  * order3 gives the known T(3/2) sextuple from the regular hub of u = −1/7, and the
    hand-verified irregular hub {−39/2, −448/39, −3/104} of u = 2/3, with its roots and 3R = O
    checked by the test's own group law;
* determinism, and resume after the three kinds of interruption (for dkms and order3);
* the parameter-mismatch refusal (through the state and through the unit-line hash), budget 0,
  and the CLI (run/report/audit, usage error exit 2);
* the verification gate: bad, duplicate-up-to-sign and repeated-element candidates;
* the pair scan: it rebuilds the known seed-1 almost-septuple, verified REJECT at (6, 7);
* the stop-and-save path, with a patched candidate directory and captured output. A 7-set the
  verifiers reject is saved as FLAGGED_REJECTED. With the verifier verdict patched to ACCEPT it
  is saved as SEPTUPLE_CANDIDATE, and the run stops in both cases;
* the stored seed files: well-formed lines with canonical keys, and both verifiers accept every
  line.

## 7. Open issues

* **gibbs (as specified) yields nothing at this scale.** Its base quintuples contain a regular
  quadruple. None of the 21 known sextuples has that shape: their regular quintuples sit over
  irregular quadruples (research/P02_STRUCTURE.md §3.1). The small triples are mostly regular
  (Euler-type), and the engine's lowest-rank curves have rank 1–2, so B = 100 covers only about 20
  coset points. The coset variant has the right shape, and the test shows that it rebuilds
  Gibbs 1999. But the known sextuples come from triples of height of order 10²–10³ (Gibbs 1999:
  {11/192, 35/192, 155/27}), and at about 1 s per quintuple an exhaustive height ordering cannot
  get there. A useful gibbs needs a much larger B on rank-1 curves (cheap, but above the brief's
  100) or a targeted choice of triples.
* **Element sizes.** dkms and order3 seeds reach 250+ digits. That is ĥ up to 300 on the hub
  curve, because the heights of rank-1 multiples grow like v². `--height-max` and `--per-hub`
  limit this. The miner may want to take seeds in order of size (the smallest order3 seed is
  {−289/252, −108/119, 49/68, 17204/105903, 97812/114359, −455/612}).
* **Uncertified dkms hubs** (rank bounds [1, 1] with no point found, or [0, 2]) produce nothing.
  They cost 83 % of the dkms time. A Heegner point or a larger effort would recover some of them.
* **order3 coverage.** For each curve, only S with |nᵢ| ≤ 2 in the LLL basis is tried. The hubs
  of one curve are the rational points of a genus-2 curve (§1.3 of the structure note), so they
  are finite, and a larger `--s-box` finds more. Kubert parameters u that give isomorphic curves
  are deduplicated only through the hub keys. The rank step uses ellrank's points saturated only
  at primes ≤ 100. That affects which hubs are found, but not the correctness of any seed: every
  hub and every sextuple is re-checked exactly and by both verifiers.
* **The DKMS mechanism is self-limiting.** In a dkms or order3 seed, the natural next element of
  {T, d, e₊} is e₋, which is already present (the order-3 obstruction, frozen statement §4).
  These seeds reach the miner as quintuples of a new shape. An almost-septuple would still need a
  second, accidental extension.
* **Novelty is unverified.** The irregular order-3 hubs are probably part of DKMS 2017 (recalled
  from memory, with torsion Z/2×Z/6). A web-enabled check is needed before calling any seed new,
  as the frozen statement §6 requires.
* **Not implemented** (tried and left for later):
  * The DKP 2019 matching type: {a,b,c,d} and {a,b,e,f} regular, {a,c,d,e,f} a regular
    quintuple. In torus coordinates on the hub pair {a, b}, the regular-quadruple extension is
    multiplication by (r, 1) on the norm-one torus x² − ab·y² = 1. The condition
    F₅(a, c, d, e, f) = 0 then splits into four curves of bidegree (4, 4) in the torus parameters
    (λ₁, λ₂). The Gibbs 1999 point lies on one of them, and a search over λ₁ of height ≤ 24 found
    no other rational point on it.
  * Twin-d quintuples: d₊d₋ + 1 = a²+b²+c²−2ab−2ac−2bc−3 = □. They are plentiful: 362 twin-d
    triples have elements of height ≤ 100. But their certified extensions at B = 100, and their
    regular closure, gave no sextuple on the first 30.
