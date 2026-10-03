# PS-L030 sources (accessed 2026-10-03)

Inspection levels: FULL = full text read (relevant sections); ABS = abstract/metadata only; SNIP = search snippet;
UNVERIFIED_FROM_MEMORY = recalled, not re-read this session.

| # | authors, year, title | venue / id | peer reviewed | inspection | relevance |
|---|---|---|---|---|---|
| S1 | J. Qian, F. Schalekamp, D. P. Williamson, A. van Zuylen, 2011/2014/2015, "On the integrality gap of the subtour LP for the 1,2-TSP" | arXiv:1107.1630v3 (25 Feb 2014); LATIN 2012, LNCS 7256, doi:10.1007/978-3-642-29344-3_51; Math. Programming 150 (2015), doi:10.1007/s10107-014-0835-4 | yes (journal) | FULL (arXiv v3: abstract, §1, §5, §6); journal version ABS only | Source of the conjecture (Conjecture 2) and the n <= 12 computation. sha256(arXiv PDF) b2fe5cc3...e09e5 (not committed). |
| S2 | W. Cook, S. Hougardy, M. Petrich, 2026, "Extending exact integrality gap computations for the metric TSP" | arXiv:2603.12995v5 (8 Sep 2026) | no (preprint) | FULL (v5, all 7 pages) | Complete extreme-point lists to n = 16; old lists missed 1 (n=11) and 22 (n=12) vertices. Only metric 4/3 conjecture; no mention of 1,2-TSP or 10/9 (other than the half-integral n=6 gap value). sha256(PDF) 4571c237...e7c05c (not committed). |
| S3 | W. Cook, S. Hougardy, M. Petrich, 2026, "Vertices of the Subtour Polytope" | bonndata doi:10.60507/FK2/JK95PC, dataset version 3.0 (released 2026-09-08), licence CC BY 4.0 | n/a (data) | FULL (README, file listing via Dataverse API) | Data used by the pilot: vertices6..12.txt, vertices13.7z (n=6..11 copied into work/data with attribution; hashes in work/README.md). |
| S4 | M. Mnich, T. Mömke, 2013/2018, "Improved integrality gap upper bounds for TSP with distances one and two" (journal title "... traveling salesperson problems with distances one and two") | arXiv:1312.2502v2; Eur. J. Oper. Res. 266 (2018) (ScienceDirect S0377221717308792) | yes | ABS (arXiv abstract) | 5/4 with one extra cut; 7/6 for half-integral optimal LP solutions; tight 10/9 when LP value = n and the support is subcubic. Does not settle the conjecture. |
| S5 | G. Benoit, S. Boyd, 2008, "Finding the exact integrality gap for small traveling salesman problems" | Math. Oper. Res. 33(4):921-931, doi:10.1287/moor.1080.0337 | yes | cited via S2 (FULL of S2); original not read | Framework (vertex enumeration + gap LP), metric case n <= 10. |
| S6 | S. Boyd, P. Elliott-Magwood, 2010, "Structure of the extreme points of the subtour elimination polytope of the STSP" | RIMS Kôkyûroku Bessatsu B23:33-47 | yes | cited via S2; original not read | n = 11, 12 lists used by S1; shown incomplete by S2. |
| S7 | S. Boyd, "Vertices of the subtour elimination polytope" web page (2011) | www.site.uottawa.ca/~sylvia/subtourvertices | no | cited via S1, S2; not opened | Old lists used by S1. |
| S8 | T. Villa, E. Vercesi, J. Barta, M. Mastrolilli, 2025/2026, "The integrality gap of the TSP is 4/3 if the LP solution has at most n+6 [n+8] non-zero components" | arXiv:2507.07003v2; optimization-online 2026/08 (n_plus_8.pdf) | no | FULL first page + grep of n+8 version for 1,2-TSP terms (none) | Metric case only; a structural "few extra edges" method that could in principle be adapted to {1,2} costs (possible competitor route). |
| S9 | Z. Song, 2026, "A sharper explicit bound on the subtour-LP integrality gap for metric TSP" | arXiv:2609.34600v1 | no | ABS | Metric 3/2 - eps; irrelevant to 1,2-TSP. |
| S10 | E. Vercesi et al., 2025 (Disc. Optim. 57); A. Sosso, A. M. Bernardelli, S. Gualandi, 2025/2026 (Optim. Lett., arXiv:2511.05045) | small-ATSP integrality gaps | yes / yes | ABS | Active small-n integrality-gap computation groups (ATSP); no 1,2-TSP. |
| S11 | Semantic Scholar citation lists of S1 (journal DOI and arXiv id) | api.semanticscholar.org, 2026-10-03 | n/a | metadata | 8 distinct citing works, latest 2024 ("On approximating a new generalization of traveling salesman problem", title only); none revisits the 1,2-TSP small-n computation. OpenAlex citing lists NOT checked (rate limit). |
| S12 | A. Adamaszek, M. Mnich, K. Paluch, 2018, "New approximation algorithms for (1,2)-TSP" | ICALP 2018, LIPIcs 107:9 | yes | SNIP | Approximation algorithms; quotes 10/9 as best known gap lower bound (Williamson). |
| S13 | D. P. Williamson, 1990, M.S. thesis (MIT): 9k-node family with 1,2-TSP subtour gap 10/9 | as quoted in S1 §1 ("extended to a class of instances on 9k nodes for any positive integer k by Williamson [23]") | thesis | UNVERIFIED_FROM_MEMORY for details; claim taken from S1 (FULL) | Implies gap_n >= 10/9 whenever 9 divides n: the next tight case after n = 9 is n = 18. |

## Searches run (2026-10-03)
* WebSearch: "Qian Schalekamp Williamson van Zuylen 1,2 TSP subtour integrality gap 10/9"; "Cook Hougardy Petrich 2026
  subtour elimination polytope extreme points enumeration"; "\"1,2-TSP\" subtour LP integrality gap 10/9 conjecture"
  (extended); "Petrich master thesis 2026 Bonn integrality gap"; "integrality gap subtour relaxation TSP one and two
  small instances computational 2023-2026" (extended); "distances one and two / 1,2-TSP integrality gap subtour 10/9
  proof half-integral 2020..2026" (extended).
* arXiv API: abs:subtour AND abs:integrality (60 newest, back to 2011); abs:"distances one and two"; abs:"1,2-TSP";
  abs:"TSP(1,2)"; abs:"subtour polytope".
* Semantic Scholar citations of S1 (both ids).
* Not done: OpenAlex citing list (rate-limited), Google Scholar "cited by" (not attempted), Petrich's 2026 Bonn
  master's thesis (not found online), Elliott-Magwood's Ottawa thesis (not searched).
