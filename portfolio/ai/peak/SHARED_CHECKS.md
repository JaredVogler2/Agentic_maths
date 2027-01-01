# Independent checks of the shared-page bounds

These are constructed mathematical cases. The [trace comparison](COHORTS.md) addresses a different question. The proofs supply the universal bounds. Finite implementations can expose arithmetic errors, failed constructions or an incorrect certificate on a tested batch.

## A 32-job counterexample to relying on two deadlines

Use 16-token pages, one private page initially, one possible one-tick overrun and capacity 84 pages. All prompts end in 15 unshared tokens after their complete pages. Read the following complete prefixes along a single path.

| Jobs | Complete pages | Prompt tokens | Nominal output tokens |
|---:|---:|---:|---:|
| 5 | 52 | 847 | 1 |
| 3 | 30 | 495 | 17 |
| 3 | 12 | 207 | 33 |
| 5 | 0 | 15 | 49 |
| 16 | 0 | 15 | 50 |

The first 12 pages have 11 users. No static page has more. At tick 1 the charge is $52+32=84$. At tick 2 the nominal charge is $30+2(27)=84$. At tick 18 it is $12+3(24)=84$, and at tick 34 it is $4(21)=84$. At tick 50 the last 16 jobs require 80. Each upper length fits individually. Prepending 30 complete pages to every job raises capacity to 114 and the shortest prompt to 495 tokens, with the same omission count and fanout raised to 32.

With each count of omissions from 0 through 12, the smallest possible worst excess over capacity is respectively
$$
 24,22,20,18,16,14,12,10,8,6,4,1,0.
$$
An explicit safe choice drops the first three groups and one job from the last group. The count 12 is the exact worst case with unrestricted sharing. [Theorem 9](SHARED.md) limits the two-deadline worst case to eight.

| Simultaneous extension budget | 1 | 2 | 3 | 4 | 8 | 16 |
|:---|---:|---:|---:|---:|---:|---:|
| Worst with two deadlines and unrestricted fanout | 8 | 9 | 9 | 10 | 12 | 16 |
| Worst with any deadlines and unrestricted fanout | 12 | 13 | 14 | 14 | 16 | 16 |

Each column assumes feasibility of every subset up to that column's budget at its upper lengths. Increasing the budget changes both the set of admissible instances and the protection requirement. For example at budget 25 a batch of 32 can always keep at least 25 jobs, and the unrestricted worst loss is seven.

## How to rerun

From the study folder use Python 3.10 or newer, with assertions enabled. No downloads or extra packages are required.

~~~sh
python -B scripts/shared_cycle.py
python -B scripts/shared_floor.py
python -B scripts/shared_sparse.py
python -B scripts/shared_group_budget.py
python -B scripts/shared_remainder.py
python -B scripts/shared_retention.py
python -B scripts/shared_regimes.py
~~~

Each script recomputes its JSON and compares it with the stored record.

### Page cycles and simultaneous budgets

[Code](scripts/shared_cycle.py) · [Record](evidence/sharing/cycle.json) · [One overrun](UNRESTRICTED.md) · [Several overruns](BUDGET.md)

The forward and inverse recurrences agree across 22,554 parameter combinations. For the inverse calculation, the least population to lose $k\le\Gamma$ jobs is $\max\{k+\Gamma,(q+1)(k-1)+1\}$. For larger $k$, try $1\le e<k$. Take the least over $e$ of the maximum of $k+\Gamma$, $e$ plus the least tail population to lose $k-e$, and $(q+1)(k-1+(e-\Gamma)^+)+1$. This is the threshold form of (B1). An index $e\ge k$ cannot improve the value at $e=k-1$. The clipping by $m-\Gamma$ is respected because $m\ge k+\Gamma$ implies $m-e\ge k-e+\Gamma$.

For 2,506 pairs $(m,q)$ the program brackets the infinite series after 65 rational terms, bounding the remaining sum by twice the last term. Small launches use a separate direct oracle. It enumerates ticks, maximal allowed extension sets and subsets of retained jobs, prices distinct static labels by set union, and chooses the minimum feasible capacity under nominal and joint tests. A smaller extension set is covered by an enumerated superset. The oracle includes 3,668 multisets, 1,250 seeded random cases and 324 small chain examples. Its general inputs include crossing static user sets allowed by the upper bound. A further 229 launches force the exchange step, 170 with a budget above one. A chain sweep exercises recursion into an already protected tail.

On the displayed 32-job example, 9,792 vectors of five retained counts represent all $2^{32}$ labeled subsets, with multiplicities checked by binomial coefficients. For each vector the verifier independently prices every permitted number of extensions at each release. The JSON stores each group as count, number of complete pages and nominal deadline. It includes the 30-page common addition and other budgets. In the smaller symmetric sweep, 47,576 count vectors represent 16,777,216 subsets across 608 constructions.

### Floors and bounded fanout

[Floor code](scripts/shared_floor.py) · [Record](evidence/sharing/floors.json) · [Finite floor results](FLOOR.md)

The verifier uses weighted prefix paths. Each common path segment counts exactly once if it has any live users. It confirms a safe set and rules out all choices of one fewer omission by enumerating counts of identical jobs, independently checking the number of labeled subsets represented. The sweeps include 360 paired constructions, 64 balanced partitions and 96 examples for the single-row lower bound. A 57-job example at fanout eight uses 24,443 vectors to rule out every one of 264,385,836 seven-omission choices. Separate cases exercise the four-job counterexample and the short-group boundary.

[Sparse code](scripts/shared_sparse.py) · [Record](evidence/sharing/sparse.json) · [Two-pass argument](SHARED_EXT.md)

The planner uses exact integer or rational arithmetic. A separate check examines active users of each static path segment after applying the proposed omissions. The 684 inputs include 84 aligned 768-job schedules with repeated pressure increases. The verifier checks 4,150 mixed rows and 2,413 full plans. There are 120 uses of the second cutoff repair and 80 ties at that cutoff. Both final rules win on some inputs. An additional 1,000 small cases test the original two-deadline result with unrelated private charges.

[Grouped budget code](scripts/shared_group_budget.py) · [Record](evidence/sharing/group_budget.json) · [Threshold and asymptotics](GROUP_BUDGET.md)

For 1,296 two-deadline threshold examples the verifier tests 145,872 nonempty subsets of early jobs against the corresponding late omission count and 585,144 maximal extension choices. In 726 cases all members of a final short group with positive weight were removed. Another 1,400 inputs challenge the upper threshold with general private charges. The 288 constructions with a prompt floor use a separate count optimization for the maximum late static saving.

[Remainder code](scripts/shared_remainder.py) · [Record](evidence/sharing/remainder.json) · [Refined asymptotic bound](REMAINDER.md)

The numerical checks include 972 comparisons against the least nonincreasing sequence that could defeat the tested split inequalities, rounding its required entries down. Another 432 generated pressure profiles exercise both branches of the exceptional-row argument and use compressed counts for the standing final jobs. The listed number of represented jobs is an arithmetic total over synthetic cohorts, with no production requests involved.

### Guaranteeing a target number of survivors

[Calculator](scripts/shared_retention.py) · [Record](evidence/sharing/retention.json) · [Inverse formula](RETENTION.md)

The short inverse recursion and binary search agree with the direct finite recurrence for 21,816 forward loss counts and 10,908 inverse thresholds. The checks also cover 8,076 rational bounds and 900 proportional-budget breakpoints. The following commands return 162 and 12 respectively. The first asks for the smallest nominal and jointly feasible population guaranteed to retain 100 jobs under budget four. The second asks for the worst loss out of 32 under budget one.

~~~sh
python -B scripts/shared_retention.py --retain 100 --budget 4
python -B scripts/shared_retention.py --population 32
~~~

### Across all fanouts and floors

[Code](scripts/shared_regimes.py) · [Record](evidence/sharing/regimes.json) · [Joint scaling](REGIMES.md)

The group-wise count optimizer checks 336 mixed and 346 early-group witnesses, including 9,037 omission profiles. Separately, 30,000 integer comparisons test the combined witness scale across parameter regimes, including budgets one below the batch size and floors above the population. The arithmetic checks are distinct from direct evaluations of the constructed schedules.
