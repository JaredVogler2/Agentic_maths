# PS-L018 lead record

Source: `publication_scout/raw_leads.json` (lead_id PS-L018, scout_id S1-08, file scout_scheduling.jsonl), copied in
substance on 2026-10-04. Tier A, scout promise 2, scout confidence open "low", initial status LEAD.

**Title (scout):** Independent computational audit of the Chen-Hall (arXiv, 23 Sep 2026) strong NP-hardness proof for
1|r_j, p_j = p|sum w_j T_j and its 3/2 - 1/(2N) phase-grid algorithm.

**Field:** Scheduling and sequencing; complexity of equal-processing-time single-machine scheduling; verification of a
fresh unrefereed claim.

**Question (scout wording):** "Is the MAX-CUT reduction in Chen-Hall (2026) correct, i.e., for every graph does the
constructed instance (quadratic number of jobs) have optimal total weighted tardiness equal to 'a constant minus a scaled
cut value' as claimed by their normalization theorem? Is the claimed tight ratio 3/2 - 1/(2N) of the phase-grid
assignment algorithm (for the shifted objective F + p sum w_j) valid on all small instances?"

**Scout's strongest known result:** Chen-Hall (2026, unrefereed) claim strong NP-completeness via a MAX-CUT reduction
with polynomially bounded data, plus an O(N^5) phase-grid algorithm with tight ratio 3/2 - 1/(2N) for the shifted
objective. Related equal-p problems (1|r_j,p_j=p|sum w_jU_j, sum T_j) are polynomial (Baptiste).

**Why maybe unresolved (scout):** "The claim is four days old, 38 pages, not refereed; long normalization arguments are a
classic place for gaps."

**Minimal publishable improvement (scout):** if a flaw is found, a counterexample instance with exact values (comment /
note); if no flaw, a certified computational check is supporting evidence only (low standalone value).

**Reasons to reject quickly (scout):** "Most likely outcome is that the reduction is correct (experienced authors), giving
no publication; instance sizes from a quadratic reduction may already be too large for exact solves beyond 4-5 vertices."

Scout sources (2026-09-27): S1 arXiv abstract; Brucker-Knust page (see `literature/SOURCES.md`).

## Corrections to the lead record (2026-10-04)
1. The paper exists and was read in full (v1 only; v2 404). Its abstract matches the scout's quotes verbatim.
2. Instance sizes were not the bottleneck: N = 2n^2 jobs, and the numbers are moderate for small n (n = 4: P = 41 800,
   K about 5.2e10). A generic exact DP solves n = 4 in about 13 s per graph. Time-indexed MIP solves n = 5 in about 1 s per
   graph (solver-reported).
3. The source of "open since 2010" is van den Akker et al. (2010) and Gafarov et al. (2020) (abstracts read).

## Comparative advantage (§5)
An agent can do this audit quickly and better than a human referee in one respect: the reduction is fully explicit. It has
closed-form integer parameters, a quadratic job count and a finite candidate start grid, so it can be instantiated
literally for every small graph and solved exactly by methods that use none of the paper's lemmas. The phase-grid theorem
is a universally quantified inequality over all instances, so exhaustive enumeration over millions of small instances is
cheap. Human referees rarely do either. The weakness is that a finite check can only falsify. If the proof is correct, as
our own reading of every lemma suggests, the audit gives supporting evidence, not a publication. The paper is also 11 days
old, so nobody else has done this yet, but the authors and referees are the natural audience. The value is mainly as a
status signal to the owner, not as a paper.
