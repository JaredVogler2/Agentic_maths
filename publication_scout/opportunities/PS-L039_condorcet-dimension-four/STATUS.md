# PS-L039 status

Track(s): P · Ladder level: 4 · Label: `VERIFIED_FINITE_RESULT` (stepping stones; main question open) · Status: parked ·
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
A3 branch-and-Farkas exact search, general profiles: m <= 7 certified (F04); m = 8 incomplete (run killed at
~30 CPU-min, F06a). A4 cyclic (rotation-invariant) profiles: no dimension >= 4 for m = 8, 9, 10, cyclic dimension-3
profile at m = 7 (F05); m = 11 incomplete. A5 orbit pruning under S_m + Knuth estimator: orbit-pruned m = 8 tree
estimated at ~2.4e4 nodes (~40 CPU-min) vs ~1.45e5 plain (F06b).
Explored regions and dead approaches: `work/SEARCH_LEDGER.md`.

**Kill criteria (pre-registered 2026-10-03):** kill if a resolution appears in print; kill the computational line if
m = 8 and m = 9 (general) are certified with no structural pattern emerging; kill if no symmetry class reaches m >= 12
within one further run.

**High-ceiling budget and milestones (brief §8.5; campaigns only):** budget 3 runs, used 1; M1 certified m = 8
general by run 2; M2 a structured class (cyclic / dihedral / affine-invariant) certified to m >= 12 by run 3.

**High-value signal (brief §9.6):** none (F03 is a correction of a published auxiliary claim, not a resolution).

**Evidence so far:** `verification/cws_checker.py`, `verification/check_tree.py`, `verification/check_cyclic_tree.py`,
`verification/check_cyclic_tree_v2.py` (+ outputs in `verification/out/`), `work/A5_m8_orbit_pruning/`,
`verification/HASHES.txt`, `work/A2_dual_conjecture_lp/`, `work/A3_farkas_branch_search/`, `work/A4_cyclic_profiles/`.

**Next gate:** (1) red-team verdict on F04 (F03 red team: CONFIRMED, `red_team/RT_F03_2026-10-03.md`);
(2) owner decision on notifying the authors of 2604.19851 (draft below); (3) computational: orbit-pruned m = 8
general search split into <= 20-min jobs per depth-1 orbit representative (~40 CPU-min estimated, F06), merged tree
checked by `verification/check_tree.py`. Milestone M2 (structured class to m >= 12) not met: cyclic stops at m = 10.

**Human-only items:** whether/how to contact the authors of 2604.19851 about F03; MathSciNet/zbMATH check.

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-03 | 0 → 1 | openness confirmed (F01: Geist 2014, Epoch AI page, arXiv scan to 2026-09-28) |
| 2026-10-03 | 1 → 2 | baseline reproduced (F02: Geist 6x6 profile dimension 3; method rediscovers dimension-3 profiles) |
| 2026-10-03 | 2 → 3 | new signal: F03 correction (u*_k = 1/(k+1), non-implying) and F04 certified m <= 7 |
| 2026-10-03 | 3 → 4 | separate red-team agents CONFIRMED F03 (red_team/RT_F03_2026-10-03.md: own verifier, 35,147 exact objects; wording refinement R1: the weak-duality inference is invalid, the bound alpha <= 2/k itself stays open for k >= 3) and F04 (red_team/RT_F04_2026-10-03.md: own tree checker accepts all three trees, 53/54 mutants rejected; independent MILP/DFS confirm m <= 6 only, m = 7 rests on the exact certificate). Novelty class of F04: stronger or certified verification (2604.19851 Table 3 already reports a floating-point upper bound 0.429 < 1/2 at m = 7). |
| 2026-10-03 | 3 → 3 | continuation: F05 (cyclic class, m = 8-10, checked by fixed checker v2) and F06 (m = 8 incomplete + estimate) add stepping stones only; no level change |

## Draft owner-decision note: notify the authors of arXiv:2604.19851 about F03? (DRAFT, NOT SENT; decision is the owner's, §3.4)

F03 (red-team CONFIRMED on 2026-10-03, still `PROOF_DRAFT`) says that the "simplified dual" LP (14)-(15) of
Zilberstein, Berker, Li and Martins has optimal value exactly 1/(k+1) for every m >= k+1. Their Conjectures 1.1/5.1/5.2
(u*_k <= 2/k) are therefore true for a two-line reason, and the stated consequence ("by weak duality ... Condorcet
winning sets of size 4 always exist") does not follow. By LP duality u*_k = max_x min_{(W,c)} P_x(c,W) is a lower
bound on alpha*_k, not an upper bound, and at k = 2 the claimed implication would give alpha*_2 <= 1/3, which
contradicts the known dimension-3 profiles and the paper's own Table 3 (0.524 at m = 7). The red team also noted a
possible second issue in the §5.2 derivation (observation O1 in the red-team report; not part of F03). The case for
notifying: the paper is a GAIW-26 workshop version (v1 only) and the authors are probably still revising it; a short,
private, technical note is a collegial correction that keeps others from pursuing a vacuous conjecture, and F03 is
cheap for them to check (exact certificate: uniform weight on the k+1 pairs (T\{c}, c) of one (k+1)-set T).

The case for waiting or declining: F03 has been checked only by agents of the same model family (correlated
verification), and no human has yet read §5.2-5.3 of the source against the quotes in the red-team report. Any
message would be sent by the owner under the owner's name (agents do not contact authors). The finding is not
publishable alone, so there is no priority reason to hurry; it could instead go into a joint note with F04-F06 later.
Recommended (for the owner to accept or reject): first, the owner (or a colleague) reads §5.3 and the F03 proof,
about 15 minutes. If the owner agrees, send a short private email to the corresponding author with the
counter-certificate, the duality-direction remark and the Table 3 consistency check, phrased as a question ("we
believe the inequality goes the other way, have we misread (14)-(15)?"). No public comment until the authors have
had time to reply. Nothing has been sent.
