# F08 Common lifetime rate (γ1 = γ2): Conjecture 1(ii) holds on the whole edge n1 = 1 (all n2), via a first integral of the (L, U) recursion

Opportunity: PS-L023 · Date found: 2026-10-03 · Label: `PROOF_DRAFT` · Track(s): P

## Claim
Assume γ1 = γ2 (normalised to 1), a = µ1, b = µ2, r = w1/w2, c0 = b/a, c1 = (b+1)/(a+1). Let L, U, X be F07's
edge-A sequences: L(n) = n(L(n−1) + b/(b+n−1))/(n+a), U(n) = ((n−1)U(n−1) + bL(n−1))/(n+b), L(0) = U(1) = 0,
X(n) = (b+1)(L(n) − U(n)).
1. **Theorem A (proof draft).** For all a, b > 0 and all n ≥ 1, X(n) lies between c0 and c1. If a ≠ b, then
   (a−b)(X(n) − c0) > 0 for every n, and (a−b)(X(n) − c1) < 0 for every n ≥ 2. If a = b, then X ≡ 1.
2. **Corollary (proof draft, using F07's edge-A identity).** If γ1 = γ2 and (C) holds, then SP1 is optimal from every
   initial state (1, n2), n2 ≥ 0. With F07 (edge B), Conjecture 1(ii) holds for γ1 = γ2 on both edges
   min(n1, n2) ≤ 1. This is the γ1 = γ2 analogue of Argon–Ziya–Righter's Prop. 7 (w1 = w2). The edge-A threshold is
   exactly max(c0, c1) (≥ follows from F04).
3. **Key new identity (first integral).** With κ_n = (a−1)n + ab, F = b(a−b)/a, D(n) = (b+n)L(n)/n − c0 and
   Z(n) = X(n) − c0, for all n ≥ 1:
   (b+1−a)(b+n) Z(n) = (b+1)(F − κ_n D(n)). This yields the first-order recursion
   (n+a)(b+n)κ_{n−1} Z(n) = (b+n)(n−1)κ_n Z(n−1) + a(b+1)F, so Z(n)/κ_n has the sign of F wherever κ > 0. Where
   κ_n ≤ 0 (only possible when a < 1), the identity together with the sign of D gives the sign directly. When κ_n > 0
   there is a closed form: Z(n) = a(b+1)Fκ_n Σ_{k=1}^{n} [Π_{i=k}^{n−1} i] / ([Π_{i=k}^{n}(i+a)] (b+k) κ_{k−1}κ_k).

## Evidence
`work/A_edgeA_2026-10-03/PROOF_EDGE_A.md` (full proof draft: Lemmas 1–7, every inequality explicit) and
`verify_edgeA.py` (outputs `sym_output.txt`, `exact_output.txt`, `dp_output.txt`, `neg_output.txt`).

## Verification
* Symbolic (sympy 1.14; n and the previous-step values are free symbols, so these hold for all n): 17 identities,
  covering every algebraic step. They include the induction-step certificate of the first integral,
  (n+b−1)Y_n − (n−1)Y_{n−1} = (b+1−a)(n+b−1)R_Z + b(b+1)R_D, and the polynomial certificate of the first-order
  recursion.
* Exact rationals: 60 parameter sets (13 structured: a = b, a = b+1, a < 1 with κ < 0, extreme ratios; 47 random),
  n = 1..500. That gives 122,785 exact identity checks and 89,500 exact inequality checks, with 0 failures.
* Independent DP: the red team's exact DP (`rt_dp.solve_fast`, a different algorithm, imported read-only) equals
  (w2/(b+1))(r − X(n)) at 690 edge states (24 sets, γ ≠ 1). Δ(1,n) ≥ 0 at all 640 states with (C), including 8
  sets exactly on the (C) boundary.
* Negative controls: perturbing the U recursion, the L forcing or κ breaks the identity (18/20, 20/20 and 18/20
  sets). The first two also break betweenness (11/20 and 8/20). Two simpler invariants are refuted: "nD(n)
  non-decreasing" and the homogeneous (D, Z) cone. Flipping the forcing sign in the first-order recursion makes Z
  negative at n = 2.
* Correlated-verification caveat: proof and checks come from one agent session (same model family as the other
  project agents). No separate red team yet. Needs human expert review.

## Novelty
No new literature search in this session. It relies on the project's searches (S1–S4 read; S1 says no conjecture
was stated for homogeneous lifetimes, and AZR Prop. 7 covers only w1 = w2). Jacobson et al. 2012 and Jacobson's
thesis remain unread (S15 gap). Novelty class: new result (candidate), pending red team and expert review.

## Caveats and open questions
* The Corollary depends on F07's edge-A identity Δ(1,n) = (w2/(b+1))(r − X(n)). That is a proof draft, red-teamed
  SURVIVES, exact at 26,051 + 690 states. Theorem A itself is self-contained.
* Only the edges are covered for γ1 = γ2. Interior states (n1, n2 ≥ 2) have only finite exact grid evidence (F02).
* The cases µ1 = µ2 and w1 = w2 (AZR's open conjecture) of (ii) are untouched here.
* Open: whether a similar first integral exists in the interior, e.g. for the strip n1 = 2.

## Provenance
Agent theorist session, 2026-10-03, run under a workflow orchestration script (no human direction in-session).
Discovery route: a Gosper-type telescoping of the double-sum representation of Z suggested the linear identity,
which was then proved by induction. Reproduce: `cd work/A_edgeA_2026-10-03 && python3 verify_edgeA.py all 500 60`
(about 40 s, one core). Disclosure status: private.

## Promotion
Not promoted. With F04 (necessity) and F07 (edge B), this completes "Conjecture 1 on the edges for γ1 = γ2", a
natural core for a short note. Decide after a red team.

## Red team 2026-10-03 (separate session, run claude/jolly-faraday-8pbn9a; verdict SURVIVES; label not changed by the red team)
A hostile red team re-derived every step by hand and with its own sympy code: Lemmas 1–4, homogeneity, the first
integral, (★), Cor. 7′, both branches of the lower bound (κ_n > 0 and κ_n ≤ 0), the upper bound with strictness,
and the Corollary's induction. It found **no flaw and no gap that affects a claim**. Its exact DP was written from
deep_dive §1 with no project code, using two transition-law methods that agree on 980 Δ values. It checked
480 random γ1 = γ2 sets with (C) true, n ≤ 60 (28,800 edge states). Of these sets, 170 lie exactly on the (C)
boundary, 210 have µ1 < µ2, 175 have w1 < w2, 104 have κ ≤ 0, and the categories a = b+1, a = b and extreme γ were
included. Results: Δ(1,n) ≥ 0; the F07 identity is exact; strict betweenness holds; and on the boundary the exact
sign pattern Theorem A predicts holds at 10,200 states. 0 failures. Negative controls: C2 violated gives Δ(1,1) < 0
in 60/60 sets. With C1 violated and C2 true, the first violation sits exactly at the index predicted from X in 60/60
sets. Dropping U breaks the identity in 60/60 sets, and γ1 ≠ γ2 breaks it in 40/40. Large n: the first integral and
strict betweenness are exact for n ≤ 1500 at 14 extreme (a, b) pairs, including κ crossing zero at n = 495 and 500.
Presentation points:
(1) the first integral holds in the stronger form (n+b−1)Y_n ≡ (n−1)Y_{n−1}, identically in (L(n−1), U(n−1));
(2) (★) at a = b+1 can be proved directly, so the continuity argument is correct but not needed;
(3) the Corollary for all n still rests on F07's edge-A identity (a proof draft), and the "= max(c0, c1)" half
rests on F04;
(4) the combined claim is (ii) on {min(n1, n2) ≤ 1} with weak optimality. At a = b and r = 1, Δ ≡ 0 on edge A.
Same-model-family caveat: this is correlated evidence and needs human review. Report:
`red_team/REDTEAM_F08_2026-10-03.md`; code `red_team/redteam_F08_2026-10-03/`; record F09.
