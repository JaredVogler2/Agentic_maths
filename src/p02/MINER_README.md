# P02 production search: corpus, miner, clique (`corpus.py`, `miner.py`, `clique.py`)

These three modules run the long P02 search for a rational Diophantine septuple. The search walks the
neighbourhood of known and generated sextuples with the certified extension engine (`extend.py` /
`mw.py`, see `EXTEND_README.md`). It stores every object it meets, verified by both repository
verifiers, and survives VM restarts.

| file | role |
|---|---|
| `src/p02/corpus.py` | canonical forms and keys; append-only verified JSONL stores; novelty against `known.py`; septuple-candidate files; run registry; ledger; `--summary`, `--audit` |
| `src/p02/miner.py` | the resumable best-first search over quintuple (Q5) and quadruple (Q4) work units; the engine wrapper with per-curve caches; SQLite state; CLI |
| `src/p02/clique.py` | global compatibility graph on all corpus elements; exact pair tests with a numpy prefilter and an incremental cache; Bron–Kerbosch for every K6 / K7 |
| `tests/p02/test_miner.py` | 30 tests (`python3 tests/p02/test_miner.py`, about 25 s) |

Dependencies: the standard library for `corpus.py`, plus gcc and GMP to build verifier B on first use.
`miner.py` also needs PARI 2.15 through cypari2, and gmpy2. `clique.py` also needs numpy and gmpy2.

## Commands

```
# the production search (single process; resumable; stop it with SIGTERM or let the budget expire)
nice -n 5 python3 -u -m src.p02.miner --search-id main --seeds results/P02/seeds --budget-seconds 36000
nice -n 5 python3 -u -m src.p02.miner --search-id main --resume --seeds results/P02/seeds --budget-seconds 36000
python3 -m src.p02.miner --search-id main --status            # last checkpoint's status.json

# the global clique search (incremental: only new elements are paired with the rest)
nice -n 5 python3 -m src.p02.clique
nice -n 5 python3 -m src.p02.clique --extra more_elements.txt

# the corpus
python3 -m src.p02.corpus --summary       # records per store: novel, zero-square, bad lines
python3 -m src.p02.corpus --audit         # re-verify every stored record with both verifiers

python3 tests/p02/test_miner.py -v
```

After a VM restart, run the same command with `--resume`. Search parameters (radii, levels, triple rule,
engine settings) are stored when the search is created. A resumed search uses the stored values and
says so if the command line differs. Only the run bounds (`--budget-seconds`, `--max-units`,
`--max-total-units`) and the bookkeeping options (checkpoint, stats, seed-poll intervals, `--nice`,
`--mw-cache`) apply per process. Use a new `--search-id` for different search parameters.

Miner options: `--r5 150 --r4 120` (level-0 radii), `--growth 2 --max-level 3` (iterative
deepening), `--triple-rule effort0-first|engine`, `--q4-bias 0`, `--no-q4`, `--no-q5`, `--no-join4`,
`--no-expand-q4`, `--graph-min-x 3`, `--saturation 1000`, `--max-effort 3`, `--rand-seed 1`,
`--no-isogeny`, `--check-triple sample`, `--max-points 2000000`, `--unit-timeout 900`,
`--checkpoint-seconds 60`, `--checkpoint-units 0`, `--stats-seconds 60`, `--seed-poll-seconds 60`,
`--no-known-seeds`, `--nice N`. Exit status: 0 for a normal stop (budget, unit bounds, empty queue,
SIGTERM/SIGINT); **2 for a SEPTUPLE CANDIDATE accepted by both verifiers** (saved, and the run stops
at once); 3 for a usage error (for example, the search exists and `--resume` was not given).

## Canonical form, keys, deduplication

A tuple is a set of reduced `Fraction`s. {aᵢ} is Diophantine iff {−aᵢ} is, so the two are identified:
`canonical(S) = min(sorted(S), sorted(−S))`, compared lexicographically by value. The key is the
canonical tuple written `p/q,p/q,...`. An all-positive set therefore has an all-negative canonical
form. Compound objects use one orientation for all their parts:

* almost-septuple (Q; x, y): the key of the 7-set, which determines Q and {x, y} (the unique failing
  pair). Q, x, y are stored in the orientation of the canonical 7-set, with x < y;
* quintuple / quadruple with an extension set X: `key(base) + "|" + X`, with X in the base's
  canonical orientation. Only sets of even size can equal their negation. For such a base the
  orientation that makes the sorted X smaller is used, and the miner closes X under negation.

Every store deduplicates by key under an exclusive `flock`. Before appending, a writer re-reads the
lines other processes appended, so deduplication also works across processes. The miner also
deduplicates units, sextuples, almost-septuples and flagged 7-sets in its own state: this makes its
counters independent of what other processes stored.

## Files and formats (all under `results/P02/`)

| path | content |
|---|---|
| `corpus/sextuples.jsonl` | type `sextuple`: `key`, `elements`, `signs`, `max_naive_height`, `novel`, `known_as`, `structure` (regular sub-quadruples/quintuples, torsion-6 triples), `provenance`, `verification` |
| `corpus/almost_septuples.jsonl` | type `almost_septuple`: `quintuple`, `x`, `y`, `xy_plus_1`, `novel`, `quintuple_novel`, ... |
| `corpus/quintuples_multi.jsonl` | type `quintuple_multi`: a quintuple with ≥ 3 sextuple extensions, `extensions`, `square_pairs` |
| `corpus/quadruple_graphs.jsonl` | type `quadruple_graph`: `quadruple`, `extensions`, `edges`, `degrees`, `triangles` (stored when \|X\| ≥ 3) |
| `corpus/anomalies.jsonl` | a record that failed verification, with the failing certificates. It should always be empty: every entry is a bug report |
| `candidates/candidates.jsonl`, `candidates/SEPTUPLE_CANDIDATE_<id>.json` (+ `.cert.json`), `candidates/FLAGGED_REJECTED_<id>.json` | every 7-set flagged by the search, with the full output of both verifiers under the default options and under `--strict` |
| `runs.jsonl` | one line per process: run id, git commit, code files modified since the commit, SHA-256 prefixes of the code files, command line, versions, host, and the miner's configuration |
| `ledger.jsonl` | one line per processed miner unit (below) |
| `miner_state/<search_id>/state.sqlite` | the search state (not for git: `miner_state/.gitignore`) |
| `miner_state/<search_id>/status.json`, `stats.jsonl`, `seed_rejects.jsonl`, `lock` | the last checkpoint's status; one stats line per interval; rejected seed lines; an exclusive `flock`, so that only one process runs a search (a second one exits with status 3) |
| `miner_state/curves.jsonl` | one line per TripleMW built: curve key, ainvs, rank bounds, r, certified, torsion, regulator, generator heights, saturation bound, φ-rank, isogeny status, build time |
| `miner_state/rank0_cache.jsonl` | effort-0 `ellrank` data per curve (key, `[lower, upper, #points]`, rand seed, PARI version) |
| `miner_state/logs/` | stdout of miner runs |
| `clique/vertices.txt`, `edges.jsonl`, `state.json` | the incremental pair-test cache |
| `clique/report.json`, `reports.jsonl`, `new_sextuples.jsonl` | the last report, all reports, and each new K6 in seed format |

Every corpus record has `provenance`, with these fields: `source` (`known.py`, `seedfile`,
`miner:Q5`, `miner:Q4`, `miner:join5`, `miner:join4`, `clique`); `run_id` (a line of `runs.jsonl`);
`git_commit`; `command`; `search_id`; `unit_index` and `level` (a line of the ledger); `parent`
(`{"type": "quintuple"|"quadruple", "key": ...}`); and for engine-derived objects `engine`, the unit's
coverage metadata (triple, rank, rank bounds, rank certified, certified, radius, certified radius,
points, saturation bound). Seed-file objects carry `seed_file`, `seed_offset` and the seed's own
`seed_provenance`.

**Seed files** (`--seeds FILE|DIR|GLOB ...`) have one JSON object per line:
`{"type": "sextuple", "elements": ["p/q", ...], "provenance": {...}}`. The types `almost_septuple`
(`quintuple`, `x`, `y`), `quintuple` and `quadruple` (`elements`) are also accepted. A directory
means its `*.jsonl` files, except the generators' `*.units.jsonl` logs. The files are re-read every
`--seed-poll-seconds`. Only complete lines are read, from the byte offset stored in the state, so
files being appended by another process are safe. A line without `type` is ignored. A line that
fails the exact check is logged to `seed_rejects.jsonl`. The corpus stores are themselves valid seed
files.

**Ledger line** (`ledger.jsonl`, one per processed unit): `uid` = `<search_id>:<unit_index>`,
`search_id`, `run_id`, `unit_index`, `type` (`Q5`/`Q4`), `key`, `level`, `priority`, `seq`, `depth`,
`parent` (the sextuple that enqueued the unit, or the quadruple for an `expand_q4` unit), `outcome` (`ok`, `error: ...`, `timeout: ...`), `requeued_at_level`, `seconds`,
`utc`. When the engine ran, it also records `triple` (values), `triple_indices`, `curve` (canonical
triple), `rank`, `rank_bounds`, `rank_certified`, `complete`, `certified`, `radius`,
`radius_certified`, `points`, `mw_seconds`, `enum_seconds`, `torsion`, `triple_rule`, `choice_pass`,
`candidates_tried` (`[indices, pass, certified, [lower, upper, r]]` per triple built). It then gives
the unit's results: `n_ext` (\|X\|), `n_engine`, `extensions` (`[x, ĥ, zero_square]`, in the unit's
canonical orientation), `known_outside_region` (elements of X known from sextuples but not in the
engine's region), `new_sextuples`, `new_almost`, `flagged`, and for Q4 `edges` and `triangles`.

## Verification

Every stored object is checked by **both** verifiers: A (`verifiers/p02_verify.py`) in-process on the
exact certificate bytes when the object is added, and B (`verifiers/p02_verify.c`) in one
`--stream --size any --quiet` batch per checkpoint. The verdicts, including both summaries for
single-certificate objects, are stored in `verification`. The certificates and expected verdicts are:

| object | certificates | expected (both verifiers) |
|---|---|---|
| sextuple | the 6-set | ACCEPT or ACCEPT_ZERO_SQUARE (flagged) |
| almost-septuple | Q + [x, y] | REJECT, reason NOT_SQUARE, at exactly the pair (6, 7) |
| quintuple_multi | Q; Q + [x] for each x; [x, y] for each pair | accept, accept, accept iff x·y+1 is a square, else REJECT at (1, 2) |
| quadruple_graph | Q4; Q4 + [x]; [x, y] | the same, so the edge set is verified in both directions |

An object is stored only if every certificate gets its expected verdict from both verifiers; otherwise
it goes to `anomalies.jsonl`. `python3 -m src.p02.corpus --audit` repeats the check on every stored
record. A 7-set flagged by the search is verified at once, under the default options and under
`--strict`, with both verifiers' full output saved. If both accept it, the files are called
`SEPTUPLE_CANDIDATE_*` and the miner stops with status 2. If not, the files are called
`FLAGGED_REJECTED_*` (this can happen only with a broken or mocked extension oracle), and the miner
counts them and continues. `novel` means only "not among the objects of `src/p02/known.py`": a
web-enabled prior-art check is still required (frozen statement §6).

## The search (`miner.py`)

**Work units.**
* **Q5** (a quintuple Q). X = the engine's extensions of Q (ellipsoid radius R5·growth^level on the
  chosen triple) ∪ the extensions of Q already known to the search. Each x gives the sextuple Q + x.
  Each pair x, y gives a SEPTUPLE CANDIDATE if x·y+1 is a square, and otherwise the almost-septuple
  (Q; x, y). \|X\| ≥ 3 gives a `quintuple_multi` record.
* **Q4** (a quadruple Q4). X = its quintuple extensions (radius R4·growth^level) ∪ the known ones,
  with the compatibility graph on X. Each edge gives a sextuple, each triangle a SEPTUPLE CANDIDATE,
  and each vertex with two non-adjacent neighbours y, z the almost-septuple (Q4 + x; y, z). With
  `expand_q4` (on by default), each quintuple Q4 + x becomes a Q5 unit. The extension can have a
  smaller height on the quintuple's curve than on the quadruple's, so this adds coverage.
* Every sextuple new to the search enqueues its 6 quintuples and 15 quadruples, deduplicated by key.
  Seeds are the 21 known sextuples, the classical quadruples and Euler's quintuple (`known.py`), and
  the seed files.

**Order.** (level, priority, insertion order). The priority is the unit's max naive height
log max(\|num\|, den), plus `q4_bias` for Q4 units, so the search stays near low heights.

**Iterative deepening.** A unit finished at level L < `max_level` is re-queued at level L+1 with its
radius multiplied by `growth`. All level-L work comes before level-(L+1) work, and new units always
get the cheap level 0 first. The defaults give radii 150, 300, 600, 1200 (Q5) and 120, 240, 480, 960
(Q4). The enumeration cost grows like growth^(r/2) per level on a rank-r curve, and `max_points`
(2·10⁶) caps a single unit (the unit is then uncertified).

**Joins.** The state keeps the known extensions of every quintuple (`ext5`) and quadruple (`ext4`) met
so far. When a sextuple registers, each of its six elements is added over the complementary
quintuple. A pair with an earlier extension is a candidate or an almost-septuple (`miner:join5`): this
is the global form of `known.py`'s `sextuple_pairs`. Each pair of its elements is added over the
complementary quadruple. A new element compatible with an earlier one gives a new sextuple
(`miner:join4`), which is registered in turn. Joins use exact tests only.

**Engine and triple choice.** For the tuple of a unit, the effort-0 `ellrank` data (lower bound, upper
bound R, number of points found, after `setrand(rand_seed)`) of every triple ranks the triples:
* `effort0-first` (default): by ("effort 0 found R points" first, R, indices);
* `engine`: by (R, "found R points" first, indices), exactly `extend.CHOICE_RULE` (a test checks that
  it reproduces `choose_triple_mw`).

In both rules the first candidate whose TripleMW certifies the rank is used. The default avoids
curves where effort 0 already fails: certifying one of those costs `ellrank` up to effort 3 plus the
isogeny-class search, up to about 50 s per curve (one early Q4 unit spent 99 s there). Heights on
different curves are not comparable, so either rule is a work heuristic, and every unit records its
triple and rule.

The effort-0 data and the TripleMW objects are cached per curve (LRU, `--mw-cache 1500`). {a,b,c}
and {−a,−b,−c} have the same curve, so the key is the canonical triple, and a unit whose triple has
the other orientation runs on the negated tuple. The effort-0 data persist in
`miner_state/rank0_cache.jsonl`, since they are deterministic functions of the curve. TripleMW is
built with `extra_x = ()`, so it does not depend on the unit that built it. Only if no triple
certifies that way are the tuple's other elements tried as extra coset points (pass 1), and if
none certifies, the first candidate runs uncertified.

**Determinism.** Every decision depends only on the state and on the engine's outcomes, which are
deterministic (fixed `setrand`, history-free caches). Timing never enters a decision, except the
unit timeout: a unit that times out is recorded as `timeout`, and that depends on the machine. A
resumed search therefore repeats an uninterrupted one exactly. The tests compare units, sextuples,
indexes, counters, ledger lines and corpus keys after a crash at an arbitrary point, and after a
SIGTERM.

**Checkpoints and restarts.** The state is one SQLite database (WAL, `synchronous=FULL`) holding
units, sextuples seen, the `ext5`/`ext4` indexes, almost-septuples, flagged 7-sets, counters,
seed-file offsets and an outbox of ledger lines. All changes since the last checkpoint sit in one
open transaction. A checkpoint runs every 60 s, on SIGTERM/SIGINT, at the end of a run, and every
`--checkpoint-units` units if set. It flushes the corpus (verifier B on the buffered records), then
COMMITs, then moves the outbox to `ledger.jsonl`. That last step skips uids already present after the
recorded ledger offset, so a crash between COMMIT and append never duplicates a line. A crash (VM
restart) loses only the units since the last commit, and `--resume` redoes them identically. Records
they had already written are deduplicated by key. The budget also interrupts a running unit, which
then stays queued. SIGTERM is handled between units. `P02_MINER_CRASH_AFTER_UNITS=k` makes a
process die without a checkpoint after k units (a test hook).

**Stats line** (every 60 s, also in `stats.jsonl`): units/h per type over the interval, units done,
queue, sextuples (new to the search / novel w.r.t. `known.py` / in the interval), almost-septuples
(same), flagged 7-sets, certified units per type, the \|X\| histogram per type, the cache hit rates
(effort-0 data and TripleMW) and the mean seconds per unit.

## How to read the coverage metadata

For a unit with `certified: true` and `radius_certified: R` on curve E_T (T = `triple`):
* **Claim**: every x such that base ∪ {x} is Diophantine (0 accepted as a square) and whose point T_x
  on E_T has canonical height ĥ(T_x) ≤ R is in the engine's X. The claim holds under
  (A1) the rank is certified (PARI's 2-descent upper bound is trusted), (A2) saturation is proven
  only at primes < `saturation_bound` (1000 by default) and at 2 by the φ-rank, and (A3) PARI's
  heights are accurate at 256 bits. See `EXTEND_README.md`.
* It is a statement about **one curve**. Heights on different triples, of different units, or on the
  curve of a quintuple versus that of its sub-quadruple are not comparable, and there is no conversion
  to the naive height of x.
* A Q5 unit certified at radius R says: there is no septuple Q ∪ {x, y} with both T_x and T_y of
  height ≤ R on E_T, beyond the pairs listed. Pairs with an x from `known_outside_region` are also
  checked, but x lies outside the claim. A Q4 unit says the same for the triangles on its curve.
  **Negative results are VERIFIED_FINITE_RESULTs, conditional on (A1)–(A3), and never proofs of
  non-existence.**
* `certified: false` (rank not certified, `max_points` reached, or a timeout) means **no coverage
  claim**. The listed extensions are exact, but others may exist at any height. The ledger records
  `rank_bounds`, `r` and `complete`.
* Deeper levels of the same unit reuse the same curve (the choice is deterministic), so their
  claims nest: level L covers ĥ ≤ R·growth^L on the same E_T.
* Joins and the clique search make no coverage claims. They report exact objects.

## The clique search (`clique.py`)

The vertices are all distinct nonzero elements of the corpus stores and candidate records, plus
`--extra` files (JSONL objects, or whitespace/comma-separated rationals). Records have different
orientations, so the graph is built on W = U ∪ −U, with U the set of absolute values. Negation is an
automorphism, so for uᵢ, uⱼ ∈ U only two tests are needed: uᵢuⱼ + 1 and 1 − uᵢuⱼ (the latter also for
i = j). For u = p/q, uᵢ·s·uⱼ + 1 is a square iff T = (s pᵢpⱼ + qᵢqⱼ) qᵢqⱼ is a perfect square. A
numpy prefilter drops pairs whose T is a non-residue modulo one of 40 primes near 1000 (sound: a
square is a residue mod every prime), and the survivors get the exact `gmpy2.is_square` test. The
cache (`clique/`) stores the vertex order, the edges found and the number of vertices tested, so a
later run tests only new vertices against the others.

Cliques: Bron–Kerbosch with pivoting in degeneracy order (Eppstein–Löffler–Strash), on local
Python-int bitsets, lists every maximal clique of size ≥ 6. The K6 and K7 are all their 6- and
7-subsets, deduplicated with their mirrors by canonical key. A K6 not in the corpus is a **new
sextuple**: it is stored (source `clique`, verified by both verifiers) and appended to
`clique/new_sextuples.jsonl` in seed format, so the miner can take it via `--seeds`. A K7 is a
**SEPTUPLE CANDIDATE**, saved with both verifiers' output; the exit status is then 2. On the 21 known
sextuples the search finds exactly those 21 K6s (42 signed cliques) and no K7. A direct k-clique
listing gives the same (tested).

## Measured rates (smoke run of 2026-09-25, VM with 4 shared CPUs, load 3.5–4.5 from other agents)

Command: `nice -n 5 python3 -u -m src.p02.miner --search-id main --seeds results/P02/seeds --budget-seconds 570`
(log: `results/P02/miner_state/logs/main_smoke_*.log`). The search stayed as it was, and can be resumed.
A Singular job and two generator processes were running at the same time.

| quantity | value |
|---|---|
| units | 2,200 in 570 s (664 Q5, 1,536 Q4), all at level 0, **all certified**, no errors or timeouts |
| throughput | 3.9 units/s = **13.9k units/h** (in the mix: Q5 ≈ 4.2k/h, Q4 ≈ 9.7k/h) |
| time per unit | mean Q5 0.40 s, Q4 0.19 s; median 0.24 s, p90 0.58 s, p99 1.2 s, max 2.0 s |
| where the time goes | 48% effort-0 `ellrank` for the triple ranking (2,992 curves, 0.09 s each); 50% TripleMW builds (1,076 curves, 0.26 s each); 1.2% coset enumeration (283k points) |
| caches | effort-0 data 77% hits (9,792 of 12,784); TripleMW 51% hits (1,124 of 2,200) |
| checkpoints | 11, 1.35 s in total (corpus flush with verifier B, COMMIT, ledger) |
| start-up | 21 known and 953 seed sextuples, 20,427 units queued, in about 8 s |
| seeds | 1,489 lines polled from `results/P02/seeds/{dkms,order3}.jsonl` while the generators were writing them; 1,479 new sextuples |
| \|X\| histogram | Q5 {0: 108, 1: 551, 2: 5}; Q4 {1: 1, 2: 373, 3: 828, 4: 314, 5: 17, 6: 3} |
| found by the search itself | **1 new sextuple** (`miner:Q4`, unit 1874, level 0; not in `known.py`; 4 regular quadruples and 1 regular quintuple); no new almost-septuple; no flagged 7-set |
| sizes | state DB 35 MB (1,501 sextuples, 35k unit rows); ledger 2.3 MB (about 1 KB per unit); corpus 5.6 MB |
| corpus audit | 11,094 certificates re-verified by both verifiers in 1.9 s, 0 failures, 0 anomalies |
| clique search | 8,196 vertices (16,392 signed), 27,757 edges (18 zero-square), pair tests 8.4 s, cliques 0.8 s; the K6 are exactly the 1,501 corpus sextuples; 0 new K6, 0 K7 |

The unit cost is Mordell–Weil data, not enumeration. At level 0 the ellipsoids hold only about 100
points. So the queue (33k units after the run, mostly from the generators' seeds) takes about 2.5
hours at level 0. Each deeper level costs more per unit, by up to growth^(r/2) in enumeration, and
the curves are already cached.

## Tests (`tests/p02/test_miner.py`, 30 tests)

Canonical forms and sign equivalence; dedupe within and across Corpus instances; the verification
record and `--audit`; anomalies; novelty; candidate files with both verifiers' output. Units with the
real engine: the DKP quadruple reproduces its 5 extensions, its 3 compatible pairs (the known
sextuples) and the 2 almost-septuples, certified at radius 120. A Q5 unit on each Gibbs 2016 seed
reproduces its almost-septuple. The engine is orientation-invariant, its caches are hit, and the
`engine` rule equals `choose_triple_mw`. A unit over its timeout is recorded as `timeout`; the budget
interrupts a running unit and leaves it queued; PARI stays usable after both. Mock oracles plant septuple-like graphs: a Q4 triangle, and
a Q5 compatible pair, are flagged (and rejected by the verifiers), and an accepted candidate stops
the run with status 2. Iterative deepening gives the right order and radii. Resume equivalence: a
crash without a checkpoint, and a SIGTERM, each followed by `--resume`, end in exactly the state of
an uninterrupted run, and a replayed outbox gives no duplicate ledger line. Clique search: the known
K6s exactly; Bron–Kerbosch against a direct listing; prefilter soundness against exact tests on all
pairs; the incremental cache; a planted K7/K8. CLI usage errors and seed-file polling (a torn last
line is read once complete; bad lines are rejected).

## Open issues

* The state DB grows by about 20 KB per sextuple with long keys. It is disk-local (`.gitignore`) and
  survives VM restarts. If it is lost, start a new search seeded from the corpus
  (`--seeds results/P02/corpus/sextuples.jsonl`): the ledger shows which units were already done, but
  they will be redone.
* The ledger and the `quadruple_graph` store grow by about 1 KB per unit. Decide what to commit.
* `effort0-first` differs from `extend.CHOICE_RULE`. Use `--triple-rule engine` to follow the engine's
  rule exactly, at the cost of the slow certification attempts.
* The coverage radius is fixed per level. Enumeration grows like growth^(r/2), so rank-6/7 quadruple
  curves at level 3 can hit `max_points` (the unit is then uncertified). The mod-p sieve of
  `EXTEND_README.md` would remove that bottleneck.
* The clique pair tests are O(n²) in the number of distinct elements, and each run caches its work.
  The numpy row loop handles about 10⁴ new vertices in a few minutes; a blocked 2-D version would be
  needed near 10⁶.
* The miner's joins and the clique search overlap by design. The joins are immediate and local; the
  clique search is global and periodic.
