[All ten studies in this series](https://github.com/JaredVogler2/Agentic_maths/tree/main/portfolio/ai) · Study 11 · Scheduling and inference

# The latency cost of perfect prefix reuse

**[Read the paper](paper.pdf) · [One-page validation](validation.pdf) · [Download the study](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/prefix/study.zip)**

*Jared Vogler research program · AI-assisted working paper · 1 January 2027*

A sharp latency ratio for minimum-work schedules. A 1% allowance cut the number of affected trace groups from 21,880 to 2,433.

[Reproducibility guide](validation.md) · [Source ledger](SOURCES.md) · [AI disclosure](AI_USE.md) · [Full reproduction guide](REPLAY.md)

## First questions for review

Check the antichain reduction and the cut inequality in Section 4.4. Would an engine retaining several paths still benefit from revisiting a prefix?

## Study guide

How long can short requests wait if a serial scheduler avoids rebuilding every shared path? In the one-path model, the exact worst ratio grows linearly in batch size. It can be computed from at most three integer triples. Equal-length requests change the order to the square root of batch size. Any fixed percentage of permitted rework gives a constant bound.

**Start with the seven-leaf example.** The best minimum-work latency is 210,032. The unrestricted latency is 110,039. The worked calculation checks all 5,040 orders.

```sh
python -B quickcheck.py
python -B replay.py
```

The full check uses a C++17 compiler. Use `python -B replay.py --portable` for the offline Python-only subset. See [replay instructions](REPLAY.md) for dependencies and optional replications.

## What was measured

Across 105,420 groups of eight from two 2026 prompt-block traces, 21,880 have a latency penalty at zero extra work, falling to 2,433 with a 1% allowance. Local moves recover 99.97% of the available improvement in aggregate but miss the optimum in 990 of the 20,245 opportunities. A regrouping by arrival time uses the same records. These are offline path costs with simultaneous release. Live inference may retain many paths and face very different queueing costs.

## Where to look

- [Paper](paper.pdf) and [editable manuscript](paper.md) for the reductions, constructive guarantee and trace experiment.
- [Validation sheet](validation.pdf) and [numerical evidence](evidence/) for the independent checks.
- [Python counterpart](reference.py), [compiled oracle source](oracle.cpp) and [local policy](exchange.cpp) for implementations.
- [Sources and reuse terms](SOURCES.md) for the 2026 data, credit and the older delivery-routing literature.

The most useful first review would attack the interpolation in Section 3.2 and check the closest deliveryman and bicriteria routing results for overlap.

At equal heights and zero slack, Section 4.4 bounds the leading coefficient between 0.17547 and 0.1875 on the square-root scale. See the [two integer certificates](REPLAY.md) and the [cut tests](evidence/equal_cuts.json). The exact coefficient remains open.

## Editable materials

[Manuscript](paper.md) · [LaTeX source](paper.tex) · [Citation](CITATION.cff) · [Integrity manifest](SHA256SUMS)
