# PS-L072 lead record

Source: `publication_scout/raw_leads.json`, `lead_id` PS-L072 (scout id TCPE-02, tier C, tracks P, O). Randomized
draw, first worked 2026-10-03 (claude/jolly-faraday-tnc5k0).

**Question (verbatim):** "Raise the best known lower (dual) bound of any PESPlib instance (R1L1..R4L4, BL1..BL4,
R1L1v..R4L4v and the other set-01..03 instances), ideally the bus instances BL1-BL4 whose dual bounds have received
the least attention, with a bound that is independently checkable."

**Scout's sources:** PESPlib page (full page, 2026-10-02); Lindner & Masing arXiv:2306.02746 (abstract); Masing,
Lindner & Ebert, forward cycle bases, SN Oper. Res. Forum 4(3) 2023 (snippet). Re-checked this run: the PESPlib page
(full, 2026-10-03) and arXiv:2306.02746 (full text, 2026-10-03). The scout's premise "bus instances have had fewer
dual-bound attempts" is **stale**: Lindner & Masing improved exactly BL1-BL4 (and R4L4v) by split cuts (Table 4),
and the page's LB column was not updated (deep_dive.md §1-2).

**Scout's minimal publishable improvement:** "New best dual bounds for several PESPlib instances with a public
certificate ... or a structural reason why cycle-decomposition bounds plateau."

## Comparative-advantage paragraph (brief §5), written 2026-10-03
The dual side of PESPlib is held by one group (ZIB: Borndörfer, Lindner, Masing, Roth, Liebchen, Ebert, Gleixner,
Riedmüller) with a mature concurrent solver (ConcurrentPESP), SCIP/Gurobi, and 4-hour-per-instance runs that already
optimise over the full split closure (= all flip inequalities). The split closure provably leaves 31-55% gaps
(arXiv:2306.02746 §6). An improvement therefore needs either (a) exact reasoning beyond rank-1 splits (branching, multi-
cycle sub-PESPs solved exactly, stronger extended formulations such as the 2025 column-generation model, whose LP
already takes 17,000 s on a 10-line R1L1 sub-instance), or (b) far more compute. An agent on 2 cores and 20-minute
jobs has neither a theory edge nor a compute edge. Its genuine advantages are narrower: tedium (independent exact
checkers, certificates that the page itself says it lacks: "Lower bounds are not verified"), and auditing (stale LB
column, solution-file conventions). Comparative advantage for track P: 1-2 of 5; for track O (verified-bound
certificates and a validator): 3 of 5.
