# PS-L069 sources (accessed 2026-10-03 unless stated)

Full texts are not committed (licences); SHA-256 of the downloaded PDFs is in `pdf_sha256.txt`.

| # | source | venue / id | peer reviewed | inspection level | relevance |
|---|---|---|---|---|---|
| S1 | Montemanni R., Ceschia S., Schaerf A. "A compact model for the home healthcare routing and scheduling problem" | EURO J. Comput. Optim. 13 (2025) 100101, doi:10.1016/j.ejco.2024.100101; PDF via air.uniud.it/retrieve/02b9fc7b-... | yes | **full text** (Sec. 3-5, Tables 3-4 read line by line) | Problem definition restated (Sec. 3), weights lambda1=lambda2=lambda3=1/3 (Sec. 5.1), per-instance LB/UB for sets B-G of the Mankowska benchmark; B6, B9, B10 and all C-G instances lack proven optima as of this paper; set A "not challenging enough for any of the methods". |
| S2 | Ceschia S., Da Ros F., Di Gaspero L., Mancini S., Maniezzo V., Montemanni R., Rosati R.M., Schaerf A. "A unified formulation for home healthcare routing and scheduling problems" | ITOR (2025, online), doi:10.1111/itor.70140; air.uniud.it/handle/11390/1321406 | yes | **full text** (Sec. 1, 7.1 read; skimmed rest) | The Uniud "unified framework"; Sec. 7.1 explicitly defers Mankowska results to S1 and S3; no new Mankowska bounds. |
| S3 | Ceschia S., Di Gaspero L., Rosati R.M., Schaerf A. "Multi-neighborhood simulated annealing for the HHCRSP" | ITOR 33(1):38-67 (2026), doi:10.1111/itor.13585 | yes | full text (grep-level: lines on optimality in group B) | "we consistently achieved optimal solutions for seven out of 10 instances in group B. We always find the same value for the remaining three, but whether it is optimal is unknown." |
| S4 | Reula M., Parreño-Torres C., Lamas-Fernandez C., Martinez-Sykora A. "A flexible mathematical model for Home Health Care Problems" | EJOR 327(3):791-807 (2025), doi:10.1016/j.ejor.2025.05.055 | yes | **abstract only** (Semantic Scholar/IDEAS; ScienceDirect 403, Southampton eprints 403/401, CORE 403/429) | Claims "a larger number of optimal solutions and stronger lower bounds on benchmark instances"; per-instance table NOT seen. Blocker for openness confirmation. |
| S5 | IOLab Uniud, hhcrsp data and toolbox repository | github.com/iolab-uniud/hhcrsp commit d4b8e9b76ef8fea99d608edb6d8876df50c9eca2 (2025-11-27), MIT | n/a | full (cloned) | 70 Mankowska instances in JSON; 70 best-known solutions; Python validator (cost = (travel + total tardiness + max tardiness)/3). |
| S6 | IOLab hhcrsp-toolbox | github.com/iolab-uniud/hhcrsp-toolbox commit 2df6d6d (2024-05-22) | n/a | cloned, grep only | No best-known/LB table found. |
| S7 | Kummer A.F. hhcrsp-dataset-2021 | github.com/afkummer/hhcrsp-dataset-2021 | n/a | cloned, listing only | Alternative (Kummer) dataset; not used. |
| S8 | Mankowska D.S., Meisel F., Bierwirth C. "The home health care routing and scheduling problem with interdependent services" | Health Care Manag. Sci. 17(1):15-30 (2014) | yes | **not opened** (definition taken from S1 Sec. 3 and S5 validator) | Primary source of the benchmark. UNVERIFIED_FROM_MEMORY beyond what S1 states. |
| S9 | Kummer A.F., de Araújo O.C.B., Buriol L.S., Resende M.G.C. "A BRKGA for the home health care problem" | ITOR 31(3):1859-1889 (2024); arXiv:2206.14347 | yes | citation via S1 only | Source of CPLEX 2 h LBs (MILP column of S1 Tables 3-4). |
| S10 | Semantic Scholar citation lists of S1 (9 citing works) and S4 (3 citing works) | api.semanticscholar.org | n/a | metadata | No citing work's title indicates new exact results on the Mankowska benchmark (titles: unified formulation (S2), Reula (S4), reviews, other variants). |

## Added by the red team / finalizer, 2026-10-03 (see `red_team/RED_TEAM_2026-10-03.md` §4)
Correction: S3 shares two authors (Ceschia, Schaerf) and the IOLab group with S1; it is a second source from the same
group, NOT an independent confirmation of S1.

| # | source | venue / id | peer reviewed | inspection level | relevance |
|---|---|---|---|---|---|
| S11 | van Montfort, Leitner, Paradiso, "An exact algorithm for vehicle routing problems with temporal dependency constraints" | arXiv:2604.16064v1 (17 Apr 2026), sha256 56f19fa4... | no (preprint) | full text (red team: grep + related-work and problem sections) | Price-cut-and-enumerate for synchronisation, min/max gaps, precedence; Solomon-derived instances, NOT Mankowska. Implements the A2 route; fourth active exact group. No collision. |
| S12 | Qiu, Wang, Yin, Cheng, Wei, "An exact algorithm for the HHCRSP with variable departure times" | Annals of OR (2025), doi:10.1007/s10479-025-06690-w | yes | metadata only | Unknown whether Mankowska data are used. |
| S13 | Algendi, Urrutia, Hvattum, Melo, "Nested logic-based Benders decomposition for an integrated home healthcare problem" | EJOR 328(1):32-48 (2026) | yes | abstract (IDEAS) | Own 40 instances; not Mankowska. |
| S14 | Kummer et al. (S9) arXiv:2206.14347 | arXiv | - | full text, grep (red team) | Confirms Mankowska et al. 2014 proved optimality only for the 10-patient instances. |
| S15 | Original Mankowska instance files, HHCRSP.zip (05.05.2015) | prodlog.wiwi.uni-halle.de/forschung/research_data/hhcrsp, sha256 e588db2cca99193b3857c8bb7b9c05d8ed6ea3d378786b789beb205144edb679 | n/a | full (data; diffed field by field) | IOLab JSON rounds distances to 3 decimals (F04). |
| S16 | OpenAlex record of S4 (abstract + reference list) | api.openalex.org | n/a | abstract + references | S4 cites S1, so S4 very likely compares against S1's per-instance table. |
