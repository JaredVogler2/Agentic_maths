# Targeted discovery scout — chemistry, physics, quantum — 2026-10-04

Owner directive: run the discovery pipeline specifically for new opportunities in chemistry, physics, and quantum.

## Novelty-first shortlist

### PS-L105 — stochastic compartment CRN non-explosion (CHEMISTRY / stochastic processes)
**Question.** Anderson–Howells–Rojas La Luz (Bull. Math. Biol. 2026), Open Problem 3.8: decide explosivity of their explicit content-dependent-fragmentation compartment model.

**Current-status evidence.** The published 2026 article explicitly labels the question open and proves that Lyapunov functions depending only on aggregate compartment/species totals cannot establish non-explosion; any successful proof must exploit within-compartment distribution. A September 2026 independent project report claims fragmentation-law-dependent results, so priority/statement fidelity must be audited before compute.

**Agent edge.** State-dependent Foster–Lyapunov synthesis over low-degree distribution-sensitive statistics; exact generator algebra; SMT/SOS search for coefficients; CTMC truncation only as hypothesis generator.

**First falsifiable milestone.** Reconstruct the generator exactly from the paper; search a preregistered family V=aC+bE+cS+d(sum_i e_i s_i)+e(sum_i s_i^2)+... for a drift inequality outside a finite set. Either obtain an exact symbolic certificate or prove that this entire feature family cannot work.

**Verification.** Exact rational generator calculation + independent symbolic checker; no simulation-only claims.

**Decision:** KEEP_SCOUTING, high promise but competition check required.

### PS-L106 — AME(8,4) / AME(7,6) exact existence (QUANTUM INFORMATION)
**Question.** Construct an absolutely maximally entangled AME(8,4) or AME(7,6) state, or prove nonexistence.

**Current-status evidence.** A 2026 open-problem catalogue still lists both finite existence questions as unresolved. They are finite polynomial/quantum-code existence problems and therefore unusually compatible with exact search and certification.

**Agent edge.** Translate stabilizer/additive subclasses to finite-field code constraints first; then SAT/CP-SAT/Groebner search over structured non-stabilizer ansätze. Any candidate has a cheap exact verifier: every required marginal equals identity/d^k.

**First falsifiable milestone.** Exhaust a clearly specified structured subclass not already excluded in the literature (start with monomial/minimal-support or graph-code ansatz after a literature audit), producing either an exact state or a machine-checkable UNSAT certificate.

**Verification.** Exact algebra over cyclotomic/finite-field amplitudes; independent marginal checker; DRAT/FRAT if SAT encoding used.

**Decision:** GO to deep dive. High impact, finite verifier, potentially high compute.

### PS-L107 — CQC conjecture low-dimensional closure (QUANTUM INFORMATION)
**Question.** The Schneeloch et al. CQC conjecture bounds the sum of classical mutual informations from measurements in two mutually unbiased bases by shared quantum mutual information.

**Current-status evidence.** Iqbal, Quantum Information Processing (July 2026), explicitly states the conjecture remains open and proves sufficient conditions/extensions.

**Agent edge.** Exact/interval global optimization in the smallest unsolved dimensions; exploit Schmidt/local-unitary reductions; seek either a certified counterexample or a dimension-restricted theorem.

**First falsifiable milestone.** Reproduce known sufficient-condition examples, then interval-certify the conjecture for a nontrivial restricted family (e.g. two-qubit X/Bell-diagonal or pure-state family not already covered) or produce a certified violating state.

**Verification.** Interval entropy bounds and independent high-precision optimizer; symbolic endpoint analysis where possible.

**Decision:** GO to deep dive; publication-sized restricted cases are plausible.

### PS-L108 — smallest output dimension for minimum-output-entropy nonadditivity (QUANTUM CHANNELS)
**Question.** Determine or lower the smallest output dimension admitting a violation of minimum-output von Neumann entropy additivity; companion target: an explicit practically computable finite-dimensional violating pair.

**Current-status evidence.** QIQCOP Zoo (Sept. 2026) records the threshold as unsolved and says no practically computable explicit finite-dimensional violating pair is known.

**Agent edge.** Symmetry-reduced channel parameterizations + SDP/automatic differentiation for discovery, followed by interval eigenvalue/entropy certification. A finite explicit pair would be independently checkable.

**First falsifiable milestone.** Reproduce a known asymptotic/random-channel violation pipeline at a tractable size, then optimize structured low-output-dimension channels; freeze any candidate gap before exact/interval certification.

**Verification.** Two independent entropy implementations; interval eigenvalue bounds; rigorous upper bounds on each single-channel minimum and a certified entangled-input tensor-product value.

**Decision:** KEEP_SCOUTING / high ceiling. Verification is harder than discovery because single-channel global minima must be certified.

### PS-L109 — finite-dimensional stronger diamond-norm submultiplicativity constants (QUANTUM / MATHEMATICAL PHYSICS)
**Question.** Determine exact or rigorous lower/upper bounds for alpha(d)=sup_T ||Theta∘(id-T)||_diamond /(d||id-T||_diamond) for small d.

**Current-status evidence.** The older universal problem may have been resolved by a 2026 preprint claiming alpha<=1/sqrt(2), so the universal conjecture is not a clean target. However, exact finite-d constants remain a possible stepping-stone only after checking that preprint and subsequent work.

**Agent edge.** Diamond norm is SDP-computable; symmetry reduction and rational/interval SDP certificates can turn numerical extrema into exact finite-dimensional results.

**First falsifiable milestone.** Read the 2026 claimed resolution and exhaust its stated equality cases; compute certified alpha(3) bounds tight enough to determine whether a new finite-dimensional statement exists.

**Verification.** primal/dual SDP certificates with interval residual bounds.

**Decision:** PARK pending prior-art audit; do not attack the superseded universal statement.

### PS-L110 — rigorous small-system benchmark from condensed-matter theory (PHYSICS)
**Question.** Mine the 2026 CMT-Benchmark's 50 expert-authored condensed-matter problems for a problem whose published benchmark answer is computational/analytic but admits a stronger exact or rigorous finite-size certificate.

**Current-status evidence.** ICLR 2026 CMT-Benchmark contains 50 original expert-researcher problems spanning quantum many-body physics and classical statistical mechanics. These are not automatically open research problems, so this is a lead-generation substrate, not a novelty claim.

**Agent edge.** Exact diagonalization, tensor networks, interval arithmetic, finite-size scaling and symbolic checks can expose reproducibility gaps or yield rigorous finite-size bounds.

**First falsifiable milestone.** Screen all 50 statements/solutions for (a) an explicit unresolved extension, (b) a numerical result lacking certification, or (c) a finite-size record that can be improved exactly. Promote only a target that survives a separate literature novelty search.

**Verification.** Problem-specific independent solver + exact/interval checks.

**Decision:** KEEP_SCOUTING. Useful physics feeder, not yet an opportunity claim.

## Triage

Highest immediate expected research value:
1. PS-L106 AME finite existence — strongest finite exact-verification structure.
2. PS-L107 CQC low-dimensional/restricted closure — current explicit open conjecture with bounded stepping stones.
3. PS-L105 compartment CRN — strongest chemistry theorem target, but competition/fragmentation-law fidelity must be resolved first.
4. PS-L108 minimum-output-entropy explicit violation — very high ceiling, harder global certification.
5. PS-L110 CMT benchmark mining — physics feeder requiring a second novelty gate.
6. PS-L109 diamond norm — parked because a 2026 preprint may have resolved the parent conjecture.

## Exclusions
No energetic-materials/explosives optimization, wet-lab-only discovery, unsafe synthesis, or claims based only on simulation. Broad topics such as high-Tc mechanism and general 2D area laws were not promoted because they lack a one-run falsifiable stepping stone with strong agent comparative advantage.

## Follow-up novelty corrections
- PS-L106 remains open at the parent level, but the obvious linear/minimal-support and F4-linear stabilizer subclasses have already been exhausted in 2026 work. Therefore its first pilot must target a genuinely nonadditive/non-minimal-support ansatz; repeating linear-code search is rejected as prior art.
- PS-L107 strengthened: the July 2026 paper reports random-state simulations in d=3 and d=5 with no contradiction, making a rigorous low-dimensional/restricted-family closure a natural agent-sized next step rather than another Monte Carlo sweep.
- PS-L108 strengthened: current open-problem tracking records d<=183 from the conjugate random-channel ensemble and still asks for a practically computable explicit finite-dimensional pair. A useful first publication target is therefore an explicit certified pair, even without determining the exact threshold.
