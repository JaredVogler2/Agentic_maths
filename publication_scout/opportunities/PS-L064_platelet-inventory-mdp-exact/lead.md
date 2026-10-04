# PS-L064 lead record

Source: `publication_scout/raw_leads.json`, lead_id PS-L064 (scout BHO-08, file scout_tierC_biomed_healthops.jsonl),
scout promise 3, tracks P, O, safety screen PASS.

**Title (lead):** Platelet (perishable) inventory MDPs: exact optimal policies and certified optimality gaps for the
published ADP benchmark scenarios beyond m = 3 shelf-life days.

**Question (lead, verbatim):** "Abouee-Mehrizi, Mirjalili and Sarhangian solve the platelet MDP exactly only for maximum
shelf life m = 3 and, for m = 5 (7 x 21^4 = 1.36M states per period-of-week), benchmark their ADP policy only against
information-relaxation lower bounds; m = 8 only against myopic policies. Compute exact optimal policies (CPU-only,
sparse/vectorized value iteration with action-elimination and certified Bellman-residual stopping) for their m = 5 (and
m = 6 if feasible) scenarios and report the true optimality gaps of ADP, the myopic policy and the information-relaxation
bounds; test the (s,S,S(x)) structural claims numerically on these instances."

**Lead's stated risks:** "May be a minor computational note; Farrington-style GPU work may already cover it; the
incremental insight (ADP gap) may be small."

**Paper identified (2026-10-04):** Abouee-Mehrizi H., Mirjalili M., Sarhangian V., "Platelet Inventory Management with
Approximate Dynamic Programming", INFORMS Journal on Computing 38(1):207-231 (online 11 Mar 2025),
doi:10.1287/ijoc.2023.0245; arXiv:2307.09395v2 (9 Feb 2025). Code/data: github.com/INFORMSJoC/2023.0245 (MIT).

## Comparative-advantage paragraph (brief §5)
The field's stated obstacle is size: the paper (S1) and the thesis (S4) call exact value iteration intractable for
m > 3 ("7×21^4 = 1,361,367 states"), and the GPU paper (S3) needed 49.5 GPU-hours for two m = 5 settings and could not
do m = 8 ("over 12.6 billion possible states"). An agent can read the authors' public code line by line. The code's
action set is order-up-to-20 (`orders()` returns max(S - sum(x), 0) for S = 0..20), so post-order stock never exceeds
20 and the reachable state space is {x : sum x <= 20}: 7 x C(24,4) = 74,382 states for m = 5, not 1.36M. On that model,
careful vectorized CPU engineering gives exact, certified solutions for all 36 published m = 5 settings in seconds each,
plus exact replicas of the authors' simulation estimator with common random numbers. This combination of reading code,
re-implementing the model twice and running exhaustive certified computation is cheap for an agent. It is tedious for a
human, and the field has not done it for these instances. The expected yield is a reproducibility and benchmark note,
not a new theory. Pattern: unreproduced computational claim (4) and computation stopped early (3).
