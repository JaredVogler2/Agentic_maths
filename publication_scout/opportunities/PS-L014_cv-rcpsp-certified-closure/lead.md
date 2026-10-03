# PS-L014 lead record

Source: `publication_scout/raw_leads.json` (lead_id PS-L014, scout_id S1-04, file scout_scheduling.jsonl), copied in substance
on 2026-10-03.

**Title:** Certified closure of the small-but-hard CV RCPSP dataset (Coelho-Vanhoucke 2020) and other OR&S datasets
(RG30/RG300, sD, MMLIB).

**Question (scout wording):** "How many of the 623 CV instances (built to be 'impossible to solve' by 2020 branch-and-bound
codes while being as small as possible) still lack a proven optimum, and can they be closed with CP-SAT/LCG/SAT plus proof
logging? Same question for the other Ghent OR&S datasets (RG30, RG300, DC1/DC2, sD, MMLIB50/100/+) ..."

Field: scheduling / RCPSP. Tier A, scout promise 3, initial status OPENNESS_UNCONFIRMED. Scout's "strongest known result":
"the current open count was not found in accessible sources."

Minimal publishable improvement (scout): a table closing a substantial fraction of the remaining CV / RG300 / MMLIB
instances with optimal schedules and machine-checkable optimality proofs (VeriPB/DRAT).

## Corrections to the lead record (2026-10-03)

1. **The open count is now known and tiny.** Coelho & Vanhoucke 2026 (C&OR 186:107308, full text read, Table 5 and
   Table 18): CV had 22 open instances in August 2024; their SAT campaign (up to 20 h per instance) closed 18 and left
   **4 open** (average gap 2.2). RG30: 116 -> **4 open** (average gap 1.5). The OR&S best-known workbook (version 6,
   February 2025) agrees exactly: CV open = cv108 (LB 46 / UB 47), cv365 (60/62), cv373 (62/66), cv542 (69/71); RG30 open =
   Set 1 Pat42 (72/73), Set 1 Pat81 (69/71), Set 4 Pat22 (63/64), Set 4 Pat26 (63/65).
   So the scout's premise ("CV largely unsolved") is stale: 619/623 CV instances are already closed (uncertified).
2. The S1 paper states that the remaining instances were also run for 20 h by five other procedures (composite B&B,
   three metaheuristics, matheuristic) without any new bound.
3. Across all 13,413 OR&S instances, 852 remain open after S1 (most in J120 (274), RG300 (348), DC2 (140), J90 (66)).
   Dated update: workbook v6 (Feb 2025) gives 849 (RG300 347); the SolutionsUpdate portal on 2026-10-03 gives RG300 336
   (after an RG300_4C upload, 2026-03) and J120 272, DC2 140. CV and RG30 stay at 4 open each on the portal.
   These are larger instances (60-300 activities), where 4 CPUs are unlikely to compete with 20 h SAT runs.
4. No proof logging was used in S1 (SAT solver SBVA-CaDiCaL; no DRAT mentioned), so the 12,561 "closed" instances
   rest on uncertified solver claims. The *certification* angle is still unoccupied in print as far as found, but proof
   logging for cumulative scheduling exists off the shelf (Pumpkin, Flippo et al. CP 2024), so it is not a capability gap (full text read by the red team; VeriPB-style cumulative logging is still future
   work in the Glasgow line, McIlree 2026, but SAT + DRAT also covers it).
5. Competition is current: the owners uploaded best-known files to the portal through 2026-09, and Hexaly reported RG300
   improvements on 165/480 instances (blog, 2024-08-12). Source: red-team report `red_team/RED_TEAM_2026-10-03.md`.

## Comparative-advantage paragraph (§5)

An agent with 2 cores has no advantage on the 8 remaining open CV/RG30 instances: they survived 20 h SAT runs by the
dataset owners plus five other 20 h procedures, and neither CP-SAT (2 workers) nor a SAT/CaDiCaL encoding (red team) moved
any of them in our pilots. On the certification angle, the agent's advantage is only patience and
bookkeeping (re-solving 2,400 small instances with a proof-logging solver and checking the logs); the tools (Pumpkin
+ its checker, or a SAT encoding + CaDiCaL + DRAT-trim) are public and the closest groups (TU Delft ConSol, Ghent OR&S)
could do it routinely. Value of certifying already-closed benchmark optima is low (significance 1-2 on the §8.2 scale).
