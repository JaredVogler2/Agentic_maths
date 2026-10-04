# Moment-Lyapunov ansatz

Let a state contain compartments i with counts (e_i,s_i). Define
Q_ES=Σ e_i s_i, Q_E2=Σ e_i², Q_S2=Σ s_i².

For independent fair molecular allocation to two daughters, conditional on parent (e,s):
E[e1 s1 + e2 s2] = es/2,
E[e1²+e2²] = (e²+e)/2,
E[s1²+s2²] = (s²+s)/2.
Thus fragmentation produces expected decrements
ΔQ_ES=-es/2,
ΔQ_E2=-(e²-e)/2,
ΔQ_S2=-(s²-s)/2.
At fragmentation intensity proportional to s, these yield negative terms of orders es², e²s, s³.

Internal 0→E changes Q_ES by +s and Q_E2 by 2e+1. Internal E+S→E+2S changes Q_ES by +e and Q_S2 by 2s+1 at mass-action rate es, yielding positive e²s and 2es²+es. Hence a weighted combination can potentially cancel the dangerous autocatalytic degrees if fragmentation's coefficient/kernel is favorable.

This calculation is only an algebraic lead. The exact model includes coagulation; merging (e1,s1),(e2,s2) creates positive cross terms in all second moments. The next step is to include those terms and determine whether aggregate-square corrections or a different convex/concave distribution statistic controls them. No non-explosion claim until the full generator inequality is proved.
