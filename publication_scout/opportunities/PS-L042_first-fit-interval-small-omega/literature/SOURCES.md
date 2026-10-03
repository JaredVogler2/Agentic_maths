# PS-L042 literature ledger (accessed 2026-10-03)

| # | authors, year | title | venue | id | inspection level | what it gives |
|---|---|---|---|---|---|---|
| S1 | H. A. Kierstead, D. A. Smith, W. T. Trotter, 2016 (arXiv 2015) | First-fit coloring on interval graphs has performance ratio at least 5 | European J. Combin. 51 (2016) 236-254 | DOI 10.1016/j.ejc.2015.05.015; arXiv:1506.00192 | full_text (arXiv v1 PDF, read sections 1-2 and intro) | defines walls (support condition), Prop. 1 (wall => FF lower bound); Fig. 3 FF uses 4 colours on clique size 2; Fig. 5 FF uses 7 colours on clique size 3 (wall T2); 5 <= R <= 8; no exact small values claimed beyond the figures |
| S2 | Peng Li, Yaokun Wu, 2012 | First-Fit chromatic number of interval graphs (conference talk slides, Halifax, June 20 2012) | talk slides, https://math.sjtu.edu.cn/faculty/ykwu/data/Talk/20120620.pdf | URL | full_text (slides) | defines FF(k); slides state FF(1)=1, FF(2)=4, "FF(3) = 12 - 5 = 7", FF(4) >= 11, FF(k) >= 4k-5 (Thm 1), FF(k) <= 8k-9 for k >= 2 (Thm 2), asymptotic FF(k) < 8k - (2-e) log_3 k. The slides give no proof of the upper bound FF(3) <= 7 that we could find; no corresponding journal paper located (Crossref / web search 2026-10-03). |
| S3 | N. S. Narayanaswamy, R. Subhash Babu, 2008 | A note on first-fit coloring of interval graphs | Order 25 (2008) 49-53 | DOI 10.1007/s11083-008-9076-6 | metadata + secondary description (S2, S5) | FF(k) <= 8k - 3 (column construction) |
| S4 | S. V. Pemmaraju, R. Raman, K. Varadarajan, 2004 | Buffer minimization using max-coloring (SODA 2004) | SODA | UNVERIFIED_FROM_MEMORY for venue details | snippet (via S1, S5) | FF(k) <= 10k |
| S5 | W. T. Trotter, research problems page | First-fit coloring of interval graphs | https://trotter.math.gatech.edu/rprob.html | URL | full_text (via fetch summary) | history; Chrobak-Slusarek FF(k) >= 4k-9 (k>=4); 8k-3, Howard 8k-4; no small exact values listed |
| S6 | M. Chrobak, M. Slusarek, 1988 | On some packing problems related to dynamic storage allocation | RAIRO Inform. Theor. Appl. 22 (1988) 487-499 | UNVERIFIED_FROM_MEMORY (cited in S1 ref [1]) | metadata via S1 | R >= 4 |
| S7 | H. A. Kierstead, J. Qin, 1995 | Coloring interval graphs with First-Fit | Discrete Math. 144 (1995) 47-57 | DOI 10.1016/0012-365x(94)00285-q | metadata (Crossref) | FF(k) <= 25.72k |
| S8 | A. Gyarfas, J. Lehel, 1988 | On-line and first fit colorings of graphs | J. Graph Theory 12 (1988) 217-227 | DOI 10.1002/jgt.3190120212 | metadata | introduces walls |
| S9 | D. A. Smith, 2010 | The first-fit algorithm uses many colors on some interval graphs | PhD thesis, Arizona State University | https://keep.lib.asu.edu/items/149332 | metadata only (PDF link returned 404 / HTML on 2026-10-03) | asymptotic 5 - eps; small exact values not checked |
| S10 | I. Curbelo, 2024 | Online coloring of short interval graphs and two-count interval graphs | arXiv:2412.17193 | arXiv | snippet | backup topic (FF on 2-count interval graphs <= 4w-3) |

Searches run 2026-10-03: WebSearch (several phrasings: "first-fit interval clique size 2/3/4", "Grundy number interval graphs clique", "FF(4)"),
arXiv API abs:"first-fit" AND abs:"interval graphs" (3 hits: 2412.17193, 1506.00192, 1211.0297), Crossref queries
"first-fit coloring interval", "grundy number interval graphs", "first-fit interval graph clique" (25 rows each).
OpenAlex and Semantic Scholar APIs were rate-limited (no results). No PDFs committed.

Session 2 (2026-10-03) additions:
| S11 | X. Ye, Y. Xu, Z. Wang, J. Zheng, Y. Li, 2026 | FirstFit online coloring in the random order model | arXiv:2608.29603 | arXiv | abstract (via fetch summary) | random-order FirstFit; no small exact values for interval graphs |
Searches 2026-10-03 (session 2): WebSearch "first-fit coloring interval graphs exact value clique number 3 FF(3) seven colors";
"Grundy number interval graphs clique size 4 maximum first-fit colors computer search"; "first-fit interval graphs clique
size 4 exact number of colors 11". No source stating FF(4) = 11 or a proof of FF(3) <= 7. Smith 2010 thesis PDF
(keep.lib.asu.edu .../Smith_asu_0010E_10043.pdf) and Trotter's 135-First-fit.pdf returned 404: NOT INSPECTED.


## Codex access update, 2026-10-03 (supersedes the S9 access blocker above)

S9 was recovered from the public ASU CloudFront object. Relevant results/wall sections and conclusion were inspected, with full-text searches; this was not a complete line-by-line reading. No FF(4)=11 claim was found in the inspected material. URL, checksum, page ranges and remaining novelty limits are in [the review memo](../expert_review/CODEX_REVIEW_2026-10-03.md). The owner no longer needs to obtain this PDF.
