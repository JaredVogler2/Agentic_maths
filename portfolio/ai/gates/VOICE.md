# Bounding a comparison without joining its records

This supplement gives the calculations for the voice transfer in the resource-limit study. Every gate assigns failed tasks zero. We measure leads in credited successes and use the same gate in both arms. The official task rewards stay fixed. For December, A denotes the Gemini Live 1 package and B the GPT Live 1.2 package. Among 900 task pairs, both arms succeed 732 times, A alone 60 times, B alone 63 times and neither 45 times. These are outcomes of the submitted configurations under different conditions. The shared-success subset is selected after observing both outcomes. The companion study on fallback after two failures reuses these 1,800 December task scores and the 1,300 October scores in our complete cells. It asks which failures can be rescued by an additional attempt.

## Which summaries retain a sharp lower bound?

Fix one binary gate. In cell $t$ of size $b_t$ let $s_{At}$ and $s_{Bt}$ count task successes. Let $p_{At}$ be the number of definite passes of the gate, and $q_{Bt}$ the number of possible passes. If unresolved ratings can take either value, the sharp lower bound on A's lead is

$$
L=\sum_t [s_{At}+p_{At}-b_t]_+-\sum_t\min(s_{Bt},q_{Bt}).
$$

The first sum pairs A successes with nonpasses first. The second pairs B successes with passes first. The upper bound follows by reversing arms and negating. These are Fréchet intersection bounds within each cell, a special case of the two-variable bounds in [Puccetti and Wang, equation (3.5)](https://arxiv.org/abs/1512.03232v3). All bounds condition on the specified summaries alone. They neither assume independence nor claim that each permitted linkage could arise from the underlying simulator.

**Shared task successes.** Match the December trial summaries by language, domain, canonical task and trial index. Write $s_{11,t}$ for the number of tasks in cell $t$ on which both arms succeeded. Count credit only on those tasks. In the displayed formula replace both $s_{At}$ and $s_{Bt}$ by $s_{11,t}$, leaving $b_t$ and all gate counts unchanged.

To prove sharpness, fix one arm and a cell. Any $s_{11,t}$ quality rows can be assigned bijectively to the shared successes. The remaining rows can fill the remaining positions regardless of the other task rewards. At the lower endpoint for A, use the fewest available passes by assigning definite nonpasses and unresolved rows first, resolving the latter to fail. For B assign definite passes and unresolved rows first, resolving the latter to pass. These choices are compatible because the two arms have separate quality records. Reversing the choices attains the upper endpoint. For the conjunction, keep Interaction and Generation together on each quality row throughout. The extrema are for each gate separately.

| Gate on 732 shared successes | Explicit passes only | Unresolved ratings allowed |
|:--|--:|--:|
| Interaction | 29 to 315 | 24 to 322 |
| Generation | $-128$ to 186 | $-219$ to 196 |
| Both | $-5$ to 214 | $-15$ to 222 |

Entries give A minus B in credited successes. Allowing unresolved ratings, Interaction gives A at least 249 and B at most 225. Requiring both reduces these numbers to 128 and 143. Of these three gates only Interaction certifies a lead on this subset. The analysis does not establish which particular tasks would retain credit.

**Four-group calculation.** Return to the full cell success counts. Put $x_t=s_{At}+p_{At}-b_t$ and $y_t=q_{Bt}-s_{Bt}$. Then

$$
L=\sum_t\big([x_t]_++[y_t]_+-q_{Bt}\big).
$$

When replacing several cells by one group, all three quantities inside the brackets or linear term sum. For either vector $z=x,y$, the lost contribution of group $H$ is

$$
\sum_{t\in H}[z_t]_+-\left[\sum_{t\in H}z_t\right]_+
=\min\left(\sum_{t\in H}[z_t]_+,\sum_{t\in H}[-z_t]_+\right).
$$

A grouping preserves the full lower bound exactly when no group contains both strict signs of either vector. Partition by sign pair, assigning zeros to either sign. This uses at most four groups. Four can be necessary. Take four cells of four calls, two task successes in each arm per cell, and give the two arms pass counts $(1,1),(1,3),(3,1),(3,3)$ respectively. Every merger loses a positive contribution.

This compression concerns one fixed common gate and one endpoint. It can use the data to choose groups. A grouping need not preserve another gate, the opposite endpoint, the original cell labels for varying rules or any privacy guarantee. For the December conjunction of Interaction and Generation, with unresolved ratings allowed either way, the full lower bound is 16. Two sign groups preserve 16. Simply reporting Chinese airline separately from the other 850 calls gives 5. The three domain totals give $-5$.

## Why optimization commutes with the missing links

In each cell sort burdens in increasing order. For any nonincreasing credit rule, any $s$ successes earn at least the sum of the last $s$ credits and at most the sum of the first $s$. Assign A at the end and B at the beginning to attain the lower endpoint simultaneously for all rules, and swap for the upper endpoint. Tied burdens have identical credit. Let $H(g,w)$ denote the lead for rule $g$ and a feasible completion $w$ of the withheld links and unresolved burdens. A common minimizing completion $w_-$ gives

$$
\max_g\min_w H(g,w)=\max_g H(g,w_-)=\min_w\max_g H(g,w).
$$

Indeed $H(g,w_-)\le H(g,w)$ for each rule and completion. For the last equality take the maximum on both sides and use feasibility of $w_-$. The same ordered assignment works at every permitted variation $\eta$. This property need not hold for partially ordered burdens. Two incomparable burdens can each be preferred by an admissible rule. With one success to assign, neither location is uniformly worse.

This example rules out one assignment minimizing every rule. Optimizing the gate and taking the least favorable linkage can still commute. [Theorem A](QUOTAS.md) proves this for cell quotas and more generally for matroid bases. The [multidimensional analysis](UNLINKED.md) applies it to the December submissions.

For Interaction we resolve unknown flags adversely or favorably as appropriate. For the nested policy, removing nonresponse never reduces the set passing at a threshold of two flags. Setting unknown flags to zero simultaneously expands both pass sets, and setting them to one shrinks both. Order calls by passing the strict rule, passing only the relaxed rule or failing both. For each endpoint the sharp lead is the same affine mixture of the uncapped lead and the two hard-gate leads. The two triples are $(-3,73,-197)$ and $(-3,279,15)$. The mixture weights are $1-\lambda$, $\lambda(1-\theta)$ and $\lambda\theta$.

Holding task counts and the Interaction definition fixed, at least 73 changes of documented binary pass/fail verdicts are required to erase the strict guarantee in December, even after unresolved ratings are assigned adversely. Each change affects the lower bound by at most one. It suffices to turn 73 documented B failures into passes in cells where B has more task successes than possible passes, never exceeding this difference. The replay constructs such a tie. This calculation counts changes of recorded verdicts. One change of the scoring definition can alter many verdicts at once.

## A scalar dynamic program independent of matching

Consider either extremal assignment. Let $L$ be the number of distinct ordered burden ranks. Write $F_t(j)$ for the A minus B cumulative count of successes through rank $j$ in cell $t$, with $F_t(0)=0$. Define

$$
G(i,j)=\sum_t\max_{i\le x\le j}F_t(x),\qquad
S_k=\max_{0=i_0\le\cdots\le i_k=L}\sum_{h=1}^k G(i_{h-1},i_h).
$$

Here $i,j,x$ are integer cutoff indices. The value at zero variation is $d=\max_j\sum_t F_t(j)$, since a common nonincreasing credit is a mixture of common thresholds. For $k\ge1$ the value at $\eta=1/k$ is $S_k/k$.

To see this, round every credit $g$ to $\lfloor kg+U\rfloor/k$ with the same random $U$ uniform on $[0,1)$. This preserves monotonicity and the allowed variation of one grid step. Expected credit is unchanged, so a grid optimum exists. Each cell's grid rule averages $k$ threshold rules. Order the layers from highest required credit to lowest. At a given rank the number of accepting layers in any two cells differs by at most one. Equivalently, the largest cutoff in any layer is at most the smallest cutoff in the next layer. A violation admits a rank accepted through the higher credit level in one cell while the other cell rejects even at the next lower level. Conversely a layer-count difference of at least two yields such a violation. Thus the layers admit separating boundaries $i_h$ and each cell can maximize its cutoff separately within each band. This gives $S_k$ by adding the signed counts. Between observed ranks, use step functions with common breakpoints.

For intermediate $\eta>0$ put $j=\lfloor1/\eta\rfloor$ and $\delta=1-j\eta$. The exact value is

$$
D(\eta)=(\eta-\delta)S_j+\delta S_{j+1}.
$$

Write each credit as the integral of its threshold indicators at levels $y\in(0,1]$. Collect levels $y,y+\eta,\ldots$ for $0<y\le\eta$. Their count is $j+1$ on a set of length $\delta$ and $j$ on its complement. The same layer separation follows from the variation bound, giving the displayed upper bound by integration. Mixing the grid optima with probabilities $j(\eta-\delta)$ and $(j+1)\delta$ attains it. The probabilities sum to one and their weighted variation is $\eta$.

For $k\ge L$, $S_{k+1}=S_k+d$. Indeed $k+1$ bands must contain a zero-width band, removable at loss at most $d$. Conversely split a band at a maximizer of the common lead $d$. In each cell at least one half retains its original maximum, and the other is at least its value at the split. This adds at least $d$. Taking $S_0=0$, the multiplicity of $\min(1,k\eta)$ is $2S_k-S_{k-1}-S_{k+1}$ for $1\le k\le L$. The coefficients are nonnegative. Mixing rules makes $D$ concave as a function of the permitted variation, extended constantly beyond one. Hence $kD(1/k)$ is concave for positive $k$ by the perspective operation, with limit zero at zero. Equivalently, mix $k_1,k_2$ in proportions $w,1-w$ and apply concavity of $D$ with weights proportional to $wk_1,(1-w)k_2$. The second differences telescope to $S_j/j$ at every reciprocal variation after adding $d$. The recurrence for the best partition of $[0,j]$ takes the maximum over the preceding boundary. With running interval maxima the full computation uses $O(TL^2+L^3)$ arithmetic operations for $T$ cells and $O(TL+L^2)$ memory.

The replay independently calculates the entire curve by minimum-cost flow. In each cell a chain goes from higher to lower ranks at zero cost. At each rank cells can switch via a shared node at cost one. Each A success supplies one unit and each B success can absorb one. The shortest path cost is zero within a cell and one between cells whenever the destination rank is no higher than the source. Integer flows therefore reproduce the matching problem in the paper. This calculation uses the actual extremal order assignments. The dynamic program uses the cumulative intersection formulas.

## Reproduction and checks

Run from the study directory with Python 3.10 or later, without optimization.

    python -B scripts/voice.py
    python -B scripts/rebuild_voice.py

The first command works offline with the standard library. It verifies the [data](evidence/voice.json) and [source ledger](evidence/voice_sources.json) hashes, compares 16 whole curves with integer flow, verifies 81 attempted three-group compressions of the tight example and exhausts 6,561 two-cell, two-call, two-rank marginal panels at five variation levels. The linked controls enumerate distinct signed outcomes and feasible grid rules. At variation $2/3$ a grid of thirds suffices by the mixture calculation above. Output must equal the [recorded results](evidence/voice_results.txt) before the final success message.

For shared successes the [paired counts](evidence/voice_pairs.json) list each cell's task counts in the order both, A only, B only, neither. The [independent check](scripts/voice_check.py) processes one quality row at a time. For each possible number of rows assigned to shared successes it stores a set of attainable credited counts. Skipping a row leaves the state unchanged. Assigning it increases the row count by one and adds each allowed pass indicator in turn. This recovers all attainable counts, including intermediate integers, in 216 cases covering 18 cells, both arms, three gates and two treatments of unresolved ratings. Direct subset enumeration checks this procedure on all 729 ordered triples of joint quality states for all four target sizes and six gate and rating settings, giving 17,496 cases.

The second command is optional. It checks 25 pinned public files, with under 4 MB of source content. To use a local archive append `--archive-dir PATH` and use the ledger's short filenames. It verifies the common frame, canonical task sets, rating versions, quality counts, official scores, all 72 cell summaries and the December task pairs. No audio, simulations, adjudication transcripts or model calls are required. The extraction compares regenerated aggregates to the released files in memory.

Each arm maps a language/domain pair to six entries.

1. The task-success count.
2. The scored-call count. A task error has no quality row.
3. A nine-entry table in row-major order, Interaction by Generation. For each axis the order is pass, fail, unscored.
4. Triples giving reported utterance count, call count and how many of these calls lack Generation scores.
5. Two histograms on zero through five adverse flags, assigning unknown flags first zero, then one.
6. One row per component in the order nonresponse, interruption, selectivity, monologue and tool misuse. Each gives the flagged and unknown counts for that component, followed by the definite and potential passes after omitting it.

For count sensitivity, `literal` keeps the published field, `zero` hides all zeros and `missing` hides all counts with unscored Generation. Hidden counts can take any ordered value from zero through an overflow class above the reported maximum. A zero is an observation about the field, often associated with a coverage gap. It does not establish silence or speed.

See the [source notes](SOURCES.md) for the distinct model packages, historical discrepancies and terms.
