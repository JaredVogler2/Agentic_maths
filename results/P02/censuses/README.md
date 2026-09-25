# P02 extension-engine runs: seed censuses and README audit

Stored runs behind the numbers of `src/p02/EXTEND_README.md` (review r2, finding F5). Everything was
produced between 2026-09-24 23:26 and 2026-09-25 00:12 UTC. The source is commit `f404fd0` plus the
uncommitted engine files of this fix pass, identified by SHA-256 (each JSON file records these hashes as
`provenance.engine_source_sha256`):

    c395c228d2813ed2dddb6a9bd47f9102a5c6af491c37e227cd1c8975a324825d  src/p02/extend.py
    e081738a4b32ca9f68f943bc2c697d62c03ed88ab2972a6451be4f2f9c36db14  src/p02/mw.py

Environment (also in each file's `provenance`): Python 3.11.15, PARI 2.15.4, cypari2 2.2.0, gmpy2 2.3.1,
numpy 2.4.6; a VM with 4 shared CPUs (Intel Xeon @ 2.80 GHz). Two jobs ran at a time, niced.

| file | content |
|---|---|
| `run_censuses.sh` | resumable driver for the four census jobs. It skips a job whose JSON exists, appends every attempt to the job's `.log`, and ends by checking each file's verdict and writing `SHA256SUMS` |
| `seed{1,2}_B{1000,4000}.json` | CLI output: `command_line`, the main result with `provenance`, `cross_result`, `cross_check`, `mismatch`, `wall_clock` |
| `seed{1,2}_B{1000,4000}.log` | the command, the CLI's printed report and PARI's messages, with UTC start and end lines |
| `SHA256SUMS` | SHA-256 of the four census JSON files |
| `readme_audit.py`, `.json`, `.log` | recomputation of every other README number (see below). The script is resumable by section |
| `test_extend_mutants.log` | `python3 tests/p02/test_extend.py --mutants`: each review-r2 bug re-introduced in a temporary copy of `src/p02`, and its regression tests must fail |

## Seed censuses

Commands, run from the repository root by `run_censuses.sh`, each prefixed with `nice -n 5`:

```
python3 -m src.p02.extend 243/560 1147/5040 1100/63 7820/567 95/112 --triple 0,1,3 --cross 1,3,4 --height 1000 --saturation 5000 --check-triple all --json results/P02/censuses/seed1_B1000.json
python3 -m src.p02.extend 243/560 1147/5040 1100/63 7820/567 95/112 --triple 0,1,3 --cross 1,3,4 --height 4000 --saturation 5000 --check-triple all --json results/P02/censuses/seed1_B4000.json
python3 -m src.p02.extend 7657/420 480/91 441/260 425/1092 191840/273 --triple 1,2,3 --cross 0,1,2 --height 1000 --saturation 5000 --check-triple all --json results/P02/censuses/seed2_B1000.json
python3 -m src.p02.extend 7657/420 480/91 441/260 425/1092 191840/273 --triple 1,2,3 --cross 0,1,2 --height 4000 --saturation 5000 --check-triple all --json results/P02/censuses/seed2_B4000.json
```

Each job runs the engine on the named triple (ellipsoid ĥ ≤ B), then on the `--cross` triple (same B),
and compares the two (`compare_results`). `--check-triple all` re-tests the three triple conditions
exactly on every visited point. `--saturation 5000` saturates the generators at all primes < 5000.

| job | B | triples | coset points | enumeration s | wall s | extensions (ĥ on triple 1 / triple 2) |
|---|---|---|---|---|---|---|
| `seed1_B1000` | 1000 | (0,1,3) / (1,3,4) | 16 807 / 22 367 | 2 / 1 | 7 | 196/45 (9.94 / 8.42), 38269/6480 (15.63 / 14.70) |
| `seed1_B4000` | 4000 | (0,1,3) / (1,3,4) | 268 678 / 357 850 | 138 / 101 | 242 | 196/45 (9.94 / 8.42), 38269/6480 (15.63 / 14.70) |
| `seed2_B1000` | 1000 | (1,2,3) / (0,1,2) | 23 093 / 18 628 | 3 / 1 | 7 | 13/105 (5.86 / 7.60), 43953/39605 (14.12 / 16.44) |
| `seed2_B4000` | 4000 | (1,2,3) / (0,1,2) | 369 470 / 298 063 | 188 / 83 | 275 | 13/105 (5.86 / 7.60), 43953/39605 (14.12 / 16.44) |

In all eight runs:
* the rank is certified: rank 4 = the `ellrank` upper bound, with 4 points found on E;
* the torsion is Z/2×Z/2;
* the φ-rank is 6 = r + 2, an independent 2-saturation check;
* the enumeration is complete;
* `certified_radius` = B;
* every visited point passed the exact triple re-check;
* the extension set is exactly the known pair.

Both cross-checks agree in every job, `mismatch` is false, and the driver's final verdict is OK for
all four jobs.

**Claim** (`VERIFIED_FINITE_RESULT`, conditional on (A1)–(A3) of `src/p02/EXTEND_README.md`). For
Gibbs 2016 seed 1 and seed 2, the two known sextuple extensions are the only x with S ∪ {x} Diophantine
(0 accepted as a square) whose point has ĥ ≤ 4000 on either named triple curve. The claim depends on
three assumptions:
* (A1) PARI's `ellrank` upper bound 4 is trusted;
* (A2) the index [E(Q) : ⟨G, E_tors⟩] has no prime factor < 5000 (ellsaturation) and is odd (φ-rank).
  Primes ≥ 5000 are not excluded, since no index bound is computed;
* (A3) PARI's canonical heights are accurate at 256 bits.

The septuple question is untouched: no septuple candidate appeared, and this is not a proof that no
other extension exists at larger height.

## README audit

`readme_audit.py` recomputes, section by section:

| section | what it recomputes |
|---|---|
| `gibbs1999_five_subsets_B200` | the Gibbs 1999 sextuple minus each element, radius 200 |
| `fermat_B200` | {1,3,8,120} and {1,3,8}, radius 200 |
| `multi_extension_quadruples_B80` | the two known.py quadruples on two triples each, radius 80 (the F4 counts 416/786 and 172/467) |
| `brute_force_B40` | the brute-force table (5 triples and a quadruple) |
| `bench` | the benchmark table |
| `rank6_B800` | the rank-6 curve at radius 800 (854 922 points) |
| `saturation_timing` | `ellsaturation` at Bsat = 1000, 3000, 5000 and 10⁴ on the rank-6 curve |
| `height_gap` | the naive/canonical height gap on the engine and minimal models (F11) |
| `growth_formula` | the corrected point-count formula (F8) |
| `family_T2_23` | the F1 curve T(2/23): uncertified without the isogeny search; with it, rank 1 is certified, and there are 4 extensions at radius 1000 and 7 at radius 4000 (heights 0, 3 × 910.907, 3 × 3643.626) |
| `ellheegner_T2_23` | `ellheegner` on that curve (11-digit conductor) under a 300 s alarm: it did not finish, which is why the engine does not use it |
| `reviewer_uncertified_cases` | the 3 rank-uncertified runs of the reviewer's random sample: still uncertified with the isogeny search (no coverage claim), while the default triple of each tuple certifies |

Command: `nice -n 5 python3 -u results/P02/censuses/readme_audit.py >> results/P02/censuses/readme_audit.log 2>&1`.
The log shows four passes. The first ran the first nine sections. The second added `family_T2_23`,
then failed in `ellheegner_T2_23`: the alarm surfaced as a Python exception, and the fix was to catch it.
The third ran the Heegner section, and the fourth `reviewer_uncertified_cases`. Sections already
stored are skipped.
