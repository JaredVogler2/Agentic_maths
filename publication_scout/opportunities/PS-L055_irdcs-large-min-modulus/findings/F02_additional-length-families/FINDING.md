# F02: additional length families from the Theorem M gadgets

Date: 2026-10-02 (America/New_York). Label: `PROOF_DRAFT` with finite computational checks.
AI-generated extension of F01, not a separate publication claim. Novelty is unconfirmed; no human review.

## Statement

For every integer t >= 5 with gcd(t,6)=1, let h=(t-1)/2. The gadget lemmas of
`research/P05_MPS1_CONSTRUCTION_2026-10-02.md` give the following IRDCS:

| length | minimum modulus | number of classes | pairs | triples | coarse differences C |
|---|---|---|---|---|---|
| 61t | (31t+1)/2 | 28t | 23t | 5t | {16,...,40,43,45,46} |
| 65t | (33t+1)/2 | 29t | 22t | 7t | {17,...,44,50} |

In each row the exact set of moduli is the disjoint union of [ct-h,ct+h] over c in C.
These are additional explicit families, not a proof of existence at every sufficiently large length.
They do not improve F01's asymptotic minimum-modulus/length ratio 23/90: the ratios here tend to
31/122 and 33/130, respectively. They use the same method, so should be folded into the same paper if useful.

## Proof by the existing gadget lemmas

The plans are `../../work/A4_extension/extension_K61.json` and `extension_K65.json`.
They consist only of Z/W pair gadgets, ordinary queens triple gadgets, and one g1 run absorber.
For K=61 the triples (S,D) are (28,20),(29,18),(30,16),(31,19),(32,17):
their windows are exactly 46,...,50. The absorber has (s,e,X)=(46,50,5).
For K=65 the triples are (29,22),(30,19),(31,21),(32,23),(33,17),(34,20),(35,18):
their windows are exactly 49,...,55. The absorber has (s,e,X)=(49,55,5).

The independent integer-only `check_plan.py` checks every Z/W inequality of Lemmas 1 and 2,
every triple inequality of Lemma 3, both sufficient absorber inequalities, and the run windows.
It also checks that pair blocks, triple first/middle/window blocks and absorber low/boundary blocks
partition {0,...,K-1}, and that their coarse differences are distinct and exactly C.
These checks do not depend on t. Lemmas 1–5 therefore supply full residue classes, cover each
point exactly once, and supply exactly the stated disjoint modulus intervals for all admissible t.
The least endpoint gives the stated minimum. Counting gadgets gives the pair/triple counts. QED,
subject to review of the inherited gadget lemmas and this finite-plan application.

## Verification and falsification

* `plan_checks.json`: all exact finite hypotheses hold, including a newly found K=45 control plan.
* `verify_extension.py`: separately reconstructs full congruence classes and checks multiplicity one;
  102 values of t per family (every admissible 5<=t<=301, plus 1001 and 2003).
  It also rechecks the original K=45 generator for 100 values and rejects four corruptions per plan.
* `repo_verifier_results.json`: existing P05 Python verifier accepts ten additional checks (five per new family),
  at the claimed minimum modulus. Two small certificates are archived.
* `explicit_general.py` and `explicit_k45.py` are unchanged copies of the repository generators at 353305b.
  This is independence of the checker logic, not an independent invention of the generator or an external review.
* Parametric validity relies on the proof above; testing 102 parameters alone would not prove it.

## Negative experiment

Bounded searches for better asymptotic ratios at (K,min coarse difference) =
(68,18),(72,19),(76,20),(80,21),(84,22),(88,23) all returned UNKNOWN after 40-second solver budgets.
UNKNOWN is a timeout, not infeasibility. This experiment used only the proved g1 absorbers and runs of length >=2.
No optimality or obstruction is established. Search logs, plans, code and budgets are under `work/A4_extension/`.

## Promotion

None. This is an incremental extension of PS-L055 F01, not an independent breakthrough or publication.
