# What changes when a seed changes the request?

## A mobile test outside the original benchmark family

The primary comparison **did not reproduce the decision reversal**. On 116 AndroidWorld templates the matched rate of recovery after two failures was $2/13$, compared with $70/387$ under independent seed draws. Both recommend stopping when a backup costs one quarter of a success.

One of the 12 prespecified choices of roles did reverse, under all four completions of missing scores. The apparent benefit is sensitive to what counts as the same request. In a subsequent analysis, even the most favorable uniform matching of attempts that preserved the goal text through stopping gave a recovery rate below one quarter in **every** case. Allowing assignments that changed goal text on just one half of an expected request out of 348 could bring the most favorable case to break-even. This is a property of the finite archive and the specified replay choices.

## Protocol and source

We used Christian Kasim Loan's [Mobile Harness Leaderboard](https://huggingface.co/datasets/CKL/mobile-harness-leaderboard-results/tree/f8496aacba68954c86bceaf02efe22dac34a933c), released on December 28, 2026. The [project protocol](MOBILE_PLAN.md) was posted on January 1, 2027, [at revision d117b07](https://github.com/JaredVogler2/Agentic_maths/blob/d117b07fc213b7cbedd1f3c26043a79a2fc59c92/portfolio/ai/fallback/MOBILE_PLAN.md) before we retrieved either run-level CSV. We had seen the [data card](https://huggingface.co/datasets/CKL/mobile-harness-leaderboard-results/blob/f8496aacba68954c86bceaf02efe22dac34a933c/README.md), including solved totals, versions, protocols and caveats. Those totals determined the primary roles. The document was a public project plan without independent registration. No planned comparison was changed or dropped.

These are **four harnesses around one model**. Each used DeepSeek-V4.1-Flash-1017 with thinking off according to the data card. The provider dates this model to [October 17, 2026](https://api-docs.deepseek.com/updates#deepseek-v41-flash-1017-update) and lists a [December 14 update](https://api-docs.deepseek.com/updates#deepseek-v41-flash-1214-update). The panel uses the October build. Archive dates do not establish run dates.

| Code | Harness | AndroidWorld solved / scored | MobileWorld solved / scored |
|:--|:--|--:|--:|
| D | Mobilerun, vision | 228 / 348 | 34 / 78 |
| M | M3A | 217 / 348 | 31 / 80 |
| G | Ghost 2.0 | 213 / 348 | 51 / 80 |
| U | mobile-use | 191 / 346 | 38 / 80 |

The primary order **DMG** uses D and M first and pays for G only if both fail. D and M had the two highest AndroidWorld solved totals among the three complete harnesses. The order within the pair does not change eligibility or recovery. Here U denotes a harness. In the paper class U refers to a family of matching laws. All versions, scores and scoring denominators agreed with the card's panel descriptions. The [source ledger](SOURCES.md) provides checksums, build information and the license of the modified extract.

AndroidWorld has 116 templates and three seeds, 186, 483 and 567. MobileWorld has 80 tasks at seed 186. We found exactly one row per harness on all 428 task and seed keys. Each key had the same goal string across its four rows. Across seeds, 74 AndroidWorld templates had three distinct goal strings, five had two and 37 had one. We kept only numerical counts of equality, including the multiplicity of each seed's string for the exploratory analysis. No prompt or trajectory is included.

### Estimands

Give templates equal weight. Let $D_0$ denote joint failure of the first two arms and $W_0$ that event followed by a successful backup. Report $e=P(D_0)$, $w=P(W_0)$, $q=w/e$ when defined and $v_\lambda=w-\lambda e$ per original request. Positive incremental value favors adding the backup, negative value favors stopping. The prices $1/4$ and $1/2$ represent fractions of the value of a successful resolution. They are hypothetical, independent of token bills.

The **matched** design samples one uniform seed for all arms. The **product** design samples a uniform seed independently for each arm on the same template. In **class P**, all three pairwise seed tables equal the product tables and a single joint seed law applies to every template. Product is in P. Matching identical labels is outside P. These are evaluator choices. Neither design models a logged sequence of live attempts.

## Planned results

### The primary roles

| AndroidWorld | $e$ | $w$ | $q$ | $v_{1/4}$ | $v_{1/2}$ |
|:--|--:|--:|--:|--:|--:|
| Matched | $91/348$ | $14/348$ | $2/13$ | $-35/1392$ | $-21/232$ |
| Product | $774/3132$ | $140/3132$ | $70/387$ | $-107/6264$ | $-247/3132$ |
| P minimum | $43/174$ | $11/261$ | $22/129$ | $-41/2088$ | $-85/1044$ |
| P maximum | $43/174$ | $4/87$ | $8/43$ | $-11/696$ | $-9/116$ |

Independent sampling raises the conditional recovery rate by $136/5031$, about 2.70 percentage points. Eligibility falls by $5/348$ while unconditional rescue rises by $7/1566$. The net change per request is $101/12528$ at a quarter and $73/6264$ at a half. Neither gain reaches break-even. The 3,132 product cells are $116\cdot3^3$ reuses of the same scores. This gives no additional observed trials.

### All rotations and missing outcomes

There are four triples and three backup choices per triple. Three orders use no missing results, while nine involve both missing U outcomes. Completing each relevant pair in all four ways gives $3+9\cdot4=39$ cases. The [planned results table](evidence/mobile_plan.csv) includes every design, rate, probability and net value. The cases reuse the same observations. These exact panel calculations carry no sampling-based claim about new requests.

* Every matched rate is strictly below the corresponding common P minimum. At half price, all designs in all 39 cases favor stopping.
* At a quarter, all matched results favor stopping. **MUG** is the sole order for which product favors buying. All P laws then favor buying, under every completion.
* For **GUD**, product favors stopping, but P includes rates on both sides of one quarter for completions `00`, `10` and `11`. Under `01` the entire interval is below one quarter.

The missing U scores are on template 102 in the extract's one-based sorted order, at seeds 483 and 567. Bits in the tables fill those positions in order. One denotes a success. For MUG the table displays expected net totals over 348 requests, retaining the fractions that would otherwise round away.

| Fill | Matched $q$ | Product $q$ | P range | Matched total | Product total | Worst P total |
|:--|--:|--:|:--|--:|--:|--:|
| 00 | $24/103$ | $76/296$ | $[75,77]/296$ | $-7/4$ | $2/3$ | $1/3$ |
| 01 | $23/102$ | $75/293$ | $[74,76]/293$ | $-5/2$ | $7/12$ | $1/4$ |
| 10 | $24/102$ | $75/293$ | $[74,76]/293$ | $-3/2$ | $7/12$ | $1/4$ |
| 11 | $23/101$ | $74/290$ | $[73,75]/290$ | $-9/4$ | $1/2$ | $1/6$ |

The smallest positive guarantee is just $1/2088$ per request. It depends on a stated matching convention and on full credit for simulated rescues.

### MobileWorld with the original primary roles

The second panel provides no empirical distribution of repeated seeds. Use only identical tasks in the DMG order. D has two unscored outcomes. Filling $j$ of these as successes yields exactly $38-j$ joint failures and 14 rescues among 80 tasks. Therefore $e=(38-j)/80$ and $w=14/80$. The sharp rate endpoints are $7/19$ and $7/18$. All three possible rates favor buying at $1/4$ and stopping at $1/2$. The net per original request ranges from $9/160$ to $1/16$ at a quarter and from $-1/16$ to $-1/20$ at a half. On the 78 fully scored keys $e=36/78$ and $w=14/78$, with net $5/78$ and $-2/39$ respectively. These are the 80 tasks in this archive. [Kong and coauthors](https://arxiv.org/abs/2512.19432v3) describe 201 in the underlying benchmark. This contrast cannot isolate a treatment effect or a change in model quality.

## Exploratory analysis of request identity

The seed can change what is being measured. [Rawles and coauthors](https://arxiv.org/abs/2405.14573v5), Sections 3.3 and 5, describe how seeds determine task parameters and how performance varies with those parameters. The archive contains one scored result at most per harness on a given task and seed. It does not separate decoding randomness from task variation.

Consider just the 74 AndroidWorld templates with a different goal string at every seed. Their DMG matched rate is $12/58=6/29$ and the product rate is $122/480=61/240$. They give opposite decisions at a quarter. In the 37 templates with one visible goal the rates are $2/29$ and $8/129$. The five mixed templates give $0/4$ and $2/36$. This split was examined after seeing the scores.

A second diagnostic keeps the original primary pair aligned while drawing only G's seed independently. The overall DMG rate rises from $14/91$ to $18/91$. Making the initial draws independent too brings it down to $70/387$. The denominator changes in this last step. In MUG completion `00` the corresponding sequence is $24/103$, $83/309$, $76/296$. The reversal already occurs at the middle step.

### The strongest favorable matching with the same goal

Allow a different joint seed law for each template, retaining only uniform single-arm seed margins. Require every reached attempt to carry exactly the first attempt's goal string. This permits arbitrary dependence within that restriction. It includes matching the same seed and permits additional choices when goal strings repeat. A shared P law can violate this requirement, so the two uncertainty sets serve different purposes.

By [Theorem 4](MISMATCH.md), in a block of equal goal strings with $n$ labels, $f_1,f_2$ initial failures and $s_3$ backup successes, we can attain simultaneously

$$
R_0=\min(f_1,f_2,s_3),\qquad
N_0=(f_1+f_2-n-s_3)_+ .
$$

These are the most rescues and the fewest unrescued joint failures. Sum over all blocks before forming the rate or net total. The bounds are exact even if unused labels may come from other blocks. We can fill unused positions within class without changing the reached prefixes. With a mismatch budget the same theorem gives the sharp frontier, using only these counts and their counterparts after pooling blocks within a template.

**Every one of the 39 cases favors stopping at a quarter under every such same-goal law.** The highest upper rate is $25/102$ in MUG completion `10`. In particular, none of the favorable MUG results under P can be obtained if reached requests must keep the same goal text. Equal text can still hide differences in state. Conversely, unequal strings may sometimes be operationally equivalent.

| Roles | Fill | Same-goal $q$ range | Best net total | Reached cutoff | Full cutoff |
|:--|:--|:--|--:|--:|--:|
| DMG | none | $[13/92,4/23]$ | $-7$ | $7$ | $14$ |
| MUG | 00 | $[3/13,25/103]$ | $-3/4$ | $3/4$ | $3/2$ |
| MUG | 01 | $[23/103,4/17]$ | $-3/2$ | $3/2$ | $3$ |
| MUG | 10 | $[24/103,25/102]$ | $-1/2$ | $1/2$ | $1$ |
| MUG | 11 | $[23/102,24/101]$ | $-5/4$ | $5/4$ | $5/2$ |

Net totals are at a quarter over 348 requests. A cutoff is the least **expected count** of mismatched requests at which some matching breaks even. It may be fractional because schedules may be randomized. The reached audit counts a mismatch only if the goal changes before stopping. The full audit also checks the uncalled positions of the preassigned tuple. For DMG, permitting $k$ reached mismatches raises the best total from $-7$ by

$$
\min(k,9)+\tfrac14\min\big((k-9)_+,4\big).
$$

The full audit raises it by $\tfrac12\min(k,18)+\tfrac18\min((k-18)_+,8)$. These are worst-case sensitivities to the evaluation design. The sharpness constructions require score information. A live service could lack that information.

![A. Recovery intervals under the same-goal restriction and under shared P. Circles mark identical labels and squares mark product sampling. The dashed vertical line is the quarter price. B. Best DMG net total when mismatch is charged on reached attempts or the full tuple. Dots mark the first break-even budgets.](figures/mobile.pdf)

### How many rescues combine different goals?

Under product, the expected number of full-tuple mismatches is $622/3$ out of 348. For 74 templates the probability of equal text across all three draws is $1/9$, for five it is $1/3$ and for 37 it is one. Under common P the sharp counts are 158 to 232. The two-string templates have fixed equality probability $1/3$ by pairwise independence. For binary labels the number of unequal pairs is either zero or two. In three-string templates the total mass on the three diagonal cells can range from zero to $1/3$. The Latin rules $i+j+k=1$ and $i+j+k=0$ modulo three realize the extremes.

For DMG, product crosses strings on $608/9$ requests **through stopping**, with P ranging from 55 to 74. Restricting attention to actual backup opportunities, the product table has 774 eligible cells out of 3,132. In 331 cells all three draws use the same goal, with 29 rescues. The other 443 cells account for 111 of the 140 rescues. Discarding mixed cells would change the sampling weights and need not preserve uniform label margins.

In MUG, for **every** completion and common P law, mixed strings account for at least $45/74$ of rescues. The rate among equal-string eligible cells is at most $29/159$ and among mixed-string eligible cells at least $59/181$. Conditional rates in these subsets answer a different question from the matching bounds.

Keep all costs and discount the value of a mixed-string rescue by fraction $\delta$. For eligibility $e$, rescue probability $w$ and mixed rescue probability $x>0$, the quarter-price break-even discount is $(w-e/4)/x$. The following endpoints are sharp separately for each completion.

| MUG fill | P minimum discount | Product discount | P maximum discount |
|:--|--:|--:|--:|
| 00 | $1/60$ | $6/187$ | $3/64$ |
| 01 | $1/80$ | $21/740$ | $11/252$ |
| 10 | $3/236$ | $21/736$ | $11/252$ |
| 11 | $1/118$ | $9/364$ | $5/124$ |

Thus crediting these rescues at **95%** of full value removes every favorable common P decision in MUG. The largest admissible discount is $3/64$, less than five percent. This is a sensitivity check. The logs provide no empirical conversion between goals.

### Other checks on the apparent reversal

* Excluding all three AndroidWorld templates with a recorded setup rerun leaves 113 templates. It also removes the two missing scores. The MUG matched and product rates are $23/100$ and $73/287$. The P range is $[72,74]/287$. Both primary DMG rates and the P maximum stay below a quarter.
* Delete one template at a time. MUG still stops under matching and buys under product for **all four** completions in 106 of 116 deletions. Requiring every P law to buy reduces this to 92. For the 20 single app-group deletions the corresponding counts are 11 and nine. The primary DMG P maximum stays below a quarter in every one of the 136 deletions. These are sensitivity calculations with equal weight on the remaining templates.
* The [label analysis](RELABEL.md) gives an exact six-template explanation of the common P intervals. Simultaneously renaming the three seed labels in all systems on just one template can remove the strict MUG guarantee. These renamings keep matched results and independent products unchanged. They alter the meaning of using one shared P law. Physical seed labels can have real cross-template meaning, so this is a stress test of that convention.

## Limits and retests

The [data card](https://huggingface.co/datasets/CKL/mobile-harness-leaderboard-results/blob/f8496aacba68954c86bceaf02efe22dac34a933c/README.md) reports that Ghost was developed by the benchmark author and tuned on 71 AndroidWorld tasks with another model. Its build was not publicly available when documented. Mobilerun had a swipe crash. M3A could change its final answer. Ghost handled provider overloads differently on AndroidWorld. On MobileWorld, mobile-use was moved to another server for 66 tasks, including 60 initially failed runs with empty replies. Its 80 scores count toward the 1,708 mobile scores audited, but the decision comparisons use only the other 1,628. Handling of setup errors also varied. All released outcomes are used as recorded. No harness ranking, deployment price or claim of a causal gain is intended.

The [planned calculations](scripts/mobile.py) and the [exploratory calculations](scripts/mobile_exploratory.py) use exact fractions. For three labels [one solver](scripts/mobile_law.py) recovers the [known 66 vertices](https://arxiv.org/abs/2008.04655v1) of the line-sum-one array polytope scaled to probabilities. Eight cells determine the other 19 by line sums. It starts with the eight-dimensional unit cube and imposes the remaining nonnegativity cuts, retaining vertices and crossing-edge intersections. Each conditional extremum with a positive denominator is attained at a vertex, since a mixture averages the component rates using denominator weights. The [second solver](scripts/mobile_retest.py) generates primal and dual certificates by exact simplex on 19 independent equations and verifies all 27 line sums. It retests the 161 planned result rows, all 78 P endpoints and all four MUG discount intervals. A separate [enumeration](scripts/mobile_mismatch.py) checks the entire mismatch frontier under unrestricted single-arm dependence. See [the exploratory transcript](evidence/mobile_exploratory.txt) and [the mismatch transcript](evidence/mobile_mismatch.txt).

For a direct follow-up, hold the task instance and initial environment fixed, vary the model's sampling randomness separately, randomize a prespecified matching across repeated clean starts and log the verifier outcome. This would permit a test of same-request recovery and a comparison to a live continuation. [Lei and Huang](https://arxiv.org/abs/2608.27911v3) and [Yang and coauthors](https://arxiv.org/abs/2605.18859v6) study handoffs and routing where previous actions alter later evidence. The present calculations reuse frozen outcomes and cannot measure those interventions.
