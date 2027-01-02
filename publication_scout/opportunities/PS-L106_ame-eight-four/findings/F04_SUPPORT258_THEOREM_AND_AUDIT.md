# F04 — AME support +1 exclusion and audit

## Claim
For every AME(2k,d) state, writing q=d^k, support q+1 in any fixed local product basis is impossible.

## Independent proof audit
For a k-party projection S, maximal mixing forces q positive diagonal fibers each of mass 1/q. With q+1 support points, exactly one fiber has cardinality two and all other fibers are singletons. Every singleton support coefficient has squared modulus 1/q.

Let G be the globally defined set of coefficients whose squared modulus differs from 1/q. For each S, G is contained in that cut's doubleton, so |G|<=2. Normalization excludes |G|=0 and |G|=1. Hence G consists of exactly two support words. For every S those same two words must form the unique doubleton and therefore have identical S-projection. Since every coordinate lies in some k-subset, the two words agree coordinatewise, contradiction.

The audit uses only diagonal marginal equations and positivity of nonzero support weights; no phase or off-diagonal assumption is hidden.

## AME(8,4)
q=256. Published prior work excludes support 256. F04 excludes 257. Therefore any AME(8,4), if one exists, has support at least 258 in every product basis to which the minimal-support exclusion applies.

## Correction to F03 search architecture
F03 wrote 35*256=8960 support-cover inequalities. That is a valid weaker one-side-per-bipartition relaxation, but the strongest direct diagonal necessary condition uses all C(8,4)=70 four-party marginals, hence 70*256=17920 coverage inequalities. Equivalently, for each of 35 complementary bipartitions impose both row and column coverage.

Future support searches should use the 17920-condition formulation before weights/phases.

## Novelty
A targeted 2026 web search found the current AME(8,4) problem statement and the known minimal-support exclusion, but no direct q+1-support theorem. This is not a substitute for expert/forward-citation review.
