# P05 symbolic CI repair — 2026-09-26

The clean-checkout run 36263225322 at commit
775c501a7dd9880f6cc88a8064cadf547faf97e5 installed NumPy 2.1.3,
SymPy 1.13.3 and Z3 4.13.3 successfully. H351 and all 622 stored bases
passed their executed checks. The run then failed two general-q symbolic
queries in `audit_lemmas.py`: Z3 returned UNKNOWN, not a counterexample.
The threshold/SymPy and hidden-assumption stages were never reached.

## Repair and soundness

The required symbolic checks now supply constructive witnesses instead of
asking Z3 to discover them through universal quantifiers in the negated claim.
The domains and hypotheses, including arbitrary integer q >= 2, are unchanged.

* Lane surjectivity: from x-r=j*q choose t=j+1. Check 1<=t<=L and
  x=r+q*(t-1), with L=floor((n-r)/q)+1.
* Forward class lift: from t-c=j*d choose divisibility witness k=j;
  check x-A=j*M, with A=r+q*(c-1), M=q*d.
* Reverse class lift: from x-A=k*M choose t=floor((x-r)/q)+1 and j=k;
  check the range, divisibility and reconstruction identities.

These are stronger obligations than mere existence of some witness. A
counterexample to the original inclusion/surjectivity statement would also
defeat these particular witnesses. UNSAT for the latter counterexample
query therefore proves the original implication. No bounded restriction
on q, n or moduli is introduced. The existing mutation checks still demand
SAT counterexamples and recheck them using literal Python integer arithmetic.

Z3 is now required when this audit is run. UNKNOWN remains a failing result
for every required obligation, and its reason is printed. The alternative
nonlinear-mod encoding remains the pre-existing, explicitly reported
diagnostic; it is not a proof dependency. SymPy separately certifies every
residue case of the induction thresholds; the publication entry point must
require it and record its version and completed audit results.

This repairs computational verification, not the theorem statement. It is
not a Lean formalization or independent human proof review.
