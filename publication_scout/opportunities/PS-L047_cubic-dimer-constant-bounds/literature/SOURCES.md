# PS-L047 sources (accessed 2026-10-03 unless stated)

Normalisation used throughout this folder: **per site** (log of the number of perfect matchings divided by the number
of vertices). He 2026 (eq. 1.2), Csikvári 2016 (ln pm(G)/v(G)), Friedland–Peled 2005 and FKLM 2008 (|m|_pr = number
of lattice points) all use per-site normalisation, so their numbers are directly comparable. A per-dimer
normalisation would double every value (e.g. Schrijver 0.440076 per site = 0.880152 per dimer).

| # | authors | year | title | venue | id / URL | inspection | peer reviewed | relevance |
|---|---|---|---|---|---|---|---|---|
| S1 | Qidong He | 2026 | A new upper bound on the dimer constant of Z^3 | arXiv preprint, v2 11 Aug 2026 | arXiv:2607.28810 | full text (PDF v2, pdftotext), sha256 e8dc1b8a... | no | Upper bound 0.452130 (Table 2, (m,n)=(5,5), 16.5 h Java run); states best lower bound 0.441075 = (1/2)log(5^5/6^4)+0.001 (Csikvári 2016). **Footnote 1:** "Csikvári noted to us that the number 0.001 was not optimal and, according to a computation by GPT which was not human-verified, could be plausibly improved to at least 0.002775." Acknowledgment credits GPT-5.6 Sol Ultra for the diagonal-layer idea. Says upscaling of the earlier transfer-matrix approach "remains computationally prohibitive". |
| S2 | Péter Csikvári | 2016 (arXiv 2014) | Matchings in vertex-transitive bipartite graphs | Israel J. Math. 215(1):99–134 | arXiv:1407.5409 (v2, 27 Jul 2014) | full text of arXiv v2 (sha256 1299a056...); published version NOT read | yes | Theorem 1.4: for vertex-transitive d-regular bipartite G the gap g(p)=λ_G(p)−G_d(p) is monotone increasing, g ≥ ∫_0^p f(x)^ℓ dx. Remark 4.3 (extends to lattices) and Remark 4.4 (for Z^3: compute λ_L(p) precisely for p away from 1 and use g(1) ≥ g(p)). The arXiv v2 does NOT contain the explicit number 0.441075; the "+0.001" is attributed by He (S1). Published-version wording: UNVERIFIED_FROM_MEMORY/attribution only. |
| S3 | Shmuel Friedland, Uri N. Peled | 2005 (arXiv 2004) | Theory of computation of multidimensional entropy with an application to the monomer-dimer problem | Adv. Appl. Math. 34(3):486–522 | arXiv:math/0402009 | full text (arXiv v1, sha256 1af5cabb...) | yes | Theorem 6.6 (the transfer-matrix lower and upper bounds used here); Table 4 (log β~(m1,m2) for torus cross-sections up to (6,4), the last from Lundow); dimer lower bound from Table 4 = 0.3794013885, "a weak lower bound"; best lower bound stated as 0.4400758 from Schrijver (5.4). |
| S4 | S. Friedland, E. Krop, P. H. Lundow, K. Markström | 2008 (arXiv 2006) | On the validations of the asymptotic matching conjectures | J. Stat. Phys. 133:513–533 (venue/pages UNVERIFIED_FROM_MEMORY) | arXiv:math/0603001 (v3) | full text of arXiv version (sha256 c2aff70b...) on the passages grepped (intro, §1 bounds) | yes | Monomer-dimer h_3 bounds (h_3 ≥ 0.7845241927 earlier; new lower via h_3(0.6814)); for the pure dimer constant restates 0.440075 as best known lower bound and 0.457547 (Lundow) as upper. No transfer-matrix dimer lower bound better than Schrijver. |
| S5 | Caroline J. Klivans, Nicolau C. Saldanha | 2025 | Domino tilings beyond 2D | arXiv:2507.22625 (Surveys in Combinatorics 2026) | arXiv:2507.22625 | full text grepped for "entropy", "lower bound", "0.44" | survey (LMS LNS) | No numerical lower-bound improvement on the 3D dimer constant. |
| S6 | Per Håkan Lundow | 2001 | Compression of transfer matrices | Discrete Math. 231:321–329 | doi:10.1016/S0012-365X(00)00327-1 (DOI UNVERIFIED_FROM_MEMORY) | not read; value 0.457547 = log β~(6,4)/24 read in S3 Table 4 and reproduced here | yes | previous upper bound; (6,4) value reproduced by F01. |
| S7 | Mihai Ciucu | 1998 | An improved upper bound for the 3-dimensional dimer problem | Duke Math. J. 94(1):1–11 | — | not read (cited in S1, S3) | yes | upper bound 0.463107 = log β~(4,4)/16, reproduced by F01. |
| S8 | A. Schrijver | 1998 | Counting 1-factors in regular bipartite graphs | J. Combin. Theory B 72:122–135 | — | not read (statement quoted in S2 Thm 1.1 and S3 (5.2)) | yes | gives λ_3 ≥ (1/2)log(5^5/6^4) = 0.440075842629... (computed here in arb). |
| S9 | J. F. Nagle | 1966 | New series-expansion method for the dimer problem | Phys. Rev. 152:190–197 | — | not read; value 0.446 as quoted in S1 | yes | non-rigorous estimate. |
| S10 | L. Vanderstraeten, B. Vanhecke, F. Verstraete | 2018 | (tensor-network dimer entropy, title UNVERIFIED) | (venue UNVERIFIED) | — | not read; 0.44988452 as quoted in S1 | — | non-rigorous estimate. |
| S11 | T. Otsuka, Y. Akutsu | 2022 | Residual entropy of the cubic dimer model: the higher order tensor renormalization group approach | J. Phys. Soc. Jpn. 91(5):055003 | — | not read; 0.44715 as quoted in S1 | yes | non-rigorous estimate. |
| S12 | Péter Csikvári | 2017 | Lower matching conjecture, and a new proof of Schrijver's and Gurvits's theorems | J. Eur. Math. Soc. 19(6):1811–1844 | — | not read (cited in S1) | yes | 2-lift inequality used by He for the upper bound. |

## Searches run (2026-10-03)
* arXiv API: `ti:"dimer constant"` (→ S1 and Huo et al. 2007 only); `au:Csikvari` (all 2014–2026 listings; no new
  dimer-constant paper as of 2026-09-16 latest listing); `ti:matchings AND ti:vertex AND ti:transitive`;
  `au:Friedland AND ti:entropy`; `abs:dimer AND abs:"lower bound" AND abs:lattice`; `abs:"cubic lattice" AND
  abs:"perfect matchings"`; `abs:"monomer-dimer" AND abs:entropy AND abs:bound`; `ti:domino AND ti:tilings AND
  ti:beyond`. Script: `literature/arxiv_query.sh`.
* WebSearch: "lower bound dimer entropy cubic lattice Z^3 perfect matchings 0.441 improved"; '"dimer"
  "three-dimensional" entropy rigorous lower bound 2024 OR 2025 OR 2026 arXiv Csikvári lower matching'. Hits: S1, S3,
  S4, Friedland–Gurvits (math/0603410, monomer-dimer), Priezzhev (old Hammersley-bound improvement, not read).
* Not run / not available: OpenAlex/Semantic Scholar citing-work lists of S1 and S2 (left for the red team).

## Full texts
PDFs were downloaded to the session scratchpad for reading and are not committed (licence); hashes above.
