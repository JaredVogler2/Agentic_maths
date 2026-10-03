# PS-L023 lead record

Lead pool entry `PS-L023` (scout `S2-03`, file `scout_stochastic_manufacturing.jsonl`, tier A, scout promise 4,
initial status `LEAD`, scout confidence that it is open: medium). Folder created 2026-10-03.

**Lead text (from `raw_leads.json`):** "Clearing system (no arrivals), one server, two job types with exponential
lifetimes (rates theta_1, theta_2), rewards r_1, r_2, non-preemptive service; objective: maximize total expected
reward. For homogeneous service times the paper gives necessary and sufficient conditions for optimality of a strict
priority policy. For heterogeneous exponential service times the authors 'conjecture a set of necessary conditions,
which would also be sufficient when one parameter is identical (reward or lifetime rate) for the two types of jobs'.
Prove or refute these conjectured conditions (exact statement to be taken from the paper, which was not opened:
publisher page returned HTTP 403)."

**Notation used in this folder** (the paper's): service rates mu_i, lifetime (abandonment) rates gamma_i (written
`g_i` in code), rewards w_i. The lead's theta_i / r_i are the paper's gamma_i / w_i.

**Update 2026-10-03:** the exact statement was obtained from the authors' HAL deposit (literature/SOURCES.md, S1); it is
frozen in `deep_dive.md` §1. The equal-reward part of it is the 2008 Argon–Ziya–Righter Conjecture 1 (S3).

## Comparative-advantage paragraph (§5)
Levers 3 and 4: the claim is a conjecture stated in a paper that rests on "an extensive numerical study" (S1 §3).
Floating-point value iteration was presumably run on bounded state spaces. With exponential service and lifetimes, the
optimal value function satisfies a finite triangular recursion with rational coefficients. The sign of the
priority index Delta(n1,n2) can therefore be decided **exactly** for every state in a box and for every rational
parameter point. A counterexample would be a rational parameter vector plus one state, and an independent rational
calculation checks it in well under a second. Exact certification over large boxes, at parameter points near the
boundary of (C) where floating-point screening is least reliable, is cheap for an agent and tedious by hand. What the
agent cannot do cheaply is prove the conjecture for all states (infinitely many). That needs a structural argument,
and the AZR authors called it "a significant challenge".
