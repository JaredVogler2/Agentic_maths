# Red-team replication: decision-tree certificate cert_N7_A.json (PS-L062, 2026-10-03)

**Claim attacked.** `verification/cert_N7_A.json` is a legal nested (Sobel-Groll) procedure that classifies all 7
units correctly on all 128 defect vectors. Its expected number of tests is 33126821/5120000.

**Verdict: REPRODUCED, not refuted.**

## Source-fidelity check
I fetched Malinovsky 2020 (arXiv:1805.01345v3) myself and extracted the text of the nested-class definition,
parts (a) and (b). It matches the quote in `deep_dive.md`:
* when D is non-empty, test a proper subset D' of D. If positive: D <- D', and D - D' goes back to B. If
  negative: C += D', D <- D - D';
* when D is empty, test a subset B' of B. If positive: D <- B'. If negative: C += B';
* a singleton D moves to C;
* the procedure ends when C = S.

Both p values, 3/10 and 3/8, lie inside [1-1/sqrt2, (3-sqrt5)/2] = [0.29289, 0.38197].

## Method (code: `replication_2026-10-03/cert_check/check_cert.py`, output: `check_cert.out`)
I wrote this from the definition alone. It does not import, copy or read the discovery agent's code; I read only the
JSON certificate. It uses exact `Fraction` arithmetic.
1. **Legality.** I replay each path symbolically with the state (B, D, C). The checker rejects a test that is not a
   proper subset of D when |D| >= 2, a test that is not a subset of B when D is empty, any test made after
   everything is classified, a leaf with a non-empty B or D, and any subtree that cannot be reached.
2. **Correctness.** This check works on the information alone and does not use the nested semantics. At every
   leaf, the set of defect vectors (out of 128) that agree with the test outcomes on the path must be exactly one
   vector. A second, separate per-vector walk re-derives the candidate set from the positive and negative tests.
3. **Value, computed three ways.** (a) The sum over leaves of depth times P(leaf). (b) The sum over the 128
   vectors of depth times P(v). (c) Integer weights over the common denominator 10^4 * 8^3 = 5,120,000.
4. **Optimality (extra, beyond the claim).** I wrote my own exact DP over nested states (B, D). It uses the
   posterior P(D' positive | D has a defective) = (1 - q(D')) / (1 - q(D)) (Result 1). There are 3^7 = 2187 states.
5. **Negative controls.**
   * 5 random truncations, a pos/neg swap at the root, a test that mixes D and B, and a retest of all of D: all
     8 are rejected.
   * 200 random mutations of test sets: 193 are rejected. The other 7 are legal trees with a different value; none
     has the claimed value.
   * Positive control: individual testing is accepted, with E = 7.

## Results
* The tree has 127 internal nodes and 128 leaves, so each defect vector reaches its own leaf.
* It passes the legality and determinacy checks on all 128 vectors.
* Depth histogram: {4:2, 5:9, 6:15, 7:23, 8:31, 9:20, 10:14, 11:11, 12:1, 13:2}.
* E (leaf sum) = E (per vector) = E (integer weights) = **33126821/5120000** (6.4700822265625), equal to the
  claim.
* My independent nested-optimum DP also gives exactly 33126821/5120000. So the tree is an optimal nested
  procedure, as the discovery agent's DP A and C found.
* Counts checked: 128 vectors x 3 evaluation paths, 2187 DP states, 8 + 200 negative-control mutations,
  1 positive control. Runtime < 1 s.

## Hidden assumptions and remaining risks
* The certificate assumes the reading in which a positive test of D' sends D - D' back to B. This is the
  source's own rule ("B_t = N - C_t - D_t"). A stricter reading that kept D - D' apart would be a different
  (non-Sobel-Groll) class. It is not the class the conjecture names.
* This report checks only the certificate. Whether 33126821/5120000 is below GPTA* (33135893/5120000) belongs to the
  separate claim checked in `REPLICATION_2026-10-03_gpta-star-n7.md`. Whether Conjecture 2 is meant to allow
  pairing that adapts to history is a question about how to read the statement, and is not tested here.
* **Correlated evidence.** This replicator is the same model family as the discovery agent. Its agreement is
  correlated evidence, not independent human verification. The algorithm used is different (symbolic state replay
  plus a determinacy check on consistent sets, and a separately written DP).
