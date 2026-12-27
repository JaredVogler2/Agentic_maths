# Why arbitrary deterministic futility cutoffs do not improve these four objectives

[Enumeration](ENUMERATION.md) · [Terminal restrictions](FRONTIER.md) · [Longer horizons](EN0.md)

**Extension for review, 27 December 2026.** Keep the same Bernoulli model, errors and objectives. Consider a fixed schedule with at most five looks, arbitrary integer cutoffs and futility as the only early decision. The rule continues exactly when cumulative successes exceed the cutoff, and rejects only at the terminal look. Disabled looks, duplicate times and jumps in cumulative cutoffs are allowed in this extension. Assume no data-dependent choice of calendar or cutoff. We show why the class C optima would still apply.

## Normalize the times

Merge looks at the same time using the largest cutoff. Ignore negative cutoffs and remove any later interim test implied by an earlier one. For example a later cutoff at most the earlier one cannot stop a surviving trial because cumulative successes never decrease. The terminal horizon is retained. Replace every cutoff, including the final one, by its running maximum. Survival through every look is unchanged. A negative terminal cutoff with earlier active constraints simply becomes the largest earlier cutoff. Without any active constraints, rejection would be certain, violating the size limit.

The first active time is no larger than EN₀ because every path reaches it. Any competitor at least as good as one of the four displayed designs therefore has this time at most 52. For the two minimax objectives this reasoning applies at their optimal horizons. A strictly shorter horizon is already ruled out by [the terminal proof](FRONTIER.md), which uses only individual futility events and padding of outcome sequences. In the two free-horizon rows no N ≤ 69 is feasible even with arbitrary rejection events, by [the weighted-error bound](EN0.md). Thus N ≥ 69 in every relevant comparison. If needed, insert redundant interim looks after the first active one, copying the most recent cutoff until there are five distinct positive times including the terminal horizon. There are enough unused times. These copies cannot change any stopping event or cost.

## Normalize the increments

Write tᵢ for the remaining times and rᵢ for the nonnegative nondecreasing cumulative cutoffs. Define

    sᵢ = max over j ≥ i of {rⱼ − (tⱼ − tᵢ)}.

Every feasible rⱼ is strictly below tⱼ, since otherwise rejection is impossible. Hence 0 ≤ rᵢ ≤ sᵢ < tᵢ. The recursion sᵢ = max(rᵢ, sᵢ₊₁ − (tᵢ₊₁ − tᵢ)) gives 0 ≤ sᵢ₊₁ − sᵢ ≤ tᵢ₊₁ − tᵢ. This is class C.

If a path stops at i under the strengthened cutoff, then for some j ≥ i its current total plus every possible remaining success through j is at most rⱼ. It could never have rejected under the original rule. Conversely sᵢ ≥ rᵢ everywhere. The two rejection events coincide path by path. The transformed rule can only stop earlier and preserves N. Consequently any strict improvement in the wider class would give a strict improvement in class C. The [finite and tail bounds](EN0.md) then apply. This argument excludes early efficacy decisions, randomized rules and response-adaptive look times from its scope.

[Small exhaustive test](scripts/normalize.py) · [Output](results/normalize.txt). The test checks the cutoff transform across every binary path at representative small schedules, including disabled and decreasing cutoffs. It is a regression check. The general reduction is the argument above.
