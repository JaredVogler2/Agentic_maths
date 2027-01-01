# Study 11 · Does keeping a prefix ever increase the best attainable latency?

**Analysis plan · 1 January 2027.** The two source traces, their within-batch geometries, the empty-start answers and the finite-cache tests are already known to us. A mathematical example also suggested that carrying a prefix into a new batch could make a *relative* work limit more demanding. We have not extracted the prior requests for this test or calculated the warm results on the traces. We will publish these choices before doing so. This is a time-stamped secondary analysis, without independent registration.

## Batch and retained state

Use the same [2026 prefix traces](https://huggingface.co/datasets/harvardMadsys/2026_prefixcache/tree/ba89a343a048073dda72617bb6087910da6214d0), [snapshot and checksums](SOURCES.md) as the original study. Use FreeInference and Chutes separately. Sort by arrival with file order as the stable tie breaker. Take complete disjoint groups of eight from the beginning of each file in that order. Expect 40,943 and 64,477 groups.

The primary initial state is the archived **input** path of the last request to finish strictly before the earliest arrival in the group. Break ties by the largest original file position. Retain nothing if no candidate exists. Keep only the lengths shared with the eight new inputs. For a second scenario, use the same rule restricted to positive session identifiers represented in the group. This second choice uses the whole group and assumes access to a session store. No other state is carried over.

These are hypothetical serial batches. Start all eight jobs together in the model. Time determines grouping and eligibility only. We cannot infer actual cache contents, transfer times, decoding costs, arrivals under a different deployment or the latency a provider achieved. Repeated uses of the same earlier requests do not provide independent observations.

## Primary comparison

The machine can keep one path. Its first build cost for request $i$ is its block length minus the common prefix with the saved path. Later costs subtract the common prefix with the preceding request. Total latency is the sum of the eight cumulative build costs. A request completed at zero cost counts. Use whole blocks.

For each starting state, the work budget is 101% of the minimum total work **from that state**, rounded down. The primary quantity is the number of groups for which the lowest total latency under this budget is **strictly greater** with the primary retained state than with an empty start. Use all groups, pooled with equal weight per group, including groups where there is nothing useful to retain. Also report ties, improvements, the two trace-specific counts and the subset with positive reusable length. Do not omit cases with zero minimum work.

## Other checks

- Compute the same comparisons at minimum work, 5% extra and unrestricted work. Compare sums of latency. Report a minimum-work penalty when the constrained optimum exceeds the unrestricted optimum for the same initial state, distinguishing newly affected and relieved groups. Keep the second session-based scenario separate.
- Repeat on groups whose eight recorded service intervals overlap for strictly positive time and whose eight session IDs are positive and distinct. Split by whether the retained path came from a session represented in the group.
- At the original empty-start **absolute** 101% work cap, retaining a path cannot make the optimum worse. Check this control directly. Also check the change in minimum work against the largest common prefix with the saved path.
- For each group with increased latency, find the smallest addition to the new 101% cap that recovers or beats the empty-start result. Check whether adding back just the useful length of the saved path suffices. For the integer calculation, apply the floor to each original work cap before adding whole blocks.
- Independently verify computed scores on a deterministic sample including the first and last positive-reuse groups in each source and scenario, and check at least one adverse case if any exists. Provide a replay on the derived geometries, stripping original identifiers, time stamps and content. Report later analyses as such.

All findings will describe these particular trace transformations. Even a mathematical worst case says little about the frequency of a delay in a production server.
