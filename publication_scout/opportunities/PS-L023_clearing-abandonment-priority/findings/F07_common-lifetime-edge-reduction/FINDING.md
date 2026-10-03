# F07 Common lifetime rate (γ1 = γ2): the edges reduce to explicit sequences; Conjecture 1(ii) proved on the edge n2 = 1

Opportunity: PS-L023 · Date found: 2026-10-03 · Label: `PROOF_DRAFT` (edge n2 = 1, and the edge-A identity);
edge n1 = 1: `VERIFIED_FINITE_RESULT` (symbolic for small n, all parameters) + `OBSERVED_PATTERN` (float, n ≤ 600) ·
Track(s): P

## Claim
Assume γ1 = γ2 (normalised to 1), r = w1/w2, a = µ1, b = µ2.
1. **Edge B (n2 = 1), proof draft.** While SP1 is optimal below on the edge,
   Δ(n,1) = w2 (n/(a+n)) [r Q(n) − 1], where Q(n) = (a+n)L(n; a, b)/n satisfies
   Q(n) = (a+n)[(n−1)Q(n−1) + a]/[(n+b)(a+n−1)], Q(1) = (a+1)/(b+1). Q(n) always lies between a/b and
   (a+1)/(b+1) (elementary induction). Hence **if (C) holds, SP1 is optimal from every initial state (n, 1)**. This is
   the γ1 = γ2 analogue of half of Argon–Ziya–Righter's Proposition 7 (which treats w1 = w2).
2. **Edge A (n1 = 1), reduction (proof draft of the identity).** While SP1 is optimal below on the edge,
   Δ(1,n) = w2 [ r/(b+1) − M(n) ]. Here M(n) = L(n) − U(n) is given by the explicit recursions
   L(n) = n(L(n−1) + b/(b+n−1))/(n+a) and U(n) = ((n−1)U(n−1) + b L(n−1))/(n+b) (L(0) = U(1) = 0).
   (b+1)M(1) = (b+1)/(a+1) (C2) and (b+1)M(n) → b/a (C1). So on edge A the conjecture is equivalent to
   (b+1)M(n) ≤ max(b/a, (b+1)/(a+1)) for all n.
3. **Edge A evidence.** For n = 1..16 the sign structure (b+1)M(n) − b/a = (a−b)·(positive) and
   (b+1)M(n) − (b+1)/(a+1) = (b−a)·(positive) holds as an identity of rational functions with non-negative
   coefficients, for **all** a, b > 0 (`edgeA_symbolic.py`). So the edge-A inequality is proved for n ≤ 16 and every
   parameter value (31 identities). A float64 screen over 380 (a, b) pairs (0.02..50) and n ≤ 600 found every threshold sequence
   monotone, with its supremum at an endpoint (max relative excess 2.2e−15, i.e. rounding).
4. **Edge B for all parameters (identity).** Without γ1 = γ2: Δ(n,1) = w1 L(n; µ1/γ1, µ2/γ1) − w2 [1 − ψ(n−1)] with
   ψ(n−1) = Π_{i<n} (µ1+iγ1)/(µ1+iγ1+γ2), up to the first violation on the edge. Exact at 372 edge states
   (`edgeB_general.py`). It reproduces the Table 1 γ1 > γ2 counterexample at (10,1) exactly, so that published
   counterexample is an edge-B phenomenon with an explicit formula.

## Evidence
`DERIVATION.md` (this folder). `work/A4_strip_reduction/strip_formulas.py` (`check`: both edge identities equal the
exact DP at 322 states; the edge-B closed form, the Q recursion and the Q bound: 690 exact checks; `scan_np 600`:
float screen). `work/A4_strip_reduction/edgeA_symbolic.py` (sympy identities, output in LOG.md and
`edgeA_symbolic_output_n16.txt`). `work/A4_strip_reduction/edgeB_general.py` (general-rate edge-B identity, 372 exact
checks).

## Verification
Identities checked exactly against the full DP (a different computation). The induction for edge B was written by
the agent and re-derived symbolically (Q recursion, D(n) recursion) and numerically (690 exact checks). Not yet
red-teamed by a separate session. Correlated-verification caveat applies.

## Novelty
No edge result for γ1 = γ2 was found in S1–S4. S1 says that for homogeneous lifetimes "no such conjecture has been
stated", and AZR's Prop. 7 covers only w1 = w2. Novelty class: new result (candidate), pending red team, expert
review and the S15 gap (Jacobson et al. 2012 not read).

## Caveats and open questions
* Only the edges are covered; interior states are supported by F02's finite grid only.
* Edge A for all n is open. The symbolic pattern suggests a betweenness invariant for the 2-D linear recursion
  (L, U).
* The proof assumes γ1 = γ2 exactly (exchangeability). The w1 = w2 edges are AZR's Prop. 7.

## Provenance
Agent session 2026-10-03 (PS-L023 research agent). Reproduce: `cd work/A4_strip_reduction && python3
strip_formulas.py check && python3 strip_formulas.py scan_np 600 && python3 edgeA_symbolic.py 16` (~3 min). Disclosure status:
private.

## Promotion
Not promoted. Together with F04 this could form the core of a note on Conjecture 1. Decide after the red team.

## Red team 2026-10-03 (separate session; verdict SURVIVES; label not changed by the red team)
A hostile red team re-derived the whole edge-B proof by hand: ψ(j) = µ1/(µ1+j+1), the Δ(n,1) identity, the Q and
D recursions (forcing term a(b−a)/b), and the betweenness step (it reduces to 0 ≤ b(n−1)). It found no error, and no
hidden assumption beyond γ1 = γ2 and positive rates. With its own exact DP (no shared code), it confirmed exactly:
* the edge-A identity at 26,051 states, and the edge-B identity at 26,028 states (150 γ1 = γ2 sets, 50 of them
  exactly on the (C) boundary, n ≤ 200);
* Q betweenness at 30,000 (set, n) pairs;
* M(n) by the U recursion against the direct distributional sum at 7,500 pairs (the U recursion was re-derived
  independently);
* the general-rate edge-B identity at 5,010 states;
* Δ ≥ 0 on both edges for all 129 (C)-holding sets, up to n = 200.
An independent symbolic re-implementation (sympy rational-function field) reproduces the n ≤ 16 certificates and
extends them to **n ≤ 40** (79 identities, all certified). Edge A for all n remains
open. Minor: the limit (b+1)M(n) → b/a is stated without proof; a short argument is in the report. Agreement comes
from the same model family and is correlated evidence. Report: `red_team/REDTEAM_F04_F07_2026-10-03.md`.

## Theorist session 2026-10-03 (edge A for all n; see F08)
The open edge-A inequality (b+1)M(n) ∈ [min, max] of {b/a, (b+1)/(a+1)} now has a proof draft **for all n and all
a, b > 0**: `work/A_edgeA_2026-10-03/PROOF_EDGE_A.md`, recorded as finding F08. The key step is an exact first
integral of the (L, U) recursion, (b+1−a)(b+n)Z(n) = (b+1)(F − κ_nD(n)) with κ_n = (a−1)n + ab, Z = (b+1)M − b/a,
D = (b+n)L/n − b/a and F = b(a−b)/a. It reduces the problem to the first-order recursion
(n+a)(b+n)κ_{n−1}Z(n) = (b+n)(n−1)κ_nZ(n−1) + a(b+1)F. The upper bound uses the monotone version of this finding's
edge-B betweenness lemma (with a ↔ b). Checks: 17 sympy identities valid for all n; 122,785 exact identities and
89,500 exact inequality checks (60 sets, n ≤ 500); this finding's edge-A identity re-checked against the red
team's DP at 690 more states; negative controls fail as they should. The symbolic n ≤ 40 certificates are now
superseded by the all-n argument, which still needs a red team. Same-model-family caveat applies.
