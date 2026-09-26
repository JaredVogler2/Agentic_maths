# T2-N01 — IRDCS with only odd moduli, and with every modulus divisible by 4 / 2^k / k, for large lengths

take2 ID: **T2-N01** (new take2 problem; it grew out of T2-R05 = repository P05, but is a different question).
Started 2026-09-26 (session 1); resumed after a usage-limit cut-off in session 2 (2026-09-26 ~11:40-13:30 UTC).
Full narrative, every failed attempt and all numbers: `RESEARCH_LOG.md`. Every solver run: `search_ledger.jsonl`.

## Definitions (frozen)
* **IRDCS of length n** (Myerson–Poon–Simpson 2009): a finite set of classes S(a, m) = {x in [1, n] : x = a (mod m)}
  with pairwise distinct moduli m >= 2 such that every x in [1, n] lies in exactly one class and every class has at
  least 2 points of [1, n]. Certificates: JSON `{"n": n, "classes": [[a, m], ...]}` with 1 <= a <= m.
* **odd IRDCS**: every modulus odd. **Div4 / Div(k)**: every modulus divisible by 4 / by k.
* **heft** h = sum over the classes of 1/m (MathOverflow 462981, Myerson: "Given a cover, we let h = sum m_i^{-1} ...
  call h the heft"; Emanuel uses the same notion, e.g. heft 1.02042 for his length-83 odd IRDCS).

## Frozen sub-questions
Source of E1-E4: P. R. Emanuel, *Odd incongruent restricted disjoint covering systems*, INTEGERS 12A (2012) #A8, §2
"Open Questions" (https://math.colgate.edu/~integers/a8self/a8self.pdf, accessed 2026-09-26). Emanuel showed by exhaustive search that
no odd IRDCS is shorter than 83, and exhibited odd IRDCS of every length 83..101 (his Theorem 2; exhaustive counts for
83..90, single DLX examples for 91..101).
* **E1.** "Is it true that all odd IRDCS must use moduli at least as large as 9?" — i.e. can a modulus 3, 5 or 7 occur
  in an odd IRDCS?
* **E2.** "All of the odd IRDCS found, excluding those of length 90, use the modulus 9 to cover the middle position.
  Is there a good reason for this, or is it just chance?"
* **E3.** "... we do not know what is happening for larger lengths" (> 101). Weak form: odd IRDCS of new lengths > 101.
  Strong form (take2): is there N0 with an odd IRDCS of every length n >= N0?
* **E4.** "Every odd IRDCS found to date has heft at least 1.003 ... Are there any odd IRDCS with heft less than 1?"
* **Q3-for-all-n (take2 extension of MathOverflow 462981 Q3).** MO Q3 asks for *some* n with every modulus divisible
  by 4; answered on 2026-08-09 with n = 344 (found by OpenAI Codex, checked by Myerson;
  https://mathoverflow.net/questions/462981, accessed 2026-09-26). take2 asks: is there N1 such that for **every**
  n >= N1 an IRDCS of length n with every modulus divisible by 4 exists? (and the same for 2^k, and for k).
* **MPS OP(3).** Myerson, Poon, Simpson, *Incongruent restricted disjoint covering systems*, Discrete Math. 309 (2009)
  4428-4434, Open Problem (3): "does an IRDCS exist with every modulus divisible by k for any value of k?" (k = 2 by
  doubling, k = 3 at length 129 by MPS; k = 4 at length 344 by MathOverflow 2026; k >= 5: no example known to us).

## Status (end of session 2, 2026-09-26)
| item | result | label |
|---|---|---|
| E3 weak form | **odd IRDCS of lengths 102, 103, 104, 105, 106** (`certs/odd/`), found by large-neighbourhood search walking up from Emanuel's length-101 example | `VERIFIED_FINITE_RESULT`; `POTENTIALLY_NOVEL` (no source knows an odd IRDCS of length > 101) |
| E3 weak form, 107..200 | not found (LNS: 107..110 fail; plain randomized SAT: 110..200 fail at 6-10 s per try) | open |
| E3 strong form | **Theorem A**: no lane-lifting system with single-class rules and a-priori (admissible-set) separation can produce odd IRDCS at all large lengths (`RESEARCH_LOG.md` §7.3); so a proof needs another idea | `PROOF_DRAFT` (theorem); question open |
| E1 | **no odd IRDCS of length <= 112 contains the modulus 3** (cadical, every placement UNSAT for n = 83..112, also 114, 117; kissat agrees on a sample; Emanuel: no odd IRDCS below 83). Moduli 5, 7: open even at n = 100 | `EXPERIMENTAL_OBSERVATION` (two solvers, no DRAT proof); E1 open |
| E2 | the literal reading (centre position(s)) fails already in Emanuel's own length-83 example (centre 42 covered by 11) and in several of his printed examples; our length-103 cover has the centre covered by 47. Table in `RESEARCH_LOG.md` §6.5 | `EXPERIMENTAL_OBSERVATION` |
| E4 | no odd IRDCS with heft < 1 found; lowest heft known to us 1.00568 (our length 106) | open |
| Div4, finite | **every N in 314..323 and 325..349** (35 lengths; 324 not found), certificates in `certs/div4/`, `certs/div4_ext/`; 344 was known (MathOverflow) | `VERIFIED_FINITE_RESULT`; `POTENTIALLY_NOVEL` except n = 344 (`PRIOR_ART_FOUND`) |
| Div4 for all large N | **Lemma C**: follows from "odd IRDCS for all large n" plus a finite base range (2-adic slots: odd, 2 mod 4, 0 mod 4); an exhaustive search of small lifting systems (<= 5 families) finds no closed system producing Div4 or odd families (`RESEARCH_LOG.md` §7.2, §7.4) | `PROOF_DRAFT` (Lemma C); computational check of the model; question open |
| MPS OP(3), k >= 5 | not attacked | open |

Minimality of any length is NOT claimed (e.g. 314 is only the smallest Div4 length known to us; 324 is merely
unresolved). "POTENTIALLY_NOVEL" is based on the searches recorded in `RESEARCH_LOG.md` §1 (Emanuel 2012 and thesis,
MPS 2009, MathOverflow 462981 as fetched 2026-09-26, web searches of 2026-09-26); it needs expert confirmation
(`NOVELTY_REQUIRES_EXPERT_REVIEW`).

## How the certificates were found and checked
* Search: `t2n01_lns.py` (LNS across lengths: keep part of a nearby cover, SAT completes the rest), `t2n01_extend.py`
  (solver-free: re-read the classes on Z and test nearby windows [s, e]), `t2n01_lanes.py` (lane SAT for Div4),
  cadical 1.7.3, single-threaded.
* Check: every file under `certs/` passes `t2n01_check.py` (own checker, two coverage algorithms, family predicate)
  AND `verifiers/p05_verify.py --min-modulus 3|4` (repository verifier); `t2n01_manifest.py` re-runs both and writes
  `MANIFEST.tsv` (122 files, 0 failures, sha256 per file, 2026-09-26).
      python3 t2n01_manifest.py
      python3 t2n01_check.py --family odd certs/odd/*.json
      python3 t2n01_check.py --family div:4 certs/div4/*.json certs/div4_ext/*.json

## File index
| path | contents |
|---|---|
| `README.md` | this file |
| `RESEARCH_LOG.md` | openness check (§1), session-1 tools and results (§3), session 2 (§6: tools, E3, E1, E4, E2, Div4, verification, CPU), theory (§7: lane lemma, Lemma C, Theorem A, systems search), status (§8) |
| `search_ledger.jsonl` | one JSON line per solver run (parameters, seed, time, status, file) |
| `cpu_budget_session2.txt` | solver seconds of session 2, one line per run |
| `MANIFEST.tsv` | every certificate: n, family, #classes, min modulus, heft, sha256, verdicts of both checkers |
| `certs/emanuel/` | Emanuel's printed odd IRDCS (lengths 83..101), decoded and re-verified (prior art) |
| `certs/odd_ext/` | session 1: windows of Emanuel's examples (lengths 83..101 only; prior-art lengths) |
| `certs/odd/` | **new odd IRDCS, lengths 102..106** |
| `certs/mo344/` | the MathOverflow length-344 Div4 cover (prior art) |
| `certs/div4/` | Div4 covers: 320, 344 (session 1, lane SAT), 325..340 (session 2, LNS) |
| `certs/div4_ext/` | Div4 covers from windows: 314..319, 321..323, 341..343, 345..349 |
| `t2n01_check.py` | exact checker (definition + stepping), family predicates odd, div:K, v2:J, ... |
| `t2n01_published.py` | decodes Emanuel's compact/alternate notation and the MathOverflow 344 cover |
| `t2n01_search.py` | CP-SAT model (session 1; too weak with 1 worker) |
| `t2n01_sat.py` | CNF model + cadical binary (session 1) |
| `t2n01_multi.py` | session 2: randomized-restart SAT driver (shuffled CNF, forced classes, `--full`, exact-bookkept heft bound via a decision-diagram PB encoding) |
| `t2n01_lns.py` | session 2: large-neighbourhood search across lengths (walk / adaptive pool mode, optional heft bound) |
| `t2n01_extend.py` | solver-free window extension |
| `t2n01_lanes.py` | lane search for Div(q) (single + doubling chain + SAT lanes; session 2 adds shuffling/options) |
| `t2n01_div4_odd.py`, `t2n01_div4_seq.py` | session 2 Div4 designs that FAILED (odd lane; sequential/random-split lanes), kept for the record |
| `t2n01_e1_sweep.py` | session 2: E1 sweep (forced class (r, q) in the odd model, all residues up to reversal) |
| `t2n01_systems.py` | session 2: exhaustive/DFS search over small lane-lifting systems (theory §7.4) |
| `t2n01_pysat_run.py` | runs one python-sat back-end on a DIMACS file (always under `timeout`) |
| `t2n01_manifest.py` | re-verifies every certificate with both checkers, writes `MANIFEST.tsv` |
| `t2n01_dlx.c` | dancing-links search (session 1; abandoned) |
