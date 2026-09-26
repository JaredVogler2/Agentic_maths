# T2-R02 audit — rational Diophantine septuple (repository P02)

take2 ID: **T2-R02** (= repository P02). Audit date: 2026-09-26. Auditor: take2 audit agent (Prompt2 §21).
Status at audit time: P02 searches **stopped at the user's request on 2026-09-26**; this audit does not restart them.

> Complete (2026-09-26, about 12:45 UTC). Sections 1-10 below; scripts in `audit_scripts/`.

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
against the FrontierMath page (not readable from the first-cycle VM). The definition quoted in the frozen
statement ("a set of m distinct nonzero rationals such that the product of any two plus 1 is a perfect square")
imposes no positivity; §6 confirms this against the FrontierMath page (readable on 2026-09-26).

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

**Code** (`src/p02/`, about 19,100 lines of Python in 22 modules + 419 lines of C): verifiers-independent core `regular.py`
(regular extensions d±, e±), `known.py` (21 sextuples, 5 almost-septuples, 2 multi-extension quadruples),
`structure.py`, `families.py`, `order4.py`; PARI-based engine `mw.py` + `extend.py` (Mordell-Weil coset enumeration
with coverage metadata), `miner.py`, `corpus.py`, `clique.py`, `generators.py`, `hub.py` + `hubsieve.c`,
`public_known.py` (import of Dujella's ratio.html and Rathbun's Zenodo tables). Five READMEs
(`EXTEND_`, `GENERATORS_`, `HUB_`, `MINER_`, `ORDER4_README.md`). Early triage files (`derive_regular.py`, `ec.py`,
`extsearch.py`, `flipbfs.py`, `gensext.py`, `regquint_ext.py`, `verify_frac.py`, `verify_int.py`, `seeds.json`) were
committed by another session's stop hook and are reference material only. **Everything that touches elliptic
curves imports `cypari2` (not installable in the take2 environment)**; `regular.py`, `known.py --list` and the
verifiers do not.

**Verifiers**: `verifiers/p02_verify.py` (Python `Fraction` + `isqrt`, 502 lines) and `verifiers/p02_verify.c`
(C + GMP, 1058 lines), documented in `verifiers/P02_VERIFIERS.md`; tests `tests/p02/test_verifiers.py` (1982
lines). **Tests**: 10 test files in `tests/p02/` (about 10,700 lines, 387
tests) plus `tests/p02/data/`.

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

No septuple, and no almost-septuple beyond the publicly known ones, was ever found. Nothing is `SOLVED`. Labels are
the repository's, checked against this audit's re-runs (§4); "re-run" means re-executed on 2026-09-26.

| # | result | where | label | audit status |
|---|---|---|---|---|
| S1 | **Order-4 R-cycle (the "19/21 corollary").** If R = (1/abc, rst/abc) has order 4 on E_T (Dujella-Mikic criterion; E_T(Q) contains Z/2 x Z/8), every P in S + 2E_T(Q) with a nondegenerate orbit gives the 7-set T ∪ {x(P), x(P+R), x(P+2R), x(P+3R)} with 19 of 21 squares; only the two disjoint "diagonals" d0d2+1, d1d3+1 can fail, so the 7-set contains no sextuple; it is an almost-septuple iff exactly one diagonal is a square and a septuple iff both are. Diagonals in closed form: u0 = f(d0), u1 = rho(u0) for an explicit Moebius involution | `research/P02_ORDER4.md` §0-§1 | `PROOF_DRAFT` (59 sympy identities) + `VERIFIED_FINITE_RESULT` (20 cycle certificates) | symbolic proofs re-run OK; 20 certificates: both verifiers and a third implementation give exactly the two diagonals failing; own group-law check on T0 for m = 3, 5, 7, -3 |
| S2 | **Theorem 9.2 (septuple exclusion).** For 19 of the 39 order-4 triples found, no point of S + 2E_T(Q), at any height, gives a septuple T ∪ {4-cycle}; hypotheses: rank Jac(G_T)(Q) = 0 (PARI `ellrank` upper bound, 9 cases via the Cassels pairing, 2 via isogenous curves) and torsion of order 8. **Theorem 9.1**: for C8 n = 2, E_T(Q) = Z/2 x Z/8 exactly, so no 4-cycle 7-set exists at all | `P02_ORDER4.md` §5.3, §9.3 | Theorem 5.3 `PROOF_DRAFT`; hypotheses `VERIFIED_FINITE_RESULT` per triple | 17 of 19 rank-0/torsion-8 hypotheses and Theorem 9.1's curve re-computed with command-line gp: all match (§4.6) |
| S3 | **Order-4 triples: structure.** All order-4 triples come from a Pythagorean triple and a point of a genus-2 curve D; torsion S happens exactly for the regular ones (curve C8); the **Gamma family** gives infinitely many non-regular order-4 triples with rank E_T >= 1; the surface of all order-4 triples is of general type (sketch); the diagonal curve X_T has genus 3 with J(X_T) ~ E_T x F_Y x F_Z | `P02_ORDER4.md` §2-§3 | `PROOF_DRAFT` (+ F_p point counts) | first three Gamma members re-checked (R of order 4, S non-torsion, non-regular); 39 stored triples all satisfy the criterion and the harmonic form; regular iff S torsion (4 of 39) |
| S4 | **Diagonal search**: 39 order-4 triples, 38 searched, 6,761 nondegenerate 4-cycles, 13,522 diagonals, **0 squares**; complete triple lists on 2,472 curves (Theorem 9.3, conditional on ellrank) | `P02_ORDER4.md` §9 | `VERIFIED_FINITE_RESULT` (boxes) | not re-run (needs cypari2) |
| S5 | **Mechanisms of the 5 almost-septuples of `known.py`**: type A (seed 2, DKP a, DKP b: x, y regular quintuple extensions of two sub-quadruples sharing a triple) and type B (seeds 1, 3: one regular quadruple extension d(T), one regular quintuple extension); relations independent (smooth relation variety of dimension 1, 2, 3, 2, 2); seed 1, DKP a, DKP b "self-squaring"; pattern census (10,136 + 48,403 classes) | `research/P02_STRUCTURE.md` §0, §2, §4-§6 | census `VERIFIED_FINITE_RESULT`; statements `PROOF_DRAFT`; internally refereed | census tests pass (52 tests); **this audit: the dichotomy does not cover all known almost-septuples** — 35 of the 37 public ones have both extensions regular, 2 have an irregular extension (§5, I6) |
| S6 | **Families (SG3).** The component of the seed-1 relation variety through seed 1 has geometric genus >= 16, so no one-parameter family through seed 1 on it; B-type P4 surface census complete to rho-height 60 (30 B-type P4 sextuples up to sign); the DKP surfaces V_a, V_b explicit, with no rational point of nonzero distinct values of Markov height <= 19; apex-root coordinates; relation classes (146 classes, DKP a/b among them, have rational builds with two equations) | `research/P02_FAMILIES.md` §0-§10, `P02_FAMILIES_REFEREE.md` | `PROOF_DRAFT` / `VERIFIED_FINITE_RESULT` (boxes); 57 claims internally refereed: 46 confirmed, 10 corrected, 1 refuted (F31, corrected) | 37 tests run, 27 pass and 10 skip; certificates verify (133 quintuples, 60 sextuples, 4 almost-septuples) |
| S7 | **Certified finite censuses.** Gibbs seeds 1 and 2 have only their two known sextuple extensions up to canonical height 4000 on two triples each; hub search: 1,269 certified hubs (76M coset points), **0 K4**, and the K4-e found are exactly the 5 known almost-septuples; each of the 130 sub-triples of the 5 known almost-septuples certified to radius 332.5-7000 | `results/P02/censuses/`, `P02_HUB_SEARCH.md` §0, §4-§5 | `VERIFIED_FINITE_RESULT`, conditional on rank certification, saturation bounds and PARI heights ((A1)-(A4)) | not re-run (cypari2); census manifest 4/4 OK; the 5 almost-septuple and 334 sextuple certificates verify |
| S8 | **Mining yield gate**: 6,672 certified miner units, 574 sextuples new to the corpus (DKMS/order-3 type), 0 new almost-septuples, 0 K7 among 15,679 values | `P02_YIELD_GATE.md` | `VERIFIED_FINITE_RESULT` (negative) | seed files verify (2,373 lines); their manifest is stale (§5, I2) |
| S9 | **Infrastructure.** Two independent exact verifiers with a 34-test mutation suite; a corpus of 2,499 verified sextuples and 37 almost-septuples (the latter = the public ones, imported by the stopped, unreviewed public-data workflow) | `verifiers/`, `results/P02/corpus/` | tool | 34/34 verifier tests pass; every stored certificate behaves as claimed |

## 4. Reproducibility check

Environment of this audit: 1 core used, Python 3.11, gmpy2 2.3.1, sympy, PARI/GP `gp` 2.15.4 command line, **no
cypari2** (so nothing that computes on elliptic curves through the P02 engine can run). Repository HEAD
`2f06a675f547d3de118dc714b6000859461f7477`. Verifier sources: `verifiers/p02_verify.py` SHA-256 `4d0c6c5e...`,
`verifiers/p02_verify.c` SHA-256 `ce279b79...` (last changed in commit `2196cc3`, 2026-09-24). The system has
`libgmp.so.10` but no `gmp.h`; the C verifier was built with the header of the Ubuntu package
`libgmp-dev 2:6.3.0+dfsg-2ubuntu6.1` **extracted into the scratchpad** (not installed) and linked against the
system `/usr/lib/x86_64-linux-gnu/libgmp.so.10`:
`gcc -O2 -std=c99 -Wall -Wextra -I<extracted include> -o p02_verify_c2 verifiers/p02_verify.c libgmp.so.10`
(no warnings). Scripts and outputs: copied to `audit_scripts/` in this folder (originals in the session scratchpad).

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
and 8 sympy identities OK), and a byte-identical copy of `results/P02/order4_theory/symbolic_proofs.py` run from the scratchpad
(**59 of 59** identities OK, "FAILED: none", 16.9 s; includes A1-A3, G1-G3, H1-H2, I1, Q1).

**4.4 Integrity manifests**: `results/P02/censuses/SHA256SUMS` 4/4 OK. `results/P02/seeds/SHA256SUMS`
**8 FAILED**, 23 OK: see §5, I2.

**4.5 Not reproducible here**: every rank, saturation, height and coverage claim (censuses, miner, hub radii,
Theorem 9.2's rank-0 hypotheses, Theorem 9.3) needs PARI through cypari2 or a port to `gp` scripts. These rest on the
first-cycle logs and on the first cycle's own adversarial reviews only.

**4.6 Theorem 9.1 and 9.2 hypotheses re-computed with command-line `gp`** (PARI 2.15.4, not through cypari2;
`gt_rank_gp.py`, 1.1 s). For each of the **17** records of `results/P02/order4_theory/gt_selmer_rank0.jsonl`, G_T was
rebuilt from the u-line formulas (transcribed from `o4lib.uline`: Z^2 = (w^2 - u_R)(u_R w^2 - u_R^2 + k)), its
Jacobian taken with `ellfromeqn`, and `ellrank` / `elltors` run: **17/17 give rank upper bound 0 and torsion of order 8**
(Z/4 x Z/2), matching the stored bounds (including the 7 records whose bound needs the Cassels pairing, s = 2 or 4).
Not re-checked: the 2 isogeny-class cases (`gt_isogeny.jsonl`), and that the 8 torsion points map to the 8 natural
points of G_T (`torsion_images`). Theorem 9.1's curve (C8 n = 2, T = {-36/35, 49/60, -85/84}) re-computed: `ellrank`
bounds [0, 0], torsion [16, [8, 2]], conductor 110670, all as stated. These are the same PARI library's algorithms,
so this is a reproduction, not an independent proof; Theorem 5.3 itself remains `PROOF_DRAFT`.

## 5. Issues found

Severity: **H** = changes what may be claimed; **M** = stale or inconsistent record that could mislead; **L** = cosmetic.
No arithmetic error was found in any stored object: every certificate behaves exactly as its store claims (§4).

| id | sev. | issue | evidence | fix (by the owner; this audit changes nothing outside `take2/`) |
|---|---|---|---|---|
| I1 | H | **Over-generalised structure claim.** `P02_STRUCTURE.md` §4 says "No known almost-septuple has an irregular extension" and §0 "x and y are never irregular". This was true of the 5 objects of `known.py` (the only ones "known" when written) but **fails for 2 of the 37 publicly known almost-septuples**: `40fb4644b4b568b5` (DKP 2018, positive elements, ratio.html stated item 18: x = 48351/29120 up to sign is in no R4/R5 relation; 7 accidental squares) and `1a48da296732ec70` (implied by Rathbun rows 501/502: y is irregular; 6 accidental squares). Confirmed with the repository's own `structure.census` / `mechanism` ("none cover 0/5"). The type-A/B dichotomy therefore describes 5 hand-picked objects, not "the known almost-septuples"; 35/37 have both extensions regular (8 A only, 5 B only, 22 both, in the loose sense of `mech37.py`) | `audit_scripts/mech37.py`, `.json` | restrict every mechanism statement to the 5 objects, or re-run the census on all 37 before any claim |
| I2 | M | **Stale checksum manifest.** `results/P02/seeds/SHA256SUMS`: 8 FAILED (`dkms_fast.*`, `order3.*`). The seed files grew by 222 + 352 = **574** lines when the yield gate resumed the generators, after the manifest, `README.md` table (304 / 1,294 sextuples) and `AUDIT.json` were written. The data themselves verify (526 + 1,646 lines ACCEPT/ACCEPT) | `sha256sum -c`, §4.1 | regenerate the manifest, table and AUDIT.json, or document the append |
| I3 | M | **Red test at stop time.** `tests/p02/test_miner.py::TestCorpus::test_novelty_flag` fails: the novelty hook added by the stopped public-data workflow marks the DKMS k = 3 sextuple the test uses as public (ratio.html §5.2, listed sextuple 9). It also shows that "new" sextuples of the yield gate (574) and hub search (54) were new only to the repository corpus | `audit_scripts/novelty_probe.py`, earlier test log | pick a family member absent from public data, or assert on `known_as` only |
| I4 | M | **Stale counts in `research/P02_STATUS.md`.** "The corpus now has 2,224 verified sextuples" (now 2,499), "the only almost-septuples in the corpus are the 5 in `known.py`" (now 37, all public), and "34 distinct up to sign" public almost-septuples: `results/P02/public/summary.json` gives 34 only **without** sign normalisation (exact 5-sets) and **37 up to global sign** (3 "cross-sign" cases implied by pairs of Rathbun rows) | `public/summary.json` `union`, `prior_art_verifier_comparison` | correct the numbers and their grouping rule |
| I5 | M | **Stale convention flags.** `P02_FROZEN_STATEMENT.md` §1 marks the sign convention and the zero-square convention **UNCONFIRMED** against the FrontierMath page (egress-blocked then). The page is readable now (§6): no positivity; "the square of a rational number" | §6 | mark "any signs" as confirmed; keep ZERO_SQUARE as a literal-reading flag |
| I6 | M | **"Refereed" means internally refereed.** `P02_FAMILIES_REFEREE.md` is an adversarial review by another workflow step of the same branch and model family, not an external or human referee. Its labels stay `PROOF_DRAFT`; five minor wording items of the corrections check were left open at the stop (`P02_STATUS.md`) | referee header, STATUS | never describe these notes as refereed outside the repository |
| I7 | M | **Unreviewed data mixed into the corpus.** The public-data workflow (`wf_3d74aec3-1a0`) was stopped before its adversarial check; `results/P02/public/` and the corpus novelty hook are unreviewed, yet the corpus stores now include its records (2,499 sextuples, 37 almost-septuples) and `hub/runs/pub_almost`, `pub_almost_tail`, `pub_rathbun` are partial | STATUS "Work stopped" | label the imported records as unreviewed wherever counts are quoted |
| I8 | M | **Reproducibility depends on cypari2.** Every rank, saturation, height and coverage claim (S2-S4, S7) needs `cypari2` + PARI 2.15.4; 139 of the 387 unit tests (four whole files) cannot run without it, and nothing ports the key certificates to `gp` scripts. This audit re-derived only 17 G_T ranks and one E_T with `gp` | §4.3-§4.6 | ship `gp` scripts for the certificates that matter for publication (Theorem 9.2 hypotheses, Theorem 9.1, the seed censuses) |
| I9 | L | Theorem 9.2 hypotheses not re-checked here: the 2 isogeny-class cases and the "8 torsion points map to the 8 natural points" step; the rank bounds come from one implementation (PARI) | §4.6 | independent Magma/Sage check before publication |
| I10 | L | `P02_FROZEN_STATEMENT.md` §3 item 17 says Rathbun's search content is "unknown"; the public import has since read Rathbun's 2024 Zenodo table (2,001 sextuples, doi:10.5281/zenodo.13362704). The frozen statement was not updated | `public/summary.json` | add a dated note |
| I11 | L | No final report: `results/P02/REPORT.md` was never written, so the results are spread over seven research notes and the order-4 note's §9 | STATUS | a short index (this audit can serve) |
| I12 | L | Minor novelty wording: the Gamma family's "infinitely many non-regular order-4 triples" is new only as a statement about the inducing triples; the curves themselves are Dujella-Peral's (§6). `P02_ORDER4.md` §0 says this correctly, but the phrase "not in the repository before" could be misread as novelty | `P02_ORDER4.md` §0 item 3 | keep `NOVELTY_REQUIRES_EXPERT_REVIEW` |

Checks that found **no** problem: all certificate stores (§4.1-§4.2); `results/P02/censuses/SHA256SUMS` (4/4); the count
"19 of 39" (17 Selmer/Cassels records + 2 isogeny records); Theorem 9.1's curve; the 20 cycle certificates' failing pairs;
the "no candidate" record (`results/P02/candidates/` absent; no stored 7-set is accepted by either verifier).

## 6. Current literature / open status (dated, with URLs)

All accessed **2026-09-26**. Evidence levels: **F** = fetched and read by this audit; **S** = search-engine summary only.

| source | level | what it says (relevant part) |
|---|---|---|
| A. Dujella, "Open problems on Diophantine m-tuples and elliptic curves", <https://web.math.pmf.unizg.hr/~duje/pdf/open2.pdf> | F (fetched 03:04 UTC and again 12:32 UTC; both copies SHA-256 `d466d9fc...`, identical) | dated **September 18, 2026**. **Problem 3.2 "Is there any rational Diophantine septuple?"** carries no [Solved] mark and no partial-solution note. **Problem 3.3**: "Are there infinitely many almost rational Diophantine septuples, i.e. sets of seven rationals such that all products increased by 1 are squares, with one exception?" (Gibbs 2016, Dujella-Kazalicki-Petricevic 2018 examples; unsolved). Problem 3.4: explicit absolute bound on the size (under plausible conjectures), open. Problem 3.8 (integer triples with Z/2xZ/6 torsion) has a 2026 partial result (Adzaga, arXiv:2608.01057). **Many other problems of the list were solved in 2026, several explicitly "with assistance from ChatGPT 5.6 Sol" or "Claude Fable"** (e.g. Problems 4.8 and 5.6 name ChatGPT 5.6 Sol; the PDF credits N. Wildner (2026) with 3.9 and 5.7-5.9, and a search summary adds 1.12, 1.13, 4.3) |
| FrontierMath open problem "A Rational Diophantine Septuple", <https://samaritan-research.org/frontiermath/open-problems/diophantine-septuple> | F (via WebFetch summary) | statement: seven **distinct non-zero** rationals with a_i a_j + 1 "the square of a rational number" for every pair; **no positivity condition**; status **unsolved** ("known to exist for n <= 6, unknown whether they exist for n >= 7"); notes that Bombieri-Lang implies a uniform bound. This **resolves the frozen statement's UNCONFIRMED sign convention** (any signs are allowed); the zero-square case stays a literal reading (0 is the square of the rational 0) |
| A. Dujella, "Rational Diophantine m-tuples" (ratio.html), <https://web.math.pmf.unizg.hr/~duje/ratio.html> (mirror <https://dujella.github.io/ratio.html>) | F (WebFetch summary) | "it is still not known whether there exist any rational Diophantine septuple (7-tuple)"; almost septuples of Gibbs 2016 and DKP 2018; nothing on order-4 points, Z/2xZ/8, or 19/21 seven-sets; no 2025/2026 news on the page (the repository's import recorded Last-Modified 2024-08-20) |
| A. Dujella, "Diophantine m-tuples, References", <https://web.math.pmf.unizg.hr/~duje/ref.html> | F (copy saved 03:05 UTC) | 2025-2026 rational-tuple entries: DKP "Rational Diophantine sextuples with strong pair" (RACSAM 119 (2025)); Batta-Szikszai-Tengely (Ramanujan J. 68 (2025)); Andrasek; Andrasek-Kazalicki-Vlah (Ramanujan J. 70 (2026)); Wildner (Problem 3.9); and **Z. Zeng, "The regular neighbourhood of the parametric rational Diophantine sextuples, identically in Q(t)", preprint 2026** (no link; not found by web search). **Nothing claims a septuple** |
| A. Dujella, public post (LinkedIn), found via search | S | "during the last two months" considerable activity on problems from the open-problems list, several solved, some with AI tools (Wildner) |
| Web searches "rational Diophantine septuple 2026", "almost rational Diophantine septuples infinitely many", "... Z/2Z x Z/8Z point of order 4 ... 2026", "quintuple two sextuple extensions septuple 2025 OR 2026" | S | no claimed septuple; no infinite family of almost-septuples; no statement of the order-4 19/21 construction; 2026 off-target items: "Seven squares from three numbers" (arXiv 2604.08729), Dujella's Debrecen talk "Four (and seven) squares from three numbers", Andrasek (arXiv 2604.19140), arXiv 2604.17018 |

Earlier first-cycle checks (not repeated beyond the above): `research/P02_ORDER4_PRIOR_ART_2026-09-25.md` (fetched
primary sources 2026-09-26 00:25-00:50 UTC: Dujella-Mikic 2014/2020, Dujella-Peral 2019, DKMS 2017, Dujella 2007,
Campbell-Goins).

**Status of the headline problem: `OPEN_CONFIRMED_AS_OF_2026-09-26`** (Dujella's list of 2026-09-18, the FrontierMath
page and ratio.html; no contrary claim found). Problem 3.3 (infinitely many almost-septuples) is also open.

**Status of the repository's novelty-flavoured claims** (labels per Prompt2 §12; none is upgraded by this audit):

| claim | label after this audit | reason |
|---|---|---|
| order-4 criterion, Z/2xZ/8 torsion, regular order-4 family C8 | `PRIOR_ART_FOUND` | Dujella-Mikic 2020 Lemma 1(iii), §3, §4; Dujella-Peral 2019 §5; Dujella-Mikic 2014 Remark 4 (first cycle's fetched sources) |
| harmonic form 1/(1+AB)+1/(1+AC) = 1/(1+BC) | `KNOWN_RESULT` in substance (reformulation) | algebraically equivalent to the Dujella-Mikic factor |
| 19/21 R-orbit 4-cycle 7-sets (disjoint missing pairs, no sextuple inside) | `NO_PRIOR_ART_FOUND` (first cycle: `NO_PRIOR_STATEMENT_FOUND_2026-09-25`), short corollary of published ingredients; `NOVELTY_REQUIRES_EXPERT_REVIEW` | nothing new found today |
| infinitely many non-regular order-4 triples of positive rank (Gamma curve, conductor 192) | curves `PRIOR_ART_FOUND` (Dujella-Peral §5); the order-4 inducing triples `NO_PRIOR_ART_FOUND`; `NOVELTY_REQUIRES_EXPERT_REVIEW` | thin: a different triple inducing a published curve |
| X_T genus 3, J(X_T) ~ E_T x F_Y x F_Z, G_T, Theorem 5.3/9.2 (19 of 39 triples) | `NO_PRIOR_ART_FOUND`; `NOVELTY_REQUIRES_EXPERT_REVIEW` | no search result touches these |
| type-A/B mechanisms, P4 surface, seed-1 genus >= 16, DKP surfaces, relation classes | `NO_PRIOR_ART_FOUND` (not searched specifically by the first cycle); **prior-art risk**: Gibbs's viXra survey 1610.0016 and DKP 2018/2019 constructed these objects and may state their mechanisms; the unread Zeng 2026 preprint is adjacent | `NOVELTY_REQUIRES_EXPERT_REVIEW` |
| height-certified censuses and hub coverage radii | `NO_PRIOR_ART_FOUND` for the specific radii; low significance | finite-height negative results |
| the 574 + 54 "new" sextuples | `LIKELY_KNOWN` (DKMS/order-3 family members; at least one is listed on ratio.html §5.2, see §4.3) | "new" meant "new to the repository corpus" |
| 3 "cross-sign" almost-septuples in `results/P02/public/summary.json` | `KNOWN_RESULT` (implied by pairs of Rathbun's public sextuples up to global sign) | not stated as such in the two sources, but trivially derived; the repository does not claim them |

## 7. Publishable partial results and gaps

Prompt2 tiers (§3): B strong partial theorem, C certified computation, D construction/family, E structural discovery.
Nothing here is Tier A. Order = expected value per unit of remaining work.

| # | candidate paper | tier | what exists | what is missing before submission | assessment |
|---|---|---|---|---|---|
| P1 | **"Points of order 4 on curves induced by Diophantine triples, and 19/21 seven-sets"**: S1 (4-cycle 7-sets, disjoint diagonals, closed forms), S3 (Pythagorean parametrisation, Gamma family, genus-3 X_T and its Jacobian splitting), S2 (G_T and the septuple exclusion for 19 explicit triples), S4 as a negative computational appendix | E (+ C appendix) | full derivations and 59 sympy identities (`P02_ORDER4.md`, `order4_theory/symbolic_proofs.py`); certificates; web prior-art audit | (1) human-readable proofs in place of identity scripts; (2) an honest novelty paragraph: ingredients are Dujella-Mikic 2020 / DKMS 2017, and 19/21 sets as such are elementary (any sextuple plus a regular extension of a sub-quadruple); the value is the structure (disjoint diagonals, no sextuple inside, G_T); (3) independent check (Magma or Sage) of Theorem 9.2's hypotheses, including the 2 isogeny cases and the torsion-image step; (4) expert prior-art opinion (A. Dujella is the natural reader: he maintains the problem list and the order-4 literature); (5) check the unread Zeng 2026 preprint and Gibbs's viXra survey | the one realistic paper: a short note (8-15 pp) for a specialised venue (e.g. Glasnik Matematicki, Rad HAZU, Mathematical Communications) or an arXiv note. It does not approach 20/21, so its interest is structural |
| P2 | **"The regular substructure of the known almost rational Diophantine septuples"** (S5 + parts of S6) | E | census of 5 objects, type A/B, dimension counts, self-squaring classes, pattern census | (1) redo the census on **all 37** public almost-septuples (cheap: seconds, `structure.census` runs without cypari2); this audit already shows 2 of 37 fall outside the regular pattern (I1), which is itself the interesting fact to explain; (2) read Gibbs 2016 (viXra 1610.0016) and DKP 2018/2019 in full: they built these objects and may describe the mechanisms; (3) relate to Problem 3.3 | only publishable after (1)-(2); could become a section of P3 |
| P3 | **Families of almost-septuples and Problem 3.3** (S6: seed-1 genus >= 16, explicit DKP surfaces, P4 surface census, relation classes) | E / B- | internally refereed notes, code, certificates | a positive or a sharp negative statement: an infinite family of almost-septuples would answer Dujella's Problem 3.3 (open); a proof that a whole natural class (e.g. all type-B configurations) has finitely many points would be a Tier B result. Neither exists: current results are per-component and per-box | not publishable as is; this is where real progress would be, but it is research, not extraction, and the user has stopped P02 |
| P4 | Certified censuses (S7, S8): seed censuses to height 4000, hub coverage radii, 0 new almost-septuples in 6 CPU-h of mining | C | stored runs, logs, coverage files | reproducible `gp` versions; comparison with Rathbun's 2024 low-height table (which already lists 2,001 sextuples and implies the 37 almost-septuples) | low standalone value (finite-height negatives for a problem with no height bound); at most an appendix of P1 or a data deposit |
| P5 | Period-3 pair walks (two-parameter rational family of quintuples, pq = -3/4); DKMS-type sextuple re-derivation | D | `P02_FAMILIES.md` §9.3, `P02_FROZEN_STATEMENT.md` §4 | prior-art search (rational quintuple families are classical; DKMS-type sextuples are published) | `LIKELY_KNOWN`; not worth a paper |
| P6 | Verifier pair + mutation corpus + verified corpus | tool | code, tests | none for use; for a data release: provenance of each record (most are public) | not a mathematics paper; could accompany P1 as supplementary material |

## 8. Bottleneck

* **Mathematical, for the headline.** Every mechanism found, in the repository and in the literature, stops one square
  short: the septuple condition is one extra square on a variety whose relevant curves have genus >= 2 (genus 3 for
  X_T, genus 9 for the septuple curve W_T, genus >= 16 for the seed-1 component) or on surfaces of general type, so
  by Faltings / Bombieri-Lang each fixed family yields finitely many points and no family is known to produce one. The
  FrontierMath page itself notes that Bombieri-Lang would imply a uniform bound on the size of rational Diophantine
  tuples. Search does not help: 6 CPU-h of mining and hub search found only public objects, and Rathbun's public
  low-height table already covers that region.
* **For the partial results.** Human expert review and novelty confirmation (the ingredients of P1 are published), and
  reproducibility without cypari2 (I8).
* **Programmatic.** The user stopped P02 on 2026-09-26 to free resources for T2-R06 (repository P06).

## 9. Expected return

* **Headline (septuple):** probability of success with the existing methods is very small (no quantitative estimate is
  justified; no heuristic predicts septuples, and the structural evidence points the other way). Value if found:
  very high (Dujella Problem 3.2, FrontierMath open problem).
* **P1 (order-4 note):** moderate probability of a short accepted paper after expert review, low-to-moderate impact.
  Cost: roughly one writing session plus an independent Magma/Sage check and one expert contact. Main risks: a
  referee judging it a corollary of Dujella-Mikic 2020; and competition, since Dujella's list is being worked
  actively in 2026, often with AI assistance (§6).
* **P2/P3:** low without new research; P3 would matter only with a result on Problem 3.3.
* **Everything else:** negligible as publications; useful as infrastructure if P02 is ever resumed.

## 10. Recommendation and concrete next steps

**Recommendation: `PARKED`** (respecting the user's stop of 2026-09-26). Keep all data and code as they are, and do
not restart any search (miner, hub, public-data workflow, order-4 diagonal search). One **optional, search-free**
extraction task (P1) is worth offering to the user as a separate decision; it would move T2-R02 to
`ACTIVE_PUBLICATION_WORKFLOW` only on the user's approval.

Next steps, in order (none needs new searching):
1. **Decision for the user:** approve or decline the P1 write-up ("Points of order 4 on curves induced by Diophantine
   triples, and 19/21 seven-sets"). If declined, T2-R02 stays parked and this audit is its record.
2. If approved, write P1 in `take2/T2-R02_rational-diophantine-septuple/` from `P02_ORDER4.md` §1-§3, §5, §9 and §10:
   human-readable proofs; a novelty paragraph that states plainly what is published; the 19-triple exclusion as a
   theorem with its computational hypotheses listed per triple.
3. Before any submission: an independent Magma or Sage check of Theorem 9.2's hypotheses (all 19 triples, including
   the 2 isogeny cases and the torsion images) and of Theorem 9.1; `gp` scripts for everything cited (extend this
   audit's `gt_rank_gp.py`).
4. Before any submission: read Gibbs's viXra survey 1610.0016, DKP 2018/2019 and (if obtainable) the Zeng 2026
   preprint; then ask A. Dujella for a prior-art opinion (`READY_FOR_EXPERT_REVIEW` at the earliest).
5. Before any mechanism claim (P2): run the structure census on all 37 public almost-septuples (seconds, no cypari2)
   and explain the 2 irregular cases of I1.
6. Housekeeping for the owning branch (outside `take2/`, so not done here): fix I2-I5 and I10 (manifest, red test,
   STATUS counts, convention flags, Rathbun note); mark `results/P02/public/` as unreviewed wherever counts are quoted.
7. Watch Dujella's list (open2.pdf) and arXiv for Problems 3.2/3.3 at each take2 dashboard refresh; a solution by
   others would retire the headline and change P1's framing.

Audit scripts and outputs are preserved in `audit_scripts/` of this folder (`run_verifiers.py` expects the C
verifier compiled as `p02_verify_c2` next to it; `indep_check.py` writes `values.txt` to its working directory).
