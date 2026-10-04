# PS-L074 deep dive: certified global minimum of LJ7 (and LJ8) by rigorous interval branch-and-bound

Date: 2026-10-04 · Branch: claude/jolly-faraday-q88f9i · Draw: randomized 2026-10-04T00:21Z seed 6bd19ff748313cd5 ·
Sections 1-2 were written (01:10Z) before any B&B compute; sections 3-5 after the pilot.

## 1. Frozen statement
Source wording (S1, Kuznetsov & Sahinidis, JOGO 2025, full text): "What is the minimum-energy configuration of a cluster
of identical atoms interacting with each other via the Lennard-Jones potential ... the question of solving this problem
to global optimality has remained elusive for all but the smallest clusters"; the paper's contribution: "enable the
proof of global optimality for the putatively optimal 5- and 6-atom Lennard-Jones clusters by a general-purpose global
optimization solver". S3 (Lecomte, arXiv:2607.09555, Jul 2026): "the global minimum is certified deterministically only
for N <= 6 ... For N >= 7 no certificate is known."

Definitions: E_N(x) = sum_{i<j} V(|x_i - x_j|), x in (R^3)^N, V(r) = r^-12 - 2 r^-6 (S1 eq. (1); min V = -1 at r = 1).
In CCD units V_CCD(r) = 4(r^-12 - r^-6) the energies are identical. V*_N = inf E_N. Putative values (S10, full table):
V*_5 <= -9.103852, V*_6 <= -12.712062, V*_7 <= -16.505384 (pentagonal bipyramid, D5h), V*_8 <= -19.821489 (Cs).

Question frozen for this lead: give a machine-checkable certificate that V*_7 = E_7(pentagonal bipyramid), i.e.
(a) eps-version (what S1/BARON and S6/Charibde actually deliver): V*_7 >= E_put - eps for a stated eps (Charibde used
eps = 1e-9 for N = 5), with every inequality rigorous (directed rounding / exact rationals); (b) exact version: in
addition, every configuration with E <= E_put lies, up to the Euclidean group and relabelling, in a neighbourhood in
which E is certified convex with a unique critical point (Krawczyk/alpha-theory), so the putative configuration is the
global minimiser (and unique up to symmetry). Then LJ8.

Partial results that would count: a certified lower bound on V*_7 strictly better than the best published rigorous
bound. The best published bound I could find is S1 eq. (17) with M = 6: V*_7 >= 7*6/30 * V*_6 = -17.79689 (it relies on
the BARON N = 6 result; with the trivial V*_6 >= -15 it would be -21). Ambiguities: (i) "certified" in S1 means a
BARON run with default tolerances (not rounding-safe, cf. S6 Table 7.4 where BARON's LJ5 value is wrong after the 5th
digit); a rigorous re-certification of N = 5, 6 is itself of some value; (ii) whether the eps-version or the exact
version is wanted: the community has accepted eps-versions (S6: eps = 1e-9; S1: solver gap).

## 2. Prior-art audit (§12)
| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | partly | Hoare & Pal 1971 (via S1, S10; not opened); Maranas & Floudas 1992 (via S1; not opened) | Putative LJ7 from Hoare-Pal 1971; M-F 1992 deterministic claims are invalid per S1 ("incorrect optimality certificates (for example, for the 7-atom instance ...)"). |
| strongest current work | yes | S1 full text (2026-10-04); S2 repo cloned (commit 8585b76) | N = 5, 6 proved with BARON; N = 6 took 31.7 h single thread (x588 over N = 5). No N = 7 attempt reported; repo has 5-atom GAMS models only. |
| papers citing the strongest work | yes | OpenAlex cites:W4408283080 (2), Semantic Scholar (4), 2026-10-04 | S3, S4 (Lecomte, Jul 2026: diameter-bound notes; S3 explicitly "For N >= 7 no certificate is known" and its own interval B&B fails at N = 6), S8 (Durand, JOTA Aug 2026: heuristic), S9 (heuristic). None certifies N >= 7. |
| exact equations / distinctive numbers searched | yes | GitHub code search "16.505384" + certified / lower bound; arXiv/WebSearch "pentagonal bipyramid ... certificate" | Nothing. |
| equivalent formulations / older terminology | partly | "microclusters", "molecular conformation", "interval", "Charibde", "alphaBB", Kearfott/Csendes/Messine interval LJ (WebSearch) | Only the N = 5 interval proof (S6/S7). Not checked: Morse-cluster or distance-geometry certificate literature. |
| recent preprints (last 24 months) | yes | arXiv listing searches (6 queries, newest first), Zenodo, 2026-10-04 | S3, S4, S5, S15; none certifies N >= 7. |
| theses / dissertations | partly | S6 (Vanaret PhD, Ch. 7 full text); searched for a Kuznetsov PhD thesis (Georgia Tech) - not found; UFRJ COPPE thesis "Uma Abordagem Deterministica para a Minimizacao Global da Energia Potencial de Moleculas" found by title only (page 404) | Vanaret: N = 5 only. UFRJ thesis unread (owner task, low priority: likely older and smaller N). |
| code and data repositories | yes | GitHub repo search (3 queries: 0 relevant; "lennard-jones cluster": 23 heuristic/MD repos), S2 cloned, Zenodo records of S3/S4 (PDF only) | No public certificate or certification code for N >= 7. S3's lj_bnb.c is described but not public. |
| author pages / errata | partly | S2 commit log (no activity after 2025-03-22) | No erratum or follow-up from S1's authors found. |
| negative results that could rule out the idea | yes | S3 Sec. 7 (full text) | **Strong negative datapoint:** a per-pair interval B&B with gauge fixing needs 1.5-2.0e6 nodes for N = 5 and "N = 6 exhausts memory". S1: N = 6 costs 588x N = 5 even with a strong convex envelope. |
| source that poses the question verbatim | yes | S1 abstract/intro (quoted in §1); S3 Sec. 2 | "global optimality has remained elusive for all but the smallest clusters"; "For N >= 7 no certificate is known". |
| competition | yes (2026-10-04) | S3/S4 author (3 LJ certification notes in Jul 2026, with an interval B&B code); ENAC/Charibde group active (S8, Aug 2026); Sahinidis group (S1); AI-assisted Lean proofs of Thomson N = 7, 8 (S13, Sept 2026; this program killed PS-L083 for that reason) | Real priority risk: at least two groups hold working rigorous codes for N <= 6, and AI-proof teams are moving through small-N point-energy problems. |
| "assume it is already solved" | yes | S1 and S3 read in full; S6 Ch. 7 read in full; Durand 2026 abstract | Not solved as of these sources (latest dated 2026-07-13 for S4 and 2026-08-20 for S8). Gap after 2026-08-20 covered only by searches. |

Openness label: `OPEN_CONFIRMED_AS_OF_20261004` (LJ7 and LJ8 global optimality: no certificate found in full-text reads
of S1, S3, S6 or in citation/arXiv/GitHub/Zenodo searches; S3, July 2026, states it explicitly). Residual risk:
unpublished work by the S1, S3 or S8 groups; the AIChE 2022 abstract (403) and the UFRJ thesis (404) unread.
