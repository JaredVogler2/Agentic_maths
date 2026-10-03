# PS-L025 sources

All accessed 2026-10-03 unless stated. Downloads were kept in /tmp (not committed). SHA-256 of the
PDFs read are given so the exact files can be matched later.

| # | authors, year, title | venue | DOI / arXiv / URL | peer reviewed | inspection | relevance |
|---|---|---|---|---|---|---|
| S1 | Y. Alghouass, A. Driouch, M. Lagmah, F. Meunier (2026), "Bucket Brigades: Uniqueness of the Fixed Point and Three-Worker Asymptotics" | arXiv preprint (math.DS), v1 18 Apr 2026, only version as of 2026-10-03 | arXiv:2604.17127 (pdf sha256 cff74e21...c147924) | no | **full text** (10 pp., pdf and html) | Strongest current work. Uniqueness of fixed point for all n (Thm 1.1); reset map for n=3 (Lemma 2.1); Prop 1.2 (Region 2); Thm 1.3 (v3 <= v2 < v1: fixed point / standard 3-cycle / theta-cycle, nothing else); Sec 3.1 (v3<v1<v2: invariant set Sigma, cycle of length 63,667 at v=(1.2,3,1)); Sec 3.2 (Region 1 outside v1<v2<v3 lacks proof: "This deserves future work."); Sec 3.3 (open problem quote, p. 9). |
| S2 | J.J. Bartholdi III, L.A. Bunimovich, D.D. Eisenstein (1999), "Dynamics of two- and three-worker 'bucket brigade' production lines" | Operations Research 47(3):488-491 | DOI 10.1287/opre.47.3.488 (from S1's reference list + lead record; DOI string itself UNVERIFIED_FROM_MEMORY); author-hosted preprint https://www2.isye.gatech.edu/~jjb/bucket-brigades/papers/3-worker.pdf (rev. Oct 29 1996; sha256 55769651...5e464) | yes | **full text of the author preprint** (10 pp.); the published version (1999_Bartholdi_Bunimovich_Eisenstein.pdf on the same site) is a scanned image, text not extracted | Regions 1/2/3/k, cycle-length list along r2=0.75 (reproduced, F01), Lemma 1 (v1<vn necessary), Sec. 7: "for lines of more than three workers, examples to the contrary are easily found" (last-fastest not sufficient for n>=4). |
| S3 | J.J. Bartholdi III, D.D. Eisenstein (1996), "A production line that balances itself" | Operations Research 44(1):21-34 | DOI 10.1287/opre.44.1.21 ; author preprint fixedpt6.pdf (39 pp.) on the same site | yes | full text of the preprint downloaded; **skimmed** (searched for multi-worker / chaos passages), not read line by line | Foundational convergence for slowest-to-fastest; existence of fixed point. |
| S4 | K.S. Gurumoorthy, A. Banerjee, A. Paul (2009), "Dynamics of 2-worker bucket brigade assembly line with blocking and instantaneous walk-back" | Operations Research Letters 37(3):159-162 | https://www.cise.ufl.edu/~arunava/papers/orl-bucketbrigade.pdf (preprint, sha256 fb61297e...a2a2) | yes | full text (first 2 pages read closely, rest skimmed) | Complete 2-worker classification with stations; no periodic cycles of period > 2 for 2 workers. |
| S5 | D. Armbruster, E.S. Gel (2006), "Bucket brigades revisited: Are they always effective?" | European Journal of Operational Research 172(1):213-229 | metadata from S1 reference list and search snippets (academia.edu / ASU pure) | yes | **metadata/snippet** | 2 workers whose speeds do not dominate (speed crossing at X), passing vs blocking. Not n>=4. |
| S6 | J.J. Bartholdi III, D.D. Eisenstein, Y.F. Lim (2009), "Deterministic chaos in a model of discrete manufacturing" | Naval Research Logistics 56:293-299 | DOI 10.1002/nav.20337 (printed on the pdf) | yes | abstract + first page (author-hosted pdf) | Chaos in a bucket-brigade extension (finite walk-back / discrete); different model. |
| S7 | T. Wallner, D. Krupke, A. Schmidt, S.P. Fekete (2026), "Pass the Bucket: Efficient, Robust, Local Load Balancing for Teams of Heterogeneous Robots" | arXiv preprint (IROS 2026) | arXiv:2608.27085 (sha256 fbd684a4...7c2) | no | abstract + model section skimmed | Recent (Aug 2026) collision-driven robot bucket brigades: different model (robots reverse on collision, finite speed both ways); cites S2, does not address the ADLM open problem. Competition check: not overlapping. |
| S8 | Y.F. Lim, K.K. Yang (2009), "Maximizing throughput of bucket brigades on discrete work stations" | Production and Operations Management 18(1) | metadata only (reference list of S7) | yes | metadata | Discrete stations; not the no-station n>=4 asymptotics. |
| S9 | A.I. Bratcu, A. Dolgui (2005), "A survey of the self-balancing production lines ('bucket brigades')" | J. Intelligent Manufacturing 16(2):139-158 | DOI 10.1007/s10845-004-5885-7 (search result URL) | yes | metadata/snippet | Survey; not read in full (paywalled). |
| S11 | J.J. Bartholdi III, D.D. Eisenstein (1998), "Bucket brigades: A self-organizing scheme for sharing work" | author-hosted teaching note, dated 26 Feb 1998 | https://www2.isye.gatech.edu/~jjb/bucket-brigades/papers/bbrigade.pdf (sha256 f320fab1...679165), accessed 2026-10-03 | yes | **full text** (pdftotext, searched; exercise section read) | Added by red team. Exercise 1C: faster-to-slower sequencing -> "Eventually the faster workers will be constantly blocked by the slowest worker": informal folklore for the generic outcome of F03 (no proof, no exceptions). |
| S12 | S. Childress (2005), course notes on bucket brigades | NYU course notes, Feb 2005 (not peer reviewed) | https://math.nyu.edu/~childres/bb.pdf, accessed 2026-10-03 (novelty re-audit) | no | **full text** | Reset map as a "chain of minima", stated to work for n workers (informal prior form of F01 / Prop. 2.1); claims n >= 4 dynamics can be chaotic, one numerical example v = (3, 3.5, 2, 4) (not decreasing). Nothing on decreasing speeds. See literature/NOVELTY_REAUDIT_2026-10-03.md. |
| S10 | "Hirotsu et al." (named in the task brief) | -- | not found by the searches run today | -- | none | UNVERIFIED: could not identify this source; not used. |

## Searches run (2026-10-03)
- arXiv API `all:"bucket brigade"` sorted by date (50 newest): only S1 and S7 are on bucket-brigade
  production/robot dynamics; the rest are quantum RAM. No follow-up to S1 by its authors as of 2026-10-03.
- arXiv abs page of S1: v1 only.
- WebSearch (extended): "bucket brigade production line dynamics four workers periodic orbits chaos no-station
  instantaneous walk-back" -> S1, survey S9, Armbruster-Gel/Murakami EJOR papers, IFAC 2019 paper; nothing on n>=4 asymptotics.
- WebSearch: "Alghouass Driouch Lagmah Meunier bucket brigades 2026" -> only S1 (arXiv + pith.science mirror).
- WebSearch: Gurumoorthy et al. -> S4.
- Semantic Scholar API and OpenAlex API: **blocked** (HTTP 429 / shared daily budget exhausted). Forward
  citations of S1 were therefore NOT checked through a citation index; substitute: arXiv full-text listing
  (above) and web searches. This is a gap to close next run.

- Red team (2026-10-03): Semantic Scholar `paper/arXiv:2604.17127/citations` returned `{"offset":0,"data":[]}` (0 indexed
  citing papers); OpenAlex still "Insufficient budget"; arXiv API all:"bucket brigade" newest 8 (to 2026-09-30): no
  new production-line paper besides S7; WebSearch (3 extended queries, see red_team report) found S11 only.
  BE96 preprint (fixedpt6.pdf) grep: only an experimental remark on faster-to-slower ("no convergence was evident").

## Quotes (verbatim from S1, arXiv v1)
- p. 9, Sec. 3.3: "Describing the asymptotic behavior of bucket brigades for four workers and more (still assuming
  constant velocities and instantaneous walk-balks) seem to be a challenging open problem." (sic: "walk-balks", "seem")
- p. 9, Sec. 3.2: "However, even though this is proved in the paper by Bartholdi and Eisenstein [3] when v1 < v2 < v3,
  they do not provide any proof for the other values in this region. This deserves future work."
- p. 4: "Experimentally, it seems that the only other possible behavior is the eventual alternation between
  (0, v1/(v1+v3), 1) and (0, 0, v1/(v1+v3)) (...), but a proof remains elusive."
