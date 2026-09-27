# P05 mass verification (2026-09-23)

> **Superseded status (banner added 2026-09-26).** The headline status is now `EXPERT_REVIEW_READY`: a
> computer-assisted theorem whose only computational input is the verified finite lemma H351, with a Lean 4 formal
> proof (`lean/P05/`). See `research/P05_STATUS.md` and `research/P05_EXPERT_REVIEW_PACKET.md`. The "candidate
> theorem", "conditional on (H)" and `NOT_READY_FOR_PUBLIC_SOLVED_CLAIM` wording below is historical. Not peer
> reviewed; not a public solved claim.

This is an independent re-check of the P05 artifacts in `results/P05/base/` and of the covers
that `src/p05/construct.py` outputs. It uses only the two stand-alone verifiers
`verifiers/p05_verify.c` and `verifiers/p05_verify.py` (see `verifiers/P05_VERIFIERS.md`) plus the
small scripts in this directory. The verifiers check each certificate against the definition
itself, so the finite results below do not depend on `construct.py` or `families.py` being correct.

**Result: every check passed. There were 0 failures.**

| label | claim |
|---|---|
| `VERIFIED_FINITE_RESULT` | All 622 base certificates are accepted by both verifiers with the family-specific options. Each also satisfies its family predicate (P: every modulus ≥ 3; N3: no modulus divisible by 3; M3: every modulus divisible by 3). |
| `VERIFIED_FINITE_RESULT` | For **every n in [17, 100000]** (99,984 values), `construct.py` outputs a cover of [1, n]. Every modulus is ≥ 3 and every class has ≥ 2 hits. The C verifier accepts all of them in stream mode. The Python verifier in definition mode also accepts every one for n in [17, 1500], and as an extra for n in [17, 5000]. |
| `VERIFIED_FINITE_RESULT` | The same holds for n = 10^6, 10^7 and 5·10^7 (C verifier), and for n = 10^8 as an extra. |
| unchanged: `PROOF_DRAFT` | The statement "for every n ≥ 17" is a **candidate theorem**: `PROOF_DRAFT` conditional on the finite hypothesis (H) of `research/P05_PROOF.md` §5 (351 certificates, a `VERIFIED_FINITE_RESULT`). It depends on the lane lemma, the recursions and the threshold induction. This check covers only finitely many n and is not mathematical review. Novelty: `APPARENTLY_NOVEL_PENDING_EXPERT_AND_BIBLIOGRAPHIC_REVIEW` (prior-art audits: `research/P05_WEB_PRIOR_ART_AUDIT_2026-09-23.md`, `research/P05_PRIOR_ART_WEBSEARCH_2026-09-24.md`; updated 2026-09-25 by `research/PRIOR_ART_AUDIT_2026-09-25.md` to `NO_PRIOR_STATEMENT_FOUND_2026-09-25`, hence `APPARENTLY_NOVEL_PENDING_EXPERT_REVIEW`; see `research/P05_STATUS.md`); publication status `NOT_READY_FOR_PUBLIC_SOLVED_CLAIM`. Not `SOLVED`. |

**Which construction is checked here (added 2026-09-24).** This directory checks the output of
`src/p05/construct.py`, whose default **base-first** rule uses any verified base certificate on disk
(N3 up to 100, M3 98–107 and 109–340) before recursing. That is a valid instance of the recursion of
`research/P05_PROOF.md`, but it is **not** the proof's canonical **fixed rule** (bases exactly (H),
fixed lanes), and its covers differ (for example 281 classes at n = 10^6, against 255 under the
fixed rule; the maxima over 17 ≤ n ≤ 10^5 are 224 and 193). The fixed rule was checked separately:
by the proof writer's `proof_construct.py` (every n ∈ [17, 60000]; `research/P05_PROOF.md` §11.3),
by `tests/p05/cleanroom_construct.py` (every n ∈ [17, 30000], with the C verifier and, in reviewer
R3's run, the Rust verifier), by audit A4 (`research/P05_M3_THEOREM.md` §5) and by audit A5
(`research/P05_AUDIT_HIDDEN_ASSUMPTIONS.md`).

## Environment

* Git commit `f9d2e394135b1c6b745b61d9eb006b6cbcc89de9` on branch `claude/optimistic-euler-em45dv`.
  **The working tree is dirty.** Uncommitted changes: `M src/p05/README.md`, `M src/p05/base_search.py`,
  `?? results/P05/verification/` (this directory) and `?? tests/p05/cleanroom_construct.py`
  (another agent's file). The files these runs use (`src/p05/construct.py`, `src/p05/families.py`
  and both verifiers) have no uncommitted changes.
* Python 3.11.15, gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0, ortools 9.15.6755. ortools is not
  used by any check here.
* Machine: 4 shared CPUs. Every step ran single-threaded, one job at a time.
* sha256 of the inputs:

| file | sha256 |
|---|---|
| `verifiers/p05_verify.c` | `0ea30a3a7de572ba9ca481fe86429b5dfe7fd9bed653f1b0c6df8d881a0db5fa` |
| `verifiers/p05_verify.py` | `73c22ab2a56b47bf9fb6ac25c205179649d359abe388cf071401c0b82b24b2fc` |
| `src/p05/construct.py` | `c386dbfd56c98922adb641cee1f2529c26f8e58e621c0e1886655ac500cb393c` |
| `src/p05/families.py` | `4e9e474c467f3c10395f623ef9df0732e4439aba3d1ccd60ba1c0fe28a31988f` |
| `verification/verify_bases.py` | `9b622254812895b78ad2cdaadc3c40eca58ab020a58d3615a9693b050dc9c547` |
| `verification/index_check.py` | `30953300e60e1a671c0bc96a28e4012b312541ddec259689557094420701838e` |
| `verification/negative_controls.py` | `bef99ef0ee116c42a405b476afa74e6e64fbab3e41a705ee8e1b2a3697cae3a6` |
| `verification/base_manifest.sha256` | `5ec3d957886c575122f355566b72b69a564194905e088e9d0e759ff98b3b7b07` |

## Reproduce

```sh
bash results/P05/verification/run_all.sh /tmp/p05_mass     # about 220 s; exit 0 iff all checks pass
```

`run_all.sh` builds the C verifier with `gcc -O2 -Wall -Wextra -Werror` into the work directory
and runs every step below. It writes `base_results.json` here and puts the large streams
(about 260 MB) in the work directory. The log of the run reported here, started at
2026-09-23T23:34:19Z, is `run_log.txt`. It is the second full run; the first gave identical
verdicts and identical stream hashes. The exact commands inside it are:

```sh
gcc -O2 -Wall -Wextra -Werror -o $W/p05_verify verifiers/p05_verify.c
# 1. base certificates
sha256sum -c --quiet results/P05/verification/base_manifest.sha256
python3 results/P05/verification/verify_bases.py $W/p05_verify results/P05/verification/base_results.json
#    per file, each a separate subprocess on the file as stored:
#    $W/p05_verify               --min-hits 2 --min-modulus M FILE      (M = 3 for P, 2 for N3/M3)
#    python3 verifiers/p05_verify.py        --min-hits 2 --min-modulus M FILE   (definition mode)
#    python3 verifiers/p05_verify.py --fast --min-hits 2 --min-modulus M FILE
#    M3 only, extra: $W/p05_verify --min-hits 2 --min-modulus 3 FILE
#    + family predicate, filename n == "n", directory == "family", "min_hits" == 2 (checked in the script)
# 2. every n in [17, 100000]
python3 -m src.p05.construct --range 17 100000 > $W/sweep_17_100000.jsonl
python3 results/P05/verification/index_check.py $W/sweep_17_100000.jsonl 17 100000
$W/p05_verify --stream --quiet --min-modulus 3 --min-hits 2 $W/sweep_17_100000.jsonl
python3 -m src.p05.construct --range 17 1500 > $W/sweep_17_1500.jsonl   # identical to the first 1484 lines (cmp)
python3 verifiers/p05_verify.py --stream --quiet --min-modulus 3 --min-hits 2 $W/sweep_17_1500.jsonl
# 3. large n
python3 -m src.p05.construct --n N > $W/big_nN.json              # N = 1000000, 10000000, 50000000
$W/p05_verify --min-modulus 3 --min-hits 2 $W/big_nN.json
python3 verifiers/p05_verify.py --fast --min-modulus 3 --min-hits 2 $W/big_nN.json   # extra
```

`index_check.py` is needed because a verifier checks each line only as a cover of *its own* `n`.
The script confirms that the stream has exactly one certificate for each n in [LO, HI], in order,
with no `error` lines. It also reports the minimum modulus and how many covers are M3-shaped.

## Results

| check | scope | passed | failed | wall time |
|---|---|---|---|---|
| manifest `sha256sum -c` | 622 files | 622 | 0 | <1 s |
| 1. C verifier on base certificates (P: `--min-modulus 3`; N3, M3: `--min-modulus 2`; `--min-hits 2`) | P 315, N3 65, M3 242 | 622 | 0 | 39.3 s for all of step 1 (622 × 4 or 5 subprocesses) |
| 1. Python verifier, definition mode, same options | 622 | 622 | 0 | (included above) |
| 1. Python verifier `--fast`, same options | 622 | 622 | 0 | (included above) |
| 1. extra: M3 through C with `--min-modulus 3` | 242 | 242 | 0 | (included above) |
| 1. family predicate + metadata (`n` = filename, `family` = directory, `min_hits` = 2) | 622 | 622 | 0 | (included above) |
| 2. `construct.py --range 17 100000` | n = 17..100000 | 99,984 lines, no `error` lines | 0 | 23.2 s |
| 2. `index_check.py` (one certificate per n, in order) | n = 17..100000 | 99,984 | 0 | 4.2 s |
| 2. **C `--stream --min-modulus 3 --min-hits 2`** | n = 17..100000 | **99,984 ACCEPT** | 0 | 9.1 s |
| 2. **Python definition mode (not `--fast`) `--stream`** | n = 17..1500 | **1,484 ACCEPT** | 0 | 4.6 s |
| 2. C `--stream` on the 17..1500 file | n = 17..1500 | 1,484 | 0 | <1 s (manual run) |
| 3. C, n = 10^6 (281 classes) | 1 | ACCEPT | 0 | 0.003 s (construct 0.10 s) |
| 3. C, n = 10^7 (363 classes) | 1 | ACCEPT | 0 | 0.017 s (construct 0.19 s) |
| 3. C, n = 5·10^7 (428 classes) | 1 | ACCEPT | 0 | 0.079 s (construct 0.56 s) |
| 3. extra: Python `--fast` at 10^6, 10^7 and 5·10^7 | 3 | 3 | 0 | 0.03 s / 0.08 s / 0.35 s |
| extra: Python `--fast --stream` | n = 17..100000 | 99,984 | 0 | 54.4 s |
| extra: Python definition mode `--stream` | n = 17..5000 | 4,984 | 0 | 77.4 s |
| extra (manual, not in `run_all.sh`): n = 10^8 (464 classes), C and Python `--fast` | 1 | ACCEPT (both) | 0 | C 0.16 s, Py 0.76 s, construct 0.84 s |
| extra (manual): manifest hashes vs `cert_sha256` of the latest SAT line in `results/P05/ledger.jsonl` | 622 | 622 match | 0 mismatch, 0 missing | <1 s |

**Covered n-ranges:**
* Base certificates: P at n = 11 and 17–330; N3 at n = 34, 36–39 and 41–100; M3 at n = 98–107 and 109–340.
* Constructed P covers:
  * C verifier: every n in [17, 100000], plus n = 10^6, 10^7, 5·10^7 and (extra) 10^8;
  * Python definition mode: every n in [17, 1500] (required) and every n in [17, 5000] (extra);
  * Python `--fast`: every n in [17, 100000] and the four large n.

**Side statistics:**
* In the sweep over 17..100000:
  * the minimum modulus used is 3;
  * the largest cover has 224 classes, at n = 75655;
  * 99,902 of the covers have every modulus divisible by 3 (M3-shaped). The 82 that do not are
    exactly n = 17–97 and n = 108, the direct P base certificates, as `src/p05/README.md` states.
* The large-n covers are all M3-shaped.
* Of the 65 N3 base certificates, exactly 1 uses modulus 2.

**Stream and certificate hashes** (the output is deterministic, and two runs gave the same hashes):

| output | sha256 |
|---|---|
| `construct --range 17 100000` (99,984 lines, 255,384,004 bytes) | `c4fc6e6430b93bc02b915832837de096f84415f5e134f9264801569c9d04e46b` |
| `construct --range 17 1500` (1,484 lines) | `8d4fa6d199d7e7e661a6bc222a5a6bdfcfced99cd414cf04cc799674b1c095b3` |
| `construct --n 1000000` | `52144554e63c7b337dd9ea92aaeaa4965138bb232a0ae4288729b85570220e30` |
| `construct --n 10000000` | `289969a90a50f6d612dced9c3852446e491056dd097574bd59d50eda71985156` |
| `construct --n 50000000` | `aa2882f79548bc1ab0ae655c6008bd3a54d2ed43aca0b3db9dd68319b990d641` |
| `construct --n 100000000` (extra) | `de60f23c24ced7ca9b1b6c513b1e18fb3746b0bd575294349355df2fca8d2f45` |

## Negative controls (in `run_all.sh`)

`negative_controls.py` makes 6 mutants from the sweep stream:
* the residue of the n = 50000 cover shifted by +1;
* the last class of the n = 99999 cover dropped;
* one modulus of the n = 1000 cover increased by 3;
* one class of the n = 60 cover duplicated;
* a modulus of the n = 77777 cover set equal to another modulus in the same cover;
* the class (1, 2) added to the n = 20 cover.

Brute force confirms that the three mutants with small n are invalid. The C verifier, the Python
verifier in definition mode and the Python verifier with `--fast` each reject all 6 (exit 1,
`accept=0 reject=6`). `index_check.py` fails on a stream with one line removed.

Changing `n` by ±1 is **not** a valid negative control. For example, the n = 1000 cover is also a
valid cover of [1, 999], [1, 1001] and [1, 1002], which brute force confirms. A first attempt that
used "n := n+1" was therefore correctly ACCEPTed and was replaced.

## Files here

| file | contents |
|---|---|
| `base_manifest.sha256` | `sha256sum` of all 622 `results/P05/base/**/*.json` (C-locale sorted, repo-relative paths). Check it with `sha256sum -c`. |
| `base_results.json` | per-file results from step 1: family, n, class count, the min-modulus option used, sha256, ok |
| `verify_bases.py`, `index_check.py`, `negative_controls.py` | helper scripts (stdlib only; none imports `src/p05`) |
| `run_all.sh` | driver for every step above |
| `run_log.txt` | full log of the reported run |

## What this does not show

* It says nothing about any n outside the listed ranges. The claim for all n ≥ 17 is still
  `PROOF_DRAFT`, as in `src/p05/README.md`.
* The CP-SAT INFEASIBLE entries in the ledger (for example no P cover for n = 12–16) were not
  re-checked here. They have since been re-checked elsewhere: no P cover for n = 12–16 is a
  `VERIFIED_FINITE_RESULT`, and the N3 and M3 entries are `TWO_SOLVER_FINITE_RESULT`
  (`research/P05_PROOF.md` §10.2; ledger lines appended on 2026-09-24). None is used in the proof.
* That the two verifiers were written independently is what `verifiers/P05_VERIFIERS.md` states.
  It was not re-audited here. Both verifiers agree on every input above. A third verifier by a
  different author, `verifiers/p05_verify_rs` (Rust; written by another instance of the same LLM),
  later accepted all 622 base files and the `construct.py` output for every n ∈ [17, 30000]
  (reviewer R3, `verifiers/p05_verify_rs/README.md`).
