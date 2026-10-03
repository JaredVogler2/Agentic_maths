# PS-L083 sources

Checked 2026-10-03 (run claude/jolly-faraday-ajtslt). Inspection levels: `full text` (read the relevant sections in a
downloaded copy), `intro` (introduction read), `README` (repository README read from raw.githubusercontent.com),
`summary` (WebFetch model summary of a page, not read verbatim), `abstract`, `snippet` (search-result snippet only).
PDFs were downloaded to the session scratchpad and are not committed; their hashes are in `SHA256SUMS.txt`.

| id | source | inspection | what it says for this lead |
|---|---|---|---|
| S1 | R. E. Schwartz, "Divide and Conquer: A Distributed Approach to Five Point Energy Minimization", arXiv:2301.05090v4 (updated 2026-09-28) | intro (pp. 1-3) | Lists N = 4, 6, 12 as "well understood"; N = 5 "notoriously intractable"; proves the N = 5 phase transition. Does not mention N = 7. v4 comment: "I also used ChatGPT to help make the notation consistent and to check all my computer code." |
| S2 | R. E. Schwartz, "The 5 Electron Case of Thomson's Problem", arXiv:1001.3702v5 | intro (pp. 1-3) | "There are certain values of n where the minimal configuration is rigorously known for all the power laws": n = 2, 3, 4, 6, 12. "The case n = 5 is conspicuously absent from the above list of known results." |
| S3 | L. Kryvonos, L. Liehr, M. A. Taylor, "Energy minimization for eight points on the sphere", arXiv:2609.22077v1 (2026-09-18) | intro (pp. 1-3) | N = 8 log and Coulomb minimiser (square antiprism) proved, computer-assisted and "fully verified in Lean". Table 1 "Known globally minimizing configurations on S2" lists N = 2, 3, 4, 5, 6, 12; N = 7 absent. Only paper citing S1 in Semantic Scholar (S11). |
| S4 | H. Tran (Vals AI), GitHub `huwngtran/thomson-n7-lean`, README "Snapshot of 2026-09-27" | README | Claims Lean 4 theorems `thomson_seven` and `thomson_seven_unique`: for every configuration x of seven distinct points on the unit sphere, E(x) >= E(P) = 14.4529774142..., equality only for P up to a linear isometry and relabelling. 17,895 lines, Mathlib only, standard axioms, Lean Comparator and a second kernel (nanoda) pass. "The proof was produced by ten Claude Sonnet 5.5 agents over about 15 hours in September 2026." Method follows S3 and S9 (three-point SDP certificates on slabs and a cap, rigidity plus exact second-order local minimality). Search-result description: "Statement not human-certified. Not peer reviewed." |
| S5 | Vals AI blog "thomson-n7-lean-proof", 2026-09-28 | summary | Same claim as S4; "N = 8 was posted on 18 September 2026." |
| S6 | GitHub `alejandrozarco/thomson-n7-log` (Zenodo DOI 10.5281/zenodo.23086382), 2026-09-29 to 2026-10-03 | README | Computational certificates plus Lean 4 formalisation that the PBP minimises the logarithmic energy and the Riesz s = 2 energy for N = 7; "not peer reviewed"; produced by "AI models under the direction of the repository owner"; method adapted from S4. Records a soft k = 2 ring mode whose second derivative vanishes at s = 0 and s = 2. |
| S7 | D. Armentano et al., "Characterization of Logarithmic Fekete Critical Configurations of at Most Six Points in All Dimensions", arXiv:2502.10152v3 | abstract | For N = 7 on S2, characterises the minimiser among critical configurations with an antipodal pair; "numerical evidence to support the conjecture that this configuration is also the unrestricted global minimizer" (log energy). Conjecture source cited by S6. |
| S8 | Wikipedia, "Thomson problem" (fetched 2026-10-03) | summary | Table: N=4 3.674234614, N=5 6.474691495, N=6 9.985281374, N=7 14.452977414, N=8 19.675287861. "In September 2026, Hung Tran ... claimed an exact proof of this, accepted by the Lean kernel, found by ten Claude Sonnet 5.5 agents over 15 hours." |
| S9 | J. Tooby-Smith, A. Zughaid, GitHub `jstoobysmith/Thomson-N-8-Warrant` | not read (cited by S4, S6) | Lean development for N = 8 using LP and three-point SDP bounds (per S4/S5). |
| S10 | News: KuCoin flash, Startup Fortune, AlphaSignal, Digg, hermes-ai.net (Sept/Oct 2026) | snippet | Report S4's claim. |
| S11 | Semantic Scholar citations of arXiv:2301.05090 (API, 2026-10-03; `s2_cites_2301.05090.json`) | API listing | 1 citing paper: S3. |
| S12 | Yudin 1992 (Coulomb bounds, N = 4, 6), Kolushov-Yudin 1997 (log octahedron), Andreev 1996 (icosahedron, N = 12), Cohn-Kumar 2007 (universal optimality) | cited in S1/S2/S3 only | N = 6 Coulomb is rigorous: Yudin [S3 ref 16] and Cohn-Kumar universal optimality. Andreev 1996 is the N = 12 icosahedron result, not N = 6. Details UNVERIFIED_FROM_MEMORY beyond what S1-S3 state. |

Blocked or degraded: GitHub REST API for S4/S6 repositories (session not enabled; read READMEs through
raw.githubusercontent.com instead); OpenAlex API (daily rate limit exhausted, "Insufficient budget"); no publisher
sites were needed.
