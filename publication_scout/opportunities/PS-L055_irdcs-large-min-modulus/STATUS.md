# PS-L055 status

Track: P · Ladder level: 8 · Label: `PROOF_DRAFT` · Status: active · Claim owner: Jared Vogler (pending review)

**Frozen statement:** Theorem M of `research/P05_MPS1_CONSTRUCTION_2026-10-02.md` (commit `aa1ff33`).

**Why an agent can win here (§5):** the construction was found by solver-driven design (CP-SAT coarse plans, gadget
search) and then proved; verification of any instance is cheap and exact.

**Strongest prior art (with inspection level, re-audited 2026-10-03):** MPS 2009 author manuscript (full text: question
on p. 4 and §5 (1), second part; best example m₁ = 10); IWOCA 2007 (full text, problem (3)); WCNT 006:13(iii) (full text);
Emanuel thesis 2011 (full text, Ch. 5 read: finite examples to m₁ = 50, §5.2.1 says no guaranteed method); Emanuel,
Integers 2012 (odd half of (1) only); Lyman–Morris–Toomey 2012 (full text, m₁ = 3); MO answer 499017 (full text via API:
does not ask or answer (1)); Hough 2015 (ℤ, opposite answer, snippet). Published DM version of MPS 2009 **not read**
(403). See `literature/PRIOR_ART_AUDIT_2026-10-03.md` and `literature/STATEMENT_FIDELITY_2026-10-03.md`.

**Attack strategies:** A1 lane lifting: killed (type barrier, 2026-09-27); A2 {2,3}-covers by CP-SAT: finite only
(n ≤ 202); A3 block blow-up with run absorbers: **succeeded** (F01).

**Kill criteria (pre-registered 2026-10-02):** a prior answer to MPS (1) with an explicit unbounded family would
reduce F01 to a re-proof; an error in Lemmas 1–5 not repairable by another plan.

**Evidence so far:** literal check for every admissible t ≤ 999 and t = 2003; three P05 verifiers on 76
certificates; independent re-implementation (166 t ≤ 500); t-independent plan check.

**Statement fidelity (2026-10-03):** confirmed against MPS 2009 manuscript, IWOCA 2007, WCNT 2006 and Emanuel's quotation of
the published version; definition-level re-check of 66 objects (t ≤ 200) plus 4 negative controls. Do not claim
Conjecture 5.1 (length 4M − 3) or "every M is a minimum modulus"; cite as the second part of MPS problem (1).

**Novelty re-audit (2026-10-03):** no prior answer found (verdict in `literature/PRIOR_ART_AUDIT_2026-10-03.md`).
Residual gaps are owner actions: published DM version, Google Scholar/MathSciNet citers, GitHub-wide search.

**Next gate:** clean-checkout reproduction package with CI green, and Lean formalisation of Lemmas 1–5 (level 9).

**Human-only items:** expert review; bibliographic confirmation; authorship and AI-disclosure decision.

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-02 | 0 → 7 | Theorem M proved and verified; agent red-team clean |
| 2026-10-03 | 7 → 8 | statement fidelity confirmed (4 primary formulations + Emanuel's quote of the published version); substance audit found no prior answer (MO 499017 does not answer it). Caveats: published DM version, Google Scholar and MathSciNet blocked today (owner actions); agent audits are correlated |


## Codex continuation, 2026-10-02
Level remains 7. F02: two additional length families, finite plan hypotheses checked exactly and 102 parameters per family checked from the definition. Six attempts at stronger asymptotic ratios timed out; none proves impossibility. Novelty and human-review gates remain. MathOverflow access succeeded using the direct answer URL; see literature/2026-10-02-codex-audit.md.
