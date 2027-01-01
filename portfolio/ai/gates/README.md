[All ten studies in this series](https://github.com/JaredVogler2/Agentic_maths/tree/main/portfolio/ai) · Study 18 · Evaluation and optimization

# How resource limits can reverse an agent comparison

**[Read the paper](paper.pdf) · [One-page validation](validation.pdf) · [Download the study](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/gates/study.zip)**

*Jared Vogler research program · AI-assisted working paper · 1 January 2027*

In a robot simulation, a four-call cap tied 3–3 on held-out starting states. On the full panel, even a randomized monotone rule on calls and steps can retain at most 315.02 of 1,201 GPT-6 Astra successes on average if a Qwen fine-tune must lead by one.

[Reproducibility guide](validation.md) · [Source ledger](SOURCES.md) · [AI disclosure](AI_USE.md) · [Robot simulation](motion.pdf) · [Retained credit](coverage.pdf) · [Computation](coverage_cost.pdf) · [Protocol](MOTION_PLAN.md) · [Voice supplement](voice.pdf) · [Policy frontier](unlinked.pdf) · [Quotas and linkages](quotas.pdf) · [List regret](lists.pdf)

## First questions for review

Check the reward constraint, then repeat on new tasks using matched infrastructure, a fixed minimum service rate and a cap announced in advance.

## Study guide

A common rule awards credit to successful attempts under the same resource limits. A task-specific rule can depend on the task. This study derives the sharp comparison at every intermediate degree of permitted variation, recovers all possible shapes of the sensitivity curve and tests the method on text and voice submissions.

**A contemporary transfer test.** The [VLA-Arena comparison](MOTION.md) uses 5,100 simulated manipulation episodes recorded in November 2026. A call cap chosen on the first half of the starting states tied 3 to 3 on the other half. Retrospectively, even the most favorable probabilistic monotone scoring rule using both calls and steps can retain only about 315 of GPT-6 Astra's 1,201 successes while putting the fine-tuned Qwen system ahead by one expected credit. See the [time-stamped protocol](MOTION_PLAN.md), [retention bounds](COVERAGE.md), [algorithms and hardness](COVERAGE_COST.md) and [exact policies](motion/rules.json). Run the isolated test with `python -B motion/review.py`.

**How few resources and tasks suffice?** Every admissible sensitivity curve occurs with just one resource, even when all successful runs have distinct integer ranks. With one trial per task per arm, the minimum task count is usually the larger success count. Theorem 3 identifies exactly when one more task is needed and when a second resource saves it. The construction concerns new panels. Replacing several actual cost measures by one can change the comparison.

* The historical telecom workflow improves the total success count for GPT-4.1 from 156 to 236. Across every common rule that gives weakly less credit for using more of any resource, the original arm can at best tie. With fully task-specific rules it can lead by 82.
* On a separate 2026 banking panel, Opus 5 has 189 successes versus 156 for Opus 4.7. A common cap of 23 assistant tool calls reverses this to 44 versus 101. At that cap, 29 tasks favor Opus 4.7, eight favor Opus 5 and 60 tie. Choosing a cap afresh with each scored task withheld gives 44 versus 97. The largest possible lead for Opus 4.7 is 61 under a fixed common monotone rule on the four counts.
* These are retrospective scoring limits. They do not estimate how an agent would change its behavior under a live cap. Task-specific selection is an extreme sensitivity analysis.

The 2,600 text runs, 3,100 analyzed voice calls and 5,100 robot simulations give 10,800 scores. The companion third-attempt study shares 4,400 of them, comprising 912 default telecom trials, 388 Opus 5 banking trials and all 3,100 voice scores. The two studies cover 20,183 distinct scores in all, including 1,708 mobile scores used only in the third-attempt study. Treat the overlapping records as shared evidence.

Read the [paper](paper.md) and [source ledger](SOURCES.md). The [transcript](evidence/replay.txt) and [text report](evidence/report.json) include controls and sensitivity results.

## Can any other rule preserve the reversal?

Consider common monotone rules on the reported Interaction flags and the exact Generation issue share. The [policy frontier](UNLINKED.md) gives two tests for the December submissions. Ignoring both nonresponse and the fact that Generation was sometimes unscored, no such rule can guarantee a reversal, even allowing arbitrary interactions among the other four flags and the issue share. With no separate penalty for unscored Generation, a rule can guarantee a reversal exactly when the allowed change in credit for one nonresponse flag exceeds $1/166$.

If a policy ignores nonresponse, a penalty cap above $3/31$ for unscored Generation is necessary and sufficient for a guaranteed reversal overall. To lead both overall and on shared successes under a single rule requires a cap strictly above $8/61$. These are retrospective bounds on expected credit. Penalizing an unscored call expresses a service policy. It supplies no evidence about the quality of the missing answer.

[Theorem A](QUOTAS.md) characterizes when optimization over gates and hidden assignments can be exchanged for all panels in its model. In a related sensitivity problem with total cross-label cost $S$, keep only $h$ possible linkages to trace a curve of worst-case leads. The [finite coefficient](LISTS.md) determines the worst possible overstatement from the best such list to within one success. It is zero for $S<h(h+3)/2$, and asymptotic to approximately $1.48424 S/h^3$ as both $h$ and $S/h^3$ diverge. On the four-flag cell analysis of these particular submissions, just one nested linkage suffices for both curves.

## Reproduce offline

Use Python 3.10 or later from this directory, without optimization. The two main checks use only its standard library.

    python -B quickcheck.py
    python -B replay.py

The first checks a two-task example attaining the largest possible interpolation gap. The full replay compares matching costs against independent integer maximum-closure calculations and tests 16,384 small labeled graphs. The [inverse construction](scripts/inverse.py) checks 8,010 one-resource panels and 435 examples where two resources save a task. A separate dynamic program checks all 32,054 rank orders and task assignments up to relabeling with one success per arm per task through five tasks. Expect a PASS line. The run can take tens of seconds.

The [historical profiles](evidence/telecom.json) record a multiplicity followed by two lists of four outcomes in trial order. An empty vector marks a failure. The [banking file](evidence/banking.json) aggregates sorted profiles of successful trials by anonymous task and discards trial order. Within each arm a task has four opportunities. Vectors list assistant messages, simulator messages, assistant-requested tool calls and simulator-requested tool calls. [Input routines](scripts/inputs.py), [matching method](scripts/spectrum.py) and [independent checks](scripts/independent.py) document the calculation.

## December 2026 voice submissions

The two most recent full-frame voice-v2 packages in the pinned December 2026 archive report 792 and 795 task successes. Requiring an Interaction pass reverses this ordering by at least 73 credited successes, even without identifying which task generated each quality row. Removing the nonresponse criterion eliminates the guarantee. These are comparisons of archived submissions with different run conditions.

The [paired task counts](evidence/voice_pairs.json) show that both submissions succeeded on 732 of the same tasks. Scoring just those successes leaves Gemini Live 1 ahead by 24 to 322 with the Interaction requirement. Requiring both Interaction and Generation gives a range from $-15$ to 222. These limits allow all within-cell assignments of the quality records, including assignments to the other 168 tasks. The subset uses both systems' outcomes and supplies no independent test.

See the [voice supplement](VOICE.md) for the missing-link calculation, the scalar dynamic program and the [recorded results](evidence/voice_results.txt). The first command checks the aggregate evidence offline, including 216 checks of the shared-success calculation against an independent enumeration. The optional second command reconstructs the counts from 25 pinned public files totaling 3.42 MB.

    python -B scripts/voice.py
    python -B scripts/rebuild_voice.py

With the existing optional plotting dependency installed, redraw the [voice comparison](figures/voice.pdf) using the following command.

    python -B scripts/plot_voice.py voice-redrawn.pdf

## Optional text source reconstruction

The following require network access or a local copy of the original files via --archive-dir. Allow several gigabytes of free RAM. The scripts read data in memory, verify exact checksums and compare anonymous profiles.

    python -B scripts/extract.py
    python -B scripts/current.py --include-excluded

The [historical extractor](scripts/extract.py) reads about 142 MB using the [source filenames](evidence/sources.json). The [2026 audit](scripts/current.py) reads about 746 MB with the optional missing-panel check, or 445 MB without it. The [current manifest](evidence/current_sources.json) lists unique name fields to use for local files. The [archive reader](scripts/release.py) checks all four reported reliability summaries for each included current arm. A changed public object will fail checksum verification.

To redraw the [figure](figures/gates.pdf) with the [plotting script](scripts/plot.py), install the optional dependency.

    python -m pip install -r requirements.txt
    python -B scripts/plot.py gates-redrawn.pdf

## Editable materials

[Manuscript](paper.md) · [LaTeX source](paper.tex) · [Citation](CITATION.cff) · [Integrity manifest](SHA256SUMS)
