# PS-L026 lead record

Source: `publication_scout/raw_leads.json`, lead_id PS-L026 (scout_id S2-06, file scout_stochastic_manufacturing.jsonl),
tier A, scout promise 2, scout confidence open "low", initial status `OPENNESS_UNCONFIRMED`.

**Question (verbatim from the lead).** "For n customers with i.i.d. exponential service times served by one server,
with deterministic appointment times chosen to minimize a weighted sum of expected waiting, idle time and overtime (no
no-shows), are the optimal inter-appointment times always dome-shaped (increasing then decreasing)? The pattern is
repeatedly reported as 'well-known' from numerical studies; whether a general proof exists was NOT confirmed by this
scout."

**Lead's proposed minimal publishable improvement.** "A computer-assisted proof of unimodality of the optimal gaps for
all n <= N0 (e.g., 10-15) in the exponential case, using exact/interval evaluation of the (convex) objective and
certified KKT conditions; or a counterexample (non-dome optimum) for some cost weights, which would be notable given
the folklore."

**Lead sources** (re-inspected this run, see `literature/SOURCES.md`): Bauerhenne-Kolisch-Schulz arXiv:2402.12561
(S1, full text of the relevant sections), Kuiper-Kemper-Mandjes 2015 (S5, metadata only), Stochastic Models 2025
"Accurate and efficient approximation of large-scale appointment schedules" (S4: identified as Bekker-Bharti-Mandjes,
arXiv:2312.02723, full text read).

## Comparative advantage (§5)
A coding agent's lever here is §5 items 3 and 4: the claim is folklore from floating-point optimizations (SQP in
Hassin-Mendel 2008, which says the optimum is only "believed to be optimal"; local search in Kaandorp-Koole 2007), and
for exponential service the objective is an explicit finite sum of polynomial-times-exponential terms. That makes
exact and ball-arithmetic evaluation, exact derivatives (hyper-dual numbers) and a Krawczyk certificate of the
unique KKT point cheap; convexity (elementary, pathwise) turns the certified KKT point into the certified global
optimum. So a counterexample, if one existed, would be certifiable in seconds, and a large certified grid costs
minutes. The limit of the lever is equally clear: a grid of certified instances is not a theorem for all cost
weights or all n. A proof for all n needs a structural idea (for example, a monotone-comparative-statics argument on
the KKT system), and no computational lever gives that directly. A parametric certificate over the weight interval for
each small n is the realistic computational extension.
