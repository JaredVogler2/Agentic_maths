[All ten studies in this series](https://github.com/JaredVogler2/Agentic_maths/tree/main/portfolio/ai) · Study 20 · Machine learning evaluation

# Identical leaderboards, different votes

**[Read the paper](paper.pdf) · [One-page validation](validation.pdf) · [Download the study](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/calibration/study.zip)**

*Jared Vogler research program · AI-assisted working paper · 1 January 2027*

With task and verdict counts from a 1,472-attempt robot benchmark, a fixed list of 39 guarantees 17 recorded failures. Eleven equally likely lists guarantee 22.27 on average. Requiring twelve lowers it to 21.92. Separate tests measure what leaderboard totals conceal.

[Reproducibility guide](validation.md) · [Source ledger](SOURCES.md) · [AI disclosure](AI_USE.md) · [Robot inspection](robot.pdf) · [Menu proofs](rosters.pdf) · [Review lists](robot/plans/) · [Robot judging protocol](ROBOT_PLAN.md) · [JudgmentBench proof](judgment.pdf) · [Unknown links](blind.pdf) · [Number of plans](support.pdf) · [Equal probabilities](uniform.pdf) · [Technical guide](METHODS.md) · [Vote-rule checks](arena/signature.py) · [Common tolerance](evidence/common.json)

## First questions for review

Verify the inspection guarantees under incomplete linkage. Challenge the sharp three-report example. Test imperfect reviewers and new tasks before considering operational use.

## Study guide

[Read the manuscript](paper.pdf) · [One-page check](validation.pdf) · [Data and references](SOURCES.md)

**Industrial inspection.** The [robot study](ROBOT.md) and [inspection theory](ROSTERS.md) ask what can be inferred when each evaluator's outcome report survives but the human labels are no longer linked to decisions. On 1,472 real robot attempts from a public 2026 benchmark, a second judge's veto removed 54 failures at the cost of rejecting 142 genuine successes. With task and verdict counts already known, the best fixed list of 39 inspections guarantees 17 recorded failures. A private draw from eleven equally likely lists guarantees 245/11 on average. Requiring twelve equally likely lists lowers it to 263/12. These are audits of a completed batch. The [posted comparison](ROBOT_PLAN.md) came before extraction of the outcomes. Menu optimization came afterwards.

**Leaderboard scores and human choices.** In the 2026 Soft-Elo release, the shared 140K subset contains 18,927 comparisons of 53 candidate models. Counting weak votes as ties, a selection from three automated judges can match **every human point total**. The smallest number of individual disagreements for that trio is **8,300**. The largest is **13,736**. Any two judges fail to match the totals, even with fractional choices. The shared 100K subset then needs two judges. Keeping weak votes at quarter points or rounding them to wins raises the 100K minimum to three. The 140K minimum stays at three.

These choices use hindsight. Exact score matching leaves the entire standard Bradley–Terry likelihood unchanged. This test asks what that aggregate can certify. It gives no guarantee about a judge chosen before seeing the human verdict, a different leaderboard design or today's deployment accuracy.

Even two selectors with identical win, tie and loss counts on every pair can differ in disagreement with people by 10,636 on the 100K panel. Both match the human totals of wins, ties and losses for every candidate. With a different constraint, one vote-pattern rule for the seven shared judges on both panels, the best possible common tolerance on expected point totals is 0.589917%. These are separate optimizations.

The [JudgmentBench supplement](JUDGMENT.md) tests a different setting with 1,530 lawyer preferences, eight machine judges and Claude Opus 4.6 outputs. **Recorded machine votes can reproduce both human recovery means exactly while differing on 60% of ballots.** Requiring all pooled profile-pair totals as well permits at most 24 of 30 unchanged task likelihoods. At 24, every even disagreement count from 300 to 918 is possible, and none outside that set. Preserving all 30 likelihoods plus the exact means requires at least 17 direct human overrides. At three-decimal precision the minimum falls to 16. These are retrospective choices among votes on three prompted profiles of one generator.

What if the selector never sees which human chose which answer? In a [separate game](BLIND.md) the selector gets only the histogram of human three-vote patterns, sees automated offers on all 510 cases, and uses one judge per case. Matching this histogram exactly can guarantee **about 67.53 complete matches** in expectation against every fixed permutation of the human patterns. Ten weighted plans attain this upper bound in the November panel. Nine cannot. The two May judges alone guarantee zero. In a check using the actual links, a particular fixed plan with no worst-case protection beat the ten-plan lottery.

### How much does randomization buy?

Six weighted plans secure 741/11 complete matches, over 99.7% of the best possible guarantee. Three and four give exactly the same value. [The support calculation](SUPPORT.md) covers every size and gives two routes to checking the upper bounds. The [equal-weight result](UNIFORM.md) covers every positive number of equiprobable entries, allowing repetitions. Ten equally likely entries guarantee 58.4 matches at best. The best choice of ten weights raises this to about 67.53. The panel and the machine votes are the same throughout.

## Reproduce from the archive

Use Python 3.11 or later in this directory. Python 3.12.14 was used. Neither command requires packages, network access or model calls.

~~~sh
python -B quickcheck.py
python -B replay.py
~~~

The first checks the 140K example, two JudgmentBench machine-only certificates, the robot inspection curves and four inspection schedules. Allow several minutes for the full run including the 35,553,743-partition check in the unknown-pairing game. It verifies four complete disagreement intervals, two aggregate histogram certificates, nine vote-pattern optimizations including a common tolerance, the minimum panel sizes under all three vote rules, 32 blend optimizations, 16 sensitivity thresholds, the JudgmentBench ranges and supplementary theorems, all 255 judge panels, weighted and equal-weight lists, and the historical MT-Bench proofs. See the [recorded replay](evidence/replay.txt) for expected output and [the technical guide](METHODS.md) for optional source regeneration, figure rendering, integer programming and independent checks.

## Where to look

- [Modern audit](arena/checks.py), [finite-flow oracle](arena/flow.py) and [discrete endpoint proofs](arena/loss.py).
- [All judge distances](evidence/arena_summary.csv), [fixed blend certificates](evidence/committee.json) and [evidence directory](evidence/).
- [JudgmentBench certificates](evidence/jb_witness.csv), [exact range](judgment/sharp.py), [override calculations](judgment/solve.py), [alternate tests](judgment/retest.py) and [source converter](judgment/extract.py).
- [Historical deletion and relabeling check](mt_check.py), [independent reconstruction](network.py) and [exact fitted-divergence bound](projection.py).

The 2026 Soft-Elo release supplies newer judges on earlier candidate answers. JudgmentBench expanded its panel in November 2026 on comparisons published in May. The separate 2023 MT-Bench application has real gaps in human coverage. Keep the scope of each experiment intact. See [source terms](SOURCES.md) before reusing the data.

## Editable materials

[Manuscript](paper.md) · [LaTeX source](paper.tex) · [Citation](CITATION.cff) · [Integrity manifest](SHA256SUMS)
