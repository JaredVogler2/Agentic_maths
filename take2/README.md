# take2 — second research cycle (Prompt2 program)

This folder holds all work of the second research cycle, run under `Prompt2` (repository root) starting 2026-09-26.
Nothing outside `take2/` is modified by this cycle, so the first cycle's work (`research/`, `results/`, `src/`,
`got-p03/`, `gpt-p06/`, ...) stays exactly as it was.

## Naming rules (read this first)

The repository already uses the names **P01–P12** (see `README.md` and `prompts/`). To avoid any confusion, take2
never uses a bare `Pxx` name for its own problems. Every problem in take2 has exactly one take2 ID:

| ID form | meaning | example |
|---|---|---|
| `T2-Rxx` | a problem that **already exists in the repository** as `Pxx`. The two digits are the same as the repository number, so `T2-R05` is the take2 work on repository `P05`. | `T2-R05` = repository P05 (IRDCS with minimum modulus >= 3) |
| `T2-Nxx` | a **new** problem found by take2's scouting. It has no repository `P` number. `T2-N05` has nothing to do with `P05` or `T2-R05`. | `T2-N01` = first new target (see table below) |

Rules for agents:
1. When you write about a problem, use its take2 ID, and add the short name the first time, e.g. "T2-N03 (no-three-in-line)".
2. Never write `P05` alone inside take2 when you mean a take2 folder. Write `repository P05` or `T2-R05`.
3. A `T2-Nxx` number is assigned once and never reused, even if the problem is parked or retired.
4. Each problem has one folder, `take2/<ID>_<short-slug>/`, with a `README.md` stating the frozen problem statement,
   status, labels and file index.
5. Claim labels follow Prompt2 §12 and §13 (`EXPERIMENTAL_OBSERVATION`, `VERIFIED_FINITE_RESULT`, `CONJECTURE`,
   `PROOF_DRAFT`, `PRIOR_ART_FOUND`, `POTENTIALLY_NOVEL`, ...).

## Table of contents

### Program-level files
| path | contents |
|---|---|
| `00_PROGRAM/` | dashboard, ranked portfolio, triage queues (ACTIVE / SCOUTING / PARKED), publication ledger, session log |
| `SCOUTING/` | raw scouting reports and the candidate pool from which `T2-Nxx` IDs are assigned |

### Problems that already exist in the repository (`T2-Rxx`)
| take2 ID | repository name | problem (one line) | queue (take2) | take2 folder |
|---|---|---|---|---|
| T2-R01 | P01 | Baillie–PSW pseudoprime: a composite passing the standard BPSW test | PARKED (audit 2026-09-26; also a public FrontierMath target) | `T2-R01_bpsw-pseudoprime/` |
| T2-R02 | P02 | rational Diophantine septuple: 7 nonzero rationals with every pairwise product + 1 a square (stopped by the user 2026-09-26) | PARKED (audit 2026-09-26; one publishable nucleus: the order-4 / 19-21 note) | `T2-R02_rational-diophantine-septuple/` |
| T2-R03 | P03 (+ `got-p03/`) | Earth–Moon: is some biplanar graph 10-chromatic? Sub-goal: every biplanar graph on 19 vertices is 9-colourable | PARKED (audit 2026-09-26) | `T2-R03_earth-moon-biplanar/` |
| T2-R04 | P04 | IRDCS in which every class is hit at least 3 times (MathOverflow Q1) | PARKED; publishable parts may become Part II of the T2-R05 paper (human decision) | `T2-R04_irdcs-three-hits/` |
| T2-R05 | P05 | IRDCS of every length n >= 17 with minimum modulus >= 3 (MathOverflow Q2); strengthened in take2 to every modulus >= 4 (S11) | ACTIVE_PUBLICATION_WORKFLOW | `T2-R05_irdcs-min-modulus-3/` |
| T2-R06 | P06 (+ `gpt-p06/`, `experiments/p06_k3_gpt/`) | explicit Gog–Magog trapezoid bijection, k >= 3 | OWNED_BY_OTHER_SESSION (branch `claude/optimistic-babbage-asvdof` is active; read-only audit done) | `T2-R06_gog-magog-bijection/` |
| T2-R07 … T2-R12 | P07–P12 | discovery engines (OEIS miner, graph-invariant engine, extremal factory, Diophantine miner, frontier scout, problem generator), not single problems; take2's scouting does their job | RETIRE (never started; take2 `SCOUTING/` does their job) | `T2-R07-R12_discovery-engines/` |

### New problems found by take2 (`T2-Nxx`)
Assigned after scouting; see `SCOUTING/CANDIDATE_POOL.md`. This table is the authoritative list.

| take2 ID | problem (one line) | queue | take2 folder |
|---|---|---|---|
| T2-N01 | IRDCS with only odd moduli for every sufficiently large length (Emanuel 2012 asks about lengths > 101), and via 2-adic lane lifting every modulus divisible by 2^k / by k for all large lengths (Myerson–Poon–Simpson 2009 Open Problem (3)). Grew out of T2-R05, but a different open question | ACTIVE (odd IRDCS at new lengths 102..106; every modulus divisible by 4 at 35 lengths 314..349) | `T2-N01_irdcs-odd-and-divisible-moduli/` |
| T2-N02 … | assigned by the wave B pool clerk in rank order (`SCOUTING/CANDIDATE_POOL.md`) | | |
