# PS-L039 status

Track(s): P · Ladder level: 3 · Label: `VERIFIED_FINITE_RESULT` (stepping stones; main question open) · Status: parked ·
Role: exploratory · Lead class (brief §5.1): high-ceiling probe
Responsible human: Jared Vogler · Conception record: `CONTRIBUTION_LOG.md` (not created; track P only)

**Frozen statement (quote the source's wording):** Geist (arXiv:1402.4303v2): "Due to the high complexity of such
problems it remains open whether a preference profile of Condorcet dimension 4 exists." Definition (Geist §1): X is a
Condorcet winning set iff for each y not in X, |{i in N : exists x in X with x R_i y}| > n/2. Epoch AI FrontierMath
open problem "Condorcet Winning Sets": "Construct an n-voter, m-candidate election (m >= 4) where no 3-candidate
subset forms a Condorcet winning set." Equivalent fractional form: exists x in Delta(S_m) with
min_{|W|=3} max_{c not in W} P_x(c,W) >= 1/2.

**Why an agent can win here (§5):** only for certified small-m / restricted-class stepping stones and for auditing
computational papers; no evident advantage on the main question (see lead.md).

**Strongest prior art (with inspection level):** Zilberstein-Berker-Li-Martins arXiv:2604.19851v1 (full text);
Geist 2014 (full text); Song-Nguyen-Lin arXiv:2506.22133 size 5 (metadata); de Azevedo-Hennebelle arXiv:2608.27653
planar size 4 (substantial).

**Attack strategies:** A1 definition-level checker: done (F02). A2 audit of 2604.19851 §5 dual: done (F03).
A3 branch-and-Farkas exact search, general profiles: m <= 7 certified (F04), m = 8 see F06. A4 cyclic profiles: see F05.
Explored regions and dead approaches: `work/SEARCH_LEDGER.md`.

**Kill criteria (pre-registered 2026-10-03):** kill if a resolution appears in print; kill the computational line if
m = 8 and m = 9 (general) are certified with no structural pattern emerging; kill if no symmetry class reaches m >= 12
within one further run.

**High-ceiling budget and milestones (brief §8.5; campaigns only):** budget 3 runs, used 1; M1 certified m = 8
general by run 2; M2 a structured class (cyclic / dihedral / affine-invariant) certified to m >= 12 by run 3.

**High-value signal (brief §9.6):** none (F03 is a correction of a published auxiliary claim, not a resolution).

**Evidence so far:** `verification/cws_checker.py`, `verification/check_tree.py`, `verification/check_cyclic_tree.py`,
`verification/HASHES.txt`, `work/A2_dual_conjecture_lp/`, `work/A3_farkas_branch_search/`, `work/A4_cyclic_profiles/`.

**Next gate:** independent red-team check of F03 (is the correction right as worded against 2604.19851 §5?) and of
F04's tree checker; then decide whether to notify the authors of 2604.19851. Computational gate: m = 8 general
certificate (F06) completed and checked.

**Human-only items:** whether/how to contact the authors of 2604.19851 about F03; MathSciNet/zbMATH check.

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-03 | 0 → 1 | openness confirmed (F01: Geist 2014, Epoch AI page, arXiv scan to 2026-09-28) |
| 2026-10-03 | 1 → 2 | baseline reproduced (F02: Geist 6x6 profile dimension 3; method rediscovers dimension-3 profiles) |
| 2026-10-03 | 2 → 3 | new signal: F03 correction (u*_k = 1/(k+1), non-implying) and F04 certified m <= 7 |
