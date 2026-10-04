# F02 — what F01 removes from Conjecture 26

The journal's Open Problems section explicitly says Conjecture 26 has two sources of indeterminacy: choice of atom set Delta and choice of decomposition D. F01 removes the first source completely.

After F01, SUBSET-ATOMIC is equivalent to a disjunction over species A of:
find d in Z^{|Lambda|} with stoichiometric conservation M d=0, d_A=1, d_S>=2 for S!=A.

Writing d_S=2+y_S for S!=A converts each candidate-A problem into nonnegative integer semigroup membership:
M_{-A} y = -M_A - 2 sum_{S!=A} M_S, y>=0 integer.

Thus the remaining hardness is entirely an affine integer-semigroup/lattice-feasibility issue, not atom-set combinatorics. This is a sharper route to Conjecture 26: reduce a strongly NP-hard nonnegative integer feasibility problem into one candidate atom while adding a forcing gadget that makes all other candidate atoms infeasible.

Important literature distinction: Doty-Zhu Proposition 10 already uses a singleton abstract atom to prove PRIMITIVE-ATOMIC iff mass conservation, but there Delta is independent of the species set. F01 is different: it preserves the SUBSET constraint Delta subset Lambda and collapses an existing subset-atomic witness to a singleton species atom. This distinction must be explicit in any manuscript.
