# PS-L039 sources (accessed 2026-10-03)

No PDFs or full texts are stored in the repository; PDFs were downloaded to a scratch directory outside the repo only.

| # | authors | year | title | venue | id | inspection level | notes |
|---|---|---|---|---|---|---|---|
| S1 | I. Zilberstein, R. E. Berker, G. Li, R. Martins | 2026 | Is Four Enough? Automated Reasoning Approaches and Dual Bounds for Condorcet Dimensions of Elections | GAIW-26 workshop (AAMAS 2026 workshops) | arXiv:2604.19851v1 | full_text | MILP/infMILP search; exact MILP values m<=6 (k=3), m=7,k=3 interval [0.345,0.429] after 720 s timeout; subsampled search m=7..9 with z=4000 rankings; Conjecture 1.1/5.1/5.2 on simplified dual LP (eqs. 14-15). |
| S2 | C. Geist | 2014 | Finding Preference Profiles of Condorcet Dimension k via SAT | AAMAS 2014 (extended abstract); arXiv:1402.4303v2 | arXiv:1402.4303 | full_text | 6-agent 6-alternative dimension-3 profile (Fig. 3); states "it remains open whether a preference profile of Condorcet dimension 4 exists"; Observation 1: dimension is monotone under adding an alternative. Definition: X is a CWS iff for each y not in X, \|{i : exists x in X, x R_i y}\| > n/2. |
| S3 | E. Elkind, J. Lang, A. Saffidine | 2015 | Condorcet winning sets | Social Choice and Welfare 44(3):493-517 | doi:10.1007/s00355-014-0853-4 (DOI confirmed via Crossref 2026-10-03) | metadata (via S1, S2 reference lists) | origin of the definition and of the dimension-4 question (per S2). |
| S4 | M. Charikar, A. Lassota, P. Ramakrishnan, A. Vetta, K. Wang | 2025 | Six Candidates Suffice to Win a Voter Majority | STOC 2025, doi:10.1145/3717823.3718235 | arXiv:2411.03390 | metadata/abstract | size 6 always suffices; lower bound alpha >= 2/(k+1) (as cited in S1). |
| S5 | H. Song, T. Nguyen, Y.-S. Lin | 2025/2026 | A few good choices | arXiv:2506.22133 (S2 of planar paper cites a proceedings version) | arXiv:2506.22133 | metadata | size 5 always suffices. |
| S6 | M. Charikar, P. Ramakrishnan, K. Wang | 2026 | An Exposition of Five Candidates Suffice for a Majority | arXiv | arXiv:2606.14666v2 | abstract + grep of full text | exposition of S5. |
| S7 | G. de Azevedo, U. Hennebelle | 2026 | Condorcet-Winning Sets and Peer Selection in Planar Metric Elections | arXiv (Aug 27 2026) | arXiv:2608.27653v1 | full_text (grep + intro/conclusion) | size 4 for planar l2 metric elections; cites S1 as "computational results point to four"; does not resolve general case. |
| S8 | J. Peters | 2026 | Two Observations on Metric Distortion and Condorcet Winning Sets | arXiv | arXiv:2606.14144 | abstract | not about dimension 4. |
| S9 | P. Colinot, A. Newman | 2026 | Fractional Dichromatic Number and Domination in Tournaments | arXiv (Sep 28 2026) | arXiv:2609.35186 | abstract | mentions an AI-obtained proof and Ramakrishnan's "book proof" of size five; not about dimension 4. |
| S10 | Epoch AI | 2026 | FrontierMath open problems: "Condorcet Winning Sets" | web page | https://epoch.ai/frontiermath/open-problems/condorcet-winning-sets | full page (WebFetch summary) | Status "Unsolved"; task: construct an election where every CWS has size >= 4; overthrow = at least half the voters rank y above all of S. Indicates active AI-lab competition. |
| S11 | Semantic Scholar citations of S1 | 2026 | - | API | - | metadata | only citing work: S7. |
| S12 | arXiv API search "Condorcet winning set" OR "Condorcet dimension", sorted by date | 2026-10-03 | - | - | - | metadata | newest relevant: S9 (2026-09-28), S7, S6, S8, S1. No paper claims a dimension-4 election or a proof of size 3/4 in general. |

Additional (2026-10-03):
| S13 | M. Charikar, A. Lassota, P. Ramakrishnan, A. Vetta, K. Wang | 2025 | Six Candidates Suffice to Win a Voter Majority (arXiv v4) | STOC 2025 | arXiv:2411.03390v4 | full_text (related work + conclusion read) | Conjecture 1: "If alpha >= 2/(k+1) then alpha-undominated sets of size k always exist. This conjecture would imply that every election has Condorcet dimension at most 3." Mentions [Blo18] (tournament dominating-set search for dimension 4, unsuccessful) and MathOverflow threads [Pál13, Spe13, Bra13]; [LVvS24] dimension <= 3 for planar l1/l_inf. |
| S14 | Bloks (cited as [Blo18] in S13) | 2018 | (thesis/report on Condorcet dimension 4 via tournaments; title not re-read) | - | - | snippet via S13 | UNVERIFIED_FROM_MEMORY beyond S13's description. |
