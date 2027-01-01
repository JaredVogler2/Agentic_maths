[All ten studies in this series](https://github.com/JaredVogler2/Agentic_maths/tree/main/portfolio/ai) · Study 16 · Sequential decision making

# The cost of fixing an inspection order in trees and monotone formulas

**[Read the paper](paper.pdf) · [One-page validation](validation.pdf) · [Download the study](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/inspection/study.zip)**

*Jared Vogler research program · AI-assisted working paper · 1 January 2027*

For independent unit-cost tests the sharp order is n / log² n on read-once AND/OR formulas. A proposed scheme for unequal test costs and a strong hardness result for almost equal prices address both Section 5 questions of Nielsen, Rohwedder and Schewior for symmetric rules.

[Reproducibility guide](validation.md) · [Source ledger](SOURCES.md) · [AI disclosure](AI_USE.md) · [Approximation scheme](scheme.pdf) · [Strong hardness](strong.pdf) · [First reduction](hard.pdf) · [Simpler order](order.pdf) · [Independent checks](challenge.pdf) · [Read-once proof](full.pdf) · [Finite census](evidence/census.json) · [Unrestricted branching](free.pdf) · [Literal budget](literals.pdf) · [Derivation](LITERALS.md) · [Term-count checks](scripts/terms.py) · [Finite results](evidence/terms.json)

**Finite collection** · [Ordering](coupons.pdf) · [Unequal prices](weighted.pdf) · [Near-uniform dice](duplicates.pdf) · [Earlier stopping](early.pdf)

## First questions for review

For the questions in Nielsen et al., Section 5, check the exchange with ties, the total description length and the quadratic cancellation in the strong reduction. For the read-once bound start with conditioning at the first probe.

## Study guide

An inspector must determine whether any route in a branching system works. A fixed order stops when the answer is known but cannot skip an irrelevant test while the answer is still open. An adaptive inspector may choose the next test.

The [paper](paper.md) gives a family of binary trees with independent fair tests where fixing the order costs a factor of order n divided by log-squared n. The [path bound](FREE.md) allows arbitrary outdegree and any independent pass probabilities strictly between zero and one. This includes trees expected to have many passing children at a node. A worked example has 20,840,446 tests, a fixed-order lower bound above 12,544 and an adaptive upper bound below 38.

The [general proof](FULL.md) extends the matching upper bound to every read-once AND/OR formula. Each variable occurs once. It allows distinct independent probabilities, arbitrarily many children and unrestricted alternation between gates. Theorem 1 supplies the lower construction and Theorem 1d gives the upper bound. These two parts can be read together without the intermediate path results.

Theorem 3 gives a second sharp order for monotone formulas with shared controls. A probabilistic construction with independent fair tests and nearly linear term count costs order n / log n times as much under fixed ordering. Theorem 4 gives a sharper answer for compact formulas. With a budget of $n$ positive terms the sharp ratio is of order $n\log\log n/\log^{3/2}n$. The full order requires a superlinear term count. Theorem 4a covers fewer terms than variables. With at most $M$ terms and no bound on variable count, the sharp order is $M(\log\log M)^2/(\log M)^{3/2}$. The analysis counts terms, with repeated variables allowed across terms. The lower bounds concern worst cases for sufficiently large instances.

For a size limit measured in literal occurrences, [Theorem 4b and its proof](LITERALS.md) count each use of a label in a different term. The worst ratio with a budget of $N$ occurrences is of order $N(\log\log N)^2/(\log N)^{5/2}$. The joint result uses **at most** $n$ variables. At $N=n$, requiring every one of the $n$ labels to be relevant would force disjoint terms.

Start with equations (2)–(4) for the example and (6)–(9) for the first upper bound. Theorem 1b removes the degree limit under a local branching condition. Theorem 1c removes that condition too. Theorem 3 addresses the parallel question for positive DNF raised in Section 5 of Hellerstein et al. The no-skipping convention is essential. Additional comparisons treat parallel lines and controls shared across lines.

## Where a paper could start

**Fixed inspection orders.** The [general-price approximation scheme](SCHEME.md) and [strong hardness proof](STRONG.md) address the two questions in [Nielsen, Rohwedder and Schewior, Section 5](https://arxiv.org/abs/2507.05877v2). If the rule accepts a central interval of passing counts, the exact budget problem is strongly NP-complete even with nearly fair tests and nearly equal costs. Check the [computational challenges](evidence/strong.json) alongside the [proof script](scripts/strong.py). The construction is too large for a full search.

**Value of adaptation.** Start with the [read-once argument](FULL.md) and the [finite census](evidence/census.json). Once a fixed order is printed, the inspector pays even for an irrelevant test if it appears before certification. Allowing the inspector to skip that test changes the model.

**Finite coupon collection.** The [unequal-price bound](WEIGHTED.md) gives a factor of 11 for ordinary collection with any number of colors. [Near-uniform dice](DUPLICATES.md) still present a counting barrier for the last optimal choice. A [different approximation](EARLY.md) treats stopping at the first duplicate or when collection becomes impossible. These problems could be assessed separately.

## The complexity of a fixed order

For the two questions in Section 5 of Nielsen, Rohwedder and Schewior, start with the [approximation scheme](SCHEME.md) and [hardness argument](HARD.md). The [planner](scripts/planner.py) is a reference implementation for small systems. The [scheme checks](scripts/scheme.py) and [exact checks](scripts/exact_interval.py) reproduce [scheme results](evidence/scheme.json) and [reduction results](evidence/exact_interval.json). The separate [unit-cost argument](ORDER.md) has a [simpler solver](scripts/order.py) and [small-instance results](evidence/order.json).

## Offline checks

Use Python 3.10 or later with the standard library and run both commands without optimization.

```sh
python -B quickcheck.py
python -B replay.py
```

The [quick check](quickcheck.py) reconstructs the factor above 330 without building the large tree. [Full replay](replay.py) checks the [stored results](evidence/results.json) and reports the groups below.

- [Small optimization](scripts/small.py) and [conditioning](scripts/conditioning.py) enumerate 190 tree shapes under two probability assignments each. The fixed and adaptive optima use different dynamic programs. All permutations are directly checked through five edges.
- [Large examples](scripts/large.py) compare counting arguments with generating functions and a direct count distribution for small parameters.
- [Parallel lines](scripts/lines.py) check the two fixed-order rules and the shared-control count.
- [Read-once proof checks](scripts/full.py) and [results](evidence/full.json) cover the partition, direct completion tests, exponential estimates and the need to separate opportunity counts.
- [Small-instance census](scripts/census.py) and [results](evidence/census.json) give exact costs and maximizing examples through 11 fair tests. Each x in a displayed formula stands for a different test, numbered from zero in left-to-right order.
- [Arbitrary independent probabilities](FREE.md), [policy checks](scripts/trials.py) and [results](evidence/trials.json) cover 199 small shapes under four assignments of probabilities per shape, plus eight other examples.
- [Rational bounds](CHARGES.md), [verification](scripts/charges.py) and [evidence](evidence/charges.json) test the exponential estimate, weighted path argument and failure law.
- [Arbitrary outdegree](scripts/extension.py) and [evidence](evidence/extension.json) check the conditional recursion and certificate lower bound. Large trees are compressed into layer recurrences.
- [Monotone DNF](scripts/monotone.py) and [evidence](evidence/monotone.json) check the expansion, missing-row obstruction, coverage bound and scale comparisons.
- [Term budgets](scripts/terms.py) and [results](evidence/terms.json) cover all 166 nonconstant monotone functions on four bits, conditional histories and more than 2.5 million input and prefix cases on small constructions.

The [transcript audit](scripts/transcripts.py) and [results](evidence/transcripts.json) test the two probability changes in Theorem 4. The [sparse formula audit](scripts/sparse.py) and [results](evidence/sparse.json) cover 548,864 input cases for Theorem 4a. Two further exact recursions check 498 formulas with extra variables. The [replay log](evidence/replay.txt) records the checks.

The [literal-budget audit](scripts/literals.py) and [evidence](evidence/literals.json) cover 215,424 input cases and 16,640 comparisons across scales in Theorem 4b.

The examples use mathematical inputs. The [source ledger](SOURCES.md) identifies the conjecture, prior methods and review limits.

Optionally redraw the branching example with [figure.py](scripts/figure.py) using Matplotlib 3.10.8. The checks do not require plotting libraries.

For an independent implementation of key steps see the [second audit](CHALLENGE.md). A separate [application to finite coupon collection](COUPONS.md) includes a [last-die audit](scripts/coupon_check.py), its [results](evidence/coupon_check.json) and a test of [early stopping](scripts/early_stop.py).

## Editable materials

[Manuscript](paper.md) · [LaTeX source](paper.tex) · [Citation](CITATION.cff) · [Integrity manifest](SHA256SUMS)
