# P02 seed generators (`generators.py`)

`src/p02/generators.py` produces rational Diophantine sextuples to seed the miner. It has three
generators. Each is deterministic, resumable after a crash or a VM restart, and bounded by a
wall-clock budget. Every sextuple line passes **both** repository verifiers, run on the exact bytes
of that line, before it is written. The measured runs are in `results/P02/seeds/`. Tests:
`tests/p02/test_generators.py`.

No septuple candidate appeared. No new almost-septuple appeared either (section 5).

Section 8 lists the fixes made after the adversarial review of 2026-09-25 (findings F1–F11).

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
  `python3 verifiers/p02_verify.py --stream --size 6 <name>.jsonl` checks a whole file. The line
  is byte for byte the certificate both verifiers accepted before it was written.
* `params` holds everything needed to rebuild the object. For `dkms` and `order3` that is the hub,
  its rank data and the coset coordinates of d. For `gibbs` it is the triple, d, e, f, how f was
  found, and f's regular relations.
* The seed file is append-only. The only exceptions are the truncation of a partial last line
  left by a crash, which the miner never reads, and the explicit `repair` command (section 3).
  The miner reads seed files from stored byte offsets, so it depends on this.
* `generator_version` changes exactly when the seed lines produced for the same parameters change.
  The stored runs were made by three versions of `generators.py` that give identical lines. The
  code that ran each unit is identified through the unit line's `run_id` (below).

Other files of a run `<name>`:

| file | content |
|---|---|
| `<name>.units.jsonl` | one line per work unit (a t, a Kubert u, or a triple): status, rank data, the certified census (gibbs), the base keys used, `new_keys` (the records the unit accounts for), timings (`seconds`/`cpu_seconds` for the computation, `commit_seconds`/`commit_cpu_seconds` for verification and pair scan), and the `run_id` of the invocation that committed it. Negative results are recorded here. The last three fields exist only in lines written after the review fixes |
| `<name>.pairs.jsonl` | almost-septuples found by pairing this run's sextuples with each other and with `known.py`'s. Both verifiers check each one. `as_expected` records whether both REJECT at exactly the pair (6, 7). A line with `as_expected: false` would indicate a bug: it is still written, flagged, and a WARNING is printed. Every measured run left this file empty, so none was written |
| `<name>.state.json` | a cache: generator, parameters, counters, cumulative CPU and wall time. The counters are rebuilt from the files at every start. The file is written at the start and end of every invocation and after every unit |
| `<name>.runs.jsonl` | two lines per invocation, linked by `run_id`. `{"event": "start", ...}` (argv, git commit, SHA-256 of the 7 code files, library versions, host, pid, resume point, orphans and pending pairs found) is fsynced before any work. `{"event": "end", ...}` (CPU, units, records, stop reason) is written at exit. A killed invocation has only its start line. The stored runs predate this scheme: each has one line without `event`, written at its end. These lines have no `type`, so the miner ignores them |
| `<name>.lock` | the run lock (`fcntl.flock`, held for the whole invocation, released when the process dies). It is never deleted. `results/P02/seeds/.gitignore` ignores it |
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
  and sorted by height: 1,861 triples at H = 40. 113 of them contain a pair with ab = −1, so every
  quintuple or sextuple containing them has a zero square (ACCEPT_ZERO_SQUARE, flagged in each
  record's `zero_square`).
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
* **Coset variants** (`--quad-mode`). d runs over the `quad_per_triple` = 4 smallest-height coset
  points of E_T with ĥ ≤ `quad_height` = 30, instead of d±(T).
  * `coset` (the stored run `gibbs_coset`) does not exclude d = d±(T). So T ∪ {d} can be the
    regular quadruple, and the quintuple is then one that the regular mode also builds. The
    report classifies its 101 quintuples: 56 are irregular over T and strict; 36 contain the
    regular quadruple T ∪ {d±(T)}, and all 36 are also in the `gibbs` census; 9 have a zero
    square (from 6 base triples with ab = −1). The quadruple T ∪ {d} is therefore irregular for 65
    of the 101, not "in general" as this README said before.
  * `coset_irregular` (added after the review) skips d ∈ d±(T), and also skips the quintuples
    whose e is in d±(T). That second case exists: for T = {−6, −5/2, −1/2} the next coset point
    gives e = −48 = d₊(T). So none of its quadruples T ∪ {d} or T ∪ {e} is regular, and it
    repeats no quintuple of the regular mode (tested).
  * `both` takes d±(T) and then the other coset points.

  This is the shape of the regular quintuples inside the known sextuples
  (research/P02_STRUCTURE.md §3.1). The test shows that the coset variant rebuilds the Gibbs 1999
  sextuple from its triple {a1, a2, a3}: d = a4, e = a6, and f = a5 comes from the regular closure.

### (c) `order3`: the published DKMS order-3 mechanism on irregular Z/2×Z/6 triples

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

**Novelty: the mechanism is published.** DKMS (Dujella, Kazalicki, Mikić, Szikszai, "There are
infinitely many rational Diophantine sextuples", IMRN 2017, arXiv 1507.00569) works with triples
whose induced curve has torsion Z/2×Z/6 because it has a point of order 3, and extends such a
triple to infinitely many sextuples. `order3` is that mechanism applied to irregular Z/2×Z/6
triples found through Kubert's family. It is not a new mechanism. Individual hubs and sextuples
may still be unlisted, but none has been checked against the literature. The evidence is web-search
snippets from the review and from this fix; arxiv.org and the author's pages returned
EGRESS_BLOCKED, so the paper itself was not read.

## 3. Verification, determinism, resume, septuple rule

* **Gate.** A candidate is dropped if its key is already accounted for, either in the file or
  earlier in the unit. It is rejected if it fails the exact pre-check: 6 distinct nonzero values,
  every product plus 1 a square, 0 accepted. For each remaining candidate, the full seed line is
  built with the verdict the exact check predicts: ACCEPT, or ACCEPT_ZERO_SQUARE if some product
  plus 1 is 0, in which case `zero_square` is true. Those exact line bytes go through **both**
  verifiers as subprocesses: `p02_verify.py --stream --size 6 --quiet -`, and the C+GMP binary
  (built from the repository source into `$TMPDIR/p02_verify_<sha16>`, as `corpus.py` does).
  The line is written only if both return exactly the predicted verdict. Rejections are listed in
  the unit line, with both verdicts and the prediction. The measured runs had 0 rejections and 0
  zero squares. The tests patch the verifier verdicts with every disagreeing combination,
  including A = ACCEPT with B = ACCEPT_ZERO_SQUARE, and check that nothing is written. They also
  check that the verified bytes are the written bytes.
* **Determinism.** Units come in a fixed order, and `setrand(rand_seed)` precedes every
  randomised PARI call (in `TripleMW` and in the Kubert rank step). Seed lines contain no
  timestamps.
  * The test runs dkms and order3 twice and compares the seed files byte for byte, and the unit
    lines apart from timings and `run_id`.
  * `results/P02/seeds/reproduce_prefix.py` re-runs a prefix of every stored run with the current
    code and compares it the same way (section 5).
  * Two runs can differ only through a unit that hit `--unit-timeout` (status `timeout`), or one
    recorded with `--on-error record` (status `error`).
  * By default (`--on-error stop`) a unit that raises is retried once in the same process. If it
    raises again, the run stops without committing it (exit status 1), and the next invocation
    retries it. So a transient failure, such as a PARI memory error, cannot change the files.
* **Resume.** The writes of a unit happen in this order:
  1. seed lines (fsync);
  2. pairs lines and septuple candidates;
  3. the unit line (fsync);
  4. the state (atomic rename).

  On start the store:
  * takes the run lock;
  * truncates any partial last line;
  * rebuilds the seen keys from the seed file;
  * keeps the longest prefix of the unit ledger whose sextuples are all in the seed file, and
    continues at its length (the state's `next_unit` is only a cache);
  * rebuilds the counters (records, rejected, almost-septuples) from the files;
  * checks the parameters against both the state file and a hash in every unit line, and refuses
    a mismatch.

  **Orphans** are records that no kept unit lists in `new_keys`: the unit that wrote them was
  interrupted before its unit line. The redone unit adopts them: it lists them in `new_keys`
  without writing them again. So the ledger of an interrupted run is the same as that of an
  uninterrupted run, apart from timings and `run_id`, and `reproduce_prefix.py`'s prefix check
  holds.

  **The pair scan** is redone at every start for all records. Any pair not yet in the pairs file
  is verified and written. Any septuple candidate is saved again, and the run stops again.

  The tests cover these interruptions. Each ends with the same seed, pairs and state as an
  uninterrupted run, and the same ledger apart from timings and `run_id`:
  * a stop by `max_units`, twice;
  * a partial last seed line;
  * lost unit lines together with a lost state file;
  * SIGKILL of a separate process while an almost-septuple is being verified;
  * SIGKILL between the unit line and the state;
  * a crash inside the candidate saving;
  * lost state files, with and without a partly lost ledger;
  * units that raise.

  The reviewer's random-SIGKILL harness (40 trials, 1 to 4 kills each) now gives identical seeds,
  ledgers, pairs and state in 40/40 trials; before the fixes, 7/40 lost the almost-septuple.
  Five random-SIGKILL trials of the real `order3` generator (u height ≤ 14, 254 units, 2–3 kills
  each) gave the seed file and ledger (apart from timings and `run_id`) of the reference that
  the code before the fixes had written.
* **One invocation per run.** `fcntl.flock` on `<name>.lock` is held for the whole invocation.
  A second invocation on the same `--out`/`--name` is refused with RunLocked, exit status 75.
  Duplicate-key lines left by two concurrent invocations of the earlier, unlocked version are
  ignored on load and counted (`report` shows them as `duplicate_lines`).
  `python3 -m src.p02.generators repair --name NAME` rewrites the seed and pairs files without
  them. That is the only rewrite of a seed file: a miner that has already read the file must
  re-read it from offset 0, and since it deduplicates by key this is harmless.
* **Septuple rule.** Every new sextuple's six 5-subsets are indexed, together with those of
  `known.py`'s 21 sextuples. Two sextuples that share five elements give (Q; x, y):
  * **x·y+1 not a square:** the almost-septuple goes through both verifiers and is written to
    `<name>.pairs.jsonl`, with `as_expected`.
  * **x·y+1 a square (0 included):** both verifiers' full outputs, default and `--strict`, are
    saved to `results/P02/candidates/`, and the run stops.
    * If both verifiers give the same verdict, ACCEPT or ACCEPT_ZERO_SQUARE, the file is
      `SEPTUPLE_CANDIDATE_generators_<hash>.json`, "SEPTUPLE CANDIDATE" is printed, and the exit
      status is 2.
    * Otherwise, which is only possible through a bug, the file is
      `FLAGGED_REJECTED_generators_<hash>.json`, the stop reason and the printed line say
      FLAGGED_REJECTED, and the exit status is 1.
    * The unit that found the 7-set is never committed. Every restart finds the 7-set again,
      saves it again (keeping `first_found_utc`) and stops again, so the run never continues
      silently past a septuple.

  `report` repeats the scan across all seed files and `known.py`. Every septuple candidate it
  finds is verified and saved in the same way, and it then exits 2, or 1 if the verifiers reject
  the 7-set. It also lists any almost-septuple found by the cross-scan that is in no pairs file
  (`almost_septuples_not_in_pairs_files`), for example one across two runs.
* **Exit status:**

  | status | meaning |
  |---|---|
  | 0 | done: units exhausted, budget or max_units |
  | 1 | stopped on an error: a unit that failed twice, a FLAGGED_REJECTED 7-set, or a failed audit |
  | 2 | SEPTUPLE CANDIDATE, and nothing else |
  | 64 | usage error, or parameters that do not match the stored run (before the fixes this was 2) |
  | 75 | the run is locked by another invocation |

## 4. Commands

```
nice -n 5 python3 -u -m src.p02.generators run dkms   --budget-seconds 840 --unit-timeout 120
nice -n 5 python3 -u -m src.p02.generators run order3 --budget-seconds 840 --unit-timeout 120
nice -n 5 python3 -u -m src.p02.generators run gibbs  --budget-seconds 600 --unit-timeout 120
nice -n 5 python3 -u -m src.p02.generators run gibbs --name gibbs_coset --quad-mode coset \
      --budget-seconds 300 --unit-timeout 120
nice -n 5 python3 -u -m src.p02.generators run gibbs --name gibbs_irr --quad-mode coset_irregular \
      --budget-seconds 300 --unit-timeout 120        # the variant without regular quadruples
python3 -m src.p02.generators report --json results/P02/seeds/REPORT.json   # yields, overlaps, cross-scan
python3 -m src.p02.generators audit      # both verifiers on every line of every seed file
python3 -m src.p02.generators repair --name NAME   # only after a concurrent run of the old code
python3 tests/p02/test_generators.py -v
```

Re-running a `run` command resumes where the previous run stopped, and a larger `--budget-seconds`
extends a run. Changing a parameter needs a new `--name`. Every generator parameter is a flag:
`python3 -m src.p02.generators run dkms --help`. Examples: `--t-list 3/2,4`, `--u-list 2/3`,
`--triples "1,3,8;2,4,12"`, `--per-hub`, `--height-max`, `--s-box`, `--include-regular`,
`--quad-mode`, `--height`, `--on-error`.

## 5. Measured yields (2026-09-25, shared 4-CPU VM, load 3–4, two runs at a time, nice 5)

CPU time is process plus children, so verifier time is included. The source is
`results/P02/seeds/REPORT.json`, written by `report`. `cpu_minutes` there is the larger of the
state's cumulative counter and the ledger's own per-unit CPU. For the stored runs that is the
state's figure; the ledger's is 1–6 % lower, because older unit lines do not count the
verification. Each generator stayed within 15 CPU-minutes: dkms 9.85 + 2.29, order3 9.69, gibbs
7.60 + 3.40.

| run | CPU min | units | sextuples (all distinct) | per CPU-min | hubs / base quintuples | overlap with known.py | largest element |
|---|---|---|---|---|---|---|---|
| `dkms` (spec defaults: max effort 3, isogeny search) | 9.85 | 460 t (h(t) ≤ 28) | 201 | 20.4 | 125 hubs | **all 10** family sextuples | 264 digits (median 78) |
| `dkms_fast` (`--max-effort 1 --no-isogeny-search`) | 2.29 | 1,009 t (h(t) ≤ 41) | 304 | 133.0 | 190 hubs | **all 10** | 266 digits (median 78) |
| `order3` | 9.69 | 5,230 u (h(u) ≤ 65) | 1,294 | 133.6 | 647 irregular hubs | 0 | 257 digits (median 43) |
| `gibbs` (regular quintuples, B = 100) | 7.60 | 530 triples (h ≤ 26 of the 40 list) | **0** | 0 | 529 quintuples, all certified | 0 | – |
| `gibbs_coset` (`--quad-mode coset`, B = 100) | 3.40 | 46 triples (h ≤ 12) | **0** | 0 | 101 quintuples, all certified (56 irregular and strict) | 0 | – |

**Across the runs.**
* dkms and dkms_fast share 185 keys. The 16 found only by dkms come from hubs whose rank needed
  effort ≥ 2 or the isogeny search.
* No other pair of runs shares a sextuple key. gibbs and gibbs_coset share 36 base quintuples
  (`gibbs_base_quintuple_overlap` in the report).
* The union has **1,614 distinct sextuples**, 10 of them known.
* The cross-scan covered 1,799 records plus `known.py`: **no almost-septuple and no septuple
  candidate**.
* `audit` (both verifiers on every line): 1,799 lines, all ACCEPT/ACCEPT, no zero squares.
  `AUDIT.json` has the hashes of the files.
* `reproduce_prefix.py` re-ran the first 120 units of dkms, 300 of dkms_fast, 1,500 of order3,
  150 of gibbs and 12 of gibbs_coset with the `generators.py` of these fixes.
  * Every seed file was byte-identical.
  * Every unit line was identical apart from timings and the new `run_id`/commit fields
    (`reproduce_prefix.log`, final `generators.py` SHA-256 in its last lines).
  * So the stored seeds match the current code, although the runs themselves recorded earlier
    SHA-256s of `generators.py` in `*.runs.jsonl`.
  * The reviewer also re-ran all five stored runs in full from unit 0, with the code before
    these fixes. Every seed file was byte-identical there too.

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
  * **The fourth has exactly the shape the gibbs generator is built for.** It is
    {−52052/6273, −46529/23452, −33620/153153, −3704965/55692, −328185/6117692, −476064/697697}
    (u = −31/51). Its regular quintuple {0, 1, 2, 3, 5} contains the regular quadruple
    {0, 1, 3, 5}: a regular quintuple R = T ∪ {d±(T), e} over the base triple
    T = {−52052/6273, −46529/23452, −3704965/55692}, plus a sixth element. The gibbs generator
    run on that triple (`--triples`, B = 5) writes exactly this sextuple: d = d₊(T), and f comes
    from the regular closure (`regular_closure:e+[0, 1, 2, 4]`). The naive height of T is
    3,704,965. So the empty gibbs result in this table reflects the height ordering of the base
    triples, not a lack of sextuples of that shape (section 7).
  * All 505 dkms/dkms_fast records have exactly the family type: R3 {t₁, t₂, t₃} and the three
    R5.
* `gibbs`: 529 regular quintuples T ∪ {d±(T), e}, each with a certified engine census at
  B = 100.
  * The engine used a curve of rank 1 (225 times), 2 (298) or 3 (6). It visited 10,372 coset
    points in all, a median of 20 per quintuple, at a median of 0.73 s per quintuple.
  * 335 of the 530 triples are regular (Euler-type). 58 contain a pair with ab = −1; they gave
    no quintuple.
  * No census found an extension, and the regular closure found none.
  * So, conditional on (A1)–(A3) of the engine, no quintuple T ∪ {d, e} built from a triple of
    height ≤ 26 has a sixth element of canonical height ≤ 100 on the chosen curve. The censuses
    are in `gibbs.units.jsonl`.
* `gibbs_coset` (`--quad-mode coset`): 101 quintuples, with d among the 4 smallest coset points of
  ĥ ≤ 30, and no extension.
  * By the report's classification: **56** are irregular over T and strict; **36** contain the
    regular quadruple T ∪ {d±(T)}; **9** have a zero square, from the 6 base triples with
    ab = −1.
  * The 36 are all in the `gibbs` census already. They took 27 s of the 300 s of engine time.
  * Median time 1.1 s per quintuple, up to 32 s.
  * `--quad-mode coset_irregular` leaves out the 36 kind.

## 6. Tests (`python3 tests/p02/test_generators.py`, 32 tests, about 50 s)

All 32 pass. They cover:
* the helpers, checked with this file's own Fraction/isqrt code: the triple list against a
  brute force, the order-3 identity against the group law, the regular closure, and
  triple_from_points;
* reproduction:
  * dkms gives exactly the 10 known family sextuples for t ∈ {3/2, 4/3, 3, 5/2, 4}, and a
    certified rank 0 for t = 2;
  * gibbs builds Euler's quintuple from {1, 3, 8}, with an empty certified census up to 60;
  * gibbs in the coset variant rebuilds the Gibbs 1999 sextuple from {a1, a2, a3};
  * `coset` takes d = d₊(T) = −48 for {−6, −5/2, −1/2}, a quintuple the regular mode also builds.
    `coset_irregular` takes neither d nor e in d±(T), and shares no quintuple with the regular
    mode. An unknown `--quad-mode` is refused;
  * order3 gives the known T(3/2) sextuple from the regular hub of u = −1/7, and the
    hand-verified irregular hub {−39/2, −448/39, −3/104} of u = 2/3, with its roots and 3R = O
    checked by the test's own group law;
* determinism, and resume after the three older kinds of interruption (for dkms and order3);
* the parameter-mismatch refusal (through the state and through the unit-line hash, exit 64),
  budget 0, and the CLI (run/report/audit);
* the verification gate:
  * bad, duplicate-up-to-sign and repeated-element candidates;
  * verifier verdicts patched to each disagreeing combination (A/B = ACCEPT/REJECT,
    REJECT/ACCEPT, REJECT/REJECT, ACCEPT/ACCEPT_ZERO_SQUARE and back, a zero-square verdict on a
    strict sextuple, MALFORMED): nothing is written, and the rejection is recorded in the unit
    line and the state;
  * the bytes the verifiers see are the bytes written;
  * mutants that ignore verifier B, ignore both verdicts, or accept any equal accepting verdicts
    all fail this test;
* the pair scan: it rebuilds the known seed-1 almost-septuple, verified REJECT at (6, 7). With
  the size-7 verdicts patched, the line is written with `as_expected: false`, a WARNING is
  printed, and the state and `report` count it;
* the stop-and-save path, with a patched candidate directory and captured output:
  * a 7-set the verifiers reject is saved and labelled FLAGGED_REJECTED;
  * with both verdicts patched to ACCEPT it is a SEPTUPLE_CANDIDATE;
  * with A = ACCEPT and B = ACCEPT_ZERO_SQUARE it is FLAGGED_REJECTED again;
* crash safety:
  * SIGKILL of a child process inside the pair scan, then resume: seeds, ledger, pairs and
    state equal an uninterrupted run; the orphan record is adopted; the prefix property holds;
    the killed invocation's start line and the unit lines' `run_id` are present;
  * SIGKILL before the state save: the counters are rebuilt;
  * lost state, and lost state together with a partly lost ledger: the state comes back, the
    CPU is kept, and `report` still lists the run;
  * a simulated septuple (x·y+1 patched to be a square) whose saving crashes. On restart it is
    saved and the run stops again, every time: FLAGGED_REJECTED with exit status 1 under the real
    verifiers, SEPTUPLE CANDIDATE with exit status 2 when they are patched to accept;
  * `report` saves and verifies cross-scan septuple candidates (exit 2 or 1), and lists
    almost-septuples missing from the pairs files;
  * the run lock: RunLocked in process, exit 75 from the CLI. Duplicate lines are ignored, and
    `repair` removes them;
  * unit errors: a transient error is retried with no effect on the files; a persistent one
    stops the run uncommitted and is retried by the next run; `--on-error record` records it;
* the stored seed files: well-formed lines with canonical keys, and both verifiers accept every
  line.

## 7. Open issues

* **gibbs (as specified) yields nothing at this scale.** This is a limit of the triple heights,
  not evidence that the shape yields nothing.
  * Its base quintuples contain the regular quadruple T ∪ {d±(T)}. None of the 21 known
    sextuples has that shape: their regular quintuples sit over irregular quadruples
    (research/P02_STRUCTURE.md §3.1).
  * But the order3 seeds contain a sextuple of exactly this shape (section 5). The gibbs
    generator rebuilds it from its base triple, whose naive height is 3,704,965, far beyond the
    height-ordered list (≤ 40, of which 26 was reached).
  * The small triples are mostly regular (Euler-type), and the engine's lowest-rank curves have
    rank 1–2, so B = 100 covers only about 20 coset points.
  * The coset variant has the known sextuples' shape, and the test shows that it rebuilds Gibbs
    1999. But the known sextuples come from triples of height of order 10²–10³ (Gibbs 1999:
    {11/192, 35/192, 155/27}). At about 1 s per quintuple, an exhaustive height ordering cannot
    get there.
  * A useful gibbs needs a targeted choice of triples, or a much larger B on rank-1 curves (cheap,
    but above the brief's 100). One targeted source: the sub-triples of the regular quadruples,
    and of the hubs, in the order3 and dkms seeds, passed with `--triples`.
* **Element sizes.** dkms and order3 seeds reach 250+ digits. That is ĥ up to 300 on the hub
  curve, because the heights of rank-1 multiples grow like v². `--height-max` and `--per-hub`
  limit this. The miner may want to take seeds in order of size (the smallest order3 seed is
  {−289/252, −108/119, 49/68, 17204/105903, 97812/114359, −455/612}).
* **Uncertified dkms hubs** (rank bounds [1, 1] with no point found, or [0, 2]) produce nothing.
  They cost 83 % of the dkms time. A Heegner point or a larger effort would recover some of them.
* **order3 coverage.**
  * For each curve, only S with |nᵢ| ≤ 2 in the LLL basis is tried. The hubs of one curve are
    the rational points of a genus-2 curve (§1.3 of the structure note), so they are finite,
    and a larger `--s-box` finds more.
  * Kubert parameters u that give isomorphic curves are deduplicated only through the hub keys.
  * The rank step uses ellrank's points saturated only at primes ≤ 100. That affects which hubs
    are found, but not the correctness of any seed: every hub and every sextuple is re-checked
    exactly and by both verifiers.
* **The DKMS mechanism is self-limiting.** In a dkms or order3 seed, the natural next element of
  {T, d, e₊} is e₋, which is already present (the order-3 obstruction, frozen statement §4).
  These seeds reach the miner as quintuples of a new shape. An almost-septuple would still need a
  second, accidental extension.
* **Novelty.** The order3 mechanism is published (DKMS 2017, section 2(c)). No individual hub or
  sextuple has been checked against the literature. A web-enabled check that can read the papers
  is needed before calling any seed new, as the frozen statement §6 requires.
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

## 8. Review fixes (2026-09-25)

The stored seed files are unchanged by these fixes. `reproduce_prefix.py` confirms that the fixed
code reproduces them.

| id | finding | resolution |
|---|---|---|
| F1 | the pair scan and the septuple rule were not crash-safe; a clean septuple stop could be resumed past; `report` saved nothing | the pair scan is redone at every start for every record not yet in the pairs file; septuple candidates are saved again and stop the run again; `report` verifies and saves cross-scan candidates and exits 2 or 1 |
| F2 | runs.jsonl had no line for killed invocations | a start line with full provenance is fsynced before any work, and an end line is written at exit; each unit line has `run_id`; version policy stated in section 1 |
| F3 | a redone unit recorded `written` 0 for records it produced | orphan records are adopted by the redone unit, so the ledger equals an uninterrupted run's |
| F4 | the state counters drifted, and a lost state was never re-created | the counters are rebuilt from the files; the state is written at start and end; the ledger has commit CPU; `report` finds runs by their ledger and uses max(state, ledger) CPU |
| F5 | no run lock | `fcntl.flock` on `<name>.lock`; duplicates are ignored and counted; the `repair` command removes them |
| F6 | the README's coset-variant claim was false | counts corrected (56 / 36 / 9); `--quad-mode coset_irregular` added; `report` classifies quintuples and gives the gibbs quintuple overlap |
| F7 | the verifier gate was untested | patched-verdict tests with every disagreeing combination; mutants are now killed |
| F8 | the gibbs-shaped order3 seed was not mentioned | sections 5 and 7 |
| F9 | FLAGGED_REJECTED was labelled SEPTUPLE CANDIDATE, and an A/B disagreement was accepted | the label, stop reason and exit status are now separate; acceptance requires equal verdicts; usage errors moved from exit 2 to 64 |
| F10 | the docs did not match the code | the verifiers now see the exact written bytes; the resume point is documented; `as_expected` is documented and warned about; error units are retried and not committed by default |
| F11 | order3 is the published DKMS mechanism | section 2(c) |
