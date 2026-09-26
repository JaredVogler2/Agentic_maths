# T2-R05 (IRDCS with minimum modulus >= 3) — take2 audit

take2 ID: **T2-R05** = repository P05 (MathOverflow Q2: incongruent restricted disjoint covering systems (IRDCS) of every length n >= 17 with minimum modulus >= 3).
Audit date: 2026-09-26. Auditor: take2 audit subagent (Prompt2 §21 workflow). Status of this file: COMPLETE (2026-09-26, about 07:05 UTC). All ten sections are filled in.

## 1. Frozen problem statement

**Source.** MathOverflow question 462981 ("Open problems which might benefit from computational experiments"),
answer by Gerry Myerson on incongruent restricted disjoint covering systems (IRDCS), question **Q2**; repository
dossier `research/P04_SOURCE_DOSSIER.md` (Q2) and `prompts/P05_EXACT_CONGRUENCE_COVER_MIN_MODULUS.md`. The
definition of IRDCS is that of Myerson, Poon and Simpson (MPS), *Incongruent restricted disjoint covering systems*,
Discrete Math. 309 (2009) 4428-4434, DOI 10.1016/j.disc.2009.02.002.

**Definition (frozen, as in `research/P05_PROOF.md` §1).** An IRDCS of length n (n >= 1) is a finite set of
congruences x = a_i (mod m_i), with pairwise distinct moduli m_i >= 2, such that
* (C2) every x in [1, n] satisfies exactly one of the congruences, and
* (C3) every congruence is satisfied by at least two integers of [1, n].
Classes need not be disjoint in Z; only exactness on [1, n] is required ("restricted", "disjoint").
"Incongruent" = distinct moduli (C1).

**Question Q2 (T2-R05).** Is it true that for **every** n >= 17 there is an IRDCS of length n whose minimum modulus is
>= 3 (equivalently, every modulus is >= 3)?

**Context.** MPS obtain IRDCS for every n >= 17 by the doubling {(1,2)} U 2C, which necessarily uses modulus 2. Covers
exist for n = 11 and every n >= 17 and for no other n (MPS; re-verified in the repository for n <= 24).

**Repository's candidate answer (frozen for this audit).** YES, conditional on a finite hypothesis (H) of 351
explicit certificates (Main Theorem, `research/P05_PROOF.md` §8), with the corollary "a cover with minimum modulus
>= 3 exists iff n = 11 or n >= 17" (Corollary 8.1, which adds a finite non-existence table for n <= 16). Stronger
companion statement: an IRDCS with **every modulus divisible by 3** exists for 98 <= n <= 107 and every n >= 109,
and (candidate characterisation) for no other n.

Take2 does **not** re-derive the theorem (Prompt2 §21); this audit runs the verification / publication workflow.

## 2. What exists (file map)

All paths are relative to the repository root. Nothing outside `take2/` was modified by this audit. The repository
P05 branch `claude/optimistic-euler-em45dv` (last commit 2026-09-24 20:23 -0400) is fully merged into the take2
branch; the latest P05-relevant commit is `f462778` (2026-09-25, prior-art labels carried into the documents).

| path | size | what it is (audit reading) |
|---|---|---|
| `research/P05_STATUS.md` | 74 l. | status table, labels, open items (human review; MathSciNet/zbMATH; archive DRAT proofs) |
| `research/P05_PROOF.md` | 1249 l. | the proof draft: definitions (§1), lane lemma (§2), 3-adic separation (§3), N3/M3 steps (§4), (H) (§5), Theorems A/B (§6-7), Main Theorem + Cor. 8.1 (§8), explicit construction and O(log^2 n) size bound (§9), remarks incl. divisible-by-3 statement and 9,6,3 runs (§10), computation/verification (§11), caveats/novelty (§12), audit trail (§13), verbatim scratch scripts (Appendix) |
| `research/P05_M3_THEOREM.md` | 1658 l. | standalone write-up (audit A4) of "every modulus divisible by 3 for 98..107 and n >= 109"; non-existence side (F) for n <= 97 and n = 108 with three methods (CP-SAT, CaDiCaL/Kissat, SAT-free lane-mask enumeration for n <= 97, hand proof for n <= 49); hashes of all 269 files |
| `research/P05_PAPER_DRAFT.md` | 1360 l. | Markdown paper draft (2026-09-25): abstract, intro, prior work (§3), proofs (§4-8), Theorem C and characterisation (§9), verification methodology (§10), reproducibility (§11), limitations (§12), references (7 external items), appendices with scripts |
| `research/P05_AUDIT_LEMMAS.md` (A1), `_THRESHOLDS.md` (A2), `_HIDDEN_ASSUMPTIONS.md` (A5) | 719/342/508 l. | agent audits; verdicts SOUND_WITH_MINOR_ISSUES / MINOR_ISSUES / MINOR_ISSUES; no mathematical error found |
| `research/P05_WEB_PRIOR_ART_AUDIT_2026-09-23.md`, `research/P05_PRIOR_ART_WEBSEARCH_2026-09-24.md`, `research/PRIOR_ART_AUDIT_2026-09-25.md` | 166/40/333 l. | prior-art audits; the last one read MPS 2007, MPS 2009 (preprint), Emanuel 2011 (relevant chapters) and MO in full |
| `research/P05_CONGRUENCE_COVER_MIN_MODULUS/README.md` | 1.4 kB | original dossier |
| `src/p05/{families,base_search,construct}.py`, `README.md` | 143/412/439/316 l. | family predicates + literal checker; CP-SAT base search (exact model and lane-split heuristic; writes ledger + certificates); construction with a **base-first** rule (not the proof's fixed rule) |
| `verifiers/p05_verify.py`, `p05_verify.c`, `p05_verify_rs/` (Rust, no dependencies), `P05_VERIFIERS.md` | 360/860/1539 l. | three verifiers written from the definition; the Python and C ones check a *minimum modulus*, not the 3-adic family predicate; the Rust one has `--family-check --path-check --require-normalized` |
| `tests/p05/test_construct.py`, `test_verifiers.py` (+ `data/`, ~140 fixture files) | 348/1094 l. | unittest suites (construction; verifier corpus, malformed-JSON fixtures, sanitizer build, stream mode) |
| `tests/p05/audit_lemmas.py`, `audit_thresholds.py`, `audit_hidden.py`, `cleanroom_construct.py` | 1044/1102/1341/421 l. | audit scripts A1, A2, A5 and a clean-room re-implementation of the fixed rule |
| `results/P05/base/{P,N3,M3}/nNNNN.json` | 622 files, 2.5 MB | certificates: P 11 and 17..330 (315), N3 34, 36..39, 41..100 (65), M3 98..107 and 109..340 (242) |
| `results/P05/ledger.jsonl` | 853 lines | append-only search ledger: CP-SAT 622 SAT, 112 INFEASIBLE, 7 UNKNOWN; CaDiCaL 1.5.3 (via pysat) 112 INFEASIBLE. The INFEASIBLE lengths are P 12-16, N3 11-33, 35, 40 and M3 17-97, 108 |
| `results/P05/2026-09-24_candidate/` | README, `note.md`, `candidate.json` | discovery package with the exact reproduction commands |
| `results/P05/reproduction/` | 1.1 MB | audit A3: clean-clone regeneration of all 351 (H) certificates without hints (156 differ from committed files, all valid) |
| `results/P05/verification/` | 256 kB | mass verification of `src/p05/construct.py` output for every n <= 10^5 and n = 10^6, 10^7, 5*10^7, 10^8 |

**Not in the repository:** any DRAT/LRAT proof (the A4 re-run `a4/run3/` with drat-trim-checked proofs for M3(n) = 0,
n <= 97 and n = 108, was never committed); any LaTeX manuscript or `papers/` directory (Prompt2 §15); any Lean/Coq/
Isabelle file; the scratch scripts of §11.3 exist only verbatim in the Appendix of `P05_PROOF.md`.

**New in take2 (this audit):** `take2/T2-R05_irdcs-min-modulus-3/t2r05_independent_check.py` — a fifth,
from-the-definition checker (standard library only; strict JSON with duplicate-key rejection) plus an independent
re-implementation of the proof's fixed rule that uses **only** the 351 (H) files.

## 3. Strongest results with labels

Labels in **Prompt2 vocabulary** (§12, §13). The repository used its own label names; the mapping is given in the
last column so that nothing is silently upgraded. "take2 assessment" is this audit's recommendation, not a claim made
by the repository.

| # | result (where) | Prompt2 label (take2 assessment) | repository label |
|---|---|---|---|
| S1 | **Main Theorem.** Assume (H). For every n >= 17 there is an IRDCS of length n with every modulus >= 3; for n >= 109 one with every modulus divisible by 3 (`research/P05_PROOF.md` §8) | `PROOF_DRAFT`; take2 recommends upgrading to **`READY_FOR_EXPERT_REVIEW`** (the complete logical chain §1-§8 has been audited by five agent audits A1-A5, two reviewers and this audit; (H) re-verified 2026-09-26). Novelty: **`NO_PRIOR_ART_FOUND`** (re-checked 2026-09-26, §6) hence **`NOVELTY_REQUIRES_EXPERT_REVIEW`** | `PROOF_DRAFT` conditional on (H); `NO_PRIOR_STATEMENT_FOUND_2026-09-25` / `APPARENTLY_NOVEL_PENDING_EXPERT_REVIEW` |
| S2 | **(H):** the 351 certificate files (N3 41..81, M3 109..326, P 17..108), manifest `f0768e6c...ee6f8b` | **`VERIFIED_FINITE_RESULT`** (reconfirmed by four checkers, §4) | `VERIFIED_FINITE_RESULT` |
| S3 | **Corollary 8.1.** For n >= 1, an IRDCS of length n with every modulus >= 3 exists iff n = 11 or n >= 17 | `PROOF_DRAFT` (+ S2) + `VERIFIED_FINITE_RESULT` for n <= 16; the n <= 16 non-existence is also **`PRIOR_ART_FOUND`** (MPS 2009; OEIS A123298 lists a(n) = 0 for n <= 10 and 12..16) — the paper should cite it rather than present it as its own | `PROOF_DRAFT` + `VERIFIED_FINITE_RESULT` |
| S4 | **Theorem A.** N3 (no modulus divisible by 3, modulus 2 allowed) covers exist for every a >= 41 (§6) | `PROOF_DRAFT` (conditional on 41 files of (H)); `NO_PRIOR_ART_FOUND` (not searched specifically) | `PROOF_DRAFT` |
| S5 | **Theorem B / Theorem C.** Every modulus divisible by 3: exists for 98 <= n <= 107 and every n >= 109 (§7, §10.1; `research/P05_M3_THEOREM.md`; 269 files, manifest `a4a2362c...f9b664`) | `PROOF_DRAFT`; **`PRIOR_ART_FOUND` (partial)**: single lengths 129 (MPS 2007/2009, Open Problem (3)/(5)) and 99 (Emanuel 2011) and the one-step three-lane construction are known; the all-n form: `NO_PRIOR_ART_FOUND` | `PROOF_DRAFT`, `PARTIAL_PRIOR_ART` |
| S6 | **M3 characterisation:** all moduli divisible by 3 is possible exactly for n >= 98, n != 108 | "if": S5. "only if": n <= 97 = **`VERIFIED_FINITE_RESULT`** (uncertified: CP-SAT + CaDiCaL + a SAT-free exhaustive lane-mask enumeration whose IRDCS counts for L <= 33 match OEIS A123298 exactly — take2 checked all terms L = 11..33 against the OEIS text entry on 2026-09-26; the repository had compared only L <= 22 with a search snippet; + a hand proof for n <= 49); n = 108 = `EXPERIMENTAL_OBSERVATION` with multi-solver agreement (CP-SAT, CaDiCaL 1.5.3 and 1.9.5, Kissat 4.0.4; no archived DRAT/LRAT). Overall: **`CONJECTURE` backed by strong finite evidence** until n = 108 is certified | "candidate characterisation"; `TWO_SOLVER_FINITE_RESULT` |
| S7 | **N3 existence set** (implicit in the documents, never stated as a result): N3(a) != 0 exactly for a in {34, 36, 37, 38, 39} U [41, inf) | "if": S4 + certificates 34, 36-39 (`VERIFIED_FINITE_RESULT`); "only if" for 11..33, 35, 40: multi-solver (CP-SAT, CaDiCaL, R1's C enumeration), uncertified; a <= 10 trivial, a = 11 from the two known covers (both contain 3, 6, 9). **`CONJECTURE`-grade characterisation, `VERIFIED_FINITE_RESULT` pieces** | not stated |
| S8 | **Runs 9, 6, 3.** For every n >= 327 the constructed cover has moduli 9, 6, 3 at three consecutive positions x in {1, 7, 13}; answers Emanuel 2011 §2.4.0.2 with N <= 327 (`research/PRIOR_ART_AUDIT_2026-09-25.md` §4; `P05_PROOF.md` §10.1) | `PROOF_DRAFT` (the argument is short and correct; take2 confirmed it computationally for n in [327, 5000]); **`NOVELTY_REQUIRES_EXPERT_REVIEW`**, and it depends on reading "using this 963 construction" in the thesis as "containing the run 9, 6, 3" | `PROOF_DRAFT` (novelty unverified) |
| S9 | Size: the constructed covers have O(log^2 n) classes (Prop. 9.1; 255 classes at n = 10^6) | `PROOF_DRAFT` (minor) | `PROOF_DRAFT` |
| S10 | Prop. 6.2 of `P05_M3_THEOREM.md`: among IRDCS of length <= 33, two with disjoint modulus sets and lengths differing by <= 1 exist only for lengths (33, 33) — explains the threshold 98 | `VERIFIED_FINITE_RESULT` (two enumerators agree on counts; counts match OEIS) | "conditional on the enumeration" |
| S11 | **NEW (take2, 2026-09-26): minimum modulus >= 4 for every n >= 17.** Lemma E: lanes mod 2 with **no** single class, E(n) = lift_{2,r}(N3(l)) U lift_{2,r'}(M3(l')); the 3-adic families make mod(N3) and mod(M3) disjoint, so the lifted moduli 2d (d >= 2) are distinct, even and >= 4 (`P05_PROOF.md` Lemmas 2.3-2.6 with q = 2). By Theorems A and B, E(n) exists for every n >= 217. It also exists for 196 <= n <= 215, which additionally uses M3/98-107; only n = 216 (lanes 108, 108) is not reached. For 17 <= n <= 217 a certificate with every modulus >= 4 exists: 193 of the 201 stored P files for 17..217 (303 of 314 for 17..330) already have minimum modulus >= 4 (the CP-SAT search never asked for it; stored P minima reach 60), and the 8 remaining lengths n = 20, 22, 37, 79, 98, 104, 133, 190 were found by CP-SAT in < 20 s in total (`take2/T2-R05_irdcs-min-modulus-3/cert_m4/`). Consequence: **for n >= 1 an IRDCS of length n with every modulus >= 4 exists iff n >= 17** (n = 11 fails: both length-11 covers contain modulus 3), which strictly contains Corollary 8.1 for n >= 17 | **`PROOF_DRAFT`** (take2; conditional on (H) (M3/98-107 is not needed for n >= 217), the stored P files with m_1 >= 4 and the 8 new certificates, all `VERIFIED_FINITE_RESULT`: C, Python and Rust verifiers with `--min-modulus 4` plus take2's literal check); E(n) checked literally for every n in [196, 3000] (only n = 216 not constructible by E; covered by `P/n0216.json`, minimum modulus 10). Novelty: `NO_PRIOR_ART_FOUND` in the sources of §6 (Emanuel 2011 Ch. 5 gives 17 as the least length for minimum modulus 4, consistent) -> **`NOVELTY_REQUIRES_EXPERT_REVIEW`**; needs an independent audit before any use | not in the repository |

**Mathematical assessment by this audit.** I re-read §1-§8 of `research/P05_PROOF.md` line by line. The lane lemma
(2.1-2.6), the separation lemmas (3.1-3.2), the two steps (4.1-4.2) and the inductions (Theorems A and B, including all
three residue rows of the lane-length table and the sharpness thresholds a >= 82, n >= 327) are correct as written. The
reduction of the Main Theorem to (H) is complete: no non-existence result, no solver outcome other than the explicit
certificates, and no unproved lemma is used. I found **no mathematical error**.

## 4. Reproducibility check

Run on 2026-09-26 (~06:28-06:55 UTC) in this container (Python 3, gcc, cargo; 4 shared CPUs), at take2 branch
`claude/adoring-pascal-l81sep`, HEAD `1fd6131`. Total CPU time about 5.5 minutes, single-threaded. Build outputs went
to the session scratchpad; `git status` confirmed that nothing outside `take2/` changed. The Python bytecode caches that
the test runs created (`src/p05/__pycache__/`, and `p04_verify`/`p05_verify` `.pyc` files in `verifiers/__pycache__/`; all
gitignored) were deleted afterwards, so the working tree outside `take2/` is exactly as it was found.

| # | what was run | outcome |
|---|---|---|
| R1 | own checker `take2/T2-R05_irdcs-min-modulus-3/t2r05_independent_check.py --construct-hi 20000` (new code, from the definition) | manifest of (H) = `f0768e6c...ee6f8b` **MATCH**; manifest of the 269-file M3 statement = `a4a2362c...f9b664` **MATCH**; **all 622 certificate files on disk accepted** (header n/family/min_hits, integer entries, m >= 2, 1 <= a <= m, distinct moduli, family predicate incl. 3-adic predicate, literal exactness, >= 2 hits); all 351 (H) files present; fixed-rule construction built from the 351 (H) files **only**: exact P/M3 cover for **every n in [17, 20000]** (0 failures) and at n = 10^5, 10^6, 3^13, 2*10^6+1 with 184, 255, 264, 280 classes (the first three equal the counts stated in `P05_PROOF.md` §9/§11.3); the run 9,6,3 occurs at some position x <= 37 for every n in [327, 5000] (the proof places it at x in {1, 7, 13}). 14 s. |
| R2 | `gcc -O2 -Wall -Wextra verifiers/p05_verify.c`, then the C verifier on all 351 (H) files (`--min-hits 2`, `--min-modulus 2` for N3, 3 for M3/P) | compiles without warnings; **351/351 ACCEPT** |
| R3 | `verifiers/p05_verify.py` (definition mode) on a 20-file sample (N3 41, 55, 67, 81; M3 109, 150, 200, 250, 279, 300, 322, 326; P 17, 18, 30, 50, 75, 97, 105, 108) | **20/20 ACCEPT** |
| R4 | Rust verifier `cargo build --release --offline` (no dependencies; target dir in scratchpad) and `--path-check --family-check --require-normalized` on N3 41..81, M3 109..326, P 17..108, and M3 98..107 | builds in 2.6 s; **41 + 218 + 92 + 10 ACCEPT**, 0 reject |
| R5 | `python3 tests/p05/test_construct.py` | **16 tests OK** (76 s) |
| R6 | `python3 tests/p05/test_verifiers.py` | **23 tests OK** (29 s; includes gcc -Werror and ASan/UBSan builds, malformed-JSON corpus, 100000-certificate stream) |
| R7 | `python3 tests/p05/audit_lemmas.py` | **20 tests OK, 2 skipped** (the 2 optional z3 tests: z3 is not installed here) (87 s) |
| R8 | `python3 tests/p05/audit_thresholds.py --quick --no-disk-min` | **158 checks, 0 failed** (8.6 s) |
| R9 | `python3 tests/p05/audit_hidden.py --quick` | **36 checks, 0 failed** (8.6 s) |
| R10 | `python3 tests/p05/cleanroom_construct.py --hi 2000 --nrandom 10 --out <scratch> --cver <scratch C binary>` | **`ALL_OK`: true** (4.4 s) |
| R11 | **new** SAT-free lane enumerator `take2/T2-R05_irdcs-min-modulus-3/t2r05_m3_lanes.c 30` (written from the definition; enumerates every IRDCS of length L <= 30, then decides M3(n) by the lane decomposition), log `t2r05_m3_lanes_L30.log` | IRDCS counts for **every L = 1..30 equal OEIS A123298**; distinct-modulus-set counts equal the table of `P05_M3_THEOREM.md` §6.3 (e.g. 32 at L = 22, 275 at L = 28, 533 at L = 30); **M3(n) = 0 for every 3 <= n <= 90** (58 s). Reaching n = 108 needs L = 36 (85762 IRDCS by OEIS); this naive enumerator grows ~2x per L, so that was not attempted within the audit budget. |
| R12 | **new** pilot `take2/T2-R05_irdcs-min-modulus-3/t2r05_min_modulus4_pilot.py 3000 20` (ortools CP-SAT, 1 worker) | E(n) built and literally checked for every n in [196, 3000]: 0 failures, not constructible only at n = 216; gaps in 17..330 without a stored m_1 >= 4 certificate: {20, 22, 37, 79, 98, 104, 133, 190}; CP-SAT found all 8 (OPTIMAL, minimum moduli 4, 5, 7, 10, 4, 13, 15, 28); the 8 files are accepted by `p05_verify.c`, `p05_verify.py` and `p05_verify_rs --family-check --require-normalized`, all with `--min-modulus 4` (19.5 s in total). |

**Not re-run (cost or missing tools):** the CP-SAT regeneration of (H) (audit A3, hours); the full mass verification
`results/P05/verification/run_all.sh` (~220 s, only checks the base-first rule already covered by R5); the
non-existence computations (CP-SAT/CaDiCaL for M3(n) = 0, n <= 97 and n = 108; N3 enumerations) — not needed for the
Main Theorem; z3 proofs of A1 (z3 missing). No P05 code (`src/p05`, `verifiers/p05_*`, `tests/p05`, `results/P05`) imports
cypari2 (only `src/p02` does), so the missing cypari2 does not affect T2-R05.

**Verdict:** everything the Main Theorem depends on computationally — the 351 (H) certificates and the arithmetic of
the fixed-rule construction — **reproduces exactly** in a fresh environment, with four independent checkers (C, Python,
Rust, and take2's new checker) plus the repository test suites. `VERIFIED_FINITE_RESULT` for (H) is confirmed.
Caveat unchanged: every checker, including take2's, was written by an instance of the same LLM family.

## 5. Issues found

Severity scale: **BLOCKER** (must be fixed before submission), **MAJOR** (a referee would very likely demand it),
**MINOR**, **INFO**. No issue below is a mathematical error in the Main Theorem.

### 5.1 Logical gaps and unverified steps

| id | severity | issue |
|---|---|---|
| G1 | INFO | **No logical gap found in the Main Theorem chain** (§3 above). The chain uses only Lemmas 2.1-2.6, 3.1-3.2, Props 4.1-4.2, two strong inductions and (H). |
| G2 | MAJOR (for the characterisation only) | **M3(108) = 0 is uncertified.** It rests on CP-SAT (21 s) + CaDiCaL (441 s, one encoding via pysat) + CaDiCaL 1.9.5 / Kissat 4.0.4 on A4's own CNF. The drat-trim-checked DRAT proofs reported by the unmerged A4 re-run (`a4/run3/`) lived in a scratch directory of a finished container and are **lost** (no DRAT, LRAT or CNF file appears in any branch history of the repository, checked 2026-09-26); `P05_STATUS.md` open item 3 ("review and archive") can no longer be done — they must be regenerated. For n <= 97 the SAT-free lane-mask method exists (and take2 re-derived n <= 90 independently, R11). The characterisation "exactly n >= 98, n != 108" is a headline of the abstract; as long as n = 108 is uncertified it must be stated as computational. |
| G3 | MINOR | The N3 non-existence (11 <= a <= 33, 35, 40) is likewise uncertified (CP-SAT + CaDiCaL + R1's C enumeration). Only used to explain why the bases start at 41. |
| G4 | MINOR | The 9,6,3 answer to Emanuel 2011 §2.4.0.2 depends on reading "a length n IRDCS using this 963 construction" as "an IRDCS whose moduli sequence contains 9, 6, 3". take2 did not re-read the thesis page; the argument itself is correct under that reading (and confirmed for 327 <= n <= 5000). |
| G5 | INFO | Non-existence for n <= 16 (the "only if" of Corollary 8.1) is presented as the repository's own enumeration; it is also in MPS 2009 / OEIS A123298 (zeros for n <= 10, 12..16) — cite it. |

### 5.2 What a hostile referee would attack

| id | severity | attack | suggested answer |
|---|---|---|---|
| H1 | MAJOR | "The method is routine: lane lifting is the classical refinement/splitting construction of natural exact covering systems (Znám; Porubský; Berger-Felzenbaum-Fraenkel), doubling and the mod-3 three-lane step are MPS's. What is new?" | Cite that literature explicitly (the draft cites **none** of it — only 7 references, all IRDCS-specific; the author names here are pointers from memory, and the exact bibliographic details must be checked). State honestly that the new ingredient is the pair of 3-adically separated families closed under both steps, plus the certified bases, and that the value is the **complete answer to a posed open question**, not a new technique. |
| H2 | MAJOR | "The proof depends on 351 machine-found certificates (lengths <= 326, up to 58 classes); all checkers were written by one LLM family." | Ship the certificates as a supplementary file in MPS compact notation (one line per certificate), give a 20-line reference checker in the paper, and ideally a **Lean proof** that checks (H) inside the kernel (see 5.5). Point out that (H) is also sufficient-but-not-minimal (349/348-file minimal subsets exist). |
| H3 | MINOR | "Why is the base range so large? Can the certificate set be reduced?" | §7 of the proof already shows K = 109 and L = 41 are forced for this form of induction (given the uncertified non-existence results). Optional: a smaller certificate set via other lane assignments (`P05_PROOF.md` §10.3: about 194 M3 files). |
| H4 | MINOR | "Significance: Q2 is a low-profile question from an MO list of computational problems." | Frame it with MPS's questions on moduli (least modulus arbitrarily large; odd moduli; divisibility by k) and Emanuel's Chapter 5 (least length for each minimum modulus M); present the divisible-by-3 characterisation and the N3 existence set as companion results. A modest note-level contribution; see §9. |
| H5 | MINOR | "Definition ambiguity (MO does not exclude modulus 1; 'incongruent')." | Already handled (`P05_PROOF.md` §1; audit A5 §2) — keep one sentence. |
| H6 | INFO | "Corollary 8.1 uses an enumeration" | cite MPS 2009 / OEIS (G5). |
| H7 | MAJOR | "Your theorem is far from sharp. Your own P certificates for n <= 330 have minimum moduli up to 60, and Emanuel (2011, Ch. 5) found least modulus M at length about 4M - 3. Why stop at 3? What about m_1 >= 4?" | **Answered cheaply by take2 (S11): minimum modulus >= 4 for every n >= 17**, by a two-line lemma (both lanes mod 2 lifted from N3 and M3) plus 8 new small certificates. The paper should state this stronger form, and it should say that minimum modulus >= M for all large n (M >= 5) and MPS's question (least modulus arbitrarily large) stay open. The 3-adic method does not reach them without new families. |

### 5.3 Overclaims, unsupported or non-standard labels

| id | severity | issue |
|---|---|---|
| L1 | MINOR | The repository uses labels outside Prompt2 §12-§13: `TWO_SOLVER_FINITE_RESULT`, `NO_PRIOR_STATEMENT_FOUND_2026-09-25`, `APPARENTLY_NOVEL_PENDING_EXPERT_REVIEW`, `PARTIAL_PRIOR_ART`, `NOT_READY_FOR_PUBLIC_SOLVED_CLAIM`, `SOUND_WITH_MINOR_ISSUES`, "candidate characterisation". Mapping used in take2: §3 table. None is an overclaim; if anything the repository **under**-labels the Main Theorem (it never uses `READY_FOR_EXPERT_REVIEW`, which the chain now merits). |
| L2 | MINOR | "Three independently written verifiers" (abstract of the paper draft): independence is of code and algorithms only; all authors are instances of the same LLM (the draft says so in §10.8 — keep the caveat next to the claim). |
| L3 | INFO | "The 3-adic separation appears to be new" — keep as `NOVELTY_REQUIRES_EXPERT_REVIEW`; do not strengthen (see H1). |
| L4 | INFO | No overclaim of "SOLVED" was found anywhere; `RESEARCH_STATUS.md` says "candidate solution", which is acceptable. |

### 5.4 Stale statements and inconsistencies between documents

| id | severity | issue |
|---|---|---|
| S1 | MINOR | `research/P05_STATUS.md`: "Owner: the session on branch `claude/optimistic-euler-em45dv` ... Other sessions work on P02 and P04; do not duplicate" — stale (the P05 session is dormant since 2026-09-24; its branch is fully merged; P02 was stopped 2026-09-26). The ownership line should be superseded by take2 (T2-R05) — take2 must not edit it, so this audit records it here. |
| S2 | MINOR | Audit A1 calls its own verdict `SOUND_WITH_MINOR_ISSUES` (`P05_AUDIT_LEMMAS.md` line 3), while `P05_PROOF.md` §13, `P05_STATUS.md` and the paper draft report "A1 `MINOR_ISSUES`". Cosmetic. |
| S3 | MINOR | `P05_STATUS.md` open item 3 and `P05_PROOF.md` §10.2 refer to DRAT proofs in scratch `a4/run3/` "until reviewed and archived" — that scratch directory no longer exists (G2). |
| S4 | MINOR | Early ledger lines for M3/N3 INFEASIBLE carry the note "single-solver side result ... not independently reproduced"; they are superseded by later CaDiCaL lines (append-only design). A reader of the ledger alone sees contradictory notes. |
| S5 | INFO | `src/p05/construct.py` (base-first rule, uses all 622 files) differs from the proof's fixed rule (uses exactly (H)); the 10^5 mass verification is of the base-first rule. The documents say so consistently; the paper should present only the fixed rule. |
| S6 | INFO | The mass verification ran on a dirty working tree (`results/P05/verification/README.md`), although the files it used were unchanged. |
| S7 | INFO | `P05_PROOF.md` §11.3 scratch scripts live in a vanished scratch path; they survive only verbatim in the Appendix (reproducible by copy-paste). |
| S8 | INFO | Openness dates: all documents say "open as of 2026-09-25"; re-confirmed 2026-09-26 (§6). The prior-art audit's "optionally query zbMATH" item is now done (§6). |

### 5.5 Formalisability (Lean 4 + Mathlib)

Everything the Main Theorem needs is elementary and finite, so a **complete formal proof is realistic**:
* Lemma 2.1 (lanes; `Nat` division/mod, `Finset.filter` cardinalities), Lemma 2.3 (lane lemma: an explicit bijection
  between two filtered `Finset`s), Cor. 2.4, Lemma 2.5, Lemma 2.6 (assembly of a partition), Lemmas 3.1/3.2 (only
  divisibility by 3, no valuations needed), Props 4.1/4.2, Theorems A/B (`Nat.strong_induction_on`) and the Main
  Theorem: straightforward, estimated 800-1500 lines.
* (H): a Boolean checker `checkCover` with a soundness lemma, then `decide` on 351 concrete lists (about 6.6 million
  mod operations in total; Lean 4's kernel has GMP-accelerated `Nat` literals, or `native_decide` with its extra
  trust assumption).
* Corollary 8.1 non-existence for n <= 16: small exhaustive `decide`.
* Harder: M3(108) = 0 (SAT-scale); possible via an LRAT certificate checked by Lean's verified LRAT checker (the
  `bv_decide` infrastructure), but not needed for the Main Theorem.
Nothing is formalised today; no Lean toolchain is installed in this container (installing Mathlib's ~5 GB cache was
out of scope for this audit).

### 5.6 What the manuscript lacks (between `research/P05_PAPER_DRAFT.md` and a submittable paper)

1. **Form.** It is a 1360-line Markdown document with repository paths, agent-audit IDs (A1-A5, R1-R3), label tables
   and verbatim scripts in the main text, and "(a candidate theorem)" in the title. A submission needs a LaTeX
   manuscript of about 6-10 pages: theorem statements, the ~3-page human proof, a computer-assisted-part section
   (what is checked, how, hashes), and a data availability statement.
2. **Bibliography.** Only 7 external items. Missing (pointers from memory; verify every entry before citing): Erdős (1950) covering systems; the exact covering / disjoint
   covering literature (Mirsky-Newman / Davenport-Rado, Znám, Porubský-Schönheim survey, Berger-Felzenbaum-Fraenkel,
   Simpson, Fraenkel-Simpson); the minimum-modulus problem (Hough 2015; Balister-Bollobás-Morris-Sahasrabudhe-Tiba);
   the Surveys in Combinatorics 2024 chapter "Erdős covering systems"; the 2025-2026 distinct-covering papers of §6 for
   context.
3. **Supplementary data.** The 351 (+10) certificates in a stable archive (Zenodo DOI or journal supplement), in MPS
   compact notation, with the manifest hashes; a minimal standalone checker.
4. **Authorship/AI disclosure.** No author list; journal policies require disclosure of AI assistance and a human
   author who takes responsibility. This is a human decision (the repository owner), not something an agent can do.
5. **Expert contact.** G. Myerson (who posed Q2) has not been contacted; that is also the cheapest remaining novelty
   check.
6. **Scope decisions.** Whether to include the divisible-by-3 characterisation (needs G2 fixed or explicit
   "computational" wording), the N3 existence set, the 9,6,3 remark (needs G4), and the size bound.

## 6. Current literature / open status (dated, with URLs)

All accessed **2026-09-26, 06:35-06:45 UTC**, from this container.

| source | URL | what it shows |
|---|---|---|
| MathOverflow 462981, answer 499017 (G. Myerson, community wiki) | https://mathoverflow.net/questions/462981/open-problems-which-might-benefit-from-computational-experiments (fetched with curl, HTTP 200, 205371 bytes, SHA-256 `4ebc4286efef0a06d770f66abddb93ab8f1a5f019116916e5ed72dc0123a900e`; WebFetch is blocked for mathoverflow.net) | "Second question: Is it true that, for every n >= 17, there is a cover of length n with m_1 >= 3?" is listed **with no update or answer**. Only Q3 (update 9 Aug 2026) and the heft question (update 16 Aug 2026) have updates. Answer last edited "Aug 17 at 6:04"; a single comment (Myerson, 2026-08-09) about Q3. **Q2 is publicly open as of 2026-09-26.** MO's definition: "m_1 < m_2 < ... < m_r", every integer 1..n satisfies exactly one congruence, each congruence satisfied by at least two of 1..n (modulus 1 is not excluded explicitly; irrelevant for Q2 since m_1 >= 3). |
| OEIS A123298 (number of IRDCS of length n) | https://oeis.org/A123298 (text format via `https://oeis.org/search?q=id:A123298&fmt=text`) | Last changed Sep 04 2023. Terms 0 (x10), 2, 0 (x5), 4, 6, 18, 14, 26, 84, 88, 46, 176, 380, 812, 844, 1770, 2164, 5554, 9244, 25384, 62092, 68176, 85762, 304892, 855072 (n = 1..38). **Matches the repository's enumeration for every L <= 33** (`P05_M3_THEOREM.md` §6.3). No mention of minimum modulus. |
| OEIS search for the min-modulus->=3 counts 4, 6, 18, 14, 24, 80, 86, 46 (n = 17..24, from audit A5) | https://oeis.org/search?q=4%2C6%2C18%2C14%2C24%2C80%2C86%2C46 | **No results** — no OEIS sequence for IRDCS with minimum modulus >= 3 (a possible small OEIS contribution). |
| zbMATH Open API | https://api.zbmath.org/v1/document/_search?search_string=%22restricted%20disjoint%20covering%22 ; `ci:1209.11032` ; `ci:1291.11004` | Only two documents use the term: MPS 2009 (Zbl 1209.11032; review by Š. Porubský: "one open problem asks whether the smallest modulus of an IRDCS can be arbitrary large") and Emanuel 2012 (Zbl 1291.11004). MPS 2009 is cited only by Emanuel 2012; Emanuel 2012 has no citing document. (This closes the repository's open item "optionally query zbMATH".) |
| Semantic Scholar Graph API | https://api.semanticscholar.org/graph/v1/paper/DOI:10.1016/j.disc.2009.02.002/citations | MPS 2009: 1 citation (Emanuel 2012). Emanuel 2012: 0. |
| Crossref | https://api.crossref.org/works/10.1016/j.disc.2009.02.002 , https://api.crossref.org/works/10.1515/integers-2012-0038 | is-referenced-by-count = 0 for both. |
| OpenAlex | https://api.openalex.org/works/doi:10.1016/j.disc.2009.02.002 | MPS 2009 cited_by_count 0; Emanuel 2012 cited_by_count 1 (the citing work could not be listed: the anonymous daily API budget was exhausted; Semantic Scholar/zbMATH/Crossref show no citing work). |
| arXiv full-text search "disjoint covering" | https://arxiv.org/search/?query=%22disjoint+covering%22&searchtype=all | 15 results, none on IRDCS / covers of intervals. Newest adjacent item: arXiv:2603.26043 (Y. Hashimoto, Mar 2026), disjoint covering systems of **Z** with one repeated modulus. |
| arXiv search "restricted covering" | https://arxiv.org/search/?query=%22restricted+covering%22&searchtype=all | 8 results, none relevant. (The arXiv export API returned HTTP 406 through the proxy.) |
| Web search (5 queries) | — | Adjacent 2025-2026 work on covering systems of **Z** with distinct moduli: arXiv:2607.19029 (minimum modulus 7, lcm 10080), arXiv:2605.18644 (moduli with prime divisors 2, 3, 5), arXiv:2606.05251 (second smallest modulus), arXiv:2506.11359 (Dalton-Jones, non-existence intervals), J. Klein, Integers 26 (2026) #A38; Klein-Koukoulopoulos-Lemieux (Zbl 1544.11010). None concerns covers of [1, n] or Q2. |
| GitHub `Aperturesurvivor/irdcs-divisible-by-4` | https://github.com/Aperturesurvivor/irdcs-divisible-by-4 | Still only the Q3 (k = 4) certificate; explicitly does not address Q2 or Q1. |

**Conclusion.** No 2025-2026 paper, preprint, MO update or repository solves Q2, supersedes the repository's result, or
anticipates the 3-adic N3/M3 recursion, the all-n divisible-by-3 statement, the characterisation, or the 9,6,3
observation. The labels `NO_PRIOR_ART_FOUND` (as of 2026-09-26) and `NOVELTY_REQUIRES_EXPERT_REVIEW` stand for S1, S4,
S5 (all-n form), S6, S7, S8. Per Prompt2 §12 this is negative evidence only. **Still not searched:** MathSciNet (no
access), Google Scholar (no API), the journal version of MPS 2009 (paywalled; the preprint, IWOCA 2007 and Emanuel 2011
agree), and the full text of Emanuel 2011 outside the chapters read on 2026-09-25 (take2 did not re-read the thesis).
Residual risk: an unpublished or thesis-level result by Myerson's group; the natural and cheapest mitigation is to ask
G. Myerson directly (he posed Q2 and supervised Emanuel).

## 7. Publishable partial results and gaps

Tier letters follow Prompt2 §3. All of P1-P4 belong in **one** short paper. None is worth a separate paper, apart from the
optional formalisation paper P7.

| id | result | tier | status | missing before submission |
|---|---|---|---|---|
| P1 | **Main Theorem**: an IRDCS with every modulus >= 3 exists for every n >= 17 (complete answer: iff n = 11 or n >= 17). With take2's S11 it becomes: **every modulus >= 4 for every n >= 17** (iff n >= 17) | **A** for MO Q2 | math chain complete and audited; (H) reproducible | (a) human expert review; (b) independent audit of S11 (Lemma E + 8 certificates) before the stronger form is used; (c) LaTeX manuscript (§5.6); (d) certificate archive with DOI; (e) human author + AI disclosure; (f) optional Lean proof |
| P2 | Every modulus divisible by 3: exists for 98..107 and all n >= 109; characterisation "iff n >= 98, n != 108" | B/C (partial prior art: n = 99, 129 and the one-step construction) | "if": `PROOF_DRAFT`; "only if": uncertified at n = 108 | a DRAT/LRAT certificate or a SAT-free L = 36 enumeration for n = 108 (G2); otherwise state it as a computational result; cite MPS07/MPS09/Emanuel 2011 prominently |
| P3 | N3 existence set {34, 36..39} U [41, inf) (no modulus divisible by 3) | E (lemma) | "if" proved; "only if" uncertified | certify 11 <= a <= 33, 35, 40 (small SAT instances), or state as computational |
| P4 | Runs 9, 6, 3 for every n >= 327 (Emanuel 2011 §2.4.0.2) | E (remark) | `PROOF_DRAFT` | confirm the thesis wording (G4); ask Myerson |
| P5 | Size bound O(log^2 n) classes; explicit construction | E (remark) | `PROOF_DRAFT` | nothing (optional) |
| P6 | OEIS contributions: (i) new sequence "number of IRDCS of length n with least modulus >= 3" (0 x10, 2, 0 x5, 4, 6, 18, 14, 24, 80, 86, 46 for n = 1..24, from audit A5's enumeration; OEIS search found no match); (ii) possibly "least modulus >= 4" counts | C (census, minor) | data exist for n <= 24 | extend terms with an enumerator (L <= 33 took ~20 min in A4); OEIS submission is a human account action |
| P7 | Lean 4 formalisation of P1 (lemmas + certificate check by `decide`) | formal verification (Prompt2 §14) | not started | a session with a Lean toolchain; about 1-2 k lines; would make P1 `FORMALLY_VERIFIED` and could be a separate short ITP/CPP-style note or an appendix |
| P8 | (not a result) natural follow-ups: least modulus >= M for all large n (M >= 5); odd IRDCS for all large n (Emanuel 2012's question) — which, by the 2-adic analogue of Lemma E (families "odd", "2 mod 4", "0 mod 4"), would also give **every modulus divisible by 4 for all large n**, strengthening the one-certificate answer to MO Q3 | B if achieved | idea only | a scouting pass. Needs a closed system of families; take2 saw no cheap one for M >= 5 |

## 8. Bottleneck

The bottleneck is **not** mathematical or computational. The theorem, its certificates and its reproduction are done.
The remaining steps are **human-gated publication steps**:
1. no human expert has read the proof (G. Myerson is the natural and cheapest reader and also the best novelty oracle);
2. authorship and AI-use disclosure have not been decided, so an arXiv/journal submission cannot start (arXiv also
   needs an endorsed submitter);
3. the manuscript exists only as a 1360-line internal Markdown dossier (§5.6).

Secondary, agent-doable bottlenecks:
- the characterisation's n = 108 case (and the N3 non-existence) lack archived certificates (G2, G3);
- the m_1 >= 4 strengthening (S11) needs an independent audit;
- no formal proof.

**Priority risk.** Myerson's MO list is being worked by AI-assisted readers: Q3 was answered with OpenAI Codex (July
2026, posted 9 Aug 2026), and the heft question by two readers within 24 h (Aug 2026). An independent public solution of
Q2 at any time is plausible. **Time to a public, dated record (arXiv preprint or MO update) is the dominant risk to the
return.**

## 9. Expected return

This is the qualitative form of Prompt2 §2. No fake numbers are used.
* **Probability of a new result:** high. The answer is complete, correct as far as six agent reviews can tell, and
  reproducible. No prior statement exists in any source searched up to 2026-09-26 (MPS 2007/2009, Emanuel 2011/2012,
  MO, OEIS, zbMATH, Semantic Scholar, Crossref, arXiv). Residual risks: an unpublished result in Myerson's group, or an
  independent public solution first (§8).
* **Mathematical value:** modest. It settles a specific question from an MO list with an elementary method: lane
  lifting and doubling are known, and the 3-adic families are new but simple. The companion results add some value
  (all-n divisible-by-3 characterisation, N3 set, m_1 >= 4, the answer to Emanuel's 9,6,3 question). No broader theory is
  opened.
* **Publication potential:** good for a short note (6-10 pp.). Realistic venues: *Integers* (where Emanuel 2012
  appeared), *Discrete Mathematics* (MPS 2009), *Journal of Integer Sequences* (OEIS link). The *American Mathematical
  Monthly* is a stretch. An MO update is a near-certain public record.
* **Verification strength:** very high. The proof is short and human-checkable, the certificates are explicit and
  small, four independent checkers accept them, a regeneration from scratch succeeded, and a Lean formalisation is
  feasible.
* **Remaining cost:** low. The work left is a few agent sessions (manuscript, certificates, optional Lean) plus human
  decisions. Compute is negligible.
* **Overall: MEDIUM expected return, with the best return per remaining effort in the take2 portfolio.** The chance of
  a publication is high, the paper is modest, and the cost is low. The expected value falls over time because of
  priority risk, so it should be finished quickly rather than extended. Only P8 could raise the value substantially, and
  P8 is speculative.

## 10. Recommendation and concrete next steps

**Recommendation: `ACTIVE_PUBLICATION_WORKFLOW`.** take2 takes over the publication workflow of repository P05 inside
`take2/T2-R05_irdcs-min-modulus-3/`. The P05 session has been dormant since 2026-09-24 and its branch is merged.
take2 must not do more discovery on the headline question.

Proposed label change (for the dashboard): Main Theorem `PROOF_DRAFT` -> **`READY_FOR_EXPERT_REVIEW`**. It is not
`READY_FOR_SUBMISSION` until steps 1-3 below are done.

1. **Human, now.** Decide authorship and AI disclosure. Email G. Myerson a two-page summary with a link to the
   certificates. Ask whether Q2 is known to be solved, how the thesis's "963 construction" question should be read, and
   whether he will comment. This is the cheapest expert review and novelty check, and it also creates a dated record.
2. **Agent, about 1 session.** Independently audit take2's S11 (Lemma E, the literal checks for n in [196, 3000], and
   the 8 certificates in `cert_m4/`). If it holds, state the Main Theorem as "every modulus >= 4 for every n >= 17" (this
   implies Q2 and Cor. 8.1 for n >= 17). Build the (H4) manifest: the P files with m_1 >= 4 for 17..217 plus `cert_m4/`.
3. **Agent, 1-2 sessions.** Write the LaTeX manuscript in `take2/T2-R05_irdcs-min-modulus-3/paper/` (Prompt2 §15
   layout: theorem, human proof, computer-assisted part, verification procedure, environment, prior work, novelty).
   About 8 pages, with the missing bibliography of §5.6(2), the certificates in MPS compact notation as a supplement, a
   30-line reference checker, and SHA-256 manifests. Leave out all agent-audit machinery.
4. **Agent, cheap.** Certify the non-existence side, or downgrade its wording. Write an independent CNF for M3(n)
   (n <= 97, n = 108) and N3(a) (11..33, 35, 40). Run the installed `cadical` 1.7.3 with proof output, check with
   drat-trim or lrat-trim built from source in the scratchpad (never system-wide), and archive the compressed proofs
   with hashes. Alternative for n = 108: a pruned SAT-free enumeration of all IRDCS of length 36, whose count must equal
   OEIS A123298(36) = 85762 (take2's naive enumerator reached L = 30 in 58 s, R11).
5. **Agent, optional, high trust value.** Formalise P1 in Lean 4 + Mathlib (§5.5), in a session with a Lean toolchain.
6. **Human.** Post an arXiv preprint (endorsed account), then an MO answer or community-wiki update that links it. Submit
   to *Integers* or *Discrete Mathematics*. Optionally submit the OEIS sequence of P6.
7. **Optional scouting, time-boxed.** P8: odd IRDCS for all large n (which would give "every modulus divisible by 4 for
   all large n") and least modulus >= 5 for all large n. Only pursue these if a closed family system appears quickly.
   Do not delay steps 1-6 for them.

Housekeeping: take2 must not edit `research/P05_STATUS.md` (stale owner line, S1). The take2 dashboard should record
that T2-R05 now owns the P05 publication workflow.

---

## Post-referee fixes (appended 2026-09-26, about 12:00 UTC; take2 publication-workflow agent)

This note is appended; nothing above it was edited. It records how the findings of `REFEREE_2026-09-26.md` (§10,
F1-F11) and item 6 of its §11 were handled. **Current labels:** the Main Theorem (S1) and S11 are `PROOF_DRAFT`,
**`READY_FOR_EXPERT_REVIEW`**, not `READY_FOR_SUBMISSION`; novelty is **`NOVELTY_REQUIRES_EXPERT_REVIEW`**; (H) and
(H4) are `VERIFIED_FINITE_RESULT`.

* **F2 (S11 rests on more than (H)).** S11 is conditional on **(H4)**: N3 41..81 and M3 109..326, plus one direct
  certificate with every modulus >= 4 for each 17 <= n <= 216. That is 459 files, 114 of them outside (H). The manifest
  `b714ca56249e5a09366edb92cfc5ebdd08528b5498a3c19665119ba1e1c596eb` was recomputed from the files by `h4_manifest.py`
  and by a coreutils one-liner, and both match. `MANIFEST_H4.md` gives the exact hashing convention. The descriptions
  "a two-line lemma plus 8 new small certificates" in row S11, §5.2 H7 and §7 P1 above understate this dependency; read
  them together with this note.
* **F3.** The check of S11 from (H) alone (E(n) for n >= 217) is the referee's C8, C11 and C14, not
  `independent_check/`, which used the base-first construction.
* **F4.** `certs_m4_v2/` holds copies of the 8 `cert_m4` files with `"min_modulus": 4`, `"family_label": "P4"` and
  solver provenance. `"family"` stays `"P"` because the Rust verifier accepts only P/N3/M3 there. The classes are
  unchanged and the originals are untouched. A re-run of the pilot's CP-SAT model (OR-Tools 9.15.6755, 1 worker, 20 s,
  default seed) returned identical class lists for all 8 lengths. The C, Python and Rust verifiers accept the copies at
  `--min-modulus 4`. (H4) with the copies is (H4-v2) = `aaaf3d0a9411779458cac596efbb43599887671414b2bf92542805586ecba516`.
* **F5 (erratum to row S11).** For "E(n) ... also exists for 196 <= n <= 215" read **195 <= n <= 215**: E(195) uses
  M3/98 on the odd lane and N3(97) on the even lane (referee C9). E(n) is not constructible exactly for n <= 194 and
  n = 216 (C10).
* **F6 (erratum to §4 R12).** For "CP-SAT found all 8 (OPTIMAL, minimum moduli 4, 5, 7, 10, 4, 13, 15, 28)" read
  "CP-SAT found all 8 (feasible; status OPTIMAL for a model without objective; the minimum moduli 4, 5, 7, 10, 4, 13,
  15, 28 are incidental, not optimised)".
* **F7, F8, F10** are handled in the LaTeX draft `paper/main.tex`. S11 is the headline and (H4) is used throughout. The
  minimum-modulus->=3 statement is a corollary, with n = 11 given by the explicit 5-class cover. The n <= 16
  non-existence is cited as prior art (MPS 2009, OEIS A123298), with the repository's enumerations as a re-check. The
  manuscript separates the theorem, the human proof, the computer-assisted part, verification, environment, prior work
  and novelty (Prompt2 §15). Scope decision: `paper/README.md`.
* **F1, F9, F11: unchanged.**
  * Human expert review, the authorship and AI-disclosure decision, the DOI archive and a formal proof are still open.
  * Novelty stays `NOVELTY_REQUIRES_EXPERT_REVIEW`.
  * The characterisation (n = 108) is not claimed in the manuscript. It appears there only as an open question, with an
    explicit "uncertified solver runs" caveat.
* The T2-R05 `README.md` was updated accordingly: (H4) is pinned, F5 and F6 are applied, the referee report is linked,
  and the labels are current.
* **Prior-art addendum (2026-09-26, about 12:40 UTC, found while writing `paper/main.tex`).** Emanuel's thesis
  (Macquarie 2011, §2.4.0.3, "IRDCS using only even moduli that aren't doublings", pp. 32-33 of the figshare PDF, SHA-256
  `0d1f003a...a980c8`) shows the following. An IRDCS whose moduli are all even and different from 2 splits into two
  IRDCS with disjoint sets of moduli, formed by the classes with odd and with even least element, halved, of lengths
  (n, n) or (n, n + 1). The first such IRDCS has length 66. This is Lemma E in its general form, as a decomposition, so
  the two-lane step is **`PRIOR_ART_FOUND`**. What remains new (no prior statement found) is the use of the N3/M3
  families to make the disjointness automatic at every length, and the all-length statement S11. S11 novelty stays
  `NOVELTY_REQUIRES_EXPERT_REVIEW`. `paper/main.tex` (Remark 4.4, §10) credits Emanuel.
