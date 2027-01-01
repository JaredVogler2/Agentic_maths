[All ten studies in this series](https://github.com/JaredVogler2/Agentic_maths/tree/main/portfolio/ai) · Study 12 · Robust capacity planning

# One extra token can displace a square root of a decoder batch

**[Read the paper](paper.pdf) · [One-page validation](validation.pdf) · [Download the study](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/peak/study.zip)**

*Jared Vogler research program · AI-assisted working paper · 1 January 2027*

A single extra token can force up to about 36.34% of requests out of an optimally trimmed batch with unrestricted sharing. In a separate trace study, aggregate page counts reduced ambiguity about the need for extra memory from 21,207 batches to 187.

[Reproducibility guide](validation.md) · [Source ledger](SOURCES.md) · [AI disclosure](AI_USE.md) · [Before knowing the budget](before_budget.pdf) · [Exact nominal peak](known_peak.pdf) · [Two-pass selection](sweep.pdf) · [Shared pages](shared.pdf) · [Worst unrestricted loss](unrestricted.pdf) · [Trace results](cohorts.pdf) · [Protocol](SHARING_PLAN.md) · [Private threshold](threshold.pdf)

**What operators can see** · [Count uncertainty](aggregate.pdf) · [Retrospective certificates](disclosure.pdf) · [Selecting counts](preselect.pdf) · [Trace comparison](readings.pdf)

**Capacity and sharing** · [Further bounds](shared_ext.pdf) · [Private charge](floor.pdf) · [Overrun budgets](budget.pdf) · [Group limits](group_budget.pdf) · [Remainders](remainder.pdf) · [Retention](retention.pdf) · [Regimes](regimes.pdf) · [Checks](shared_checks.pdf) · [Prior work](shared_refs.pdf)

## First questions for review

Check the first-cycle exchange in the sharp recurrence. Try the count rule with an externally specified budget and actual accelerator placements. Measure collection costs separately.

## Study guide

[Read the paper](paper.md) · [Check the sources and licenses](SOURCES.md) · [Try the worked example](quickcheck.py)

A decoder admits an entire batch at once and frees pages when each request finishes. First suppose prompts are private. Suppose every job fits individually at its cap. If any **one** job can take **one extra token**, the worst safety loss is asymptotic to the square root of the nominal batch size for pages of at least two tokens. A 100-job, 16-token-page example loses exactly eight admissions. The paper also gives a sharp growth-dependent law for multiple overruns and an exact repair for the separate joint-cap obstruction.

**Choosing measurements before capacity is known.** In 25,612 reconstructed groups, 86,878 of 652,741 candidate release counts suffice to reproduce the conservative single-overrun reserve for every later feasible budget. Knowing the budget first lowers the minimum to 82,444 for the tested budgets. Being told it is the *exact* nominal peak lowers that total to 65,760. The last condition itself conveys information about sharing. See the [timing comparison](BEFORE_BUDGET.md), [two-pass calculation](SWEEP.md) and [exact-peak check](KNOWN_PEAK.md). These are simulated decisions from traces. No serving latency or realized admission benefit was measured.

**For 32 jobs and 16-token pages, 480 prompt tokens is a sharp threshold.** In the one-job, one-token case, if every prompt is at least that long, deleting one job with a latest nominal deadline always suffices. Lower the floor to 479 and a batch exists in which every single deletion fails. Theorem 5 gives the exact threshold for arbitrary page size, batch size, extension cap and overrun budget. Its direct deletion rule needs only nominal feasibility and allows all survivors to extend at once. Proposition 6 gives a separate finite repair for larger losses.

**Allowing two omissions lowers the 32-job cutoff to 224 tokens.** At a floor of 223, a 493-page example defeats all 496 pairs. [Theorem 5a](THRESHOLD.md) gives the exact two-omission test for every budget when the batch has eight or more jobs. It also characterizes a range of larger deletion counts. An example at nine jobs shows that even the location within an initial page can determine the guarantee.

A 2026 workload supplies 5,946 groups of 32 length pairs. We simulate simultaneous launches at each group's nominal peak. The actual recorded starts in each group span at least 16.782 seconds. In the one-job, one-token test, 4,601 groups exceeded capacity, each by at most eight pages. The smallest prompt was 1,490 tokens, well above the threshold. This explains why one deletion always sufficed.

Moving the charge from the token being generated to the preceding token changes 1,202 group classifications. The total crossing capacity changes only from 4,601 to 4,603. The analysis charges prompts in full and makes no claim about provider failures, latency or allocator behavior.

A second decision asks which one request to defer to allow the largest common increase in all other lengths. Proposition 7 solves every omission in one calculation. Deferring the largest prompt maximized this allowance in 5,883 of 5,946 groups. Deferring a latest nominal job did so in 289. A three-job example shows that even the better of these two rules can deliver an arbitrarily small fraction of the possible allowance.

## Two routes through the shared-prefix results

- **Worst-case admissions.** Start with [the exact recurrence](UNRESTRICTED.md) and [the inverse formula](RETENTION.md). For 32 jobs with one private page initially and one possible single-token overrun, the worst loss is 5 with private pages and two deadlines, 8 for two deadlines with unlimited sharing, and 12 for any number of deadlines with unlimited sharing. With a simultaneous overrun budget see [the exact recurrence](BUDGET.md). For bounded fanout and prompt floors, see [the joint scaling result](REGIMES.md) and [checks](SHARED_CHECKS.md).
- **What to log.** [Bounds from aggregate counts](AGGREGATE.md), [shortest certificates](DISCLOSURE.md) and [fixed index selection](PRESELECT.md) address requests with known lengths but unknown shared pages. [The paired trace results](READINGS.md) distinguish decision certainty from the conservative reserve rule. These counts were calculated after the original trace analysis. See the [related work](SHARED_REFS.md).

## When requests share complete prompt pages

The 480-token guarantee assumes **no sharing**. An exact [two-deadline result](SHARED.md) shows why even arbitrarily long common prompts can be consistent with a loss of eight from a group of 32. Dropping one user need not release its whole prompt. Holding the physical budget fixed, sharing still cannot increase the memory needed for a given schedule.

A [comparison on two traces](COHORTS.md) measures reserve above each system’s own nominal peak. The two policies disagreed on whether to reserve extra memory in 3,670 of 25,612 completion-order groups. They agreed on all 135 with a common service time. The additional analysis selected 341 groups by requiring a strictly positive overlap. The policies again agreed under the primary timing rule. No trace group needed two omissions. The [analysis plan](SHARING_PLAN.md) distinguishes planned comparisons from exploratory work.

## Reproduce offline

Run from this folder using Python 3.12. The checks require only the standard library.

```sh
python -B quickcheck.py
python -B replay.py
```

The short check verifies the 100-job example, tests all 32 single deletions at the 479-token boundary and all 496 pairs at 223, then checks the three-job family. The extended replay can take an hour or more on a shared CPU. The number depends on system load. It compares regenerated evidence with the frozen records and ends with `PASS: all offline evidence matches.`

| Files | Purpose |
|---|---|
| [model.py](scripts/model.py) | Endpoint tests, exact joint cap repair, branching benchmark, constructions and lower family |
| [independent.py](scripts/independent.py) and [checks.py](scripts/checks.py) | Literal length and subset enumeration, failure controls, mixed-size tests |
| [finite.py](scripts/finite.py), [independent retest](scripts/finite_checks.py), [results](evidence/finite_checks.txt) | 6,270 threshold examples and 21,492 runs of the clipping algorithm |
| [Several omissions](scripts/multi.py), [results](evidence/multi.json) | 4,423 lower constructions, witness membership and the exceptional repair |
| [Optimization check](scripts/cross.py), [separate calculation](scripts/threshold_audit.py) | Compare with 330 optimal selections and 4,301 separate tests of the lower families |
| [allowance.py](scripts/allowance.py), [results](evidence/allowance.txt) | Exact common extra tokens for each omission, checked by a second optimization method |
| [cyclic.py](scripts/cyclic.py) and [results](evidence/cyclic.json) | Quadratic common-allowance algorithm with a single sort of prompt residues, 196,218 allowances and 34,344 stress rows |
| [moving.py](scripts/moving.py) and [results](evidence/moving.json) | Theorem 8 for varying growth bounds, 1,100 generated and 200 two-cohort stress cases |
| [charging.py](scripts/charging.py), [results](evidence/charging.txt) | 27,304 paired charging comparisons at 16 tokens per page |
| [checks.txt](evidence/checks.txt) | 18,360 profile cases and 57,147 capacity comparisons |
| [current.py](scripts/current.py), [summary](evidence/current_summary.txt), [case records](evidence/current_cases.csv) | 23,784 stresses on 2026 FreeInference lengths |
| [trace.py](scripts/trace.py), [summary](evidence/trace_summary.txt), [case records](evidence/trace_cases.csv) | 10,560 historical Azure stresses including page-size sensitivity |
| [FreeInference length pairs](evidence/freeinference) and [Azure length pairs](evidence/azure_lengths.csv) | CC BY 4.0 derivatives. [Source and change notices](SOURCES.md) apply. |

## Optional source verification and chart redraw

The two verification scripts below use a network connection by default. The first reads just four columns plus Parquet metadata. It verifies the ordered length pairs and recomputes aggregate start-time spans. Individual times are omitted from the offline files. It can also verify a local copy of the pinned Parquet file by accepting its path. The second accepts a directory containing both original Azure files. The chart script redraws [the headroom figure](figures/headroom.pdf).

```sh
python -m pip install -r requirements.txt
python -B scripts/freeinference.py
python -B scripts/azure.py
python -B scripts/figure.py
```

For the shared-prefix study, the [offline files](evidence/sharing/) suffice. Optionally place the two pinned block traces named in the [source notes](SOURCES.md) in a directory called traces and run the following commands from the study directory after installing the optional requirements. The scripts verify the input digests and rebuild the archived geometry. They can take several minutes and use substantial temporary storage.

~~~sh
python -B scripts/shared_source.py traces --verify-prefixes
python -B scripts/active_source.py traces
~~~

## Review priorities

Audit the proof that every surviving large overrun must cover one common near-full tick. Then check partial active blocks under page rounding. For the finite proofs, test the two separate extension scenarios in Theorem 5 and the deadline ordering at the final rejection in Proposition 6. In Proposition 7, check the page remainder at the last feasible shift and one token beyond. For a deployment study, first establish how the engine charges the last token, handles shared or hybrid state and reserves speculative slots. The traces contain realized lengths and do not validate a forecast.

The cyclic routine also sorts the deadlines, which keeps the quadratic bound. In the moving-growth stress the supplied growth factor is an upper bound. When no short jobs remain in the lower family, the actual factor is one and the optimal loss is zero. In such cases a positive repair count shows the cost of using a conservative bound.

## Editable materials

[Manuscript](paper.md) · [LaTeX source](paper.tex) · [Citation](CITATION.cff) · [Integrity manifest](SHA256SUMS)
