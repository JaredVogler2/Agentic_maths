# PS-L063 deep dive (`prompts/DAILY_DISCOVERY_PROGRAM.md` §8.1, §8.2, §12)

Status of this file: started by run claude/jolly-faraday-0vi36n, which died before writing anything beyond the
template. Filled with what the folder actually establishes by salvage run claude/jolly-faraday-yp0iq0 on 2026-10-04.
No new research was done by the salvage run beyond reading passages of the already-downloaded S1.

## 1. Frozen statement
Provisional (from the lead record and S1, not yet frozen by a discovery run). Bimolecular mass-action CRNs with n
species, m irreversible reactions and rank r, written (n, m, r). S1 classifies all bimolecular (3,4,3) networks: 14670
dynamically nontrivial, 10853 nondegenerate, 6486 dynamically non-equivalent classes (Lemma 3.4); 86 classes admit
nondegenerate Hopf bifurcation (57 supercritical, 54 subcritical, 25 both/Bautin; stable equilibrium + stable orbit in
29). Candidate targets: (a) the 19 classes of Remark 4.8 (nondegenerate Hopf ruled out, purely imaginary eigenvalues and
degenerate periodic orbits possible); (b) a certified census of (3,5,3) or (4,4,3) bimolecular networks for nondegenerate
Hopf. A solution for (b) is a complete list with an exact witness for every "Hopf" verdict and a machine-checkable
certificate for every "no Hopf" verdict.

## 2. Prior-art audit (§12)
| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | partial | Wilhelm's (3,4,3) example cited in S1 abstract (S1 passage, 2026-10-04) | the single example known before S1 |
| strongest current work | partial | S1 arXiv:2207.04971v3: PDF downloaded by 0vi36n; passages read by salvage run in the text extraction (2026-10-04) | counts and Remark 4.8 quoted in `literature/SOURCES.md` |
| papers citing the strongest work | no | - | - |
| exact equations / distinctive numbers searched | no | - | - |
| equivalent formulations / older terminology | no | - | - |
| recent preprints (last 24 months) | no | arXiv:2609.07265 named in lead record, not read | - |
| theses / dissertations | no | - | - |
| code and data repositories | no | - | - |
| author pages / errata | no | - | - |
| negative results that could rule out the idea | no | - | - |
| source that poses the question verbatim | yes | S1 Remark 4.8 (quoted in SOURCES.md) and "defer further analysis to future work" (S1 text line 1425) | posed in print, 2023 |
| competition | no | lead record only (2026-10-02): one active group, 2024-2026 papers | high priority risk |
| "assume it is already solved" | no | - | - |

Openness label: `OPENNESS_UNCONFIRMED` (the gap was posed in 2023; follow-ups 2023-2026 unread).

## 3. Feasibility pilot
None run. The dead run's plan: reproduce a published (3,4,3) count (or sub-count) with an independent enumerator, then
attack the 19 Remark 4.8 networks or a next class.

## 4. Scores (0–5, each with one evidence sentence)
Not scored: the run died before the novelty gate and pilot, so no score has evidence behind it (template rule: scores
without evidence are not allowed). Lead-record promise: 3/5.

## 5. Decision
No decision reached (run died). Status left `active` at ladder level 0. Gates not assessed beyond: safety (§3.1) pass
(pure mathematics), data ethics n/a, licences: arXiv paper used for reading only.
Kill criteria (defaults per brief §8.3, registered 2026-10-04 by the salvage run): see `STATUS.md`.
