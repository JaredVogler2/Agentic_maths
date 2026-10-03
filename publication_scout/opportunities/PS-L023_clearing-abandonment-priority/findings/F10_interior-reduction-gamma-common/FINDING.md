# F10 Common lifetime rate (γ1 = γ2): the interior of Conjecture 1(ii) reduces exactly to one explicit inequality, and further to either of two open lemmas (M, D12); five candidate lemmas refuted

Opportunity: PS-L023 · Date found: 2026-10-03 · Label: `VERIFIED_FINITE_RESULT`. The reduction steps §A and §C(i)
are proof-draft level; §B is a proof sketch; Lemmas M and D12 and the n2-recurrence are `OBSERVED_PATTERN`.
Track(s): P

## Claim
Normalise γ1 = γ2 = 1, and write a = µ1, b = µ2, r = w1/w2, c0 = b/a, c1 = (b+1)/(a+1), so (C) ⇔ r ≥ max(c0, c1).
For m = (n1, n2) with n1, n2 ≥ 1, let G(m) be SP1's one-step-deviation gain: Δ(m) computed with SP1 continuation
values.

**§A Exact reduction (proof draft).**
1. *Policy-improvement induction.* SP1 is optimal from every initial state ⇔ G ≥ 0 at every m. (By induction on
   n1 + n2: if R = V_SP1 at all smaller states, then Δ(m) = G(m).)
2. *Type-1 coefficient.* G(m) = w1 A(m) − w2 B(m), with A(n1, n2) = L(n1; a, b) := Σ_{j<n1} (a/(a+j))
   Π_{i=j+1}^{n1} i/(i+b), independent of n2.
   *Proof.* Under both "serve 1, then SP1" and "serve 2, then SP1", type-1 jobs are cleared before any later
   type-2 job. Clearing k type-1 jobs yields Σ_{j<k} a/(a+j) services (F04 Lemma A). The deviation's first service
   thins the n1 type-1 jobs to K1 with P(K1 ≤ j) = Π_{i=j+1}^{n1} i/(i+b) (F04 Lemma B). Subtract as in F04 Lemma D.
3. *Type-2 coefficient.* B(n1, n2) = 1 + E g(Bin(n2−1, p·P_{K1})) − E g(Bin(n2, P_{n1})), with
   g(k) = Σ_{j<k} b/(b+j), P_k ~ Beta(a, k) (P_0 ≡ 1), p ~ Beta(b, 1) and K1 | p ~ Bin(n1, p).
   *Proof.* Clearing k type-1 jobs takes T_k = Σ_{j=0}^{k−1} Exp(a+j). With j type-1 jobs waiting, the next event
   is a completion (rate a) or an abandonment (rate j), and either one lowers j by 1. Its Mellin transform
   E e^{−sT_k} = Π_{j<k} (a+j)/(a+j+s) is that of Beta(a, k), so e^{−T_k} ~ Beta(a, k). Because γ1 = γ2, each
   waiting type-2 job survives a period of length t independently with probability e^{−t}. A type-2 phase from k
   jobs yields g(k) services.
4. Hence, with T(n1, n2) := B(n1, n2)/L(n1; a, b):

   **Conjecture 1(ii) for γ1 = γ2 ⇔ T(n1, n2) ≤ max(c0, c1) for all n1, n2 ≥ 1 and all a, b > 0.**

   * At a = b, T ≡ 1 (all policies tie when w1 = w2).
   * The edges are known: T(n1, 1) = 1/Q(n1) (F07 edge B) and T(1, n2) = X(n2) (F08). Both lie between c0 and c1.

**§B Limit (proof sketch).** For fixed n1, T(n1, n2) → c0 as n2 → ∞.
* g(k) = b(ψ(b+k) − ψ(b)), and E ψ(b + Bin(n, S)) = log n + E log S + o(1) when E|log S| < ∞ (dominated
  convergence, using concavity of ψ and a variance bound).
* Hence B → 1 + b(E log(p P_{K1}) − E log P_{n1}) = 1 + b(−1/b − E Σ_{j<K1} 1/(a+j) + Σ_{j<n1} 1/(a+j))
  = (b/a) L(n1).
* Observed (`strip_arb_N400.txt`): T(n1, 400) − c0 is below 2e−4 in absolute value for a ≥ 1, but the relative gap
  is still 0.7%–88% for a ≤ 1/2 (e.g. −88.3 against c0 = 100 at a = 1/50). This slow approach is consistent with
  F02's n^(−µ/γ) rate remark. The gap has the sign of a − b in every case.

**§C Two sufficient lemmas (implications: proof draft; lemmas: observed only).**
* (i) *Interchange decomposition (identity).* G(m) = D12(m) + E[G(K); K1, K2 ≥ 1]. Here D12(m) = V(serve 1, then 2
  if any, then SP1) − V(serve 2, then SP1), and K is the waiting state after one type-1 service at m. So
  **if D12 ≥ 0 at every state, then (ii) holds for γ1 = γ2** (induction; at (1,1), D12 = G).
  * **Lemma D12** (for a > b, under (C)) holds at all **251,100** exact states: 124 pairs with a > b, box 45. These
    include a = b + 1/1000, a = b + 1 and a = b + 2.
* (ii) **Lemma M** (monotonicity in n2): for a ≠ b and every n1, n2 ↦ T(n1, n2) is strictly monotone, decreasing if
  a > b and increasing if a < b.
  * M + §B + edge B ⇒ (ii) for γ1 = γ2. For a > b, T(n1, n2) ≤ T(n1, 1) = 1/Q(n1) ≤ c1. For a < b,
    T(n1, n2) ≤ lim T = c0.
  * M holds at **555,000** exact states (222 pairs, n1, n2 ≤ 50) and at **28,800** strip states in certified ball
    arithmetic (12 pairs, n1 ≤ 6, n2 ≤ 400, 0 uncertified).
* (iii) Strict betweenness c0 < T < c1 (a > b; reversed for a < b; for m ≠ (1,1)) holds at the same 555,000 +
  28,800 states, with 0 failures.

**§D Structure (observed).** For fixed n1, the n2-sequence satisfies a first-order recurrence. With
Z(n) = B(n1, n) − c0 L(n1),

   (n+a+n1−1)(n+b+n1−1) κ(n−1) Z(n) = (n−1)(n+b+n1−1) κ(n) Z(n−1) + σ(n),

where κ = κ_{n1} is a polynomial of degree n1 in n and σ is a polynomial of degree n1 − 1.
* For n1 = 1 this is exactly F08's (★), with κ_n = (a−1)n + ab and σ = b(a−b).
* It was solved and checked symbolically in (a, b) for n1 = 2 and 3, on n2 ≤ 8 and n2 ≤ 9.
* It was fitted numerically for n1 ≤ 4 at one (a, b) and checked on n2 ≤ 40.
* With the normalisation κ(0) = ab, the coefficients carry the denominators (a−b−1) (n1 = 2) and (a−b−1)(a−b−2)
  (n1 = 3). So F08's parameter-uniform sign argument does not carry over verbatim.

**§E Negative results (refuted candidate lemmas; each is a counterexample to the lemma, not to the conjecture).**
* N1 *T monotone in n1*: false at 197,436 of 555,000 states. The first is (a, b) = (1/10, 1/50) at (1, 14).
* N2 *D12 ≥ 0 for a < b*: false at 160,999 of 210,600 states (box 45). An early example: (1/50, 5) at (8, 4).
  So the plain interchange argument cannot cover µ1 < µ2.
* N3 *E1: G(m) ≥ E[G(K')] after a type-2 service*: holds at 47,200/47,200 states with a > b, but false at
  36,641/44,000 with a < b (box 20).
* N4 *the D12 threshold lies between c0 and c1*: false. It drops below c0 at 146,951 of 250,976 states with a > b,
  which is harmless for D12 itself.
* N5 *a parameter-uniform sign for F08's Z/κ invariant* fails for n1 ≥ 2 (§D).

## Evidence
`work/A5_interior_2026-10-03/`:
* `sp1_coeffs.py`: SP1 policy evaluation giving A and B.
* `verify_reduction.py` (output `verify_reduction_output.txt`) checks:
  * R1: G = Δ of the project's optimal DP (`work/A1_exact_dp/clearing_dp.py`, separate code; γ = g ≠ 1 rescaled), at
    4,320 states.
  * R2: A = L(n1), at 4,320 states.
  * R3: the Beta-binomial closed form of B, evaluated by an independent moment formula, at 1,440 states.
  * R4: the D12 decomposition identity, at 4,320 states.
  * In all, 30 random sets with (C) true (10 exactly on the boundary); 0 failures.
* `lemmas_scan.py` (`lemmas_scan_N50.txt`): betweenness, M and N1.
* `d12_test.py` (`d12_test_N20.txt`, `d12_test_N45.txt`): D12, E1, N2–N4.
* `strip_arb.py` (`strip_arb_N400.txt`): ball arithmetic, 400-bit.
* `sym_kappa.py` (`sym_kappa_n{1,2,3}.txt`), `guess_rec.py`, `rec_explicit.py`: §D.
* `interchange.py`, `d12_split.py`, `explore1.py`: exploration.

## Verification
* All acceptance comparisons are exact (gmpy2 rationals) or certified arb balls.
* Every script prints how many objects it checked.
* Negative controls (`verify_reduction.py`):
  * NC1: γ1 ≠ γ2 breaks the identity G = w1 L − w2 B in 10/10 sets.
  * NC2: perturbing the Beta law (a → a + 1/10) breaks the closed form of B in 10/10 sets.
  * NC3: with C1 violated by 3% and C2 true, some G < 0 appears in box 40 in 12/12 sets.
* The reduction proofs (§A) are short and were checked against a separate optimal-DP code path. They were written
  and checked by one agent session and have not been red-teamed. All evidence comes from the same model family as
  the other project agents, so it is correlated. Human review is needed.

## Novelty
No new literature search this session; it relies on the project's audit (deep_dive §2; S15 unread). The Beta-law
representation of the clearing time and the policy-improvement reduction are standard tools. Novelty class
(candidate): a structural reduction of an open case, plus finite verification. This is not a resolution.

## Caveats and open questions
* Lemmas M and D12 are unproved. The finite checks reach n ≤ 50 (box) and n2 ≤ 400 (strips n1 ≤ 6).
* §B is a sketch whose constants have not been written out.
* The §D recurrence is fitted and checked only for n1 ≤ 4. No derivation for general n1 is known.
* Most promising next steps:
  1. A probabilistic proof of M. The quantity B(n1, n2+1) − B(n1, n2) compares the marginal value of one extra
     type-2 job under the deviation with its value under SP1.
  2. A derivation of the n1 = 2 recurrence, giving (ii) on the strip {n1 ≤ 2}.
  3. A proof of D12 for a > b via its coupling form (only the case a > b is needed there).

## Provenance
Agent theorist session, run claude/jolly-faraday-8pbn9a, 2026-10-03, launched by a workflow orchestration script
(no human direction in-session). Reproduce (`cd work/A5_interior_2026-10-03`), about 4 minutes on one core:
`python3 verify_reduction.py 12 30; python3 lemmas_scan.py 50 11; python3 d12_test.py 20; python3 d12_test.py 45 9;`
`python3 strip_arb.py 400; python3 sym_kappa.py 3 9`.
Disclosure status: private.

## Promotion
Not promoted. It feeds `manuscript/COMBINED_THEOREM.md` Theorem 4. A proof of Lemma M would complete (ii) for
γ1 = γ2.

## Red team 2026-10-03 (separate session; verdict SURVIVES with one wording FLAW and two GAPs; label not changed by the red team)
A hostile red team re-derived §A by hand. It wrote its own exact DP (first-step recursion over competing
exponentials, gmpy2 rationals, no project imports) and tested 160 random rational sets with γ1 = γ2 (γ not 1; 16
near-tie sets with a = b ± 1/1000; 16 with a = b ± 1) on the box n ≤ 40.

**Confirmed exactly, 0 failures:**
* A = L(n1; a, b): 256,000 states.
* The B closed form: 16,000 states (n ≤ 10), by a positive-sum route Bin(Bin(m,p),P).
* The Beta law, through V_SP1's closed form: 19,360 states.
* The D12 identity: 256,000 states.
* The equivalence "SP1 optimal on the box ⇔ G ≥ 0 ⇔ r ≥ max T": 640 tests, plus 1,075,840 per-state checks.
* Lemma M: 249,600 pairs.
* D12 ≥ 0 for a > b: 120,000 states. Its w1-coefficient is > 0 at 54,000/54,000 states, so r = max(c0,c1) is the
  binding case.

The one-step-deviation criterion is valid because the MDP is finite and acyclic: n1 + n2 drops at every epoch.

**Findings:**
* (FLAW, wording) COMBINED Prop. 3 and Theorem 4(d) drop this finding's "m ≠ (1,1)": T(1,1) = c1 exactly.
* (GAP) For a < b, "M ⇒ (ii)" also needs §B (lim T ≤ c0), which is undeclared in COMBINED Theorem 4(d) and its
  dependency map.
* (GAP) §B is a sketch. The limit was redone by hand and is correct, and floats to n2 = 20,000 are consistent.
* (Remark) The A-part holds for any γ2, with L(n1; µ1/γ1, µ2/γ1). So NC1 breaks the identity only through B.

**Negative controls:** γ1 ≠ γ2 breaks B in 40/40 sets, an in-service-abandonment mutant breaks A in 40/40, and the
perturbed Beta law breaks B at 16,000/16,000 states.

Same model family, so the evidence is correlated. Report: `red_team/REDTEAM_F10_COMBINED_2026-10-03.md`. Record: F11.
