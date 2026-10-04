# PS-L107 CQC conjecture: rigorous low-dimensional / restricted-family closure

**Status:** active · **Track:** P · **Ladder:** 1 · **Label:** OPEN_CONFIRMED_AS_OF_20261004

The CQC conjecture states that the sum of classical mutual informations obtained by measuring two parties in two mutually unbiased bases is bounded by their quantum mutual information. Iqbal (Quantum Information Processing 25:250, 2026) explicitly says the conjecture remains open, proves a sufficient condition, and reports random tests in dimensions 3 and 5 without contradiction.

## Agent-sized target
Do not attack the full conjecture first. Find the smallest nontrivial state family not already covered by the 2026 sufficient condition and prove CQC there, or find a certified counterexample.

## First experiment
1. Reproduce the paper's inequality and sufficient condition.
2. Parameterize two-qubit states after allowable local-unitary/MUB normalizations.
3. Map the uncovered region.
4. Use interval arithmetic to certify the minimum CQC slack over one explicit uncovered family.
5. If a negative slack appears, freeze the state and independently re-evaluate all entropies before claiming a counterexample.

## Kill/park
K1: chosen family already follows directly from Iqbal/Coles-Piani -> choose another family.
K2: no uncovered low-dimensional family with <=6 real parameters after literature audit -> PARK.
K3: interval global optimization cannot close a candidate family within two work blocks -> PARK or narrow.


## 2026-10-04 novelty re-audit — KILL
August 2026 prior art supersedes this opportunity. Wang–Wang–Chen construct CQC counterexamples for every d≥3, and their companion paper proves the CQC inequality for every two-qubit state. Qian independently gives broad separable counterexamples including qubit–qudit cases. The proposed low-dimensional/restricted-family closure is therefore occupied or substantially dominated. No compute performed after collision discovery.
