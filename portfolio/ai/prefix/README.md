[All ten studies in this series](https://github.com/JaredVogler2/Agentic_maths/tree/main/portfolio/ai) · Study 11 · Scheduling and inference

# The latency cost of perfect prefix reuse

**[Read the paper](paper.pdf) · [One-page validation](validation.pdf) · [Download the study](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/prefix/study.zip)**

*Jared Vogler research program · AI-assisted working paper · 1 January 2027*

Minimum-work scheduling can inflate total completion time linearly in workload size. A 1% allowance cut the affected trace groups from 21,880 to 2,433.

[Reproducibility guide](validation.md) · [Source ledger](SOURCES.md) · [AI disclosure](AI_USE.md) · [Equal-height proof](height.pdf) · [Full reproduction guide](REPLAY.md)

## First questions for review

Check the unrestricted antichain reduction and the averaging step in the equal-height proof. Can the finite equal-height optimum also be characterized?

## Study guide

How long can short requests wait if a serial scheduler avoids rebuilding every shared path? In the one-path model, the exact worst ratio grows linearly in batch size. It can be computed from at most three integer triples. At equal path lengths, the worst ratio divided by the square root of batch size has the sharp limit $2\sqrt[4]{3}/15$, about **0.1754765351**. Five groups attain the limit. Any fixed percentage of permitted rework gives a constant bound.

**Start with the seven-leaf example.** The best minimum-work latency is 210,032. The unrestricted latency is 110,039. The quick check enumerates all 5,040 orders. It also evaluates the five-group coefficient and verifies 20 positive polynomial coefficients by exact arithmetic.

```sh
python -B quickcheck.py
python -B replay.py
```

The full check uses a C++17 compiler. Use `python -B replay.py --portable` for the offline Python-only subset. See [replay instructions](REPLAY.md) for dependencies and optional replications.

## What was measured

Across 105,420 groups of eight from two 2026 prompt-block traces, 21,880 have a latency penalty at zero extra work, falling to 2,433 with a 1% allowance. Local moves recover 99.97% of the available improvement in aggregate but miss the optimum in 990 of the 20,245 opportunities. A regrouping by arrival time uses the same records. These are offline path costs with simultaneous release. Live inference may retain many paths and face very different queueing costs.

## Where to look

- [Paper](paper.pdf) and [editable manuscript](paper.md) for the reductions, constructive guarantee and trace experiment.
- [Equal-height proof](HEIGHT.md) for the sharp limit and a separate finite guarantee. See [the tests](equal_sharp.py) and [stored checks](evidence/equal_sharp.json).
- [Validation sheet](validation.pdf) and [numerical evidence](evidence/) for the independent checks.
- [Python counterpart](reference.py), [compiled oracle source](oracle.cpp) and [local policy](exchange.cpp) for implementations.
- [Sources and reuse terms](SOURCES.md) for the 2026 data, credit and the older delivery-routing literature.

## Review questions

The unrestricted formula depends on the interpolation in Section 3.2. For the equal-height limit, check how [the supplement](HEIGHT.md) uses the visit order to count delayed boundaries, then averages over random groups by changing the spacing between height levels. The optimal ratio at each finite batch size with equal heights remains open. The closest deliveryman and bicriteria routing results still need a full priority review.

## Editable materials

[Manuscript](paper.md) · [LaTeX source](paper.tex) · [Citation](CITATION.cff) · [Integrity manifest](SHA256SUMS)
