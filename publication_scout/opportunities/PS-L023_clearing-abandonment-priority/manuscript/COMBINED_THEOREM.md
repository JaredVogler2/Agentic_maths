# PS-L023: the combined result supported as of 2026-10-03 (level-6 statement)

Written by an agent (theorist role, run claude/jolly-faraday-8pbn9a) from findings F01–F10. **Nothing here has been
reviewed by a human expert.** Every proof listed is an agent-written `PROOF_DRAFT`. The red teams, the blind
replication and the authors all belong to the same model family, so their agreement is correlated evidence. This file
states what is claimed, under which hypotheses, at what evidence level, and how it answers the source. It is not a
paper draft.

## 0. Source statement (frozen; deep_dive §1)

S1 = Chen–Gayon–Lemaire, *Operations Research* 71(5) (2023), read in the HAL author version hal-03824928. The version
of record could not be opened (HTTP 403), so identical wording there is UNVERIFIED. §3, Conjecture 1:
"Consider two types of jobs with exponentially distributed service times. (i) The set of conditions (C) is necessary
for SP1 to be optimal for every initial state; (ii) The set of conditions (C) is sufficient for SP1 to be optimal for
every initial state if the two types of jobs share at least one common parameter (µ1 = µ2 or γ1 = γ2 or w1 = w2)."
(C1) w1µ1 ≥ w2µ2; (C2) w1γ1/(µ2+γ1) ≥ w2γ2/(µ1+γ2).

## 1. Model and conventions (exactly S1's model)

* Two job types. At time 0 there are n_i ≥ 0 jobs of type i, and there are no arrivals.
* Lifetimes are D_i ~ Exp(γ_i). A job abandons if it is still waiting when its lifetime expires, and cannot abandon
  once in service.
* Service times are X_i ~ Exp(µ_i). The reward w_i is earned when a type-i job enters service.
* Policies are non-preemptive and non-idling. Decision epochs are time 0 and service completions.
* The objective is to maximise the expected total reward.
* All of µ1, µ2, γ1, γ2, w1, w2 are real and strictly positive. No other restriction holds unless a statement says so.
* R(m) is the optimal value from initial state m = (n1, n2). V_SP1(m) is the value of SP1.
* **"SP1 is optimal from m"** means V_SP1(m) = R(m), so ties count (weak optimality; deep_dive §1 ambiguity (b)). The weak reading is the only consistent one: under a strict-uniqueness reading, (ii) fails trivially on the boundary of (C), since Δ(1, 1) = 0 when C2 holds with equality.
* Δ(m) = [w1 + W1(m − e1)] − [w2 + W2(m − e2)] for m1, m2 ≥ 1, with W_u as in deep_dive §1. If every state reachable
  from m under any policy has Δ ≥ 0, then SP1 is optimal from m. If Δ(m) < 0, SP1 is strictly suboptimal from m.
* **Notation for γ1 = γ2 =: γ:** a = µ1/γ, b = µ2/γ, r = w1/w2, c0 = µ2/µ1 = b/a and c1 = (µ2+γ)/(µ1+γ) = (b+1)/(a+1).
  Then (C) ⇔ r ≥ max(c0, c1). The edges are E_A = {(n1, n2) : n1 ≤ 1} and E_B = {(n1, n2) : n2 ≤ 1}.

## 2. Statements

### Theorem 1 (answers S1 Conjecture 1(i) as stated, for all rates) — `PROOF_DRAFT` (F04)
For all µ1, µ2, γ1, γ2, w1, w2 > 0: if SP1 is optimal from every initial state (n1, n2) ∈ ℕ², then (C1) and (C2)
both hold. Quantitatively:
* (a) If (C2) fails, then Δ(1,1) < 0, so SP1 is strictly suboptimal from (1, 1).
* (b) For every n ≥ 1, Δ(1, n) ≤ w1 − w2 L(n), where L(n) = Σ_{j=0}^{n−1} (α2/(α2+j)) Π_{i=j+1}^{n} i/(i+α1), with
  α_u = µ_u/γ2, and L(n) → µ2/µ1.
* (c) If (C1) fails, then n* = min{n : w1 < w2 L(n)} is finite and SP1 is strictly suboptimal from (1, n*).

*Status.*
* Proof: F04 `PROOF.md`, Lemmas 0 and A–D, plus Lemma E′ with explicit constants from the red team.
* Red team (separate session): SURVIVES, with 60,000 exact states and 189 witnesses confirmed
  (`red_team/REDTEAM_F04_F07_2026-10-03.md`).
* Blind Node.js/BigInt replication: 60,000/60,000 checks and 333/333 predicted violations.
* Not expert-reviewed.

*Fidelity.* This is exactly Conjecture 1(i). S1 states (i) with no common-parameter restriction, and Theorem 1 needs
none. Its witnesses lie on the edge {n1 = 1}. It is the non-preemptive statement S1 poses, not the preemptive variant
that S2 says the authors proved.

### Theorem 2 (S1 Conjecture 1(ii), case γ1 = γ2, restricted to the edges) — `PROOF_DRAFT` (F07 + F08)
Assume γ1 = γ2 = γ. Let µ1, µ2, w1, w2 > 0 be arbitrary (no ordering between µ1 and µ2, or between w1 and w2, is
assumed). If (C) holds, then SP1 is optimal from every initial state (n1, n2) with min(n1, n2) ≤ 1.
* (a) Edge B (n2 ≤ 1) [F07]. While SP1 is optimal below on the edge, Δ(n,1) = w2 (n/(a+n)) (r Q(n) − 1). Q(n) lies
  between a/b and (a+1)/(b+1) for every n ≥ 1 (elementary induction). Hence Δ(n,1) ≥ 0 for all n ≥ 1 under (C).
* (b) Edge A (n1 ≤ 1) [F07 identity + F08 Theorem A].
  * Δ(1,n) = (w2/(b+1)) (r − X(n)) for all n ≥ 1 under (C), where X(n) = (b+1)(L(n) − U(n)) is F07's explicit
    sequence.
  * For all a, b > 0 and n ≥ 1, X(n) lies between c0 and c1, strictly for n ≥ 2 when a ≠ b. The proof uses a first
    integral of the (L, U) recursion.
  * Hence Δ(1,n) ≥ 0 for all n ≥ 1 under (C).
* (c) Sharpness on edge A. sup_{n≥1} X(n) = max(c0, c1). Here X(1) = c1, and the c0 half follows from Theorem 1(c),
  whose witnesses (1, n*) lie on edge A. Together with Theorem 1(a):

  **for γ1 = γ2: SP1 is optimal from every initial state in E_A ⇔ (C).**

  Both edges are closed under the dynamics, so the edge statement is a statement about initial states.

*Status.*
* Edge B: proof draft, red team SURVIVES (re-derived by hand; identity exact at 26,028 states).
* Edge A identity (F07): proof draft, red team SURVIVES. Exact at 26,051 + 690 + 28,800 states against three DPs.
* Theorem A (F08): proof draft. A separate red team (F09) found SURVIVES, re-derived 23 identities independently, and
  ran an independent exact DP on 480 sets × 60 states, plus sequences to n = 1500.
* The all-n Corollary rests on F07's edge-A identity, which is itself a proof draft.
* Not expert-reviewed.

*Fidelity.* This **does not** answer Conjecture 1(ii) as stated. (ii) quantifies over every initial state, and
Theorem 2 covers only initial states with min(n1, n2) ≤ 1, and only the γ1 = γ2 case. It is the γ1 = γ2 analogue
of Argon–Ziya–Righter (S3) Prop. 7, which treats the w1 = w2 case on the same edges.

### Proposition 3 (finite certification of (ii), γ1 = γ2, interior included) — `VERIFIED_FINITE_RESULT` (F02, F06)
* For every one of the 1,575 (C)-true points of the F02 rational grid (γ1 = γ2 = 1, µ_i ∈ M13, w1 ∈ W15 plus
  boundary points), Δ ≥ 0 at every state of [0..80]² ∪ {min(n1, n2) ≤ 2, max ≤ 800}. This was decided in exact
  rationals.
* F06 adds 2,000 random γ-common boundary points: a float screen with every flagged point re-checked exactly; this
  part is observational.
* F10 (this run) adds two more sets of checks. The interior threshold T(n1, n2) (Theorem 4) lies (for (n1, n2) ≠ (1, 1); T(1, 1) = c1) strictly between c0
  and c1 at 555,000 exact states (222 (a, b) pairs, n1, n2 ≤ 50). In ball arithmetic it does so at 28,800 strip
  states (n1 ≤ 6, n2 ≤ 400).
* This is a statement about finite domains only.

### Theorem 4 (exact reduction of the interior, γ1 = γ2) — reduction `PROOF_DRAFT`, lemmas `VERIFIED_FINITE_RESULT` (F10)
Assume γ1 = γ2 = 1 (time unit), and let G(m) be the one-step-deviation gain of SP1 at m (Δ evaluated with SP1
continuation values).
* (a) G(n1, n2) = w1 L(n1; a, b) − w2 B(n1, n2) for all n1, n2 ≥ 1.
  * The type-1 coefficient L(n1; a, b) = Σ_{j<n1} (a/(a+j)) Π_{i=j+1}^{n1} i/(i+b) does not depend on n2.
  * B(n1, n2) = 1 + E g(Bin(n2−1, p·P_{K1})) − E g(Bin(n2, P_{n1})).
  * Here g(k) = Σ_{j<k} b/(b+j), P_k ~ Beta(a, k) (with P_0 = 1), p ~ Beta(b, 1), and K1 | p ~ Bin(n1, p).
* (b) SP1 is optimal from every initial state ⇔ G ≥ 0 everywhere ⇔ r ≥ sup_{n1, n2 ≥ 1} T(n1, n2), where
  T = B/L(n1). So Conjecture 1(ii) for γ1 = γ2 is **equivalent** to the explicit inequality
  T(n1, n2) ≤ max(c0, c1) for all n1, n2 ≥ 1 and all a, b > 0.
* (c) For each fixed n1, T(n1, n2) → c0 as n2 → ∞. This is a proof sketch only (digamma asymptotics).
* (d) Conditional results:
  * Lemma M together with Theorem 4(c) (limsup T ≤ c0) implies (ii) for γ1 = γ2 at every initial state; the a < b half is conditional on the §B sketch of 4(c). **Lemma M:** for a ≠ b, n2 ↦ T(n1, n2) is
    monotone with direction sign(b − a). It holds at 555,000 + 28,800 exact or certified states and is open.
  * If µ1 > µ2 and Lemma D12 holds, so does (ii). **Lemma D12** is a two-service interchange inequality, stated for all r ≥ max(c0, c1); its w1-coefficient is positive (finite check), so r = max(c0, c1) is the binding case. It holds at
    251,100 exact states with a > b and is open.

*Fidelity.* Theorem 4 reduces the γ1 = γ2 case of Conjecture 1(ii) to explicit lemmas. It is not a proof of that
case.

### What is published, not ours (for completeness of (ii))
* µ1 = µ2: this is S1's Theorem 1 (proved there, all initial states).
* w1 = w2: this is AZR's Conjecture 1 (S3, 2008). AZR prove it on min(n1, n2) ≤ 1 (Prop. 7) and under their Prop. 5
  conditions, as read in this project (deep_dive §1(d); S3 §§1, 3–4 read in full). It was not re-verified in this run.
  This project has only finite evidence for that case (F03, F06).

## 3. One-paragraph summary of what is claimed
Conjecture 1(i) holds for all positive rates (Theorem 1, proof draft). For a common abandonment rate
γ1 = γ2, Conjecture 1(ii) holds on both edges min(n1, n2) ≤ 1, and on edge A (C) is exactly the condition for SP1 to
be optimal there (Theorem 2, proof draft). In the interior it is certified on finite exact grids (Proposition 3). It
is reduced to one explicit two-variable inequality, and further to either of two open lemmas (Theorem 4). The cases
w1 = w2 (beyond AZR's edge result) and the interior for γ1 = γ2 remain open.

## 4. Dependency map
Theorem 1 ← F04 (Lemmas 0, A–D, E′).
Theorem 2(a) ← F07 edge B.
Theorem 2(b) ← F07 edge-A identity + F08 Theorem A.
Theorem 2(c) ← Theorem 2(b) + Theorem 1(c).
Theorem 4(a, b) ← F10 §A (uses only γ1 = γ2 exchangeability and the Beta law of e^{−T}).
Theorem 4(c) ← F10 §B (sketch).
Theorem 4(d) ← F10 §C + Theorem 4(c) (Lemma M + 4(c) ⇒ (ii)), plus Theorem 2(a) for the a > b half of Lemma M.
Red team of Theorem 4 and this file: F11 (`red_team/REDTEAM_F10_COMBINED_2026-10-03.md`), SURVIVES; its required edits 1–4 applied 2026-10-03 (run 8pbn9a).
Strip n1 ≤ 2: F12 (`PROOF_DRAFT`, not red-teamed) proves (ii) for γ1 = γ2 on {n1 ≤ 2} outside two parameter bands (µ2 < µ1 < γ; µ2 + γ < µ1 < µ2 + 2γ).

## 5. Open items before any external use
1. Human expert review of F04, F07, F08 and F10 §A.
2. Read Jacobson et al. 2012 and the 2010 thesis (S15), which are paywalled. Read the OR version of record.
3. Proofs of Lemma M or D12 (interior). The same question for w1 = w2 (AZR's conjecture) is untouched.
