# Independent checks of the fixed-order scheme

These tests of the [scheme](SCHEME.md) use synthetic cases and the Python standard library. None imports the reference planner. They challenge separate parts of the proof. Their finite searches give no claim of practical running time for the scheme.

## Deadline shifts with actual orders

The [restart checker](scripts/restart_check.py) clears all prices and grid dates to integers. At each revealed subset it computes uncertainty by enumerating the full outcomes consistent with each pattern of observed bits. It computes the exact optimal expected cost by enumerating all fixed permutations. Separately it tries all 144 offsets at $\delta=1/12$, including cases with free tests and cases with more than two restarts.

To check a window, put the cheap tests first, exclude over-budget tests, and round the remaining prices as in the proof. Enumerate every order of these remaining tests and place each at its earliest affordable local date in that order. This attains the minimum among all rounded-price chains. Indeed, any chain gives an order by first appearance, putting unused tests last. Earliest placement in this order only enlarges the sets. The checker records whether a minimizing order also supplies a description without a forbidden triple. At the power-of-two price guess bracketing its terminal spend, it verifies that its required blocks are singletons in these small examples.

The checker concatenates the minimizing chains, removes repeated tests and recomputes the cost of the resulting order. It checks each deadline, each window inequality and the exact average restart charge for the reference prefixes. The [record](evidence/restart_check.json) covers 22 problems, 3,168 offsets, 4,657 windows and 632,616 local orders. Of the resulting orders, 377 were suboptimal. After choosing an offset by the cost bound, the largest observed ratio to the true optimum was below 1.0271. This number describes the examples only.

## Nontrivial block expansion

The [block checker](scripts/block_check.py) works with long groups without materializing the individual tests. Starting with a constant word, insert each subsequent label as one interval in a run of an earlier label. This preserves the forbidden-triple condition. End by optionally inserting an unused interval. Use the true formula for the rounded price grid, the block length and the bracketing power-of-two guess. At each date take all scheduled intervals on each end and round them outward to that end's block boundaries. Merge overlapping intervals, even across opposite ends, and compare with the original scheduled intervals.

The [record](evidence/block_check.json) covers 72 modules and 312 groups, including 234 with block size larger than one and 59 with overlapping end descriptions. All 12,636 group-date checks give inclusion and the asserted price bound. In 8,538 cases inclusion is strict. These are tests of the compression inequality on specified feasible words. They do not assume that the chosen words are optimal.

## Gate collisions

The [merge checker](scripts/merge_check.py) keeps every admissible small chain before pruning, then traces its surviving representative through the tree. It uses a separate bin convention on the integer masses after clearing probability denominators. With $\lambda=(q+1)/q$ and largest remaining mass $h$, take all masses from $\lceil hq/(q+1)\rceil$ through $h$ as one bin, then repeat below that range. Zero stays separate. The within-bin ratio is at most $\lambda$. The test alternates retaining a first and a last representative. Full outcomes determine the correct state probabilities at every subtree and date independently of the merge formula.

On eight Boolean windows with three modules, the [record](evidence/merge_check.json) contains 16,328 admissible chains across the subtrees. Trimming retains 2,204. The representative changes at least one state probability in 6,762 chains. All 69,900 positive and 66,831 zero comparisons satisfy the claimed multiplicative bound, including cases where a true state has probability below $10^{-15}$. Four additional windows with three-color dice exercise the union-of-colors recursion, including 4,708 changes of probabilities over 5,171 chains. The cost coordinates, nesting, final-set condition when required and root objective are checked too.

Run all three tests from the study directory.

~~~sh
python3 -B scripts/restart_check.py
python3 -B scripts/block_check.py
python3 -B scripts/merge_check.py
~~~
