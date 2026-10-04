# PS-L105 — Open Problem 3.8: content-dependent compartment CRN

**Track:** P · **status:** active · **level:** 2 · **label:** PROOF_IDEA

Anderson–Howells–Rojas La Luz (Bull. Math. Biol. 2026) ask whether model (7) is explosive. The model has internal chemistry 0→E and E+S→E+2S, with compartment fragmentation/coagulation C↔2C and fragmentation rate depending on S. Their Proposition 3.9 proves that no Lyapunov function depending only on aggregate E,S,C can establish non-explosion; any proof must use within-compartment distribution.

## New proof direction from this run
Use distribution-sensitive second moments, not aggregate totals. Candidate statistics:
- Q_ES(n)=Σ_(e,s) e s n_(e,s)
- Q_E2(n)=Σ e² n_(e,s)
- Q_S2(n)=Σ s² n_(e,s)
combined with coercive aggregate terms C,E,S and, if needed, aggregate squares.

Why this is structurally promising: under an independently split/binomial fragmentation event, Q_ES and Q_E2 have explicit negative expected jumps because E–S pairs and E–E pairs are separated between daughters. Those negative terms occur at an S-dependent fragmentation rate and therefore have the same high-degree scale as the positive autocatalytic drift. This is exactly the distribution information Proposition 3.9 says an aggregate Lyapunov proof lacks.

## Critical caveat
The paper's general model permits a broad fragmentation kernel ψ. A proof must handle the exact ψ scope of Open Problem 3.8; the negative moment drift above is not valid for an arbitrary kernel that keeps all molecules together. Coagulation also creates positive cross-moment jumps. No theorem is claimed yet.

## Next falsifiable gate
Write the exact generator on {C,E,S,Q_ES,Q_E2,Q_S2} for the model's intended ψ and coagulation convention. Solve the resulting coefficient inequalities symbolically. KILL this ansatz if no positive combination can satisfy LV≤cV+d after exact treatment of coagulation and worst-case/required ψ.
