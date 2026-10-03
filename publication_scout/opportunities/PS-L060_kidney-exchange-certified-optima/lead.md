# PS-L060 lead record

Source: `publication_scout/raw_leads.json`, `lead_id` PS-L060 (scout id BHO-04, file `scout_tierC_biomed_healthops.jsonl`,
scout promise 3). Tracks P, O. Field: health-care operations (kidney exchange programmes, cycle/chain packing ILPs).

**Lead question (verbatim from the lead record):** "Using the publicly released 4,320-instance KEP benchmark and
49-method results of Barkel et al., identify the instances (large pools, long cycle limit K and chain limit L,
altruists) left without a proven optimum by any method, and close them with certified optimal values or tightened dual
bounds; publish an instance-status table analogous to MIPLIB 'open/closed'."

**Beneficiary (§2.3):** KEP operators and their OR/software teams (UK LKSS, Dutch, Canadian, ENCKEP/European
programmes) and the OR benchmark community; ultimately patients waiting for living-donor kidney transplants, through
better-tested matching software. The work is methods/bounds/benchmarks only on synthetic instances; it makes no
allocation recommendation (§3.2).

## Comparative-advantage paragraph (§5)

Lever 5 (open benchmark instances) and lever 2 (tedium/scale). A KEP solution is a set of vertex-disjoint cycles and
chains that a definition-level checker verifies in milliseconds, and an LP bound can be re-checked in exact integer
arithmetic. A time-limited comparative study (1 h, 1 thread, 49 methods) leaves a residue of unsolved instances that
nobody is paid to close. The advantage is weakened by three facts found in this deep dive: (i) the residue is
concentrated in weighted instances with 500-1000 recipient-donor pairs, which are hard for every exact method,
including a 2025 branch-price-and-cut (Petris et al., IJOC 2025) that also fails on the same generator family at
400+ pairs and K >= 4-5; (ii) this machine has only open-source MIP solvers (HiGHS) and 1 core per agent, versus
Gurobi in the source study; (iii) the published per-instance results are not downloadable as a file (only per
10-instance group via a web app), so "open" can be established only per group, not per instance.
