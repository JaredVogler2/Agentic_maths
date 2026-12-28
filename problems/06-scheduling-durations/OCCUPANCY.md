# Can a change of units explain the reported utilization?

[Research log](README.md) · [Sources](SOURCES.md) · [Exact results](results/occupancy.csv) · [Schedules](results/occupancy_witnesses.csv) · [Replay](REPRODUCE.md)

**28 December 2026 UTC · Conditional benchmark audit.** Under the staffing and utilization model below, exactly **four of 30** successful rows in the CA-RCPSP benchmark admit their printed makespan and resource utilization together when each row may use its own conversion between duration units and minutes. **At most one** can fit any one common conversion. This conclusion concerns just those two fields. The original solver implementation, processed inputs and utilization formula are unknown.

## Why the interpretation matters

The supplied validator checks whether the union of all resource skills covers the union of task requirements. That passes in all 12 files. The resource library also offers a helper that, given a skill list, searches for a **single** available resource having all of them. Even ignoring availability, 531 of 2,819 tasks lack such a resource. Every instance has at least one. For example, T006 in tiny manufacturing needs machining and CNC operation, which are split across machines and workers. The helper expects a field called `skills`, while the scenario uses `required_skills`. Whether any run mapped those fields or used that helper remains unverified.

The library can also report individual busy fractions over a requested time interval or a snapshot of occupied capacity. Both are worth checking. We assume the following precise definition for the main result.

- Every listed task must run once, with all its listed skills covered simultaneously throughout processing. One resource can supply more than one skill. Team size cannot exceed the number of requested skills. Each listed resource handles at most one task at a time.
- Each duration dᵢ is multiplied by the same unknown positive conversion c within a row. Time T runs from first start to last finish. Dependencies are finish-to-start. Shifts and lunch restrict work. The calculation omits optional disruptions, unlisted activities and special machine rules.
- Utilization U is total busy resource-minutes divided by R T, with R the full resource count, machines included. Time off and idle gaps are in the denominator. For display rounding, allow ±0.0005 in utilization and ±0.005 hours in makespan, including ties. The scripts assume trailing zeroes were suppressed.
- The four schedules below use uninterrupted tasks. The exclusion arguments still hold with preemption and reassignments if each task consumes its full processing time, never runs in parallel with itself and obeys the same instantaneous staffing limits.

## A bound independent of the unit

Let kᵢ be the number of required skills. Let mᵢ be one if a single resource can cover them all and two otherwise. Each task has only one or two requirements and all individual skills are available. Define

    W_min = ∑ mᵢ dᵢ,      W_max = ∑ kᵢ dᵢ.

Then c W_min ≤ R T U ≤ c W_max. To bound T from below, choose any nonempty subset A of requested skills. Let J(A) contain every task needing at least one skill in A and let N(A) contain every resource holding any of those skills. During execution, each task in J(A) ties up at least one member of N(A). Therefore

    T ≥ c ∑_{i ∈ J(A)} dᵢ / |N(A)|.

Also T ≥ c times the length of any precedence path in raw units. Let B be the maximum of these bounds without c. The [program](scripts/occupancy.py) enumerates all skill subsets and computes the longest path on the directed acyclic graph. Combining upper and lower bounds cancels the conversion.

    U ≤ W_max / (R B).

A ceiling below the lower rounding endpoint excludes the row regardless of the time unit. The selected bottleneck and all comparisons are rational. The earlier [resource prices](results/team_bounds.csv) give another way to certify these twelve bounds once the longest single task is included. The two families of bounds need not agree on other datasets.

| Instance | Bottleneck | Utilization ceiling | Reported Max-Plus | Excluded / successful |
|---|---|---:|---:|---:|
| Tiny manufacturing | T006 | 0.647908 | 0.782 | 1 / 3 |
| Tiny assembly | CNC and quality control | 0.349582 | 0.777 | 3 / 3 |
| Tiny quality | Machining | 0.457105 | 0.766 | 3 / 3 |
| Small 25 | CNC | 0.332669 | 0.687 | 3 / 3 |
| Small 35 | CNC | 0.407760 | 0.685 | 3 / 3 |
| Small 40 | CNC and maintenance | 0.674305 | 0.675 | 1 / 3 |
| Medium 120 | CNC | 0.448699 | 0.703 | 3 / 3 |
| Medium 150 | CNC | 0.165985 | 0.698 | 3 / 3 |
| Medium 180 | Mill operation | 0.245898 | 0.705 | 3 / 3 |
| Large 500 | Assembly | 0.578517 | 0.731 | 1 / 1 |
| Large 750 | Assembly | 0.444981 | 0.737 | 1 / 1 |
| Large 1,000 | CNC | 0.726526 | 0.750 | 1 / 1 |

The closest exclusion occurs on the 40-task instance. W002 and W005 alone cover CNC operation or maintenance. They must handle 43.90 raw units between them. Even using 148.01 resource-units of work across all ten resources gives U ≤ 14801/21950, about 0.000195 below the lower endpoint 0.6745. This particular exclusion is sensitive to display conventions and duration variation.

## Exact positive controls

Write U₋, U₊, T₋, T₊ for the rounding endpoints, with T in minutes. Every feasible conversion satisfies

    R U₋ T₋ / W_max ≤ c ≤ min(T₊ / B, R U₊ T₊ / W_min).

The four surviving intervals are pairwise disjoint. The bounds below are rounded outward. Column four gives one feasible c to four decimal places.

| Instance | Solver | Necessary interval in minutes per unit | Witness |
|---|---|---|---:|
| Tiny manufacturing | OR-Tools | [20.3737, 20.4851] | 20.4294 |
| Tiny manufacturing | Gurobi | [16.8331, 16.9372] | 16.8851 |
| Small 40 | OR-Tools | [9.7724, 11.1117] | 9.7927 |
| Small 40 | Gurobi | [8.7771, 9.4442] | 8.7969 |

Each [witness](results/occupancy_witnesses.csv) uses one distinct resource per skill, with every member indispensable. A randomized priority search found short schedules. Rearranging assembly work onto W003 and W004 and assigning flexible tasks to W001 made the 40-task teams indispensable. Set c = R U T / W_max using the printed values. Multiply each listed start by c except for the task marked END, which starts exactly its processing time before T. The exact c values appear in the [result table](results/occupancy.csv).

The checker reads the witnesses separately from the schedules' construction. It tests membership, duration, dependencies, simultaneous skills, resource conflicts, work hours, elapsed times and utilization. Start Monday 6 January 2025 at 08:00 for tiny manufacturing or 17:00 for small 40. The first ends before lunch, the second during the evening shift before midnight. Different algorithms can have different schedules. These are mathematical witnesses for two aggregate fields only. They do not reproduce a solver run or its calendar-compliance field.

## How much task-specific variation would change the exclusions?

Allow actual durations c dᵢ fᵢ with 1 ≤ fᵢ ≤ κ. Fix the previously selected bottleneck, writing its coefficients as aᵢ. On the chosen skill set aᵢ is 1/|N(A)| for tasks in J(A) and zero elsewhere. On the chosen path aᵢ is 1 for each member and zero elsewhere. Even when some other bottleneck becomes stronger, the chosen one remains a valid constraint. Necessary for compatibility is

    ∑ bᵢ fᵢ ≥ 0,       bᵢ = dᵢ (kᵢ − R U₋ aᵢ).

To maximize the left side set fᵢ = κ on positive terms and 1 on negative terms. Since every row has positive terms, the ratio of the absolute sum of negative terms to the sum of positive terms is a lower bound on κ. The table reports the greater of this ratio and 1. Reaching that value may still be insufficient.

**24 of 30 remain excluded for κ = 1.25.** This range includes dividing each duration by any efficiency between 0.80 and 1.00, the generator's range. Actual processing speeds could follow other formulas. The two relaxed exclusions are the Max-Plus rows for 40 and 1,000 tasks. For the 150-task factory the Max-Plus value requires a ratio of at least 7.46 under these assumptions.

## Independent checks and limits

The [second implementation](scripts/check_occupancy.py) starts from the earlier integer resource weights. It enumerates unordered singles and pairs, takes the least cost of a covering team and compares the weighted workload with the longest individual duration. Integer arithmetic at a common denominator reproduces [both exclusion counts](results/check_occupancy.txt). A separate event sweep integrates the number of occupied resources over time in each surviving schedule. Both implementations rejected trials with an omitted task, a missing skill and a resource overlap on the tiny manufacturing example.

**Sensitivity to trailing zeroes.** The second checker also allows half a unit in the last decimal place physically present in each CSV field. For instance it widens the tolerance on 0.56 to ±0.005. The tiny OR-Tools conversion interval then lies within [20.2099, 20.6496]. All four necessary intervals remain pairwise disjoint. The fixed-scale and 1.25-stretch exclusion counts remain 26 and 24. The four exact witnesses remain admissible because they attain the printed values themselves.

For the library's alternative snapshot definition with unit capacities and integer loads, the occupied fraction must be j/R for an integer j. Only the 1,000-task value 0.750 lies on this grid within rounding tolerance. This is a numerical screen, with no assertion about the existence of a matching snapshot.

The total busy time could include setup, disruptions or additional machinery outside the listed requirements. Averages might use only selected resources, working time, capacity weights or several stochastic runs. Any of these conventions can change the test. One must obtain the actual task-to-resource traces, duration calculation and aggregation code before judging the benchmark or comparing solvers. This is an audit of the released tables under explicit interpretations. No priority is claimed for the underlying workload inequalities.
