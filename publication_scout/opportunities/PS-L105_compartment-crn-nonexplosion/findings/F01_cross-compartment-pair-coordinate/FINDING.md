# F01 — exact cross-compartment pair coordinate

Define Q(n)=sum_i e_i s_i and D(n)=E(n)S(n)-Q(n). Thus D=sum_{i != j} e_i s_j >=0 and measures E-S pairs lying in different compartments.

For model (7), eventwise identities are exact:
- 0->E in compartment i: Delta D = S-s_i.
- E+S->E+2S in compartment i: Delta D = E-e_i.
- fragmentation of parent (e,s) into (e1,s1)+(e2,s2): Delta D = e1*s2+e2*s1 >=0.
- coagulation of compartments (e1,s1),(e2,s2): Delta D = -(e1*s2+e2*s1) <=0.

Therefore fragmentation and coagulation act in exactly opposite directions on D. Also Q=ES-D, so the total autocatalytic S-birth rate is exactly ES-D. This turns the distribution dependence into one explicit nonnegative suppression variable rather than an unstructured list of moments.

This is a proved algebraic lemma, not yet a solution of Open Problem 3.8. It suggests searching Lyapunov functions in (C,E,S,D) plus one coercive distribution term. The earlier note incorrectly treated model (7) as lacking coagulation; the version-of-record model has fragmentation C->2C at content-dependent rate and coagulation 2C->C with rate constant 2.
