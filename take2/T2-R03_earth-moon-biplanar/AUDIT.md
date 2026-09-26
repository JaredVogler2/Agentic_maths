# T2-R03 (Earth–Moon / biplanar chromatic number) — take2 audit

take2 ID: **T2-R03** = repository P03 (+ independent track `got-p03/`).
Audit date: 2026-09-26. Auditor: take2 audit agent (Prompt2 §21). Status of this file: COMPLETE (2026-09-26). The repository files were checked at commit `1fd6131` (branch `claude/adoring-pascal-l81sep`). All P03, got-p03 and RESEARCH_STATUS files are unchanged through `7af0666`: the later commits touch only `take2/`. Scripts written by this audit are in `audit_scripts/`.

## 1. Frozen problem statement
**Headline problem (Earth–Moon, thickness two).** A graph is *biplanar* (thickness <= 2) if E = E1 ∪ E2 with (V,E1)
and (V,E2) planar. Let chi_2 = max chi(G) over biplanar G. Known: 9 <= chi_2 <= 12 (lower bound: Sulanke's K6 ∨ C5,
11 vertices; upper bound: Ringel, via 6n−12 edges ⇒ degeneracy <= 11). Open question: is some biplanar graph
10-chromatic (or more)? Status re-checked 2026-09-26, see §6.

**Repository sub-goal (SG-B, frozen from `research/P03_STATUS.md`).** Let N10 be the minimum order of a biplanar graph
with chi >= 10 (∞ if none). SG-B: *every biplanar graph on 19 vertices is 9-colourable*. Adding isolated vertices shows
this is equivalent to N10 >= 20. The repository's route to it has two parts:
* the (unrefereed) external claim for <= 18 vertices;
* its own target, **no 10-critical biplanar graph on exactly 19 vertices** (see I-14).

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
Labels are this audit's (Prompt2 §12–13); where they differ from the repository's own label, both are given.
"Re-derived" means the auditor checked every step by hand on 2026-09-26.

| # | result | where | label (this audit) | comment |
|---|---|---|---|---|
| R1 | every biplanar graph on <= 15 vertices is 9-colourable (Gallai edge bound f_10(n) > 6n−12 for n = 12..15; no 10-critical graph on 11 vertices; K10 ⊇ K9) | notes §1, `arith19.py` | KNOWN_RESULT (EpsilonPhoenix §2); re-derived | supersedes Kirchweger–Scheucher–Szeider's n <= 13; not a repository result |
| R2 | n = 19 independent-triple arithmetic: t = \|Q\| ∈ {11,12,15,16}, slacks 5,1,1,5; t = 13, 14 impossible | notes §3, `arith19.py` | VERIFIED (elementary; re-derived) | EpsilonPhoenix's eq. (5) specialised to n = 19; KNOWN technique |
| R3 | leaf t = 12 is impossible (diamond argument) | proof draft §1 | PROOF_DRAFT, **passes this audit** (every step re-derived; the diamond lemma is the degree-choosability of K4 − e, which is not a Gallai tree; brute-force check re-run) | method is EpsilonPhoenix §7.1 verbatim ("exactly their situation at n = 18, t = 11") |
| R4 | leaf t = 15 is impossible | proof draft §2–3 | PROOF_DRAFT (hand) + EXPERIMENTAL computational corroboration | hand cases (0,0,0), (0,0,1) re-derived and correct; cases (1,0,0), (0,1,0) (W0/W1/W2) **not** re-derived here. Independent exact SAT closure covers **all 10** stored bases (coverage confirmed by this audit, §5 I-6); 2 of 15 runs reproduced; no DRAT/LRAT certificates |
| R5 | base lists: t = 11 → K6 ∨ C5 only; t = 12 → 4 graphs; t = 15 → 10 graphs | `results/P03/bases/` | properties: VERIFIED_FINITE_RESULT (re-run); completeness: t = 11 hand + 2 enumerators, t = 12 SMS + nauty (nauty re-run: 4), t = 15 **SMS only**, matched against EpsilonPhoenix's unrefereed list | after R3/R4 the t = 12 list is no longer needed; the t = 15 list is needed only for the SAT corroboration |
| R6 | leaf 16, sub-case alpha(F+) = 2: 1522 candidate complements, "all refuted by an exact attachment SAT (audit pending)" | notes §3.1 | candidate count: **reproduced** by this audit (`nauty-geng -tc -d2 -D7 15 45:50` + factor-critical filter → 1522, 12 s); refutation: EXPERIMENTAL_OBSERVATION, **not reproducible from the repository** (no script, log or candidate file committed); an independent re-implementation is UNSAT on the first 20 candidates, and its full run timed out (§4) | |
| R7 | Gallai cross-check of the <= 18 claim: case (16,3,7,13) has 0 graphs | notes §2 | EXPERIMENTAL_OBSERVATION (single SMS run, no stored output; SMS unavailable here) | the other 3 (KYr) / 5 (KY) cases were "running" and never reported |
| R8 | got-p03 degree-sum obstruction: in the global t = 16 branch every independent triple T of J has d_J-sum <= 29 | `got-p03/research/T16_DEGREE_SUM_LEMMA.md` | inequality correct (conditional on the leaf hypotheses); its Lemma 1 is overclaimed (§5 I-1); no novelty (it is the t = 16 slack row applied to every triple) | |
| R9 | negative results: lazy colour-cut CEGAR does not converge on the leaves; alpha <= 2 independent check (353 maximal triangle-free complements) abandoned after a 20-min thickness test | notes §3 | EXPERIMENTAL_OBSERVATION (negative) | worth keeping; explains why hand proofs were used |

**Overall state of SG-B:** NOT achieved. Open: leaf 11 (H = K6 ∨ C5, |W| = 5, a + b + d <= 5) and leaf 16 with
alpha(F+) >= 3 (in fact = 3, see §5 I-4). Nothing in the repository is, or is labelled, SOLVED.

## 4. Reproducibility check
Container: 4 shared CPUs; python3 + pysat (CaDiCaL 1.9.5), networkx, nauty (`nauty-geng`), system `cadical`.
**Not available:** SMS (`smsg`/`smsd`, needs Boost + build via `src/p03/sms_setup.sh`), `drat-trim`. Hence nothing that
needs SMS could be re-run: the base enumeration for t = 15, the (16,3,7,13) Gallai case, and the 353 enumeration. The 1522 enumeration is nauty-based and was re-run. Likewise
no DRAT proof could be produced or checked. All runs below were single-threaded. Total about 14 CPU-minutes, of which 7 went to one timed-out run (last row). That exceeds the ~10-minute guideline because the per-candidate cost was underestimated.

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
| **new audit script** `audit_scripts/cover15.py` (see §5 I-6) | every one of the 10 stored t = 15 bases is isomorphic to at least one SAT-closed instance of `run_all.sh`; the 11 `dg7e` specs cover every K7-free orbit of DG(7)_m + e (the 4 uncovered non-edges all create a K7) | **new confirmation**: the computational closure of t = 15 covers the whole stored base list |
| `check_cuts.py selftest --quick` (system cadical) | unit/lex/SB/differential steps ok; "validators + mutations" FAIL with exactly 14 failures "nosub dropped literal must be UNSOUND"; end-to-end step aborts (needs `drat-trim`, hard-coded foreign scratch path) | yes, matches its self-declared WIP state |
| leaf-16 alpha(F+) = 2 candidates: `nauty-geng -tc -d2 -D7 15 45:50` (4467 graphs, 0.5 s), then a factor-critical filter (networkx matchings) | **1522** factor-critical complements, all with omega(F+) <= 7 (12 s). The restrictions -c and -d2 are valid, since factor-critical graphs are connected with min degree >= 2 | **yes**: reproduces the notes' 1522 |
| **new independent refutation** `audit_scripts/leaf16a2.py`. Unknowns: I–F+ edges (45). Constraints: d_J(i) >= 8, d_J(v) >= 8, e(J) <= 84, no i complete to a 7-clique of F+, lex order on the rows of I, lazy "some i sees all 8 classes" clauses from 8-colourings of J found by SAT | candidates 0–19: all UNSAT (at most 14 lazy iterations, 2.9 s in total). Full run over 1522: **killed by the 420 s timeout**. No survivor was printed before the cut-off, but progress was not logged, so the number completed is unknown | **incomplete**: an independent reproduction of the 1522 refutation is still open (next step N1) |
| `got-p03/experiments/t16_degree_filter.py` on K_{6,6,6} and K_18 | 60 and 0 violating triples (correct) | the script is a correct checker, but no candidate data exists to run it on |

Not re-run (cost or missing tools): the remaining 13 end-to-end t = 15 runs (about 4 CPU-min; two representative ones
reproduced), all SMS runs, the CEGAR engines (documented as non-converging), `schnyder.py` validation, `bip_obstruct.c`.
**No stored artefact exists** for the leaf-16 alpha(F+) = 2 claim (1522 graphs "all refuted"): no candidate list,
no script named for it, no log. The candidate count is reproduced above. The refutation is not yet reproduced
independently.

Audit scripts saved with this file, not committed by this agent (`take2/T2-R03_earth-moon-biplanar/audit_scripts/`):
* `cover15.py` and `cover15b.py`: coverage of the t = 15 bases (< 1 min).
* `leaf16a2.py LO HI`: the independent leaf-16 alpha(F+) = 2 refutation, run in slices. It generates `tf15.g6` itself
  with nauty.


## 5. Issues found
Severity: **H** = affects the truth or status of a claim, **M** = a wrong statement whose conclusion survives, or a
reproducibility gap, **L** = stale or inconsistent documentation.

**The degree-sum lemma in `got-p03/research/T16_DEGREE_SUM_LEMMA.md`, checked as requested**

* **I-1 (M). Lemma 1 ("J − T is 8-critical") is not established by its proof.** The proof says "the universal apex z
  remains universal, so Q = K1 join (J−T)". But Q is only a *spanning* 9-critical subgraph of G − T, not G − T itself,
  so z need not be universal *in Q*, and Q need not equal K1 ∨ (J − T). The second paragraph only argues about vertex
  deletions, so even with that premise it proves vertex-criticality, not (edge-)criticality.
  What does follow from the leaf-16 hypothesis is weaker:
  * G − T is 9-*vertex*-critical: if chi(G − T − v) = 9, then a 9-critical subgraph avoids v and does not span G − T.
  * Hence J − T = (G − T) − z is 8-vertex-critical.
  * Hence J − T contains a spanning 8-critical subgraph. (A k-critical subgraph of a k-vertex-critical graph must
    span it.)
  * Edge-criticality of J − T does **not** follow. Encoding "J − T is 8-critical" as a search constraint would be
    **unsound pruning**.
  * The notes themselves are careful here: they separate F (the critical spanning subgraph) from F+ = J − I and claim
    for F+ only "F+ − v is 7-colourable for every v".
* **I-1b. The Gallai bound in Lemma 2 is applied correctly, and Lemma 2 is true under the leaf-16 hypotheses.**
  * f_8(15) = C(15,2) − 7² − 1 = 55. This equals Gallai's ½((k−1)n + (n−k)(2k−n)) − 1 (the algebra was re-derived
    here), and n = 15 = 2k − 1 lies in Gallai's range k+2 <= n <= 2k−1.
  * It applies to the spanning 8-critical subgraph of J − T, so e(J − T) >= 55.
  * A simpler route avoids Lemma 1 entirely. The spanning 9-critical Q_T gives e(G − T) >= f_9(16) = 70, and
    e(J − T) = e(G − T) − 15 >= 55. Then sum_T d_J = e(J) − e(J − T) <= 84 − 55 = 29.
  * The consequences (no independent triple of three degree->=10 vertices; triangle degree sum >= 22 in the
    complement) follow correctly. The checker script is correct (tested on K_{6,6,6} and K_18).
* **I-2 (L). "Key new observation" (got-p03 README) overstates it.**
  * Lemma 2 is the t = 16 row of the notes' own t-table (slack 5, i.e. a = sum_I (d(i) − 9) <= 5), applied to an
    arbitrary independent triple, which the leaf-16 hypothesis allows.
  * For the chosen I the notes already state e(F+) >= 55.
  * It is a valid static constraint for an enumeration, but it is not a new mathematical result. The lemma file itself
    correctly says "no novelty claim is made".
* **I-3 (M). The "global t = 16 convention" is only conditionally established.**
  * `research/P03_SMALL_ORDER_NOTES.md` §3.1 does state it, as a case split: either some pair (I, Q) has |Q| = 11
    (leaf 11), or every 9-critical subgraph of every G − T spans G − T (leaf 16). The split is logically sound.
  * But it is sound **only given** "|Q| ∉ {12,13,14,15} for every pair (I, Q)", and that rests on:
    * t = 13, 14: counting. Solid, re-derived.
    * t = 12: diamond argument. PROOF_DRAFT; re-derived here, correct.
    * t = 15: a long hand proof, PROOF_DRAFT, "not yet audited". The promised referee pass never appears in the
      repository. There is also an exact SAT corroboration without certificates.
  * got-p03 says the lemma "follows from the existing global t=16 convention" and lists only leaf 11 and leaf 16 as
    open. Both statements silently assume the t = 15 draft. Leaf 16 is also only half of what remains: leaf 11 is
    independent of it and open.
* **I-4 (L). "Fact (c)" is missing from the notes.**
  * The code docstrings (`sms_struct.py`, `check_cuts.py`) use "fact (c)": once leaf 11 is excluded, alpha(G) = 3.
  * Re-derived here. Take an independent 4-set S, so chi(G − S) = 9. A 9-critical Q′ ⊆ G − S of order t′ <= 15 then
    needs e(G) >= 36 + f_9(t′) + 5(15−t′) − C(15−t′, 2). This is 100, 104, 106, 106, 104 for t′ = 11..15, so only
    t′ = 11 is possible. That gives a pair (I ⊂ S, Q′ = K6 ∨ C5), which is leaf 11.
  * So in leaf 16, alpha(J) = 3, and the open sub-case "alpha(F+) >= 3" is exactly alpha(F+) = 3. The notes never
    state this.

**Status and reproducibility of the repository's claims**

* **I-5 (H for the claim's status). The leaf-16 alpha(F+) = 2 refutation cannot be reproduced.**
  * No script, candidate file or log is committed. The notes label it "audit pending".
  * This audit reproduced the candidate count (1522).
  * It also wrote an independent exact re-implementation of the refutation (`audit_scripts/leaf16a2.py`). That is UNSAT
    on candidates 0–19, but the full run timed out.
  * The refutation of all 1522 therefore remains an unverified claim.
* **I-6 (positive finding, plus one wording point). The t = 15 SAT closure covers every base.**
  * New check (`cover15.py`): each of the 10 stored t = 15 bases is isomorphic to at least one instance closed in
    `run_all.sh`/`run_m2.log`: DG(7)_1,2,3, the 11 `dg7e` instances, and the (1,2,4,4,2) blow-up.
  * The "11 orbit representatives of DG(7)_m + e" in the draft are exactly the K7-free non-edge orbits. The 4
    uncovered non-edges all create a K7, which is correctly excluded.
  * These 11 instances form only 6 isomorphism classes. The draft should say "K7-free orbit representatives".
* **I-7 (M). There are no proof certificates.**
  * No DRAT/LRAT file exists for any UNSAT claim: the t = 15 end-to-end runs, the SMS enumerations, and the 1522
    refutations.
  * `endtoend_t15.py` supports `--proof` with drat-trim, but the logs show that it was never used.
  * Under Prompt2 §11 none of the UNSAT claims is a certified finite result yet.
* **I-8 (L). The results label overstates what is verified.**
  * `results/P03/README.md` labels the base lists VERIFIED_FINITE_RESULT.
  * `check_bases.py` verifies the *properties* of the listed graphs, not the *completeness* of the lists.
  * For t = 15, completeness rests on one SMS run plus agreement with EpsilonPhoenix's (unrefereed) list. The label
    should be split.
* **I-9 (L). Stale statements.**
  * The proof draft says "An adversarial referee pass is running", and the notes say "It is being refereed". No
    referee output exists. The branch `claude/practical-noether-655iz3` has been dormant since commit `bd75e71`
    (2026-09-24 23:23 UTC).
  * Notes §2 says "The other five: running (`results/P03/`)", but nothing was ever committed.
  * The dossier `research/P03_EARTH_MOON/README.md` (2026-09-23) still says n <= 13. Its source
    `github.com/Volkopat/earth-moon-chi10` returns 404 (checked 2026-09-26).
* **I-10 (L). The pivot from the original mission is not recorded in the mission file.**
  * `prompts/P03_*.md` asks for a *construction* of a 10-chromatic biplanar graph. All the work is on the
    *lower-bound* side (SG-B).
  * The pivot is recorded only in `research/P03_STATUS.md`.
* **I-11 (L). Broken references.**
  * `RESEARCH_STATUS.md` row P03 points to a "P03 section below", which does not exist.
  * `src/p03/README.md` lists `count_obstruct.py`, which does not exist.
  * `check_cuts.py` hard-codes another session's scratch path and needs drat-trim. Its selftest reproduces exactly the
    14 declared "nosub" mutation failures. Nothing relies on it, and it says so.
* **I-12 (L). Notes on the external inputs.**
  * (F6) (Gallai's bound) and the DG(7) extremal characterization are cited second-hand (via EpsilonPhoenix and
    arXiv:1912.12654). Before any publication, cite Gallai 1963 ("Kritische Graphen II") directly.
  * The notes say Szeider's paper was read only in snippets. This audit read the arXiv HTML (§6). Its Theorem 1 is
    stronger than what the notes use: every biplanar graph with alpha <= 2 has at most 18 vertices.
* **I-13 (L, cosmetic). The diamond-lemma sketch has a gap.**
  * Case 2 says "one [colour] is missing from the list of centre 1". That needs the lists first truncated to exactly
    3 and 2 colours.
  * The lemma itself is true: it is degree-choosability of the non-Gallai-tree K4 − e (Borodin; Erdős–Rubin–Taylor),
    and it is brute-force checked.
* **I-14 (observation, not an error). The work on n = 19 does not depend on the <= 18 claim.**
  * The unrefereed EpsilonPhoenix <= 18 claim is used only in the first reduction ("we may assume G is 10-critical").
  * The leaf analysis, once complete, proves unconditionally (given Szeider for alpha <= 2): *there is no 10-critical
    biplanar graph on exactly 19 vertices*.
  * N10 >= 20 then follows from that together with the <= 18 claim. Stating the target this way makes the
    repository's contribution independent of the external claim.
* **I-15 (L).** got-p03 was committed three times with the same message (eb3efe2, 6fc0220, 6f69a87, within 8 s). This
  is harmless noise.

## 6. Current literature / open status (dated, with URLs)
All sources were accessed on **2026-09-26** with WebFetch/WebSearch.

| source | what it says (as of 2026-09-26) | bearing on T2-R03 |
|---|---|---|
| Epoch AI FrontierMath, "The Earth–Moon Problem", https://epoch.ai/frontiermath/open-problems/earth-moon | **open**. Target: a biplanar graph with chi >= 10, with explicit layers and certificate. Bounds 9 (Sulanke 1980) <= chi <= 12 (Ringel 1959). No progress notes. | headline unchanged |
| EpsilonPhoenix/earth_moon_small_order, https://github.com/EpsilonPhoenix/earth_moon_small_order (commits page https://github.com/EpsilonPhoenix/earth_moon_small_order/commits/main) | 2 commits: `766ba07` "feat: add small-order proof" and `47c8a9b` "fix: restore manifest", both shown as 2026-09-19 (the repository notes say 2026-09-18; probably a time-zone difference). Claim: every biplanar graph on **<= 18** vertices is 9-colourable, with a *partial* Lean 4 formalization whose graph-reduction and finite-case hypotheses are unproved. No paper, no 19-vertex claim. | **unchanged** since the P03 session checked it (HEAD 47c8a9b); still unrefereed |
| S. Szeider, "Biplanar graphs with independence number two are 9-colorable", arXiv:2609.28102 v1 (2026-09-23), https://arxiv.org/abs/2609.28102 ; HTML https://arxiv.org/html/2609.28102v1 | **Thm 1**: every biplanar graph with alpha <= 2 is 9-colourable, and in particular has <= 18 vertices. **Thm 2**: no biplanar graph on 19 vertices has alpha <= 2 (answers Gethner–Sulanke 2009). **Lemma 3**: no biplanar 18-vertex graph with a universal vertex has alpha <= 2. **Cor. 4**: a 10-chromatic biplanar graph has alpha >= 3. Method: SMS enumeration of 3271 graphs + SAT + a matching argument, checked in Lean 4 under hypotheses X1–X3 (subgraphs of planar graphs are planar; planar graphs extend to triangulations; K9 not biplanar). It does **not** discuss the minimum order of a 10-chromatic biplanar graph, the <= 18 claim, or alpha >= 3 at n = 19. Open problems it lists: Gethner–Sulanke OP 1(b) (28 vertices, K4-free complement), OP 2 (independence ratio < 2/17), Král's question (alpha >= cn with c > 1/12). | settles the repository's alpha <= 2 branch. Only v1 exists; not yet refereed. |
| Szeider, Zenodo 22913639 (2026-09-23), https://zenodo.org/records/22913639 | Lean 4 development (v4.30.0), 3,275 SAT instances with proofs, about 74 CPU-hours to regenerate. MIT licence. | a certified artefact of the standard the repository lacks (I-7) |
| A. Trivedi, "Biplanar clique blow-ups of C5 are 9-colourable", Zenodo 22074335 (2026-08-05), https://zenodo.org/records/22074335 | chi(C5[w]) = max{max(w_i+w_{i+1}), ceil(n/2)}; every biplanar clique blow-up of C5 is 9-colourable; names the four 10-chromatic K9-free members; C5[4,4,4,4,3] is not biplanar. | kills the "structured C5 family" construction route; note that DG(7)_m and the (1,2,4,4,2) graph of the t = 15 leaf are C5 clique blow-ups |
| arXiv search "biplanar", newest first, https://arxiv.org/search/?query=biplanar&searchtype=all&order=-announced_date_first | nothing on colouring newer than 2609.28102 | no newer paper |
| arXiv search "thickness two" OR "earth-moon", newest first | no colouring result (only astronomy papers and arXiv:2609.11822 on circuit thickness) | no newer paper |
| https://github.com/Volkopat/earth-moon-chi10 | HTTP 404 | the dossier source is dead |
| https://github.com/dicipler-pixel/operator-first/pull/19 ("Earth–Moon September 9: coordinated repairs and exact fixed-layer completion") | appeared in web search; HTTP 404 on fetch | another (possibly AI-agent) Earth–Moon effort; content unknown |

**Verdict (2026-09-26).**
* The headline problem is **OPEN**.
* No source claims that every biplanar graph on 19 vertices is 9-colourable, or that N10 >= 20.
* No source anticipates the repository's specific n = 19, alpha >= 3 leaf lemmas (t = 12, t = 15): NO_PRIOR_ART_FOUND
  for those exact statements. This is **not** a novelty claim, because:
  * the techniques are EpsilonPhoenix's (independent-triple lemma, diamond lemma, attachment bases), used there at
    n = 18;
  * the t = 12 argument is their §7.1 verbatim.
* The P03 files contain no statement labelled POTENTIALLY_NOVEL or NO_PRIOR_STATEMENT_FOUND (grep, 2026-09-26). The
  only novelty-flavoured wording is got-p03's "key new observation" (I-2), and that is not novel.
* **Competitive situation.** Two independent groups posted results at exactly this frontier between 2026-09-19 and
  2026-09-23:
  * EpsilonPhoenix: <= 18 vertices;
  * Szeider: alpha <= 2 at every order, including 19.
  * Szeider's group maintains SMS, the tool this repository depends on, and has a Lean pipeline.
  * The next natural step for either group is n = 19 with alpha >= 3, which is the repository's SG-B. The risk of
    being scooped is **high**, and the time window is probably weeks.

## 7. Publishable partial results and gaps
Publication ledger for T2-R03 (Prompt2 §14). Nothing below is close to submission.

| candidate result | tier | novelty (2026-09-26) | verification now | paper potential | missing work |
|---|---|---|---|---|---|
| **PR-1: no 10-critical biplanar graph on 19 vertices.** With the <= 18 input this gives N10 >= 20, i.e. every biplanar graph on <= 19 vertices is 9-colourable | C (new threshold for a minimal counterexample) | NO_PRIOR_ART_FOUND for n = 19. Methods are EpsilonPhoenix's. High scoop risk (§6) | alpha <= 2: Szeider (external). alpha >= 3: t = 13, 14 counting; t = 12 PROOF_DRAFT (passes this audit); t = 15 PROOF_DRAFT + SAT without certificates; leaf 16 alpha(F+) = 2 claimed but unreproducible; **leaf 11 and leaf 16 alpha(F+) = 3 open** | short note (arXiv; then e.g. Electron. J. Combin., Graphs Combin., Discrete Math.), strongest if bundled with PR-2 | (i) close leaf 11; (ii) close leaf 16 with alpha(F+) = 3; (iii) DRAT/LRAT certificates for every SAT step, plus a second independent encoding; (iv) external referee of the t = 15 hand proof, or replace it by the certified SAT closure; (v) state the result as "no 10-critical graph on 19 vertices" so that it does not depend on the <= 18 claim (I-14) |
| **PR-2: independent verification of the <= 18 claim** (Gallai join reduction + colouring enumerations + thickness tests) | C ("verify a previously unverified computational claim independently") | EpsilonPhoenix's claim is unrefereed and only partly formalised; an independent check has value, but only while the claim remains unverified | 1 of 4 KYr cases done: (16,3,7,13) has 0 graphs (single SMS run, no stored output) | as a section of the PR-1 paper, or a joint note | the SMS enumerations (17,2,8,15), (18,1,9,17), (18,2,8,16); thickness-2 tests of any survivors (one such test earlier took > 20 min); certificates. SMS needs Boost, which is absent from this container |
| **PR-3: leaf lemmas at n = 19** (diamond argument for t = 12; singleton-colouring counting on DG(7)_m for t = 15) | E | technique LIKELY_KNOWN (EpsilonPhoenix §6–7); the DG(7)_m singleton-colouring facts may be new in this form, but they are routine | t = 12 audited here; t = 15 half re-derived | not standalone; a section of PR-1 | referee the (1,0,0) and (0,1,0) cases |
| **PR-4: the SMS `--biplanar-counting` checker** (F1/F2 counting inside SMS) and the negative CEGAR results | E / methods | unknown; probably minor | controls pass (K_{5,12} accepted; K_{5,13}, K_{6,9} rejected), per `src/p03/README.md`; not re-run (no SMS) | a remark in PR-1 | none beyond PR-1 |
| got-p03 degree-sum lemma | — | not a new result (I-2) | inequality correct under the leaf-16 hypotheses; Lemma 1 overclaimed (I-1) | none | fix the statement of Lemma 1 before using it as a search constraint |

Headline-side outputs (a 10-chromatic biplanar construction): none exist in the repository. The two natural
structured families are closed externally: alpha <= 2 (Szeider) and C5 clique blow-ups (Trivedi).

## 8. Bottleneck
1. **Mathematics: leaves 11 and 16 have slack 5.**
   * The t = 12 and t = 15 leaves closed because their edge slack is 1. That forces almost every degree and every
     non-edge, and a short counting or diamond argument then finishes.
   * Leaf 11 is H = K6 ∨ C5 with five free vertices W and a + b + d <= 5. Leaf 16 is G = K1 ∨ J, with J 9-critical on
     18 vertices, 79 <= e(J) <= 84, alpha(J) = 3, omega(J) <= 7, and every independent triple of degree sum <= 29.
     Both have slack 5.
   * The lazy colour-cut CEGAR did not converge on either (documented negative result). No hand argument or feasible
     exact encoding is recorded for them.
   * This is where the difficulty of SG-B now sits.
2. **Verification debt.**
   * No certificates exist anywhere.
   * The t = 15 hand proof is unrefereed.
   * The alpha(F+) = 2 refutation cannot be reproduced from the repository.
   * The base-list completeness for t = 15 rests on one SMS run.
3. **External dependency.** N10 >= 20 needs the unrefereed <= 18 claim, unless PR-2 is done.
4. **Tooling.** SMS (enumeration and the exact thickness-2 propagator) cannot be built here (no Boost; no system
   installs allowed). Every remaining enumeration or thickness test needs it, or a replacement.
5. **Competition and time.** The owners of the relevant tool (Szeider's group) and EpsilonPhoenix are active at this
   exact frontier. The branch that owns P03 has been dormant since 2026-09-24.

## 9. Expected return
**Low.** Qualitative reasoning along the lines of Prompt2 §2:
* **Probability of a new result: low to moderate for PR-1.**
  * The two remaining leaves are the slack-5 cores where the lazy CEGAR failed. No attack on them is recorded.
  * Even a complete PR-1 is exposed to being scooped. Szeider's group (SMS + Lean, 74 CPU-hours of certificates for
    alpha <= 2) and EpsilonPhoenix are both at this frontier, and both posted within the last 8 days.
* **Mathematical value: modest.**
  * PR-1 raises the minimum order of a hypothetical 10-chromatic biplanar graph from 19 to 20.
  * That does not touch the headline gap 9 <= chi <= 12.
  * "Every biplanar graph on <= n vertices is 9-colourable" is a citable computational frontier, not a structural
    theorem.
* **Publication potential: a short note at best.** The note is credible only together with independent verification
  of <= 18 (PR-2) and with certificates.
* **Verification strength today: weak.** There are no certificates, one unreproducible claim, and one unrefereed
  long hand proof.
* **Cost: moderate to high.** It needs SMS, which cannot be built here, thickness-2 tests (> 20 min per candidate in
  the past), and new mathematics for two leaves.
* **Prior-art risk: high**, and rising week by week.

T2-R03 ranks below any target with a finite, certificate-friendly search where take2 has an edge. The residual upside
is a quick hand closure of leaf 11 and leaf 16, which would make PR-1 + PR-2 a respectable short paper. The audit
found no sign that such a closure is near.

## 10. Recommendation and concrete next steps
**Recommendation: PARKED.**
* **Ownership.** The P03 claim in `research/P03_STATUS.md` belongs to branch `claude/practical-noether-655iz3`, which
  has been dormant since 2026-09-24 23:23 UTC. take2 should not start parallel leaf work. If that session resumes, it
  owns the leaves.
* **What stays.** The partial results remain preserved in place. This audit fixes their labels (§3) and their issues
  (§5).
* **Re-activation triggers.** Any one of:
  * (a) a concrete hand argument for leaf 11 or leaf 16 appears;
  * (b) EpsilonPhoenix's <= 18 claim is refereed or formally completed, making PR-1 the only missing piece;
  * (c) SMS becomes buildable in the take2 environment, together with a time-boxed plan for PR-2.
* **Retirement trigger.** Retire SG-B if anyone posts an n = 19 (alpha >= 3) result. At that point the only remaining
  option would be independent verification.

Concrete next steps. All are cheap, and all can be done inside `take2/` without touching the P03 files.
* **N1. Reproduce the leaf-16 alpha(F+) = 2 refutation independently.** Cost unknown but more than 7 CPU-min: the first 20 candidates took 2.9 s, yet the full run did not finish in 420 s.
  * Run `audit_scripts/leaf16a2.py` in four slices (0 400, 400 800, 800 1200, 1200 1522). It now logs progress every
    50 candidates.
  * For every UNSAT, dump the final CNF, including the lazy clauses, and certify it: a local build of `drat-trim`
    from source in the scratchpad (no system install), or CaDiCaL's LRAT output with an LRAT checker.
  * This turns R6 into a VERIFIED_FINITE_RESULT, or finds a survivor.
* **N2. Certify t = 15.** About 5 CPU-min of solving plus proof checking.
  * Re-run the 15 `endtoend_t15.py` instances with `--proof`, and check the proofs.
  * Together with `cover15.py`, this makes the computational closure of t = 15 certified: conditional on the SMS base
    list, which matches EpsilonPhoenix's list.
* **N3. Record a corrected statement of the got-p03 lemma in take2**, without editing `got-p03/`:
  * "J − T is 8-vertex-critical and contains a spanning 8-critical subgraph; hence e(J − T) >= 55 and
    sum_T d_J <= 29";
  * a warning not to encode edge-criticality of J − T;
  * fact (c) (alpha(J) = 3 in leaf 16) and 79 <= e(J) <= 84.
* **N4 (only if N1–N3 are done and triggers (a) or (b) fire). One time-boxed mathematical attempt at leaf 11.**
  * H = K6 ∨ C5 is rigid: as colour partitions it has exactly 5 nine-colourings. The K6 vertices are singletons and
    C5 splits as 2+2+1.
  * That makes the singleton-colouring counting that closed t = 15 the natural tool.
  * Stop after one session if no contradiction pattern emerges.
* **N5. Monitor weekly.** Check:
  * the EpsilonPhoenix HEAD (now `47c8a9b`);
  * arXiv:2609.28102 versions and new "biplanar" listings;
  * Szeider's Zenodo records;
  * the Epoch page.
* **N6. Paperwork.** Create `take2/T2-R03_earth-moon-biplanar/README.md` (take2 rule 4) with the frozen statement
  (§1), status PARKED, and the labels from §3. Add T2-R03 to the take2 publication ledger with PR-1 and PR-2 and the
  "missing work" column from §7.
