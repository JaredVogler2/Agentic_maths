# PS-L024 sources

All accessed 2026-10-03 unless stated. Inspection level in brackets. Hashes are SHA-256 of the PDFs as downloaded
(PDFs not committed; the primary source is CC-BY but only quotes are kept here).

## Primary source
1. **Zayas-Cabán, G. & Cochran, A. L. (2023; online 2022).** "Scheduling servers in a two-stage queue with abandonments
   and costs." *Probability in the Engineering and Informational Sciences* 37(3):833–851. doi:10.1017/S0269964822000213.
   Open access (CC-BY), PDF from cambridge.org, sha256 `2a16abde7cc2882de6fe8236755eeab50704d542f230fe0e4f5bc21a8ccf3789`.
   **[full text, read]** Online appendix (supplementary PDF, sha256
   `b81ae2d67cb00801b56746f4e28268b8f477549b15edfa60320d24f4f9d52a9a`) **[searched by keyword; numerical part skimmed]**.
   Peer reviewed. No arXiv version was found (arXiv listing search and web search, 2026-10-03).
   Relevant content: model (Section 3), operator T (Section 4.1, p. 836), Theorems 4.5 and 4.6 (pp. 838–839, static
   priority conditions), the monotonicity conjecture (Section 5.1, pp. 839–840), conclusion (p. 845).

## Prior art that bears directly on the conjecture
2. **Larrañaga, M., Ayesta, U. & Verloop, I. M. (2013).** "Dynamic fluid-based scheduling in a multi-class abandonment
   queue." *Performance Evaluation* 70(10):841–858. doi:10.1016/j.peva.2013.08.009. Author copy
   https://www.irit.fr/~Urtzi.Ayesta/argi/perf-2013.pdf, sha256
   `3c3542328f71cfa5f55b0055b9b7c55215bffa78f380ad3b6f95c20c7cb90418`. **[full text, Sections 1–3.3 read; Section 4–5
   skimmed]** Peer reviewed. Cited by the primary source as [30].
   Their "Stochastic Model 1" (abandonment also during service, holding cost per customer, lump abandonment cost)
   with K = 2 classes is exactly the primary source's model with p = 0. Proposition 1 (fluid model, proved) gives a
   switching curve h(n1) that is *decreasing* in n1 (Remark 2) when c̃1µ1 ≥ c̃2µ2 and c̃1µ1/θ1 ≤ c̃2µ2/θ2: class 1 is
   served below the curve and class 2 above it. Section 3.3 / Figure 3 report that the optimal policy of the
   *stochastic* model, computed by value iteration, has the same shape ("priority is given to class 2 above the curve
   and to class 1 below the curve"). A decreasing curve of this orientation is non-monotone in x1 in the sense of the
   primary source's conjecture. Floating-point value iteration only; no exact certification and no truncation study
   reported in the parts read.
3. **Down, D. G., Koole, G. & Lewis, M. E. (2011).** "Dynamic control of a single-server system with abandonments."
   *Queueing Systems* 67:63–90. doi:10.1007/s11134-010-9201-2. **[abstract only, via Semantic Scholar API]**; the
   VU repository copy (research.vu.nl/files/2953307/276513.pdf) and core.ac.uk/download/pdf/15472217.pdf returned 403
   through the proxy. The p = 0 special case of the primary source. Abstract: c–µ rule fails in general, abandonment
   ordering condition recovers priority; counterexamples show the condition is not necessary. Whether it displays
   non-monotone optimal policies is UNVERIFIED (not read).
4. **Atar, R., Giat, C. & Shimkin, N. (2010).** "The cµ/θ rule for many-server queues with abandonment." *Operations
   Research* 58(5):1427–1439. **[metadata; as summarised in the primary source and in source 2]** Origin of the
   cµ/θ index that competes with cµ at large queue lengths.

## Other sources checked (forward citations and recent work)
5. Semantic Scholar citations API for doi:10.1017/S0269964822000213 (2026-10-03): 2 citing papers —
   Baniasadi, Griffin & Chakraborty (2026), "Emergency Department Patient Flow Optimization with an Alternative Care
   Threshold Policy", arXiv:2601.10041 **[abstract]**; Sun, Zhang & Li (2025), "Two-stage queueing model for electric
   vehicles charging stations with dynamic server allocation", J. Energy Storage, doi:10.1016/j.est.2025.117953
   **[title/metadata]**. Neither addresses the monotonicity conjecture. OpenAlex reports cited_by_count = 1
   (OpenAlex API budget then exhausted).
6. Semantic Scholar citations API for the Down–Koole–Lewis paper (68 citing works listed, titles scanned
   **[metadata]**): includes Bhulai, Blok & Spieksma (2019, Ann. Oper. Res., doi:10.1007/s10479-019-03131-3,
   **[abstract]**: conditions for strict priority via smoothed rate truncation), Chen, Gayon & Lemaire (2022, Oper.
   Res. technical note, doi:10.1287/opre.2022.2285, **[title]**: necessary and sufficient conditions for strict
   priority), Legros, Jouini & Koole (2018, Oper. Res. 66(1):200–209, doi:10.1287/opre.2017.1652, **[title]**),
   Blok (2016, Leiden PhD thesis, **[title]**), Larrañaga–Ayesta–Verloop (2015, Queueing Systems 81:99–169,
   doi:10.1007/s11134-015-9445-y, **[title]**). None of the titles concerns the two-stage tandem with routing.
7. **Andradóttir, S. & Ayhan, H. (2023).** "Optimal Server Assignment in Queues with Flexible Servers and Abandonments."
   *Stochastic Systems*, doi:10.1287/stsy.2023.0109. **[abstract via OpenAlex]** Throughput, two servers; different
   problem.
8. **Ayhan, H. (2022).** "Server assignment policies in queues with customer abandonments." *Queueing Systems*
   100:393–395, doi:10.1007/s11134-022-09792-5. **[metadata only; paywalled]** The "Ayhan open question" of the lead;
   its text was not read, so its exact question is UNVERIFIED and was not attacked.
9. **Chatterjee, B., Andradóttir, S. & Ayhan, H. (2026).** "Collaboration versus Specialization in Service Systems with
   Impatient Customers." arXiv:2601.15636 **[abstract]**. Throughput, collaborative servers; different problem.
10. **Wu, R., Ayhan, H. & Down, D. G. (2026).** "Maximizing Throughput in an M/G/1 Queue with Customer Abandonments."
    arXiv:2606.26544 **[abstract]**. Different problem.
11. **Wu, R. & Ayhan, H. (2025).** "Service Rate Control in Queues with Abandonments." arXiv:2511.08523 **[search
    snippet]**. Different problem.

12. **Lu, S., Pender, J. & Lewis, M. E. (2026).** "Control policies for a two-stage queueing system with parallel and
    single server options." arXiv:2601.13576 **[abstract; full text grepped for abandon/monotone/Zayas]**. Clearing
    system without abandonment in the controlled part; notes that a natural monotonicity conjecture fails for value
    differences in their model (different model). Cites Zayas-Cabán, Xie, Green & Lewis (2016), "Dynamic control of a
    tandem system with abandonments", Queueing Systems 84(3):279–293 **[metadata only]** (reward model; ZC&C's [49]).

## Searches run (2026-10-03)
- Web: "Down Koole Lewis ... switching curve counterexample optimal policy not monotone"; "two-class queue abandonments
  holding cost single server optimal policy not monotone / non-monotone / not a switching curve"; "single server tandem
  queue abandonments holding cost ... switching curve monotone 2024 2025 Zayas-Caban"; "Ayhan Server assignment
  policies in queues with customer abandonments".
- APIs: Semantic Scholar citations (primary source, DKL 2011); OpenAlex works (primary, DKL, Ayhan 2022, Stoch. Syst.
  2023, BBS 2019) until the daily budget ran out; arXiv abstract pages.
- §9.6 check in the discovery's own terms: "tandem queue single server abandonment optimal policy non-monotone /
  not monotone switching curve holding cost routing probability"; "cµ/θ rule tandem two-stage queue flexible server
  abandonment switching curve stochastic optimal policy value iteration". Nothing beyond sources 2 and 12.
