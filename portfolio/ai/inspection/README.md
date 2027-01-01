[All ten studies in this series](https://github.com/JaredVogler2/Agentic_maths/tree/main/portfolio/ai) · Study 16 · Sequential decision making

# The cost of fixing an inspection order in trees and monotone formulas

**[Read the paper](paper.pdf) · [One-page validation](validation.pdf) · [Download the study](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/inspection/study.zip)**

*Jared Vogler research program · AI-assisted working paper · 1 January 2027*

For independent fair tests, the largest cost ratio grows differently on binary trees and general monotone formulas. A term budget changes the rate again.

[Reproducibility guide](validation.md) · [Source ledger](SOURCES.md) · [AI disclosure](AI_USE.md) · [Literal budget](literals.pdf) · [Derivation](LITERALS.md) · [Term-count checks](scripts/terms.py) · [Finite results](evidence/terms.json)

## First questions for review

Check the conditional comparisons in Theorem 4, the lists and final rounds in Theorem 4a and the two sampling stages in Theorem 4b. For trees, check compulsory failures after conditioning.

## Study guide

An inspector must determine whether any route in a branching system works. A fixed order stops when the answer is known but cannot skip an irrelevant test while the answer is still open. An adaptive inspector may choose the next test.

The [paper](paper.md) gives a family of binary trees with independent fair tests where fixing the order costs a factor of order n divided by log-squared n. It also proves a matching upper bound on trees of arbitrary outdegree with individual pass rates at most one half and total outgoing pass probability at most one per node. A worked example has 20,840,446 tests, a fixed-order lower bound above 12,544 and an adaptive upper bound below 38.

Theorem 3 gives a second sharp order for monotone formulas with shared controls. A probabilistic construction with independent fair tests and nearly linear term count costs order n / log n times as much under fixed ordering. Theorem 4 gives a sharper answer for compact formulas. With a budget of $n$ positive terms the sharp ratio is of order $n\log\log n/\log^{3/2}n$. The full order requires a superlinear term count. Theorem 4a covers fewer terms than variables. With at most $M$ terms and no bound on variable count, the sharp order is $M(\log\log M)^2/(\log M)^{3/2}$. The analysis counts terms, with repeated variables allowed across terms. The lower bounds concern worst cases for sufficiently large instances.

For a size limit measured in literal occurrences, [Theorem 4b and its proof](LITERALS.md) count each use of a label in a different term. The worst ratio with a budget of $N$ occurrences is of order $N(\log\log N)^2/(\log N)^{5/2}$. The joint result uses **at most** $n$ variables. At $N=n$, requiring every one of the $n$ labels to be relevant would force disjoint terms.

Start with equations (2)–(4) for the example and (6)–(9) for the first upper bound. Theorem 1b removes the degree limit, and Theorem 3 addresses the parallel question for positive DNF raised in Section 5 of Hellerstein et al. The no-skipping convention is essential. The sharp upper bound for unrestricted read-once formulas remains unresolved here. Additional comparisons treat parallel lines and controls shared across lines.

## Offline checks

Use Python 3.10 or later with the standard library and run both commands without optimization.

```sh
python -B quickcheck.py
python -B replay.py
```

The [quick check](quickcheck.py) reconstructs the factor above 330 without building the large tree. [Full replay](replay.py) checks the [stored results](evidence/results.json) and reports PASS for nine groups.

- [Small optimization](scripts/small.py) and [conditioning](scripts/conditioning.py) enumerate 190 tree shapes under two probability assignments each. The fixed and adaptive optima use different dynamic programs. All permutations are directly checked through five edges.
- [Large examples](scripts/large.py) compare counting arguments with generating functions and a direct count distribution for small parameters.
- [Parallel lines](scripts/lines.py) check the two fixed-order rules and the shared-control count.
- [Arbitrary outdegree](scripts/extension.py) and [evidence](evidence/extension.json) check the conditional recursion and certificate lower bound. Large trees are compressed into layer recurrences.
- [Monotone DNF](scripts/monotone.py) and [evidence](evidence/monotone.json) check the expansion, missing-row obstruction, coverage bound and scale comparisons.
- [Term budgets](scripts/terms.py) and [results](evidence/terms.json) cover all 166 nonconstant monotone functions on four bits, conditional histories and more than 2.5 million input and prefix cases on small constructions.

The [transcript audit](scripts/transcripts.py) and [results](evidence/transcripts.json) test the two probability changes in Theorem 4. The [sparse formula audit](scripts/sparse.py) and [results](evidence/sparse.json) cover 548,864 input cases for Theorem 4a. Two further exact recursions check 498 formulas with extra variables. The [replay log](evidence/replay.txt) records all nine groups.

The [literal-budget audit](scripts/literals.py) and [evidence](evidence/literals.json) cover 215,424 input cases and 16,640 comparisons across scales in Theorem 4b.

The examples use mathematical inputs. The [source ledger](SOURCES.md) identifies the conjecture, prior methods and review limits.

Optionally redraw the branching example with [figure.py](scripts/figure.py) using Matplotlib 3.10.8. The checks do not require plotting libraries.

## Editable materials

[Manuscript](paper.md) · [LaTeX source](paper.tex) · [Citation](CITATION.cff) · [Integrity manifest](SHA256SUMS)
