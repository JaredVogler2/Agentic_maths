# F01 — exact cycle baseline

For the n-cycle with source at vertex 0, unit demand at all other vertices and uniform resistance, every spanning tree deletes one cycle edge and therefore gives two source-rooted path arms of lengths a,b with a+b=n-1. The exact loss is
F(a)+F(b), F(k)=sum_{j=1}^k j^2=k(k+1)(2k+1)/6.
Convexity of F implies the optimum is attained by |a-b|<=1.

The independent exhaustive evaluator checks this formula for n=3,...,10 using integer arithmetic. This is a baseline/control, not a novel result. The same evaluator is the seed for enumerating small nonisomorphic graphs and mining extremal relaxation gaps.

Executed independently for n=3..10. Exact optima: 2,6,10,19,28,44,60,85, matching the closed form in every case.
