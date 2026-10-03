# PS-L041 sources

All accessed 2026-10-03 unless stated. Inspection levels: full text / abstract / metadata / snippet. Local copies of
OEIS text-format entries are in this folder (OEIS content is CC BY-SA 4.0).

| # | authors | year | title | venue | id / URL | inspection | peer reviewed | relevance |
|---|---|---|---|---|---|---|---|---|
| S1 | D. Eilers (entry author); OEIS | 2022, rev. #30 May 2025 | A357269 Maximum number of stable matchings in the stable marriage problem of order n | OEIS | https://oeis.org/A357269 (`A357269.txt`) | full text | no | DATA 1,2,3,10,16; a(5)=16 by MiniZinc (Eilers, "in preparation"); Knuth 1976 problem; Latin max at n=5 is 14 |
| S2 | D. Eilers; OEIS | 2022, rev. #23 May 2025 | A357271 Lower bounds ... based on composing smaller instances | OEIS | https://oeis.org/A357271 (`A357271.txt`) | full text | no | 1,2,3,10,16,48,71,268,330,1000,1231,6472,...; "a(6), a(8), a(10), a(12), and a(16) are also conjectured to be exact"; points to Ong et al. 2025 |
| S3 | R. Ong, B. Ang, A. Ho, D. Eilers, J. Marks, G. Buzi | 2025 (poster 2024) | Improved lower bounds for n=7, 9, 11, 13, 15 (file); poster "Improved Hill Climbing for the Stable Marriage Problem", IFoRE 2024 | OEIS file a357271_1.txt; JSTOR community.39515645 | https://oeis.org/A357271/a357271_1.txt (`oeis_a357271_1_ong2025.txt`) | full text (file); poster not read | no | lb(7)=81, lb(9)=365, lb(11)=1690, lb(13)=7123, lb(15)=27059 with explicit instances (all reproduced here) |
| S4 | D. Eilers; OEIS | 2022 | A351413 max # stable matchings, Latin SMP | OEIS | https://oeis.org/A351413 (`A351413.txt`) | full text | no | 1,2,3,10,9,48,61; explicit Latin instances incl. dihedral order-6 with 48 (reproduced) |
| S5 | N. J. A. Sloane (from Thurber 2002) | 2002 | A069156 | OEIS | https://oeis.org/A069156 | full text | no | first-column Thurber bounds |
| S6 | D. Eilers; OEIS | 2023 | A368419 counts of reduced order-5 instances by # stable matchings | OEIS | https://oeis.org/A368419 (`A368419.txt`) | full text | no | 176130 reduced order-5 instances with 16 |
| S7 | N. J. A. Sloane; D. Eilers; S. A. Irvine | 2002-2025 | A069124 (pseudo-Latin, Thurber Table 1) and A371810 | OEIS | https://oeis.org/A069124 | full text | no | related lower-bound families |
| S8 | E. G. Thurber | 2002 | Concerning the maximum number of stable matchings in the stable marriage problem | Discrete Math. 248:195-219 | doi:10.1016/S0012-365X(01)00194-7 | metadata (via OEIS, OpenAlex: 25 citing works) | yes | composition lower bounds (App. C), strict monotonicity of M(n) (as quoted by OEIS) |
| S9 | A. T. Benjamin, C. Converse, H. A. Krieger | 1995 | How do I marry thee? Let me count the ways | Discrete Appl. Math. 59:285-292 | doi:10.1016/0166-218X(95)80006-P | metadata (OEIS ref) | yes | Latin marriage lower bounds |
| S10 | M. Borodin et al. (11 authors, T. Khovanova) | 2021/2024 | Sequences of the Stable Matching Problem | arXiv:2201.00645 | https://arxiv.org/abs/2201.00645 | metadata (arXiv API) | J. Integer Seq. version per lead record (UNVERIFIED) | sequences background |
| S11 | Y. Ishida | 2026 | Regular anti-phase templates in the stable marriage problem: a generator criterion, its converse, and a counting bound | arXiv:2607.10306 | https://arxiv.org/abs/2607.10306 | abstract | no | group-template instances; bound sharp for order <= 5 and Klein group; no claim above 48 for order 6 (abstract) |
| S12 | A. R. Karlin, S. Oveis Gharan, R. Weber | 2017 | A Simply Exponential Upper Bound on the Maximum Number of Stable Matchings | arXiv:1711.01032 (STOC 2018, UNVERIFIED_FROM_MEMORY) | https://arxiv.org/abs/1711.01032 | metadata | yes (conf.) | c^n upper bound |
| S13 | C. Palmer, D. Pálvölgyi | 2020 | At most 3.55^n stable matchings | arXiv:2011.00915 | https://arxiv.org/abs/2011.00915 | metadata | UNVERIFIED | 3.55^n upper bound |
| S14 | D. E. Knuth | 1976 | Mariages Stables | Presses Univ. Montréal | https://www-cs-faculty.stanford.edu/~knuth/ms.html | metadata (OEIS ref) | book | origin of the problem (Research Problem 5 per OEIS) |
| S15 | D. Gusfield, R. W. Irving | 1989 | The Stable Marriage Problem: Structure and Algorithms | MIT Press | — | metadata (OEIS ref) | book | Open Problem #1; rotation/lattice algorithms used in our lattice counter (from memory: UNVERIFIED_FROM_MEMORY) |
| S16 | Biola University news | 2025 | Three Biola students make significant discoveries regarding a matching algorithm | web | https://www.biola.edu/blogs/biola-news/2025/three-biola-students-make-significant-discoveries-regarding-a-matching-algorithm | full text | no | hill climbing with seeded profiles; no n values stated |
| S17 | Stuckey, Marriott, Tack | 2025 | MiniZinc Handbook, stable-marriage.mzn | docs | https://docs.minizinc.dev/en/stable/modelling2.html | metadata | no | the model Eilers extended |

Searches run (2026-10-03): web "maximum number of stable matchings" order 6 / 6x6 2025 2026 (snippet; only asymptotic
papers); web Eilers order 5 16 (snippet; nothing new); web "Improved Hill Climbing for the Stable Marriage Problem"
(snippet → S16); arXiv API abs:"number of stable matchings" sorted by date (metadata; newest relevant S11);
arXiv API abs:"stable marriage" AND maximum AND "stable matchings" (metadata; nothing on exact small n);
OpenAlex Thurber 2002 citing list (BLOCKED: rate limit after the work lookup).
Not read: Thurber 2002 full text, Converse 1992 thesis, Gusfield-Irving 1989, Manlove 2013, the Ong et al. poster,
the 2023 Biola project report.
