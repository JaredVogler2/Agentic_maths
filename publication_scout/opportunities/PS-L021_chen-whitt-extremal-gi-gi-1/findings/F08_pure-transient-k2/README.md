# F08 — pure transient k=2 counterexample

Exact rational result, 2026-10-05.

Take c^2=7/100, M=17/10. Let F put probabilities 217/629, 475/888, 49/408 at 7/10, 107/100, 31/20. These sum to 1, with E[U]=1 and E[U^2]=107/100. The prescribed F_u puts probabilities 7/8,1/8 at 9/10,17/10. Let G put probabilities 5/11,6/11 at 0,33/20, hence E[V]=9/10<1.

For W_0=0, W_{i+1}=max(W_i+V_i-U_i,0), exact enumeration at n=2 gives

E[W_2(F)]-E[W_2(F_u)] = 57228219/15319219520 > 0,

so the lower mean ordering remains correct, but

E[W_2(F)^2]-E[W_2(F_u)^2] = -119786571/306384390400 < 0,

so the claimed lower k=2 ordering reverses. This is the pure higher-moment counterexample requested by the prior STATUS next gate; it falsifies F07's empirical co-occurrence pattern.

Seeded numerical search seed: 202610050551. Candidate was simplified to the exact rational instance above. Fresh bounded web search found no explicit prior k>=2/pure transient counterexample. Independent implementation and specialist priority audit remain required before level promotion.

Next: independent exact path enumeration, hostile hypothesis audit, citation/priority audit.
