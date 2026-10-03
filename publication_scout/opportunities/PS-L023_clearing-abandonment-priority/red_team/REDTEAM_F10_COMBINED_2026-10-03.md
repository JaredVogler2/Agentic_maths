# PS-L023 red team of F10 (interior reduction, γ1 = γ2) and of `manuscript/COMBINED_THEOREM.md`, 2026-10-03

Session: a separate red-team agent session (run claude/jolly-faraday-8pbn9a, role RED TEAM). A workflow
orchestration script started it, with no human direction in-session. Stance: F10 and COMBINED_THEOREM.md are wrong
until shown otherwise.

Inputs read (full text, 2026-10-03): STATUS.md, deep_dive.md §1–2, manuscript/COMBINED_THEOREM.md, and the FINDING.md
of F04, F07, F08, F09 and F10. Earlier red-team reports were skimmed only for their format.

The S1 wording used for the fidelity checks is the quotation frozen in deep_dive §1 and COMBINED §0. **This session
did not re-open S1.** The S1 wording is therefore second-hand (quoted from the project files), not
UNVERIFIED_FROM_MEMORY. No other external source was used.

Code is in `red_team/redteam_F10_2026-10-03/` (new). **No project code or earlier red-team code is imported.** The
DP is written from the model text in deep_dive §1. The formulas L, g, B, Q and X are re-typed from the F10/F07/F08
claim text.

**Correlation caveat.** This session, the theorist who wrote F10 and COMBINED_THEOREM.md, and the earlier red teams
are probably the same model family. Their agreement is correlated evidence and does not replace human expert review.

## Verdict: SURVIVES, with one minor FLAW (wording) and two GAPs (one undeclared dependency, one sketch)

No error was found in the reduction itself. The fixes are textual.

| # | item | verdict | how attacked |
|---|---|---|---|
| 1 | Beta law: e^{−T_k} ~ Beta(a, k) for the type-1 clearing time | SURVIVES | Hand derivation (§1). V_SP1(n1,n2) = w1 Σ_{j<n1} a/(a+j) + w2 E g(Bin(n2, P_{n1})) holds exactly at 19,360 states (160 sets, n ≤ 10). This covers all mixed moments E P^j(1−P)^{m−j} up to order 10 |
| 2 | Type-1 coefficient A(n1,n2) = L(n1; a, b), independent of n2 | SURVIVES (holds more generally) | Exact at 256,000 states (n ≤ 40). Also exact for γ1 ≠ γ2 (40/40 sets), with L(n1; µ1/γ1, µ2/γ1). Only γ1 enters A, so "uses γ1 = γ2" is not needed for this half |
| 3 | Closed form of B (Beta-binomial mixture) | SURVIVES | Own evaluation through Bin(m, pP) = Bin(Bin(m, p), P), which uses only positive sums and differs from F10's moment route. Exact at 16,000 states (n ≤ 10). Perturbing a → a+1/10 breaks it at 16,000/16,000; γ1 ≠ γ2 breaks it in 40/40 sets. P(K1 ≤ j) = Π i/(i+b) is exact at 8,800 cases |
| 4 | One-step deviation ⇔ SP1 optimal from every state | SURVIVES | Proof in §2: the MDP is finite and acyclic. Exact tests at four r values per set (640 tests) and 1,075,840 per-state implication checks, 0 failures |
| 5 | (ii) for γ1 = γ2 ⇔ T(n1,n2) ≤ max(c0,c1) for all n1, n2 ≥ 1, all a, b > 0 | SURVIVES | Follows from 4 and L > 0. At r = max_box T, SP1 is optimal on the whole 40×40 box in 160/160 sets. At r = max_box T·(1 − 10⁻⁹), it is not, in 160/160 |
| 6 | D12 identity G = D12 + E[G(K); K1, K2 ≥ 1] | SURVIVES | It is a one-line telescoping identity (§3). Exact at 256,000 states. The control that takes K after a type-2 service never matches spuriously |
| 7 | Lemma D12 (a > b, r = max(c0,c1)) | SURVIVES as a finite observation; one missing remark | D12 ≥ 0 at 120,000 states (75 sets with a > b, n ≤ 40). The w1-coefficient of D12 is > 0 at 54,000/54,000 states, so checking at r = max(c0,c1) covers all larger r. F10 does not state this |
| 8 | Lemma M (direction sign(b − a)) and strict betweenness | SURVIVES as a finite observation (still open) | M holds at 249,600 exact consecutive pairs (160 sets, n ≤ 40), including 16 near-tie sets with a = b ± 1/1000, 16 with a = b ± 1, and γ ∈ {1/7, 2/9, 1, 3/2, 13/4, 5}. Betweenness holds at 256,000 states, **except (1,1)**, where T = c1 exactly in 160/160 sets (see item 10) |
| 9 | Theorem 4(c) / F10 §B: T(n1,n2) → c0 as n2 → ∞ | GAP (sketch, correctly labelled) | The limit computation was redone by hand (§4) and agrees. A float strip (n1 ≤ 3, n2 ≤ 20,000) is consistent. The approach is slow for a < 1 (T(1, 20000) = 3.9699 against c0 = 4 at a = 1/2, b = 2). The dominated-convergence step is not written out |
| 10 | COMBINED Prop. 3 / Theorem 4(d): "T lies strictly between c0 and c1 at 555,000 exact states" | FLAW (minor, wording) | It is false at (1,1), where T(1,1) = c1 for every (a,b) (by hand: B(1,1) = 1/(a+1), L(1) = 1/(b+1)). F10 itself says "for m ≠ (1,1)", but COMBINED drops the exception. Fix: add "(n1,n2) ≠ (1,1)" |
| 11 | COMBINED Theorem 4(d): "If Lemma M holds, so does (ii) for γ1 = γ2" | GAP (undeclared dependency) | For a < b the implication needs lim_{n2} T ≤ c0, i.e. Theorem 4(c), which is a sketch. The statement and the dependency map (§4: "4(d) ← F10 §C, plus Theorem 2(a)") omit this. Fix: "Lemma M + Theorem 4(c) ⇒ (ii)", and add 4(c) to the map. Only the half limsup T ≤ c0 is needed |
| 12 | Theorem 1 vs S1 Conjecture 1(i) | SURVIVES | Same quantifiers ("for every initial state"), no common-parameter hypothesis, same policy class. Weak optimality in the hypothesis makes the theorem stronger, so it covers a strict reading too. Spot check: Δ_opt(1,n) ≤ w1 − w2 L(n) at 2,400 general-rate states (60 random sets, γ1 ≠ γ2 allowed), 0 failures |
| 13 | Theorem 2 vs S1 Conjecture 1(ii) | SURVIVES | It is honestly scoped to E_A ∪ E_B = {min(n1,n2) ≤ 1} and γ1 = γ2, and the fidelity note says it does not answer (ii). Both edges are closed under the dynamics. Theorem 2(c)'s ⇒ direction uses witnesses (1,1) and (1,n*), both in E_A. T(n1,1) = 1/Q(n1) and T(1,n) = X(n) are exact at 6,400 + 6,400 states |
| 14 | Weak vs strict optimality (ambiguity (b)) | SURVIVES; suggest one sentence | The weak reading is forced, not convenient. Under a strict ("SP1 uniquely optimal") reading, (ii) would be false on the boundary of (C): when C2 is tight, Δ(1,1) = 0, so serving type 2 first ties. COMBINED should say this explicitly |

## 1. Beta law (hand derivation)
Set γ1 = γ2 = 1, a = µ1, b = µ2. Under SP1 from k type-1 jobs (server free), let J be the number of type-1 jobs not
yet finished, counting the one in service. While J = j ≥ 1, one job is in service and j − 1 wait. The next event is
the completion (rate a) or an abandonment (rate j − 1). Either one lowers J by 1, and a completion is immediately
followed by the next start, which takes no time and causes no gap. The phase ends at J = 0, and its last event is
necessarily a completion. Hence:
* T_k = Σ_{j=1}^{k} Exp(a + j − 1);
* E e^{−sT_k} = Π_{j<k} (a+j)/(a+j+s) = Γ(a+s)Γ(a+k)/(Γ(a)Γ(a+k+s)) = E P^s for P ~ Beta(a,k).

Since a distribution on (0,1] is determined by its moments, e^{−T_k} ~ Beta(a,k).

A waiting type-2 job survives the phase with conditional probability e^{−γ2 T_k}. This equals e^{−T_k} only because
γ2 = γ1. The deviation's first service S ~ Exp(b) gives p = e^{−S} with E p^s = b/(b+s), so p ~ Beta(b,1). All
waiting jobs are thinned by the same p, conditionally independently. The number of services from K type-1 jobs is
Σ_{j<K} a/(a+j) (F04 Lemma A; the per-step probability a/(a+j) also follows from the chain above).

Then B(n1,n2) = 1 + E g(Bin(n2−1, p P_{K1})) − E g(Bin(n2, P_{n1})) follows as F10 states. The construction uses
Bin(Bin(m,p), P) = Bin(m, pP), with P_{K1} independent of p given K1.

## 2. Is the one-step-deviation criterion valid here?
Yes, as an exact equivalence. Every decision epoch puts one waiting job into service, and no jobs arrive, so n1 + n2
falls strictly at each epoch. The MDP is therefore finite-horizon and acyclic (at most n1 + n2 decisions), and
deterministic Markov policies attain the optimum among all non-idling non-preemptive policies (backward induction).

* (⇐) Suppose G ≥ 0 on a downward-closed set S. By induction on n1 + n2, R = V_SP1 on smaller states, so
  Δ(m) = G(m) ≥ 0, and SP1's action attains the max at m.
* (⇒) Suppose G(m) < 0. Then R(m) ≥ w2 + E R(next) ≥ w2 + E V_SP1(next) = V_SP1(m) − G(m) > V_SP1(m). So SP1 is
  strictly suboptimal **from m itself**, with no induction needed.

Both directions were tested state by state: 1,075,840 checks, 0 failures.

## 3. D12 identity
V_SP1(m) = w1 + E V_SP1(K), where K is the state after one type-1 service. Write V_{12}(m) for the value of "serve
1, then serve 2 if K1, K2 ≥ 1, then SP1". On {K1 ≥ 1, K2 ≥ 1}, V_SP1(K) − [w2 + E V_SP1(K − e2 thinned)] = G(K).
Off that event the two policies coincide.

Hence V_SP1(m) − V_dev(m) = [V_{12}(m) − V_dev(m)] + E[G(K); K1, K2 ≥ 1]. The identity is correct and elementary.
D12 is linear in (w1, w2), and its w1-coefficient was positive at every tested state (item 7).

## 4. Limit (§B), redone
* g(k) = b(ψ(b+k) − ψ(b)), E log p = −1/b, and E log P_k = ψ(a) − ψ(a+k) = −Σ_{j<k} 1/(a+j).
* So B → 1 + b(−1/b + Σ_{j<n1} 1/(a+j) − E Σ_{j<K1} 1/(a+j)) = (b/a)(L1(n1) − E L1(K1)) = (b/a) L(n1).
* The step E ψ(b + Bin(n,S)) − log n → E log S needs a domination argument. It is plausible here: the event
  {Bin = 0} has probability O(n^{−a}) and costs O(log n). It is unwritten. Gap as labelled.

## 5. Negative controls (all behaved as expected)
* γ1 ≠ γ2 breaks B's closed form in 40/40 sets. A = L(n1; µ1/γ1, µ2/γ1) still holds, which is correct (item 2). So
  F10's NC1 ("breaks G = w1 L − w2 B") is true only through B.
* A mutant DP in which the job in service may also abandon breaks A = L in 40/40 sets.
* Beta law perturbed (a → a + 1/10): B mismatches at 16,000/16,000 states.
* C1 violated by 30% with C2 true (a < b): some G < 0 inside the 40×40 box in 22/24 sets. The other 2 have their
  F04 witness beyond n = 40, which is expected from the slow n^{−a} approach.
* N1 (T monotone in n1) fails in 107/160 sets, reproducing F10 §E N1.
* r = max_box T·(1 − 10⁻⁹): SP1 is not optimal in 160/160 sets.

## 6. By-product (finite evidence for (ii), γ1 = γ2)
Under (C) at r = max(c0,c1), exactly on the boundary, Δ with optimal continuation is ≥ 0 at all 256,000 states
(160 sets, box 40×40), and SP1 is optimal everywhere in the box. This is correlated with F02's grid evidence and is
finite only.

## 7. Required edits (for the orchestrator or theorist; this red team did not edit COMBINED_THEOREM.md)
1. Prop. 3 and Theorem 4(d): change "strictly between c0 and c1" to "strictly between c0 and c1 for
   (n1,n2) ≠ (1,1); T(1,1) = c1".
2. Theorem 4(d) and the dependency map: "Lemma M + Theorem 4(c) (limsup T ≤ c0) ⇒ (ii) for γ1 = γ2". Mark the
   a < b half conditional on the §B sketch.
3. Lemma D12: state "for all r ≥ max(c0,c1)". Add the observation that its w1-coefficient is positive (finite
   check), so r = max(c0,c1) is the binding case.
4. §1 conventions: add one sentence that under a strict-uniqueness reading (ii) fails trivially on the boundary of
   (C) (Δ(1,1) = 0 when C2 is tight), so the weak reading is the only consistent one.
5. Optional: Theorem 4(a)'s A-part holds without γ1 = γ2, with L(n1; µ1/γ1, µ2/γ1).

## 8. Reproduce
From `red_team/redteam_F10_2026-10-03/`, about 1 minute in total on 2 cores:
* `python3 rt10_check.py 160 40 10 20261003 0 2` and `... 1 2` (concatenated in `rt10_check_output.txt`);
* `python3 rt10_controls.py` (`controls_output.txt`);
* `python3 rt10_nc_gamma.py` (`nc_gamma_output.txt`);
* `python3 rt10_d12coef.py` (`d12coef_output.txt`).

All acceptance checks use exact gmpy2 rationals, except the float strip in item 9.
