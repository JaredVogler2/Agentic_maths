# F06 Conjecture P4: the two largest of a_1..a_n occupy the two end positions; proved when n <= c_1 + 3 (Lemma L1)

Opportunity: PS-L017 · Date found: 2026-10-04 · Label: `FALSIFIED` · Track(s): P

## Red-team update (integrated 2026-10-04 by salvage run claude/jolly-faraday-yp0iq0)
**Conjecture P4 is FALSIFIED.** The q88f9i red team (`red_team/RED_TEAM_2026-10-04.md` §2) found a certified
counterexample with n = 13 (instance A: a_0 = 5; rates 1 + j/10^4, j = 1..8, and 4 + j/100, j = 1..5); both optimal
schedules (a mirror pair) put c_1 = 4.05 and c_2 = 4.04 on the same branch. See F08. The salvage run re-ran
`red_team/replication/p4_crosscheck.py` and `node rt_p4_certificate.mjs` (outputs identical to the stored ones apart
from timings). Lemma L1 remains a correct proof draft, with partial prior art in Ocetkiewicz (2009); see F09. The
integer-rate evidence listed below lies inside the strengthened L1 range (all rates >= golden ratio), so it tested a
theorem, not the conjecture. The original text below is kept as written by the discovery agent.

## Claim
Notation of S1. A schedule is (a_0, a_1, ..., a_n), with a_0 the maximal coefficient (Property 1). Let c_1 > c_2 be the
two largest of a_1..a_n, i.e. the second- and third-largest coefficients overall.

**Conjecture P4.** In every optimal schedule for (P), {a_1, a_n} = {c_1, c_2}: the second- and third-largest rates
are scheduled second and last.

**Lemma L1 (proof draft).** P4 holds in every instance with n − 3 <= c_1, i.e. n <= 4 + alpha, where alpha is the
second-largest deterioration rate overall.

**Proof of L1.**
1. *Reduction.* Write F = (n+1) + sum over all contiguous blocks of positions 1..n of the block product (F01, exact
   identity). By Property 3 every optimal schedule is V-shaped, so c_1 is at position 1 or n; by Property 2 take it at
   n. If P4 fails, then c_2 is on the right branch, hence at position n−1. Let y = a_1 (y < c_2) and
   M = (a_2, ..., a_{n−2}), with |M| = m = n − 3 >= 0.
2. *Swap identity.* Swapping y and c_2 changes F by exactly (c_2 − y)(A − (1 + c_1)B), where
   A = sum_{t=0}^{m} (product of the first t elements of M) and B = sum_{t=0}^{m} (product of the last t elements of
   M). Only blocks containing exactly one of the two swapped positions change. Those containing position 1 contribute
   y·A before and c_2·A after; those containing position n−1 contribute c_2(1+c_1)B before and y(1+c_1)B after.
3. *Rewriting A and B.* With p_t, s_t the prefix and suffix products of M and P = prod M, we have p_t s_{m−t} = P. Hence
   A = P·sum_t 1/s_t and B = P·sum_t 1/p_t.
4. *Bounds.* For m >= 1: sum_t 1/s_t < m + 1, because s_0 = 1 and every s_t > 1 for t >= 1. Also
   (1 + c_1)·sum_t 1/p_t >= 1 + c_1, using only the t = 0 term.
5. *Conclusion.* If m <= c_1 then A < (1 + c_1)B. For m = 0 this is direct: A = B = 1. So the swap strictly decreases
   F and the schedule was not optimal. ∎

So a counterexample to P4 needs n > c_1 + 3, i.e. many jobs with small rates. It also needs A >= (1 + c_1)B: a
"left-heavy" middle block.

## Evidence
- *Exact identities* (`verification/lemma_L1_check.py` → `lemma_L1_check_output.txt`):
  - the window identity on 4,000 random schedules;
  - the swap identity on 4,000;
  - strict improvement in all 2,833 random cases that satisfy L1's hypothesis.
- *Negative controls:* a wrong identity is rejected. An explicit V-shaped arrangement (n = 19, c_1 = 3/2) shows that the
  swap alone does not improve once the hypothesis is dropped. That is why P4 beyond L1 is only conjectured.
- *Empirical support for P4 (exact optima; C enumeration):*
  - 8,004 optimal sequences of 4,000 mixed instances (`work/A2_structure/layers_out.txt`);
  - 4,837 and 2,484 adversarial cluster instances (`c1c2_hunt_out.txt`, `c1c2_hunt2_out.txt`);
  - 5,500 small-rate instances N = 6..21, of which 5,325 lie outside L1's range (`p4_hunt_small_rates.txt`);
  - 600 independent Python instances, 583 outside L1's range (`verification/check_P4_output.txt`);
  - the regular family N = 5..27.

  0 violations.

## Verification
- L1 is a written proof, checked here only by the agent and by exact numerics of its identities. A human check is
  needed: this is a PROOF_DRAFT-level statement inside a CONJECTURE finding.
- The P4 evidence is exhaustive per instance but finite and random.
- Correlated-verification caveat: all checks are agent-only.

## Novelty
Searched: S1 in full (it lists only Properties 1-3 and says "We only know that Properties 1–3 ..." and "finding a new
property for (P) is a challenging research task"); web searches for "second largest" + deterioration + last position
(2026-10-04, snippet level); OpenAlex citing lists.

Not read: Mosheiov 1991 full text; Gawiejnowicz-Kurc-Pankowska 2006 (signatures); Ocetkiewicz 2013 ("partial dominated
schedules", likely dominance rules); Atsmony-Mosheiov 2022; the 2020 review, the 2025 survey and the 2023 CIE note.
P4 or L1 may well appear in Ocetkiewicz 2013 or GKP 2006.

Novelty class (§10): new result, pending (L1, if not in the unread sources); conjecture (P4).

## Caveats and open questions
- P4 cuts the V-shape search space only by a further factor of 2.
- A proof of P4 in general would be a small "new property" in S1's sense. It would not bear on the complexity question.
- Moves tried without success beyond L1: reversing M; reversing (y, M, c_2); moving c_1, c_2 or y by a cyclic shift.
  Each gives only a necessary inequality.

## Provenance
claude/jolly-faraday-q88f9i, 2026-10-04. Reproduce:
`cd verification && python3 lemma_L1_check.py 2026 && python3 check_P4.py 99 600 13`.

## Promotion
Not promoted. It would become a promotion candidate only if the owner finds P4/L1 absent from Ocetkiewicz 2013 and
GKP 2006, and a full proof of P4 is found.
