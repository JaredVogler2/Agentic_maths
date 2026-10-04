# Targeted scout — quantum, chemistry, physics, optics/lasers, computers, electricity

Date: 2026-10-04. Owner-directed domain expansion. IDs PS-L112–PS-L119 reserved here.

## PS-L112 — minimum-output entropy additivity when one channel is a nonunital qubit channel
Field: quantum information. Decision: GO DEEP DIVE.
Current status: QIQCOP audited 2026-09-09 and still marks the nonunital qubit case unsolved. Unital qubit channels are solved.
Agent-sized target: first attack self-powers and low-Kraus-rank canonical nonunital qubit channels. Numerically search for strict subadditivity; if none, derive interval-certified lower bounds over Schmidt-reduced two-use pure inputs for one explicit family.
Verification: exact CPTP parametrization, interval eigenvalue/entropy bounds, independent optimizer.
Publication step: a new analytically proved nonunital family with additivity, or a certified finite counterexample.

## PS-L113 — 8-way binary polynomial multiplication with <26 recursive multiplications
Field: computer arithmetic / circuit complexity. Decision: GO DEEP DIVE.
NIST continues to state the explicit open problem: for division into 8 blocks, can a recursion use fewer than 26 binary polynomial multiplications?
Agent-sized target: search rank-25 bilinear algorithms for length-8 convolution using SAT/SMT/CP-SAT over GF(2), symmetry breaking and tensor-rank decompositions. A construction is immediately checkable by symbolic multiplication; a lower bound for a meaningful restricted ansatz is also publishable.
First milestone: reproduce a known rank-26 decomposition independently, canonicalize its symmetry orbit, then attempt rank 25 with proof-logging.

## PS-L114 — AES S-box multiplicative complexity below 32 nonlinear gates
Field: computer circuits / cryptographic implementation. Decision: KEEP_SCOUTING.
NIST still publicly asks whether AES S-box can be implemented with fewer than 32 nonlinear gates.
Agent edge: SAT synthesis with affine-equivalence quotienting and exact circuit verifier.
Caution: high search saturation; novelty requires current record audit before compute.

## PS-L115 — exact small-instance approximation gap for one-source electrical DNR
Field: electricity / power systems / approximation algorithms. Decision: GO DEEP DIVE.
2026 theory establishes APX-hardness and O(sqrt(n)) approximation for 1-DNR; grid NP-hardness is now solved. The large approximation gap leaves finite structural targets.
Agent-sized target: exactly enumerate/certify optimum spanning trees and Min-Min/known-algorithm outputs on small graph families, search for minimal worst-case witnesses, then infer and prove a parametric bad family or improved restricted-family ratio.
Verification: rational loss arithmetic, exhaustive spanning-tree enumeration for base cases, symbolic family proof.
Do not duplicate the already-solved grid-hardness question.

## PS-L116 — metamaterial Maxwell C-symmetry in the odd case
Field: mathematical physics / electromagnetism / metamaterials. Decision: KEEP_SCOUTING.
A mathematical Maxwell source explicitly asks whether an odd Maxwell-type operator M=W M0 admits a C-symmetry and what additional conditions suffice. Fresh 2026 metamaterial literature shows effective-response bounds remain active, but source-age/forward-citation audit is mandatory.
Agent-sized target: finite-dimensional Krein-space analogues. Enumerate low-dimensional W,M0 satisfying odd symmetry, search for counterexamples to naive sufficiency conditions, then formulate a corrected theorem.
Verification: exact symbolic spectra/signatures and constructive C-symmetry.

## PS-L117 — certified BIC / photonic resonance finite model
Field: optics / photonics. Decision: KEEP_SCOUTING, not yet a claim.
2026 BIC literature is active, but the broad topic is too saturated for a generic inverse-design paper. Promote only after locating a precise published conjecture/bound or an explicit finite coupled-mode model where a new maximum-number/robustness theorem is absent.
Agent-sized feeder: enumerate low-order temporal coupled-mode matrices under reciprocity/passivity and classify exact BIC degeneracy/exceptional-point coexistence conditions.
Kill if literature already classifies the chosen dimension.

## PS-L118 — optical OFDM synchronization under ambient-light uncertainty
Field: optics / visible-light communications. Decision: PARK as engineering feeder.
A 2026 review calls robust ambient-light synchronization and joint timing/frequency synchronization open, but these are performance-engineering directions rather than sharp theorem targets. Reopen only if converted to a finite minimax estimator bound or exact identifiability theorem.

## PS-L119 — laser / non-Hermitian coupled-mode exact finite classification
Field: lasers / nonlinear and non-Hermitian optics. Decision: KEEP_SCOUTING.
Generic exceptional-point/laser questions are crowded. Search specifically for low-dimensional rate-equation or coupled-mode conjectures where exact algebraic classification of steady states, exceptional points, or stability boundaries is missing.
First gate: primary-source open statement with finite parameterization. No opportunity claim until then.

## Ranking for immediate research
1. PS-L113 — unusually crisp finite construction problem; exact verification; direct computer-science publication path.
2. PS-L112 — current audited quantum open problem with tractable restricted families.
3. PS-L115 — fresh 2026 electricity theory leaves a large approximation gap and supports exact finite witness mining.
4. PS-L116 — potentially strong mathematical-physics counterexample/theorem route after source audit.
5. PS-L117 / PS-L119 — optics/laser feeders requiring sharper source statements.
6. PS-L114 — strong but likely compute-heavy/saturated.
7. PS-L118 — too empirical until sharpened.

## Exclusions
No hazardous chemical synthesis, energetic materials, high-power laser construction, or hardware instructions. Chemistry continues through safe theoretical CRN leads PS-L105 and PS-L111 already active in the portfolio.
