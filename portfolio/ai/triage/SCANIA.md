# A workshop with 253 assessment slots

How much of a fleet model's reported performance survives a staffing limit? We fit two predictors to the [Scania Component X operating records](https://doi.org/10.5878/bnh5-ka77). On the 5,045 test trucks, our primary rule raises 2,234 alerts. It flags 37 of the 60 trucks in the most urgent time window. If the team can review only the first 253, it reaches **six of the 60**.

The test concerns a hypothetical batch of assessments. The underlying readouts came from real vehicles. Each evaluation history ends at a randomly selected readout. The trucks did not necessarily need attention on the same day. A recorded component repair supplies the event proxy. The archive cautions that repair and readout frequencies may have changed. These results measure benchmark coverage and classification penalties. They cannot measure actual workshop workload, money saved, failures avoided or intervention effects.

## From grades to a queue

The benchmark assigns grade 0 outside the 48-unit warning window, then grades 1 to 4 for increasingly short horizons. Class 4 is the final six time units. We call that class urgent. The units have no calendar conversion here. For truth $y$ and issued grade $a$, [Table 1 of the dataset article](https://doi.org/10.1038/s41597-025-04802-6) gives the following loss in points, with rows and columns ordered 0 through 4.

$$
 C=\begin{pmatrix}
 0&7&8&9&10\\
 200&0&7&8&9\\
 300&200&0&7&8\\
 400&300&200&0&7\\
 500&400&300&200&0
 \end{pmatrix}.
$$

Our [fixed forecast recipe](SCANIA_SOURCE.md) uses an ensemble of randomized trees, current readouts and recent changes. A second fit drops the changes. Both use validation class totals to adjust class probabilities. For estimated probabilities $p_{iy}$, issue the nominal grade minimizing $\sum_y p_{iy}C_{ya}$, breaking ties toward the lower grade. In both fits every nonzero grade on validation and test happens to be 4.

Each nonzero alert takes one assessment slot. Retain the first $k$ alerts at their original grade and score all other trucks as grade 0. A truck counts as reached if its alert is retained. We test two orderings of the same alerts.

* **G** ranks by predicted loss reduction $\sum_y p_{iy}(C_{y0}-C_{ya_i})$. By an exchange of one slot at a time this minimizes predicted total loss for every budget.
* **U** ranks by $p_{i4}$ and maximizes the predicted number of urgent cases reached.

Neither optimality statement requires independence. Both concern the fitted estimates. Neither guarantees the corresponding ordering on observed labels.

## Measured results

Test truth counts are $(4903,26,15,41,60)$. Of those, $(2151,13,10,23,37)$ receive a primary alert. Suppressing all alerts costs 56,100 points and retaining all costs 44,668. We round each capacity up from a fraction of the full fleet.

| Staffing | Slots | G loss | U loss | G urgent | U urgent |
|---|---:|---:|---:|---:|---:|
| 1% | 51 | 55,698 | 55,698 | 1 | 1 |
| 2% | 101 | 54,473 | 54,876 | 3 | 3 |
| 5% | 253 | 54,060 | 54,060 | 6 | 6 |
| 10% | 505 | 51,405 | 51,405 | 12 | 12 |
| 20% | 1,009 | 50,874 | 50,471 | 17 | 17 |

At 5% staffing, the 2,040-point improvement over suppressing every alert is just 17.8% of the uncapped improvement. Of the 54 urgent trucks missed, 23 never raised an alert and 31 had an alert below the cutoff. The lists share 242 of the first 253 trucks. Across all 1,009 integer capacities through 20%, G has lower loss at 397, U at 145 and they tie at 467. At 11 capacities G has lower loss while U reaches more urgent trucks. These highly overlapping prefixes cannot be treated as independent replicates.

The snapshot-only control raises 2,232 alerts, including 33 urgent cases, and costs 47,292 uncapped. At 253 slots G reaches three urgent trucks and costs 56,094. U reaches two and costs 56,201. The 101-slot G score of 56,708 is worse than suppressing every alert. With just 60 urgent test cases we draw no general ranking of methods.

## What would an auditor know?

Hold fixed the actual queue orderings, nominal grades and complete ordinary confusion matrix. Remove the link from each alert to its true class. Each possible reassignment gives one class to each truck across **both** orderings and **every** budget. The resulting bounds concern information loss in reporting. The reassignments need not be plausible histories conditional on the raw telemetry.

At 253 slots G could reach any integer from **0 to 37** urgent trucks. Its possible losses have sharp endpoints **24,858 and 58,630**. Sort the eligible truths by loss reduction from retaining grade 4, then take the best or worst 253. Even under a common assignment the G minus U differences run from $-11$ to $11$ urgent trucks and have sharp loss endpoints $\pm 5{,}610$.

What if the evaluator also retains the loss at every half percentage point through 20% for each queue? There are 80 reports. Three interpretations lead to different conclusions.

* **Ceilings.** If each loss can stay at its measured value or improve, every pair of 5% urgent counts $(g,u)$ satisfying $0\le g,u\le37$ and $|g-u|\le11$ remains feasible. All **742** pairs admit strict improvements at all 80 checkpoints. One common reassignment reaches zero in both queues through 19%, then reaches 1 in G and 2 in U at 20%. These are the simultaneous lower limits.
* **Equality.** Each observed whole-point loss identifies its own urgent count given the nominal matrix. Three-decimal means individually identify only 17 of 40 checkpoints for each ordering. Requiring common labels across both orderings and all checkpoints identifies all 80. The three-decimal displays are hypothetical.
* **A guarantee before seeing the scores.** Even two identical, strictly decreasing loss curves can conceal a difference of **16** urgent trucks at every checkpoint under the same nominal matrix and the same two lists. That difference is sharp. Using the published test matrix of [Dimidov, Jafarnejad and Frank](https://arxiv.org/abs/2606.12486v1) with a grade-4-first rule, the sharp difference at 253 is **32**. These are synthetic alternatives with different scores from those measured above.

The [score appendix](SCANIA_SCORES.md) proves the limits, constructs the alternatives and gives a sharp spacing rule for exact scores.

## What to request in a handoff

Ask first for the **urgent count reached at the intended capacity**, the eligible count by urgency, the score at that capacity and the slot definition. For variable staffing, [the reporting design](SCANIA_DESIGN.md) gives a different answer depending on the guarantee. With the primary nominal counts fixed, seven additional urgent-count reports suffice to guarantee an average ambiguity of at most five trucks over the first 1,009 capacities. Guaranteeing that width **at every capacity** requires 92 reports. Both numbers are minima over integer choices of report ranks under that disclosure rule.

[Data, methods, related work and rerun instructions](SCANIA_SOURCE.md) · [Aggregate profiles](evidence/scania_profiles.json) · [Results](evidence/scania_results.json) · [Independent checks](evidence/scania_stress.json)
