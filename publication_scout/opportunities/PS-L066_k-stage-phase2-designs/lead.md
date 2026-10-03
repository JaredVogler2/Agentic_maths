# PS-L066 lead record

Source: `publication_scout/raw_leads.json` entry PS-L066 (scout BHO-10, tier C, tracks P, O), created 2026-10-02.

**Title (scout):** Certified globally optimal and minimax K-stage (K = 3, 4, 5) single-arm binary-endpoint phase II
designs: exact branch-and-bound to verify or beat the PSO / spherical-coordinate designs.

**Question (scout, condensed):** for standard (p0, p1, alpha, beta) grids, compute provably optimal (min EN under
H0) and minimax (min maximum N, then min EN) K-stage futility designs with exact binomial operating
characteristics; certify global optimality or exhibit designs strictly better than PSO designs (Chen et al.) and
earlier three-stage tables.

**Corrections to the lead record found on 2026-10-03:**
- The PSO work is now a journal paper: Chen P.-Y., Fang X., Chen R.-B., Zhou S., Lee J.J., Wong W.K., JCGS
  35(3):1291–1304 (2026), DOI 10.1080/10618600.2025.2612633, with supplementary tables S1/S2 (four- and five-stage
  designs for p1 − p0 = 0.15) and R/C++ code on figshare (10.6084/m9.figshare.31062046.v1).
- Chen T.T. (1997) Stat Med 16(23):2701–2711 is confirmed bibliographically (it was UNVERIFIED_FROM_MEMORY in the
  lead); its tables were seen only through one example quoted in NCSS PASS ch. 130.

**Comparative advantage (§5).** The design problem is discovery-expensive and verification-cheap: a design is
six to ten integers, and its exact alpha, power and EN are rational numbers computed in milliseconds, so every
claim (ours or a published one) is independently checkable. The statistics literature treats exhaustive search
for K >= 3 as "computationally infeasible" and moved to metaheuristics (PSO), which give no optimality guarantee.
An operations-research style branch-and-bound — monotone pruning on power, a lower bound on EN, and a
Neyman–Pearson upper bound on the power any continuation can still reach — makes certified search for K = 4 and 5
at the published parameter points a matter of seconds to minutes on one core. This is pattern 1
(cheap verification) plus pattern 6 (method transfer from OR to trial design). It needs no new theory, no data and
no domain-expert judgement beyond freezing the design class, which is stated in the source's supplement.

**Risks noted by the scout:** gains over PSO may be zero; K >= 4 single-arm designs are of limited practical use.
Result after the pilot: gains are zero at most points but non-zero at several (see findings), and one published
minimax design is far from EN-minimal.
