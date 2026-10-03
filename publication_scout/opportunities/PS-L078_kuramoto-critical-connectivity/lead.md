# PS-L078 lead record

Copied from `publication_scout/raw_leads.json` (lead_id PS-L078, scout id TCPE-08) on 2026-10-03.

**title:** Critical connectivity of Kuramoto networks (power-grid/oscillator synchronization): raise the lower bound mu_c >= 11/16 by constructing denser graphs with certified stable non-synchronous equilibria (gap now [0.6875, 3/4 - eta])

**field:** Energy systems / network dynamics (synchronization of coupled oscillators, power-grid stability)

**subfield:** Kuramoto energy landscape on graphs; spurious local minima; certified Hessian positivity

**question:** Find a finite simple graph G with minimum degree >= mu (n-1) [or the normalization used in the 2026 paper] for some mu > 11/16 whose homogeneous Kuramoto energy E_G has a strict non-synchronized local minimum (e.g., a twisted/clustered state), certified rigorously; or give evidence of where the true mu_c lies within [11/16, 3/4 - eta].

**strongest_known_result:** 11/16 <= mu_c <= 3/4 - eta (eta > 0 absolute, unspecified), as of Aug 2026.

**why_maybe_unresolved:** Upper-bound work is analytic; lower-bound constructions have been hand-designed (circulants, Canale's weighted-to-unweighted blow-ups). A systematic computational search over structured dense graphs (Cayley graphs of small groups, blow-ups of weighted templates, Kneser-like and strongly regular graphs) for stable non-synchronous states seems not to have been done at scale.

**agent_advantage:** Pattern 1: a counterexample graph plus a phase vector is checked in seconds: verify the equilibrium equations exactly (or via interval Newton/Krawczyk to get a true nearby equilibrium) and certify strict local minimality by a positive-definite Hessian on the complement of the rotation direction (rational LDL^T or interval Cholesky). Discovery is a large search (graph templates x phase patterns) suited to an agent with 2 cores + Actions. Weighted templates can be searched first (continuous optimization over weights with the 11/16 Canale reduction), then converted to unweighted graphs by Canale's blow-up.

**minimal_publishable_improvement:** An explicit (family of) graph(s) certifying mu_c > 11/16 + delta, with a public checker; or an explicit computable eta for the 2026 upper bound via computer-assisted optimization of their inequalities.

**verification_route:** Exact/interval check of equilibrium + Hessian PD; second implementation (Julia vs Python-flint); check that min degree ratio computed exactly; negative controls (perturbed graphs where the state becomes unstable).

**compute_scale:** Low-medium (graphs of n ~ 50-500; Hessians of that size are cheap).

**literature_saturation:** Medium; strong analysts (MIT, Cornell, ETH) active on the upper bound; problem appears on the Randomstrasse101 open-problem list, so AI-lab competition is plausible.

**competition_2024_2026:** Very active: arXiv Aug 2026 upper-bound paper; 2025-2026 related papers (checked 2026-10-02). Lower-bound side unmoved since Canale 2022 per the Aug 2026 paper.

**reasons_to_reject_quickly:** If mu_c is in fact 11/16 (lower bound tight), searches will fail without a publishable negative result; problem sits on a public open-problem list likely targeted by AI labs.

**scout_promise:** 4

## Comparative-advantage paragraph (§5), revised 2026-10-03 after the novelty gate

The scout's premise (lower side "unmoved since Canale 2022", systematic search "not done at scale") is no longer
true: a public GitHub repository (S7 in `literature/SOURCES.md`, first commit 2026-07-29, apparently produced with
AI coding agents) already runs exactly the weighted-template + blow-up search and claims certified witnesses up to
mu = 0.691553760567. The ILP-over-circulants lever was done in 2021 (Yoneda-Tatsukawa-Teramae, S4). An agent's
remaining advantage would be a better search over templates with more classes or a different transverse mechanism;
the probe tests whether that gives anything above S7's value.
