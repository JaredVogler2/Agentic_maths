[All ten studies in this series](https://github.com/JaredVogler2/Agentic_maths/tree/main/portfolio/ai) · Study 14 · Stochastic scheduling

# When does Whittle scheduling stabilize two classes of status updates?

**[Read the paper](paper.pdf) · [One-page validation](validation.pdf) · [Download the study](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/age/study.zip)**

*Jared Vogler research program · AI-assisted working paper · 1 January 2027*

A global convergence argument for two noisy polling classes. A synchronized start can remain detectable long after service begins.

[Reproducibility guide](validation.md) · [Source ledger](SOURCES.md) · [AI disclosure](AI_USE.md)

## First questions for review

Check the whole-cohort identity behind (6), the nonpositive excess in every short window and the switch to a shorter local contraction. Compare against the journal and dissertation versions of prior two-class results.

## Study guide

A scheduler attempts to refresh a fixed fraction of devices each slot. Will the usual Whittle priority rule approach the allocation predicted by relaxing the per-slot constraint, even from a synchronized start?

**Theorem 1 in the [paper](paper.md) covers any two success probabilities strictly between zero and one.** The deterministic class allocations converge geometrically for every fixed capacity fraction, positive class split and interleaving of the two increasing unbounded score lists. For the Whittle scores, independent transmissions and strictly increasing unbounded costs of at most polynomial growth, the long-run expected per-user cost gap to the relaxation is at most of square-root order in inverse population. The bound is exponential when the relaxed cutoff splits its pivot cohort.

Three details matter for interpretation.

- Earlier failures can lose priority. In the example with reliabilities 1/8 and 63/64, the less reliable class receives less mass at slot 252 than its failures alone at slot 251.
- The general proof initially contracts a recent positive excess over long blocks. Theorem 2 gives a shorter bound for a different width after a transient or immediately under condition (1). Without that condition one two-slot example increases the short width by a factor of 129/128.
- The square-root lower example concerns the relaxation. A matching lower bound relative to the optimal feasible scheduler remains open here. At perfect reliability a separate example sustains a 5/126 relative gap to a feasible optimum at every replication scale.

At an interior cut the long-run guarantee can coexist with slow initial convergence. For one synchronized start, Proposition 3 bounds the distance between the class count and a binomial law by 2^(−N/10) at every slot. With 1,000 users and 95% success the distance to stationarity is still about 0.385 at slot 52. This is a single-slot count result.

Start with equations (4)–(7) and the distinction between an entirely unserved cohort and an individual left idle within a split cohort. Equations (8)–(11) give a second route to the finite-population bounds. The appendix checks direct perturbations of the longer block. This is a candidate for independent mathematical and literature review. No measured device data are used.

## Reproduce offline

Use Python 3.10 or newer, with the standard library and assertions enabled. From this directory run

    python -B quickcheck.py
    python -B replay.py

The [quick check](quickcheck.py) verifies the two-slot width increase, the slow-class displacement and four replications of the perfect-link example. The [full replay](replay.py) took about 70 seconds on the test machine. Expect the PASS lines recorded in the [transcript](evidence/replay.txt).

- [Model](scripts/model.py) and [reference checks](scripts/checks.py) compare cohort service with a second allocation formula. The [reference results](evidence/results.json) include 432 parameter combinations, 2,334 short blocks under (1), 5,600 labelled outcomes and nine pairs of binomial bounds on separate examples.
- [Window tests](scripts/windows.py) and [independent controls](scripts/window_controls.py) add 720 cut calibrations, 440 fluid histories and 28 finite histories. The [window evidence](evidence/windows.json) includes the 15,822 fluid and 1,424 noisy long blocks. The 3,560 comparisons with a restarted deterministic trajectory use all age-tail depths.
- [Synchronized starts](scripts/transient.py) and [results](evidence/transient.json) cover 72,779 small-system transitions and four numerical profile checks. To redraw the optional figure, use Matplotlib 3.10.8 and run `python -B scripts/figure.py`.
- [Separate calculation](scripts/profile_check.py) and [evidence](evidence/profile_check.json) check another 85,255 pairs of possible failure counts, plus 80 profile cases including reliabilities approaching one.
- [Source ledger](SOURCES.md) distinguishes prior results, the proposed extension and the limits of the literature search.

## Editable materials

[Manuscript](paper.md) · [LaTeX source](paper.tex) · [Citation](CITATION.cff) · [Integrity manifest](SHA256SUMS)
