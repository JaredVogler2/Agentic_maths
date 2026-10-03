# PS-L055: IRDCS with arbitrarily large minimum modulus (MPS open problem (1))

**Question** (Myerson–Poon–Simpson, Discrete Math. 309 (2009); IWOCA 2007): can the smallest modulus of an
incongruent restricted disjoint covering system (IRDCS) of an interval [1, n] be arbitrarily large?

**Current answer (candidate, pending human review): yes.** Finding F01 (Theorem M): for every t ≥ 5 with
gcd(t, 6) = 1 there is an explicit IRDCS of [1, 45t] whose classes have 2 or 3 points and whose moduli are exactly
[12t − h, 31t + h], h = (t − 1)/2. Minimum modulus (23t + 1)/2; n/min < 90/23 ≈ 3.913, against the Lean-verified lower
limit ≈ 3.871 (Theorem LB).

* Proof: `research/P05_MPS1_CONSTRUCTION_2026-10-02.md` (elementary, complete). Agent red-team: no error
  (`research/P05_MPS1_REDTEAM_2026-10-02.md`).
* Code and certificates: `results/P05/mps1_construction/` (`explicit_k45.py`, `coarse_check_k45.py`,
  `certs_explicit/`, `redteam/indep_check.py`).
* Related side results: Theorem LB (`lean/P05LB/`), least-length table L(M) (M ≤ 95), {2,3}-covers for
  65 ≤ n ≤ 202 and Conjecture C23 (`results/P05/mps1_pairs/`).

Status: ladder level 11, `EXPERT_REVIEW_READY` (awaiting the owner: tag, expert review; packet in `expert_review/`). Earlier: `PROOF_DRAFT` + `VERIFIED_FINITE_RESULT`; statement fidelity confirmed and novelty re-audited
2026-10-03, no prior answer found). Clean-checkout CI gate green 2026-10-03 (Actions run 37133112965). Next gate: manuscript + expert packet (level 10–11).


## Codex continuation, 2026-10-02
F02 adds explicit families at lengths 61t and 65t, with minima (31t+1)/2 and (33t+1)/2 for admissible t. Exact plan checks and 102 instance checks per family pass. These extend the lengths reached, not the asymptotic efficiency; they remain PROOF_DRAFT and are not separate publication claims. See findings/F02_additional-length-families/FINDING.md. MathOverflow answer 499017 was successfully retrieved; the targeted novelty audit remains incomplete.


## 2026-10-03: statement fidelity and prior-art audit
* `literature/STATEMENT_FIDELITY_2026-10-03.md`: verbatim question from MPS 2009 (manuscript §5 (1), second part),
  IWOCA 2007 (3), WCNT 006:13(iii), and Emanuel 2011 (quoting the published version). Theorem M answers it exactly.
  Do not claim Conjecture 5.1 (length 4M − 3) or "every M". IRDCS means *incongruent restricted disjoint* covering system.
* `literature/PRIOR_ART_AUDIT_2026-10-03.md`: novelty matrix; verdict **no prior answer found**. MO answer 499017 does
  not address the question. Closest prior work: Emanuel's thesis, Ch. 5 (finite examples to m₁ = 50, ad hoc block method).
* `verification/fidelity_check.py`: definition-level re-check from congruences (66 admissible t ≤ 200, 4 negative controls).
