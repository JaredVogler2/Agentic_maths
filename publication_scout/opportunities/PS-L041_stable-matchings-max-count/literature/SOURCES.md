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

## Additions 2026-10-03 (novelty audit run v8tfe7; details in `NOVELTY_AUDIT_2026-10-03_v8tfe7.md`, raw search output in `novelty_audit_2026-10-03_v8tfe7/`)

| # | authors | year | title | venue | id / URL | inspection | peer reviewed | relevance |
|---|---|---|---|---|---|---|---|---|
| S18 | R. W. Irving, P. Leather | 1986 | The complexity of counting stable marriages | SIAM J. Comput. 15:655-667 | doi:10.1137/0215048 | abstract (Crossref, zbMATH 0611.68015) + secondary (A005154, KOW, Cheng-Rosenbaum) | yes | rotation poset / ideals; IL family only for n = 2^t (1,2,10,268,195472); no odd-n construction |
| S19 | D. Gusfield, R. W. Irving, P. Leather, M. Saks | 1987 | Every finite distributive lattice is a set of stable matchings for a small stable marriage instance | J. Combin. Theory Ser. A 44:304-309 | doi:10.1016/0097-3165(87)90037-9 | abstract + zbMATH review 0616.06009 (full text blocked: ScienceDirect challenge, CORE 403) | yes | size <= k^2-k+4 for a k-element LATTICE, <= n0^4/8; does NOT imply 2k+1-man realisation of H(2k^2;k,k+1) |
| S20 | E. G. Thurber | 2002 | (= S8) | Discrete Math. 248:195-219 | doi:10.1016/S0012-365X(01)00194-7 | zbMATH review 0997.05002 + secondary; full text still unread (publisher blocked; Biola repository link dead) | yes | strict monotonicity + composition bounds (A357271) |
| S21 | A. T. Benjamin, C. Converse, H. A. Krieger | 1995 | (= S9) | DAM 59:285-292 | doi:10.1016/0166-218X(95)80006-P | zbMATH review 0827.05004 | yes | Latin, even order only |
| S22 | A. R. Karlin, S. Oveis Gharan, R. Weber | 2017/2018 | (= S12) | arXiv:1711.01032; STOC 2018 pp. 920-925, doi:10.1145/3188745.3188848 (per OEIS A005154) | https://arxiv.org/abs/1711.01032 | full text (sha256 cfa83be29dd2ded7...) | yes (conf.) | lower-bound survey; no small-n data |
| S23 | C. Palmer, D. Pálvölgyi | 2020 | (= S13) | arXiv:2011.00915v2 | https://arxiv.org/abs/2011.00915 | full text (sha256 5848222ee06570ad...) + BIRS 22w2245 slides (full) | UNVERIFIED | tangled grid; poset <= n^2 elements; C. Thomas TG(n)=Ω(4.17^n) |
| S24 | C. T. Cheng, W. Rosenbaum | 2020/2021 | Stable Matchings with Restricted Preferences: Structure and Complexity | arXiv:2008.08480v2 | https://arxiv.org/abs/2008.08480 | full text §1-2 (sha256 056159bc650c7d09...) | version-dependent | generic poset realisation with O(p+q) agents (4p single-colour); k-range O(kp); not compact enough to give 2k+1 |
| S25 | C. Thomas | 2019 | A recurrence giving a lower bound for stable matchings | OEIS A005154 attachment | https://oeis.org/A005154/a005154.pdf | full text (sha256 073f4b563f741c54...) | no | IL recurrence asymptotics s≈2.280142 |
| S26 | OEIS | — | A005154 a(n)=3a(n-1)^2-2a(n-2)^4 | OEIS | https://oeis.org/A005154 (`novelty_audit_2026-10-03_v8tfe7/A005154.txt`) | full text | no | IL power-of-2 lower bounds |
| S27 | Y. Ishida | 2026 | (= S11) Regular anti-phase templates ... | arXiv:2607.10306v1 | https://arxiv.org/abs/2607.10306 | full text (sha256 042bd5b194c2b2c8...) | no | group templates; prime n gives exactly n; no large odd-n counts |
| S28 | Y. Ishida | 2026 | A Quadratic Lower Bound for the Shield Number of the Stable Marriage Problem ... | arXiv:2609.17418v1 | https://arxiv.org/abs/2609.17418 | full text skim (sha256 9c863e094ffceda4...) | no | blocking pairs, not counts; also checked arXiv:2609.19237, 2607.03167 (irrelevant) |
| S29 | C. En, Y. Faenza | 2025 | All finite lattices are stable matching lattices | arXiv:2504.17916v3 | https://arxiv.org/abs/2504.17916 | full text background (sha256 8d0c60641976e9f0...) | UNVERIFIED | GI 1989 realisation O(|X|^2) time; Blair 1984 |
| S30 | M. Borodin et al. | 2021 | (= S10) Sequences of the Stable Matching Problem | arXiv:2201.00645 | https://arxiv.org/abs/2201.00645 | full text (sha256 fdad42b775ca9604...) | UNVERIFIED | Latin A069124 lower bounds only |
| S31 | A. Fenoaltea et al. (authors UNVERIFIED_FROM_MEMORY) | 2021 | The Stable Marriage Problem: an Interdisciplinary Review from the Physicist's Perspective | arXiv:2103.11458 | https://arxiv.org/abs/2103.11458 | full text §5.3.1 (sha256 9c36a8747abce57e...) | UNVERIFIED | restates IL/Knuth/Thurber; Eilers f(4)=10 unique |
| S32 | Semantic Scholar Graph API | 2026-10-03 | citations of Thurber 2002 (36), KOW (31), Palmer-Pálvölgyi (5), BCK (20), GILS (36), IL 1986 (250) | API | api.semanticscholar.org | metadata (2023-2026 items reviewed by title/abstract) | — | no new max-count constructions; OpenAlex BLOCKED (rate budget) |
| S33 | J. Hidakatsu | 2016 | Structure of the Stable Marriage and Stable Roommate Problems and Applications (MA thesis, U. South Carolina) | thesis | https://people.math.sc.edu/czabarka/Theses/HidakatsuThesis.pdf | full text grep (sha256 ef1f50010cf8571a...) | no | irrelevant (k-optimal matchings) |

Searches run (2026-10-03, run v8tfe7): 28 OEIS queries (helix diagonal and windows, 2848096, new-record variants with
85/388/1790, fixed-k helix rows, keywords "two track", "rotation poset stable", "stable matchings", "stable marriage");
5 arXiv API queries; about 12 web searches; zbMATH API (4 reviews); Semantic Scholar citations (6 seeds). No source contains
85 (n=7), 388, 1790, 8048, 35525, 666498 or a helix/lag/two-track construction. Not read (blocked): full texts of
IL 1986, GILS 1987, Thurber 2002, BCK 1995; Ong et al. poster (JSTOR); Weber 2020 thesis (proxy 502); "Eilers 2016"
could not be identified (no such item found; OEIS cites Eilers 1999 ICC TR1999-2 via Thurber and an order-5 paper "in preparation").
