# T2-R01 (Baillie–PSW pseudoprime) — take2 audit

Take2 ID: **T2-R01** (= repository P01). Naming rules: `take2/README.md`. Governing program: `Prompt2`.
Auditor: take2 audit agent (wave A2), 2026-09-26. This is a light audit: the repository never ran a research campaign on
this problem, only a 2026-09-24 triage.
Status of this file: COMPLETE (2026-09-26). Recommendation: **PARKED** (§10).

## 1. Frozen problem statement

Frozen from `prompts/P01_BAILLIE_PSW_PSEUDOPRIME.md` and `research/P01_BAILLIE_PSW/README.md`. This audit does not change it.

* Find an **odd composite** n > 1 that passes both parts of the standard Baillie–PSW (BPSW) test:
  1. **Strong probable prime to base 2.** Write n − 1 = d·2^s with d odd. Pass iff 2^d ≡ 1 (mod n), or
     2^(d·2^r) ≡ −1 (mod n) for some 0 <= r < s.
  2. **Strong Lucas probable prime, Selfridge Method A.** Take the first D in 5, −7, 9, −11, 13, … with Jacobi(D, n) = −1.
     A perfect square n is rejected. If some earlier D gives Jacobi(D, n) = 0 with |D| != n, then n has a proper factor
     and is rejected. Set P = 1 and Q = (1 − D)/4. Write n + 1 = d·2^s with d odd. Pass iff U_d ≡ 0 (mod n), or
     V_(d·2^r) ≡ 0 (mod n) for some 0 <= r < s.
* **Acceptance** (prompt "Deliverable"; FrontierMath Open Problems format): two factors y, z > 1 with n = y·z odd, and
  two independent exact implementations both accept BPSW for n.
* **Scope caveat.** "BPSW" has several published variants: the standard (strong) Lucas test used here; the
  "almost extra strong" and "extra strong" Lucas tests; and the strengthened test of Baillie–Fiori–Wagstaff (2021). A
  pseudoprime for one variant need not be one for another. T2-R01 means the **standard strong-Lucas / Method A**
  version, which is also what the repository verifiers implement.

## 2. What exists (file map)

All paths are relative to the repository root. The audit modified none of them.

| area | files | contents (audit reading) |
|---|---|---|
| task | `prompts/P01_BAILLIE_PSW_PSEUDOPRIME.md` (44 lines) | mission; required first work (two independent verifiers, cross-checks, unit tests, openness gate); research routes A–G; certificate format |
| dossier | `research/P01_BAILLIE_PSW/README.md` (1.9 KB, "status checked 2026-09-23") | exact target; A217255 seed terms; 3 sources (FrontierMath/Samaritan page, OEIS A217255, Baillie–Wagstaff 1980). No research notes beyond this |
| triage | `research/TRIAGE_2026-09-24.md`, the "P01" subsection and the score table (rows "P01 SG3" and "P01 SG4") | chance of success estimated at about 0.1% or less; the Pomerance / Chen–Greene route re-derived and judged infeasible (expected solution count 2^−24 to 2^−265 for y <= 199); a "secondary result" on semiprimes; four literature leads |
| status | `RESEARCH_STATUS.md` (line 19: "triaged 2026-09-24; not pursued"); `README.md` line 19; `research/P11_FRONTIER_SCOUT/README.md` | one-line mentions only |
| code | `src/p01/bpsw_a.py` (pure-Python ints, U/V doubling ladder); `src/p01/bpsw_b.py` (pure Python, Stein-style Jacobi, Newton square test, **2×2 matrix powers** for U_k and V_k); `src/p01/bpsw_c.c` (C99 + `__int128`, n < 2^63, V-only Montgomery ladder, `scan N` mode with a prime sieve); `src/p01/verify_certificate.py` (JSON certificate: ACCEPT only if **both** A and B accept; A/B disagreement gives ERROR; gmpy2 is informational only); `src/p01/test_bpsw.py` (unit and regression tests) | three verifiers that share no code, plus a certificate checker. There is **no search or generator code** in the repository: the triage probe code (the Chen–Greene pool measurement and the semiprime check) stayed in the 2026-09-24 session scratchpad and is lost |
| results | none (`results/` has no P01 folder) | — |
| other branches | `origin/main` and the branches `claude/optimistic-babbage-asvdof`, `claude/gracious-meitner-rgc4mg` and `claude/practical-noether-655iz3` hold the same 8 P01 files; checked with `git ls-tree`, 2026-09-26 | no hidden P01 work |

## 3. Strongest results with labels

| # | result | label | comment |
|---|---|---|---|
| R1 | Three independent exact BPSW verifiers (A: Python, U/V ladder; B: Python, matrix powers; C: C with 128-bit arithmetic) agree with each other and with gmpy2 on all odd n <= 10^6. They reproduce OEIS A001262 (first 16 terms) and A217255 (first 10 terms), and accept all primes tested | VERIFIED_FINITE_RESULT (engineering; re-run by this audit, §4) | a useful, well-tested checking tool; it has no research value by itself |
| R2 | No composite n <= 10^8 passes BPSW (C scan; re-run by this audit) | VERIFIED_FINITE_RESULT, but **PRIOR_ART_FOUND**: long known, and entirely subsumed by the verification to 2^64 (§6) | a sanity check only |
| R3 | Re-derivation of the Pomerance / Chen–Greene heuristic route (products of an odd number of primes p ≡ 3 or 27 mod 40, with D = 5), and measured "consistent prime pools" giving an expected solution count of 2^−24 (y = 31) down to 2^−265 | EXPERIMENTAL_OBSERVATION (heuristic, and the probe code is **not in the repository**, so it cannot be reproduced) | supports the "infeasible" verdict; it is not a publishable result |
| R4 | "No BPSW n ≡ ±2 (mod 5) with exactly two prime factors has a factor p <= P0" (triage "best secondary result") | unlabelled in the source. This audit rates it at most EXPERIMENTAL_OBSERVATION: P0 is **not stated**, the code is not in the repository, and the triage itself notes that the run used BPSW-based rather than proved primality | see Issue I3. Its mathematical content is a routine finite check (§7) |

No Tier A–E result exists for T2-R01.

## 4. Reproducibility check (run by this audit, 2026-09-26)

All runs were single-threaded. To avoid writing into the repository or the system temp directory, they used
`TMPDIR=<scratchpad>` and `PYTHONDONTWRITEBYTECODE=1`. Afterwards, `git status --porcelain src/` was empty.

| command (cwd `src/p01/`) | result | time |
|---|---|---|
| `python3 test_bpsw.py` | `exhaustive lists: spsp(2)=16, strong-Lucas(Selfridge A)=12, both=0` / `ALL P01 TESTS PASSED` | 2.1 s |
| `python3 test_bpsw.py --long` (exhaustive to 10^6) | `spsp(2)=46, strong-Lucas(Selfridge A)=58, both=0` / `ALL P01 TESTS PASSED` | 12.9 s |
| `bpsw_c scan 10000000` (the binary compiled by the test, in the scratchpad) | `spsp2=162 slpsp=178 both=0 primes_failing=0` | 2.3 s |
| `bpsw_c scan 100000000` | `spsp2=488 slpsp=505 both=0` | 26 s |
| independent gmpy2 re-enumeration to 10^7 (`is_strong_prp(n,2)`, `is_strong_selfridge_prp(n)`, composites only) | 162 and 178; **identical lists** to the C scan | ~10 s |

What the tests cover (read in `test_bpsw.py`):
* the Jacobi symbol against gmpy2;
* U/V values against the defining recurrence;
* the OEIS lists;
* primes pass;
* edge cases: squares, small factors, products of 80-bit and 90-bit primes;
* random agreement with `gmpy2.is_bpsw_prp`;
* the C implementation, on the OEIS terms and a few 61–63-bit numbers;
* the certificate logic, including mutation tests, malformed JSON and a stubbed accept path. The stub is needed
  because no real accept instance is known.

The count spsp(2) < 10^8 = 488 agrees with the classical Pomerance–Selfridge–Wagstaff table (recalled, not re-fetched).

## 5. Issues found (hostile reading)

* **I1 (stale description, minor).** `research/TRIAGE_2026-09-24.md` describes the second verifier as "a PARI verifier
  (2x2 Lucas matrices)". The code in the repository is `bpsw_b.py`, which is **pure Python** (2×2 matrices without
  PARI), plus a third C verifier. `RESEARCH_STATUS.md` correctly says "three independent BPSW verifiers". This does
  no harm, since the repository verifiers need neither PARI nor cypari2 and run as they are, but the triage text
  is inaccurate.
* **I2 (lost probe code).** The two quantitative triage claims (the Chen–Greene pool sizes and the expected counts
  2^−24…2^−265, and the semiprime "secondary result") rest on scratchpad code that was never committed. They cannot
  be reproduced from the repository and should be cited only as heuristics.
* **I3 (underspecified claim).** The semiprime "secondary result" does not state P0. By the triage's own admission,
  the run classified primes with BPSW rather than with a proof. As written, it is not a finite result at all.
* **I4 (prompt/dossier wording).** The dossier says "none exists below 2^64". That is right, but the bound is itself a
  computational result: the Feitsma–Galway enumeration of base-2 Fermat pseudoprimes below 2^64, checked against
  BPSW by several people (§6). It is not a theorem with a human-checkable proof. The dossier sources do not cite it.
* **I5 (test hygiene, minor).** `test_bpsw.py` writes its compiled C binary and temporary JSON files to
  `tempfile.gettempdir()`, and importing the modules creates `src/p01/__pycache__/` (git-ignored). This is harmless,
  but agents that are only allowed to write to certain locations must set `TMPDIR` and `PYTHONDONTWRITEBYTECODE`, as
  this audit did.
* **I6 (the C verifier's range).** `bpsw_c.c` is valid only for n < 2^63 (its `addm` assumes this). The docstring says
  so, and `scan` caps N at 2^32, so this is not a bug, but it cannot confirm the full 2^64 range. It does not need to.
* No mathematical error was found in the three verifiers. The Method A details were read in `bpsw_a.py`: the
  perfect-square rejection, and the treatment of Jacobi = 0 with |D| != n. The Lucas doubling formulas and halving
  modulo n were also read. The random and exhaustive cross-checks against gmpy2 (§4) agree.
* **I7 (wrong literature lead in the triage).** `research/TRIAGE_2026-09-24.md` records the lead "On the Baillie
  PSW-conjecture (ResearchGate 380080949, about 2024) claims there are no FL-pseudoprimes below 10^23". The published
  abstract (§6, L3) gives **10^21, not 10^23**. It also restricts the claim to **n ≡ ±2 (mod 5)**, with a Fermat
  base-2 test (not the strong test) and a Fibonacci-Lucas test. So it does **not** extend full BPSW verification
  beyond 2^64. It covers only the residue class in which Selfridge Method A selects D = 5. Anyone reusing the triage
  lead would overstate the known bound.

## 6. Current literature / open status (web check 2026-09-26)

Every item was accessed on 2026-09-26. "Fetched" means the page itself was read with WebFetch. "Snippet" means only a
search-engine result was seen.

* **L1. Status: open.** Epoch AI, FrontierMath Open Problems, "A Baillie–PSW Pseudoprime",
  https://epoch.ai/frontiermath/open-problems/baillie-psw (fetched). Status: **"Unsolved"**, with the sentence "to date,
  we do not know of a single non-prime number which passes the Baillie-PSW test" and "it has been verified that none
  exists below 2^64". The test is defined as strong base-2 plus strong Lucas with Selfridge Method A, exactly as in §1.
  The dossier's seed URL https://samaritan-research.org/frontiermath/open-problems/baillie-psw (fetched) shows the same
  content, also "Unsolved", with the certificate format `{"factor1", "factor2"}`.
* **L2. Full verification bound: still 2^64.** Wikipedia, "Baillie–PSW primality test",
  https://en.wikipedia.org/wiki/Baillie%E2%80%93PSW_primality_test (fetched) says: "No composite number below 2^64 …
  passes the strong or standard Baillie–PSW test", with a separate check by C. Greathouse (2011), and "there are no
  known Baillie–PSW pseudoprimes". The underlying computation is the Feitsma–Galway list of base-2 Fermat pseudoprimes
  below 2^64, checked against BPSW by J. Gilchrist in 2009 (T. R. Nicely's page,
  https://faculty.lynchburg.edu/~nicely/misc/bpsw.html, snippet). The page also mentions Pomerance's heuristic for
  infinitely many counterexamples, and the Chen–Greene set of 1248 primes whose products may contain about 740
  counterexamples. Pomerance, "Are there counter-examples to the Baillie–PSW primality test?" (1984),
  https://math.dartmouth.edu/~carlp/dopo.pdf (snippet).
* **L3. Partial range beyond 2^64, restricted to n ≡ ±2 (mod 5).** Sh. T. Ishmukhametov, B. G. Mubarakov,
  G. G. Rubtsova, E. V. Oleynikova, "On the Baillie PSW-conjecture", Izv. Vyssh. Uchebn. Zaved. Mat. 2024 no. 4,
  80–88; English: Russian Math. (Iz. VUZ) 68:4 (2024) 72–78, DOI 10.3103/S1066369X24700294.
  Sources: https://www.mathnet.ru/php/archive.phtml?wshow=paper&jrnid=ivm&paperid=9974&option_lang=eng (fetched,
  Russian abstract), https://ouci.dntb.gov.ua/en/works/lRwry0W9/ (fetched) and
  https://link.springer.com/article/10.3103/S1066369X24700294 (snippet).
  * Definitions: an "FL-pseudoprime" is a composite n with 2^(n−1) ≡ 1 (mod n) and F_(n−e(n)) ≡ 0 (mod n), where e is
    the Legendre/Jacobi symbol (n/5). The study is restricted to odd n ≡ ±2 (mod 5).
  * Claim: they proved the absence of FL-pseudoprimes up to B = 10^21, together with "new restrictions" and
    algorithms.
  * **Audit's reading of the implication.** For n ≡ ±2 (mod 5), Method A selects D = 5, P = 1, Q = −1, which is the
    Fibonacci sequence. A BPSW pseudoprime in this class is therefore a base-2 Fermat pseudoprime with
    F_(n+1) ≡ 0 (mod n), i.e. an FL-pseudoprime.
  * So the claim, **if correct**, gives: no BPSW pseudoprime n ≡ ±2 (mod 5) below 10^21. The other two residue
    classes, n ≡ ±1 (mod 5), are **not covered**.
  * Label: PRIOR_ART_FOUND (a claim in a refereed journal). This audit did **not** read the full paper or verify the
    computation.
* **L4. 2–3 prime factors up to 2^80, same residue class.** A. Shallue, J. Webster, "Fast tabulation of challenge
  pseudoprimes", ANTS XIII, Open Book Series 2 (2019) 411–423, arXiv:1806.08697, https://arxiv.org/abs/1806.08697
  (fetched). They report no PSW challenge pseudoprime (n ≡ ±2 mod 5, base-2 Fermat pseudoprime, Fibonacci
  pseudoprime) with two or three prime factors up to 2^80. By the implication in L3, this gives: no BPSW pseudoprime
  n ≡ ±2 (mod 5) with 2 or 3 prime factors below 2^80.
* **L5. Nothing new on the headline problem in 2025–2026.** Searches found no claimed counterexample and no extension
  of the full BPSW bound beyond 2^64. Queries: "Baillie-PSW pseudoprime 2025 2026 counterexample found OR verification
  beyond 2^64"; "BPSW OR Baillie-PSW pseudoprime construction claimed 2026 arXiv strong Lucas base 2 composite". Items
  found:
  * B. Hall, "U-Bit Collapse in Arnault Composites: Probing the Boundary of Strong Lucas Pseudoprimes",
    arXiv:2601.19817 (v1 2026-01-27), https://arxiv.org/abs/2601.19817 (fetched). It studies 200 Arnault-style
    composites of about 350 bits that are strong pseudoprimes to bases <= 11; **all fail** the strong Lucas test. These
    are near-misses, not a counterexample.
  * S. Einsele, G. Wunder, "From Worst to Average Case to Incremental Search Bounds of the Strong Lucas Test",
    arXiv:2406.04718 (2024), https://arxiv.org/abs/2406.04718 (fetched). Error-probability bounds; not relevant to
    existence.
  * Baillie–Fiori–Wagstaff, "Strengthening the Baillie–PSW primality test", Math. Comp. 90 (2021) 1931–1955,
    https://homes.cerias.purdue.edu/~ssw/bfw.pdf (snippet). A variant test with a $2000 prize; it does not change the
    status of standard BPSW.
  * Di Iorio (2025), a simplification of the base-2 part, as reported by Wikipedia; not read.
  * arXiv:2306.17691, "Tabulating Absolute Lucas Pseudoprimes" (title seen in search only). Tangential.
* **L6. Competition: BPSW is on an AI-lab benchmark.** The take2 curated-lists scout recorded this in the landscape
  note of `take2/SCOUTING/scout_curated-lists.md`, citing https://epoch.ai/frontiermath/open-problems (accessed
  2026-09-26 by that scout, not re-fetched here). FrontierMath Open Problems has 49 problems, 40 unsolved. Every
  problem has a programmatic verifier, and several were solved by AI or human+AI teams in 2026. "A Baillie–PSW
  Pseudoprime" is still listed as unsolved. So any cheap idea for T2-R01 is being tried by well-resourced teams, which
  lowers take2's comparative advantage further.
* **Verdict.** The problem is **open** (L1, L2; checked 2026-09-26). This audit found no evidence of a solution or of
  progress on the headline question since the 2026-09-24 triage. Not finding such evidence is not proof of absence,
  but the problem is prominent enough that a counterexample would be widely reported.

## 7. Publishable partial results and gaps

* **Nothing in the repository is publishable.** The verifiers (R1) are standard engineering. The ranges in R2 are
  long superseded (L2). The triage heuristics (R3) and the semiprime check (R4) are unreproducible (I2, I3). R4 is also
  a routine finite argument: for n = pq a base-2 Fermat pseudoprime, ord_q(2) | p − 1, so q | 2^(p−1) − 1. It is
  largely subsumed for n < 2^80 by L4 (L4 bounds n rather than p, so the overlap is only partial).
* **Tier C directions that exist in principle.** None was started. Each needs its own novelty check, because the
  tabulation literature (Shallue, Webster and coauthors) is active.
  * C1: an independent re-verification of the L3 claim (no FL-pseudoprime n ≡ ±2 mod 5 below 10^21). This first needs
    the full paper to see how the computation was organised and whether it is certificate-checkable.
  * C2: extend the L4-style tabulation (2 or 3 prime factors) to the classes **n ≡ ±1 (mod 5)**. There Method A
    selects D != 5, and the D depends on n, so the prime-by-prime sieving needs a case split by the selected D. L3 and
    L4 do not cover these classes.
  * Either would be a modest computational note (Tier C). This audit did not check the compute that Shallue–Webster
    used for 2^80, but a run of that kind is expected to be well beyond take2's one-core budget, and the mathematical
    value is incremental.
* **Tier A** (a counterexample) is the only high-value outcome, and by the triage's heuristic estimates and
  Pomerance's own sizes it is out of reach. In the Chen–Greene construction a counterexample is a subproduct of
  roughly 2^1248 candidates, with about 740 expected hits (L2).

## 8. Bottleneck

The mathematics, not the software. The known constructive route (Pomerance / Chen–Greene) needs subset-product
solutions in groups of astronomically large order. The expected count at feasible sizes is 2^−24 or less (triage R3,
heuristic). No structural idea is on the table that makes a counterexample findable. The certificate side (verifiers)
is finished.

## 9. Expected return

* Tier A: probability far below 1% (triage: about 0.1% or less; this audit sees no reason to be more optimistic).
  The payoff would be very high.
* Tier C (C1/C2): moderate probability of completion, but only with substantially more compute than take2 has. Low
  significance: a short computational note, whose novelty must first be checked against the Webster/Shallue line.
* Overall expected publication return for take2: **low**. The problem is also a public AI-lab benchmark target (L6).

## 10. Recommendation and next steps

**Recommendation: PARKED** (not RETIRE). The problem is valid, famous and still open, and the verifier kit is finished
and cheap to keep. It is not a good use of take2 resources now.

Concrete next steps (none needs doing now):
1. Keep `src/p01/` as the reference certificate checker. If a third-party "BPSW counterexample" claim appears, vet
   it in seconds with `verify_certificate.py` (two independent implementations) and `bpsw_c` (n < 2^63).
2. Correct the literature record inside take2 (done here, I7): the 2024 Ishmukhametov et al. bound is 10^21 and
   covers n ≡ ±2 (mod 5) only. The repository triage file is not edited (take2 rules).
3. Re-activation criterion: a new structural idea that makes a Chen–Greene-type subset product findable, or a human
   decision to fund C1/C2 as a computational note. For C2, first read Shallue–Webster (arXiv:1806.08697) and the
   later Webster/Shallue tabulation papers, and check that the n ≡ ±1 (mod 5) classes have not already been done.
4. If probe code is ever rewritten (the Chen–Greene pool measurement, the semiprime check with a stated P0 and proved
   primality), commit it inside take2 so the numbers become reproducible (I2, I3).

Status of this file: COMPLETE (2026-09-26).
