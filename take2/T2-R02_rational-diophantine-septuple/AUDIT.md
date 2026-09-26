# T2-R02 audit — rational Diophantine septuple (repository P02)

take2 ID: **T2-R02** (= repository P02). Audit date: 2026-09-26. Auditor: take2 audit agent (Prompt2 §21).
Status at audit time: P02 searches **stopped at the user's request on 2026-09-26**; this audit does not restart them.

> Work in progress — sections are filled incrementally.

## 1. Frozen problem statement

Source: `research/P02_FROZEN_STATEMENT.md` §1 (frozen 2026-09-24, revised the same day) and
`prompts/P02_RATIONAL_DIOPHANTINE_SEPTUPLE.md`. Restated here without change:

> Find a_1, ..., a_7 in Q \ {0}, pairwise distinct **by value** (after reduction to lowest terms), such that
> a_i·a_j + 1 is the square of a rational number for all 21 pairs i < j.

Frozen conventions (repository P02): zero forbidden; any signs allowed (the stronger all-positive variant is checked
by `--positive`); a_i·a_j + 1 = 0 is accepted as 0 = 0^2 but flagged `ZERO_SQUARE`; exact square test on the
reduced fraction (numerator >= 0 and numerator, denominator both perfect squares); {a_i} and {-a_i} are identified.
A 20/21 object ("almost-septuple") is **not** a solution. A claim needs both verifiers (Python Fraction and C+GMP),
all 21 roots, SHA-256, commit, command lines, and a web prior-art check.

Audit note: the frozen statement marks the sign convention and the ZERO_SQUARE convention as **UNCONFIRMED**
against the FrontierMath page (not readable from the first-cycle VM). Dujella's definition of a rational
Diophantine m-tuple ("a set of m nonzero rationals such that the product of any two of them increased by 1 is a
perfect square") imposes no positivity; this audit re-checks the wording in §6.

Headline status: **OPEN** (no rational Diophantine septuple is known; see §6). The user **stopped** all P02 work on
2026-09-26 (about 02:23 UTC, `research/P02_STATUS.md`); this audit does not restart any search.

## 2. What exists (file map)

All paths are relative to the repository root; nothing outside `take2/` was modified by this audit. The first-cycle
work was done 2026-09-24 to 2026-09-26 on branch `claude/optimistic-babbage-asvdof` (which also owns T2-R06).

**Human-written research notes** (read for this audit)

| file | lines | contents |
|---|---|---|
| `prompts/P02_RATIONAL_DIOPHANTINE_SEPTUPLE.md` | 40 | mission, attack portfolio A-F, anti-shortcuts |
| `research/P02_DIOPHANTINE_SEPTUPLE/README.md` | 31 | offline dossier of 2026-09-23 (Dujella open list of 2026-03-28) |
| `research/P02_FROZEN_STATEMENT.md` | 289 | frozen statement, conventions, 21-item known-results table, novelty rules |
| `research/P02_STATUS.md` | 106 | claim, plan, final state; stop at the user's request 2026-09-26 about 02:23 UTC |
| `research/P02_STRUCTURE.md` | 1240 | regular substructure of all 28 known objects; type-A/B mechanisms; pattern census; generated Appendix A |
| `research/P02_FAMILIES.md` | 736 | SG3 parametric families: P4 surface, seed-1 genus bound, apex-root coordinates, DKP surfaces, relation classes |
| `research/P02_FAMILIES_REFEREE.md` | 346 | independent referee of STRUCTURE + FAMILIES: 57 claims, 46 confirmed, 10 corrected, 1 refuted (F31) |
| `research/P02_ORDER4.md` | 890 | order-4 R-cycles on Z/2xZ/8 triples: 19/21 sets, X_T, G_T, Theorem 5.3 / 9.2 (19 of 39 triples) |
| `research/P02_ORDER4_PRIOR_ART_2026-09-25.md` | 640 | web prior-art audit (fetched primary sources) of the order-4 material and openness |
| `research/P02_HUB_SEARCH.md` | 910 | hub search: 1,269 certified hubs, 76M coset points, 0 K4, exactly the 5 known K4-e |
| `research/P02_YIELD_GATE.md` | 414 | SG1 mining gate: 6,672 miner units, 574 new DKMS/order-3 sextuples, 0 almost-septuples, 0 K7 |

**Code** (`src/p02/`, about 22,600 lines of Python + 419 lines of C): verifiers-independent core `regular.py`
(regular extensions d±, e±), `known.py` (21 sextuples, 5 almost-septuples, 2 multi-extension quadruples),
`structure.py`, `families.py`, `order4.py`; PARI-based engine `mw.py` + `extend.py` (Mordell-Weil coset enumeration
with coverage metadata), `miner.py`, `corpus.py`, `clique.py`, `generators.py`, `hub.py` + `hubsieve.c`,
`public_known.py` (import of Dujella's ratio.html and Rathbun's Zenodo tables). Seven READMEs
(`EXTEND_`, `GENERATORS_`, `HUB_`, `MINER_`, `ORDER4_README.md`). Early triage files (`derive_regular.py`, `ec.py`,
`extsearch.py`, `flipbfs.py`, `gensext.py`, `regquint_ext.py`, `verify_frac.py`, `verify_int.py`, `seeds.json`) were
committed by another session's stop hook and are reference material only. **Everything that touches elliptic
curves imports `cypari2` (not installable in the take2 environment)**; `regular.py`, `known.py --list` and the
verifiers do not.

**Verifiers**: `verifiers/p02_verify.py` (Python `Fraction` + `isqrt`, 502 lines) and `verifiers/p02_verify.c`
(C + GMP, 1058 lines), documented in `verifiers/P02_VERIFIERS.md`; tests `tests/p02/test_verifiers.py` (1982
lines). **Tests**: 11 files in `tests/p02/` (about 12,900 lines).

**Results** (`results/P02/`, 155 MB, 5,460 files; generated data, sampled only)

| folder | files | what it holds |
|---|---|---|
| `censuses/` | 15 | height-certified extension censuses of Gibbs seeds 1 and 2 (B = 1000, 4000) + README audit; `SHA256SUMS` |
| `seeds/` | 36 | generator seed sextuples (`dkms`, `dkms_fast`, `order3`, `gibbs*`), `AUDIT.json`, `REPORT.json`, `SHA256SUMS` |
| `corpus/` | 3 | `sextuples.jsonl` (2,224 verified sextuples), `almost_septuples.jsonl`, `quadruple_graphs.jsonl` |
| `clique/` | 9 | compatibility graph (15,679 vertices, 109,114 signed edges), 0 K7 |
| `miner_state/`, `ledger.jsonl` (9,690 lines: 6,063 Q4 + 3,627 Q5 units), `runs.jsonl` | | resumable miner state and unit ledger |
| `yield_gate/` | 513 | SG1 run logs and outputs |
| `hub/` | 4,686 | hub-search runs (campaigns 1 and `s2`), coverage, certificates; `pub_*` runs **partial** (stopped) |
| `order4/`, `order4_theory/` | 67 + 39 | 39 order-4 triples, 13,522 diagonals, rank screens of X_T and G_T |
| `families/` | 17 | P4 census, DKP searches, seed-1 curve points, verifier outputs for 5/6/7-sets |
| `public/` | 58 | import of public almost-septuples/sextuples (ratio.html, Rathbun Zenodo); **unreviewed** (adversarial check never ran) |
| `code_archive/` | 2 | archived code snapshots |

There is **no `results/P02/REPORT.md`** (the final report was never written) and no `results/P02/candidates/`
(no candidate was ever produced).

## 3. Strongest results with labels

_(pending)_

## 4. Reproducibility check

Environment of this audit: 1 core used, Python 3.11, gmpy2 2.3.1, sympy, PARI/GP `gp` 2.15.4 command line, **no
cypari2** (so nothing that computes on elliptic curves through the P02 engine can run). Repository HEAD
`2f06a675f547d3de118dc714b6000859461f7477`. Verifier sources: `verifiers/p02_verify.py` SHA-256 `4d0c6c5e...`,
`verifiers/p02_verify.c` SHA-256 `ce279b79...` (last changed in commit `2196cc3`, 2026-09-24). The system has
`libgmp.so.10` but no `gmp.h`; the C verifier was built with the header of the Ubuntu package
`libgmp-dev 2:6.3.0+dfsg-2ubuntu6.1` **extracted into the scratchpad** (not installed) and linked against the
system `/usr/lib/x86_64-linux-gnu/libgmp.so.10`:
`gcc -O2 -std=c99 -Wall -Wextra -I<extracted include> -o p02_verify_c2 verifiers/p02_verify.c libgmp.so.10`
(no warnings). Scratch scripts and outputs: session scratchpad, folder `t2r02/` (not part of the repository).

**4.1 Both repository verifiers on the stored certificates** (run 2026-09-26 about 12:30 UTC, `run_verifiers.py`,
`--stream --quiet`; A = Python, B = C+GMP; every line re-serialised as `{"elements": [...]}`):

| store | n | size flag | A | B | as claimed? |
|---|---|---|---|---|---|
| `hub/s2/verify_all/certs_almost_septuple.jsonl` | 5 | 7 | 5 REJECT, all NOT_SQUARE at exactly (6,7) | same | yes |
| `corpus/almost_septuples.jsonl` | 37 | 7 | 37 REJECT at exactly (6,7) | same | yes (see §5 on the count) |
| `families/certs_7.jsonl` | 4 | 7 | 4 REJECT at (6,7) | same | yes |
| `order4_theory/cycles_certs.jsonl` (4-cycle 7-sets) | 20 | 7 | 20 REJECT at exactly (4,6),(5,7) = the two diagonals | same | yes: 19/21 |
| `order4_theory/triples_certs.jsonl` + `_build.jsonl` | 25 + 7 | 3, `--strict` | 32 ACCEPT | same | yes |
| `hub/s2/verify_all/certs_sextuple.jsonl` | 334 | 6 | 334 ACCEPT | same | yes |
| `families/certs_6.jsonl`, `certs_5.jsonl` | 60, 133 | 6, 5 | all ACCEPT | same | yes |
| `corpus/sextuples.jsonl` | 2,499 | 6 | 2,499 ACCEPT | same | yes (count is 2,499, not 2,224: §5) |
| `public/sextuples_ratio.jsonl`, `sextuples_rathbun.jsonl` | 54, 2,001 | 6 | all ACCEPT | same | yes |
| `seeds/dkms.jsonl`, `dkms_fast.jsonl`, `order3.jsonl` | 201, 526, 1,646 | 6 | all ACCEPT | same | yes |

No ACCEPT_ZERO_SQUARE and no MALFORMED anywhere. **No 7-set anywhere in the stores is accepted.**

**4.2 Third, independent implementation** (`indep_check.py`, gmpy2 `mpq`, written by this audit's earlier attempt
without reading the verifiers' code; run now, 1.6 s). It re-counted the square pairs of every record of 11 stores
(all as claimed: 2,499 corpus sextuples with 0 non-squares, 37/37 corpus almost-septuples missing exactly the pair
(x, y), 20 order-4 cycle sets missing exactly two pairs, ...) and, with its own group law on
Y^2 = (X+bc)(X+ac)(X+ab), re-checked all **39 order-4 triples** of `results/P02/order4/triples.jsonl`: R has order
exactly 4 on all 39; the Dujella-Mikic factor (1+BC)^2 = BC(A-B)(A-C) and the harmonic form
1/(1+AB)+1/(1+AC) = 1/(1+BC) hold for all 39 (for some ordering); 4 are regular, S is torsion on exactly those 4,
and the repository's `regular` flags match. On T0 = {-64/255, 119/120, 225/136} the 4-cycles through P = mS
(m = 3, 5, 7, -3) are 7 distinct nonzero values with exactly the two diagonals failing (19/21). The first three
Gamma-family members (X1, X2) = (15, 8), (2415, -1768), (8109409, 10130640) give triples with R of order 4, S of
infinite order (not torsion up to order 24) and non-regular, as `P02_ORDER4.md` §2.6 states.

**4.3 Unit tests** (run by this audit's earlier attempt, 2026-09-26 about 03:04-03:06 UTC; logs in the scratchpad;
not re-run because nothing changed since and the logs are complete):

| test file | ran | result |
|---|---|---|
| `test_verifiers.py` | 34 | OK (needs the extracted GMP header; without it: 1 error, compile failure) |
| `test_known.py` | 43 | OK, 8 skipped (PARI) |
| `test_structure.py` | 52 | OK, 7 skipped (26 s) |
| `test_families.py` | 37 | OK, 10 skipped |
| `test_public_known.py` | 33 | OK, 5 skipped |
| `test_miner.py` | 49 | **1 FAILURE** (`TestCorpus.test_novelty_flag`), 34 skipped. Cause confirmed now (`novelty_probe.py`): the chosen DKMS k=3 sextuple is marked `public_as` "Dujella, ratio.html section 5.2 (listed sextuple 9 ...)" by the unreviewed public-data novelty hook, so `novel` is False. A stale test, not a mathematical error (§5, I3) |
| `test_extend.py`, `test_order4.py`, `test_generators.py`, `test_hub.py` | 41, 23, 32, 43 | **all skipped** (cypari2 missing): the certified engine, hub search and order-4 search are **not** re-checked here |

Also re-run by the earlier attempt: `python3 -m src.p02.known --list` (21 sextuples, 5 almost-septuples, 0 septuple
candidates, matching `P02_FROZEN_STATEMENT.md` §7), `python3 -m src.p02.regular --symbolic` (all 8 reproductions
and 8 sympy identities OK), and a copy of `results/P02/order4_theory/symbolic_proofs.py` run from the scratchpad
(every identity OK, "FAILED: none", 16.9 s; includes A1-A3, G1-G3, H1-H2, I1, Q1).

**4.4 Integrity manifests**: `results/P02/censuses/SHA256SUMS` 4/4 OK. `results/P02/seeds/SHA256SUMS`
**8 FAILED**, 23 OK: see §5, I2.

**4.5 Not reproducible here**: every rank, saturation, height and coverage claim (censuses, miner, hub radii,
Theorem 9.2's rank-0 hypotheses, Theorem 9.3) needs PARI through cypari2 or a port to `gp` scripts. These rest on the
first-cycle logs and on the first cycle's own adversarial reviews only.

## 5. Issues found

_(pending)_

## 6. Current literature / open status (dated, with URLs)

_(pending)_

## 7. Publishable partial results and gaps

_(pending)_

## 8. Bottleneck

_(pending)_

## 9. Expected return

_(pending)_

## 10. Recommendation and concrete next steps

_(pending)_
