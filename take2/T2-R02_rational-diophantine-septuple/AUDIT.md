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

_(pending)_

## 6. Current literature / open status (dated, with URLs)

All accessed **2026-09-26**. Evidence levels: **F** = fetched and read by this audit; **S** = search-engine summary only.

| source | level | what it says (relevant part) |
|---|---|---|
| A. Dujella, "Open problems on Diophantine m-tuples and elliptic curves", <https://web.math.pmf.unizg.hr/~duje/pdf/open2.pdf> | F (fetched 03:04 UTC and again 12:32 UTC; both copies SHA-256 `d466d9fc...`, identical) | dated **September 18, 2026**. **Problem 3.2 "Is there any rational Diophantine septuple?"** carries no [Solved] mark and no partial-solution note. **Problem 3.3**: "Are there infinitely many almost rational Diophantine septuples, i.e. sets of seven rationals such that all products increased by 1 are squares, with one exception?" (Gibbs 2016, Dujella-Kazalicki-Petricevic 2018 examples; unsolved). Problem 3.4: explicit absolute bound on the size (under plausible conjectures), open. Problem 3.8 (integer triples with Z/2xZ/6 torsion) has a 2026 partial result (Adzaga, arXiv:2608.01057). **Many other problems of the list were solved in 2026, several explicitly "with assistance from ChatGPT 5.6 Sol" or "Claude Fable"** (e.g. Problems 4.8, 5.6; Wildner solved 1.12, 1.13, 3.9, 4.3, 5.7-5.9) |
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

_(pending)_

## 8. Bottleneck

_(pending)_

## 9. Expected return

_(pending)_

## 10. Recommendation and concrete next steps

_(pending)_
