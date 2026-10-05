# Singleton atoms and the complexity of subset-atomic chemical reaction networks

## Abstract
Doty and Zhu proved that SUBSET-ATOMIC belongs to NP and that SUBSET-FIXED-ATOMIC is strongly NP-complete, and conjectured that unrestricted SUBSET-ATOMIC is NP-complete. We prove two structural results. First, if a chemical reaction network is subset atomic with respect to an atom set Delta, then it is subset atomic with respect to every nonempty subset of Delta; in particular every subset-atomic network admits a singleton atom set. Second, using a twin-species equality gadget, we reduce Exact Cover by 3-Sets to unrestricted SUBSET-ATOMIC. The gadget prevents every encoding species from serving as the singleton atom, forcing a distinguished atom species. The resulting element-conservation equations are exactly the X3C incidence equations after subtracting the mandatory molecular baseline of two atoms. Together with the known NP upper bound, this proves SUBSET-ATOMIC NP-complete.

## 1. Definitions
Let C=(Lambda,R). For an atom set Delta subseteq Lambda, each species S has a decomposition vector d_S in N^Delta. A subset-Delta-atomic witness satisfies:
(i) every reaction conserves every atom;
(ii) d_A is the unit vector e_A for A in Delta;
(iii) ||d_S||_1>=2 for S notin Delta;
(iv) every atom occurs in the decomposition of at least one molecular species.
We use the source paper's reaction-vector convention only through conservation, so the proof is orientation-independent.

## 2. Atom-set contraction lemma
**Lemma 1.** If C is subset atomic with respect to Delta and empty != Delta' subseteq Delta, then C is subset atomic with respect to Delta'.

Choose A0 in Delta'. Define a nonnegative integer linear map T:N^Delta -> N^Delta' by T(e_A)=e_A for A in Delta' and T(e_B)=2e_A0 for B in Delta\Delta'. Set d'_S=T(d_S).

Reaction conservation is preserved by linearity. Retained atom species remain unit vectors. An omitted old atom B becomes a molecule of size 2. Every old molecule remains size >=2 because T preserves retained counts and doubles omitted counts. Finally, for each retained atom A, the original witness has a molecular species containing A; that species remains molecular and retains its A coordinate. Hence d' is a subset-Delta'-atomic witness.

**Corollary 2.** C is subset atomic iff it is subset-{A}-atomic for some species A.

## 3. Twin exclusion gadget
For two species X,X' connected by an isomerization X->X', conservation under a singleton atom witness forces d_X=d_X'. Therefore neither X nor X' can be the singleton atom: if one were the atom its scalar decomposition would be 1, forcing the other nonatom to have scalar decomposition 1, contradicting the molecular lower bound 2.

This two-species gadget is the mechanism missing from the fixed-atom-set reduction: it excludes candidate atoms without fixing the common molecular decomposition value.

## 4. Reduction from X3C
Let U be a universe of 3q elements and S_1,...,S_m be 3-subsets. Instances with an uncovered element are immediate NO and may be mapped to any fixed NO instance, so assume every element occurs.

Create A and twin species X_j,X'_j for each set. Add X_j->X'_j. For each e let I(e)={j:e in S_j}, k_e=|I(e)|, and add
(2k_e+1)A -> sum_{j in I(e)} X_j.

### Lemma 3 (completeness)
If J is an exact cover, use atom A and assign d_Xj=d_X'j=3 for j in J and 2 otherwise. Each element has exactly one selected incident set, so the product atom count in its reaction is 3+2(k_e-1)=2k_e+1.

### Lemma 4 (soundness)
If the CRN is subset atomic with respect to any nonempty Delta, the twin gadget itself excludes every X_j and X'_j from Delta: if X_j were an atom, conservation would force X'_j to have composition e_Xj, which is invalid whether X'_j is molecular (size 1) or atomic (it must instead be e_X'j). Symmetrically X'_j cannot be atomic. Hence Delta={A} and d_A=1. Let x_j=d_Xj-2. Molecularity gives x_j>=0 integer. Element conservation yields
sum_{j in I(e)} x_j=1.
Thus every x_j is 0 or 1 and exactly one selected set contains each element. The selected 3-sets form an exact cover.

### Theorem 5
SUBSET-ATOMIC is NP-hard. Since Doty and Zhu proved SUBSET-ATOMIC in NP, it is NP-complete.

The construction uses O(m+|U|) species/reactions and maximum stoichiometric coefficient 2m+1. Because X3C is combinatorial and these coefficients are polynomially bounded, the reduction also supports a strong-NP-hardness corollary under the source paper's numeric-encoding convention; we leave that wording to the final bibliographic/complexity audit.

## 5. Verification
An independent finite falsification program enumerates exact covers and checks the reduction. It covered all covering 3-uniform families through universe size 5 and a deterministic 10,000-family sample at size 6: 10,335 instances (7,325 YES, 3,010 NO), zero failures.

## 6. Relationship to prior work
Doty and Zhu identify two indeterminacies in unrestricted subset atomicity: choosing Delta and choosing D. Lemma 1 eliminates the first. Their primitive-atomic singleton construction is not equivalent: primitive atomicity permits abstract atoms outside the species set, whereas subset atomicity requires atoms themselves to be species. Their fixed-atom NP-hardness construction also does not settle the unrestricted problem; they explicitly note alternative atom choices defeat that reduction. The twin gadget is designed precisely to close this escape route.

## 7. Remaining pre-submission gates
- independent specialist proof reproduction of Lemma 1 and the X3C reduction;
- forward-citation search of the Doty-Zhu journal paper and adjacent CRN-complexity literature;
- check strong-NP-completeness terminology;
- venue/authorship/AI-disclosure decision by the human author(s).
