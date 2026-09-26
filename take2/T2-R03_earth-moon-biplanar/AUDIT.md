# T2-R03 (Earth–Moon / biplanar chromatic number) — take2 audit

take2 ID: **T2-R03** = repository P03 (+ independent track `got-p03/`).
Audit date: 2026-09-26. Auditor: take2 audit agent (Prompt2 §21). Status of this file: IN PROGRESS (written incrementally).

## 1. Frozen problem statement
**Headline problem (Earth–Moon, thickness two).** A graph is *biplanar* (thickness <= 2) if E = E1 ∪ E2 with (V,E1)
and (V,E2) planar. Let chi_2 = max chi(G) over biplanar G. Known: 9 <= chi_2 <= 12 (lower bound: Sulanke's K6 ∨ C5,
11 vertices; upper bound: Ringel, via 6n−12 edges ⇒ degeneracy <= 11). Open question: is some biplanar graph
10-chromatic (or more)? Status re-checked 2026-09-26, see §6.

**Repository sub-goal (SG-B, frozen from `research/P03_STATUS.md`).** Let N10 be the minimum order of a biplanar graph
with chi >= 10 (∞ if none). SG-B: *every biplanar graph on 19 vertices is 9-colourable*, which together with the
(unrefereed) external claim for <= 18 vertices would give N10 >= 20.

**Minimal-counterexample normal form used everywhere (n = 19).** G is 10-critical, K9-free (thickness(K9) = 3),
delta(G) >= 9, e(G) <= 6·19−12 = 102. The only planarity information used in the hand arguments is (F1) e(G[U]) <= 6|U|−12,
(F2) triangle-free subgraphs on m >= 3 vertices have <= 4m−8 edges, (F3) K9-freeness. Branches: alpha(G) <= 2
(delegated to Szeider arXiv:2609.28102) and alpha(G) >= 3 (independent triple I, 9-critical Q ⊆ G−I, t = |Q| ∈ [11,16]).

Note for take2: SG-B is a *lower bound on the size of a counterexample*, not a construction. It cannot resolve the
headline problem; its value is Tier C ("a minimal counterexample must exceed a new threshold").

## 2. What exists (file map)
All paths relative to the repository root. Line counts from `wc -l` on 2026-09-26.

| path | what it is | notes |
|---|---|---|
| `prompts/P03_EARTH_MOON_BIPLANAR_GRAPH.md` (32) | original mission: construct a 10-chromatic biplanar graph (construction side) | the session pivoted to the lower-bound side SG-B; mission file never updated |
| `research/P03_EARTH_MOON/README.md` (24) | 2026-09-23 dossier: bounds 9..12, n <= 13 SAT baseline, C5[4,4,4,4,3] not biplanar | stale ("n <= 13" superseded, as P03_STATUS says) |
| `research/P03_STATUS.md` (38) | claim by session `claude/practical-noether-655iz3` (2026-09-24 12:40 UTC), frozen SG-B, baseline, plan | plan lists t ∈ {11,12,15,16} |
| `research/P03_SMALL_ORDER_NOTES.md` (155) | main technical notes: facts F1–F7, baseline table, Gallai cross-check of <= 18, n = 19 reduction, t-table, base classification, CEGAR negative result, leaf status (§3.1), status log | last entry 2026-09-24 23:25 UTC |
| `research/P03_N19_T12_T15_PROOF_DRAFT.md` (217) | PROOF_DRAFT closing leaves t = 12 (diamond argument) and t = 15 (singleton-colouring counting), plus computation table | "not yet audited"; referee pass never recorded |
| `src/p03/README.md` (29) | code index | references `count_obstruct.py`, which does **not** exist in the tree |
| `src/p03/arith19.py`, `factor_table.py`, `gallai_cases.py`, `gallai_cases2.py` | edge-bound arithmetic: t-table at n = 19, Gallai join tables, residual join cases for n <= 18 | pure Python, rerunnable |
| `src/p03/geng_bases.py` | nauty-based base enumerator (t = 11, 12) | independent of SMS |
| `src/p03/attach.py`, `attach_fast.cpp`, `static_attach.py` | engines E1/E3: CEGAR / static SAT attachment search | documented as non-converging (negative result) |
| `src/p03/sms_attach.py`, `sms_struct.py`, `em_gallai.py`, `fixed_thickness.py`, `verify_sms_solution.py`, `biplanarCounting.{hpp,cpp}`, `sms_setup.sh`, `build.sh` | engine E2 and SMS glue; SMS v1.0.0 (pinned commit) with a custom `--biplanar-counting` checker | need SMS built (not present in this container) |
| `src/p03/bip_obstruct.c` | exact (F1)/(F2) obstruction search over vertex subsets, n <= 31 | C, standalone |
| `src/p03/schnyder.py` | Schnyder 3-order SAT planarity encoding + validation vs networkx | prototype |
| `src/p03/maxtf.py` | CP-SAT max triangle-free subgraph | "too slow; kept for the record" |
| `src/p03/check_cuts.py` (2012) | independent checker of CEGAR cut logs | self-declared WIP: selftest 6465 pass / 14 fail; nothing relies on it |
| `src/p03/leaves_t12_t15/` | `t12_check.py` (t = 12 arithmetic + diamond list-colouring), `q_tables.py` (Gallai tables t = 12, 15), `lemmas_t15.py` (facts F,K,K′,D5,E on DG(7)_m), `w2_check.py` (case W2), `endtoend_t15.py` (whole t = 15 leaf as one SAT instance), `sat_witness_check.py`, `run_all.sh`, logs `run_all.log`, `run_m2.log` | the computational side of the PROOF_DRAFT |
| `results/P03/README.md`, `results/P03/bases/` | 15 base files (t = 11: 1, t = 12: 4, t = 15: 10), `check_bases.py`, `SHA256SUMS` | labelled VERIFIED_FINITE_RESULT |
| `got-p03/README.md`, `got-p03/research/T16_DEGREE_SUM_LEMMA.md`, `got-p03/experiments/t16_degree_filter.py` | independent "GPT" track: degree-sum obstruction on independent triples in the global t = 16 branch + a 34-line checker | no input data, no runs recorded |

Not present anywhere in the repository (searched): the 1522 alpha(F+) = 2 candidates for leaf 16 and their refutation
logs; any SMS output for the "other five" Gallai cases of §2 of the notes; the 353 maximal triangle-free complements;
any DRAT/LRAT proof file.

## 3. Strongest results with labels
_(pending)_

## 4. Reproducibility check
Container: 4 shared CPUs; python3 + pysat (CaDiCaL 1.9.5), networkx, nauty (`nauty-geng`), system `cadical`.
**Not available:** SMS (`smsg`/`smsd`, needs Boost + build via `src/p03/sms_setup.sh`), `drat-trim`. Hence nothing that
needs SMS (base enumeration for t = 15, the (16,3,7,13) Gallai case, the 353 / 1522 enumerations) could be re-run, and
no DRAT proof could be produced or checked. All runs below single-threaded, total about 6 CPU-minutes.

| what was run (2026-09-26) | result | agrees with repository? |
|---|---|---|
| `sha256sum -c results/P03/bases/SHA256SUMS` | 15/15 OK | yes |
| `python3 results/P03/bases/check_bases.py` | ALL OK: t = 11: 1, t = 12: 4, t = 15: 10 bases; each has chi = 9 (SAT), delta >= 8, omega <= 8, e(H) in window; pairwise non-isomorphic (8.4 s) | yes (checks properties only, **not completeness**) |
| `python3 src/p03/geng_bases.py 11 50 55` / `12 56 57` (nauty, no SMS) | 26 complements → 1 base; 1800 complements → 4 bases | yes (independent of SMS for t = 11, 12; t = 15 has no nauty cross-check, only the match with EpsilonPhoenix's list) |
| `src/p03/arith19.py` | t-table slacks 5, 1, −1, −1, 1, 5 for t = 11..16; f_10(n) > 6n−12 for n = 12..15 | yes (also re-derived by hand in this audit) |
| `src/p03/gallai_cases.py`, `gallai_cases2.py` | 6 KY survivors, 4 KYr survivors for n = 16..18 | yes |
| `src/p03/factor_table.py 9 16 75` | t = 16: only K1 ∨ (8-crit, 15) [>= 70 edges] and K2 ∨ (7-crit, 14) [>= 74] | consistent with "Q = K1 ∨ F" in leaf 16 |
| `leaves_t12_t15/t12_check.py` | arithmetic OK; diamond list-colouring 108,864 assignments, 0 failures (0.1 s) | yes |
| `leaves_t12_t15/q_tables.py` | t = 12: only K5 ∨ (4-crit, 7); t = 15: only K2 ∨ (7-crit, 13) | yes |
| `leaves_t12_t15/lemmas_t15.py` | 15/15 facts [OK] for m = 1, 2, 3 (DG(7)_m 7-critical, alpha 2, omega 6; (F), (K), (K′), (D5), (E)) (0.7 s) | yes |
| `leaves_t12_t15/w2_check.py` | 0 feasible triples for m = 1, 2, 3 | yes |
| `endtoend_t15.py --base blowup --sizes 1 2 4 4 2 --noK9 --nofacta` | UNSAT, solve 19.6 s | yes (log: 20.0 s) |
| `endtoend_t15.py --base dg7 --m 2` (c = 0, K9 + fact (a) on) | UNSAT, solve 114.5 s | yes (log: 97.9 s) |
| `sat_witness_check.py noK9` | SAT witness with 102 edges, contains K9, independent colourer: not 9-colourable | yes (encoding sanity check) |
| **new audit script** `cover15.py` (scratchpad; logic reproduced in §5, item I-6) | every one of the 10 stored t = 15 bases is isomorphic to at least one SAT-closed instance of `run_all.sh`; the 11 `dg7e` specs cover every K7-free orbit of DG(7)_m + e (the 4 uncovered non-edges all create a K7) | **new confirmation**: the computational closure of t = 15 covers the whole stored base list |
| `check_cuts.py selftest --quick` (system cadical) | unit/lex/SB/differential steps ok; "validators + mutations" FAIL with exactly 14 failures "nosub dropped literal must be UNSOUND"; end-to-end step aborts (needs `drat-trim`, hard-coded foreign scratch path) | yes, matches its self-declared WIP state |
| `got-p03/experiments/t16_degree_filter.py` on K_{6,6,6} and K_18 | 60 and 0 violating triples (correct) | the script is a correct checker, but no candidate data exists to run it on |

Not re-run (cost or missing tools): the remaining 13 end-to-end t = 15 runs (about 4 CPU-min; two representative ones
reproduced), all SMS runs, the CEGAR engines (documented as non-converging), `schnyder.py` validation, `bip_obstruct.c`.
**No stored artefact exists** for the leaf-16 alpha(F+) = 2 claim (1522 graphs "all refuted"), so that claim is
currently **not reproducible from the repository** (no candidate list, no script named for it, no log).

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
