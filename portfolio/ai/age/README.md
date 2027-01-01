[All ten studies in this series](https://github.com/JaredVogler2/Agentic_maths/tree/main/portfolio/ai) · Study 14 · Stochastic scheduling

# When does Whittle scheduling stabilize two classes of status updates?

**[Read the paper](paper.pdf) · [One-page validation](validation.pdf) · [Download the study](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/age/study.zip)**

*Jared Vogler research program · AI-assisted working paper · 1 January 2027*

Two noisy polling classes converge geometrically in the fluid model. In finite populations a second attempt per slot can change whether a cost is finite.

[Reproducibility guide](validation.md) · [Source ledger](SOURCES.md) · [AI disclosure](AI_USE.md) · [Tail conditions](tails.pdf)

## First questions for review

Check the faster-class cohort in (6), the second forced user in (U5), and the adjusted ordering in (F2). Compare the prior journal and dissertation versions.

## Study guide

A scheduler attempts to refresh a fixed fraction of devices each slot. Will the usual Whittle priority rule approach the allocation predicted by relaxing the per-slot constraint, even from a synchronized start?

**Theorem 1 in the [paper](paper.md) covers any two success probabilities strictly between zero and one.** The deterministic class allocations converge geometrically for every fixed capacity fraction, positive class split and interleaving of the two increasing unbounded score lists. For the Whittle scores, independent transmissions and strictly increasing unbounded costs, suppose each user would have finite mean age cost if attempted every slot. For all sufficiently large admissible populations the long-run expected per-user cost gap to the relaxation is at most of order $1/\sqrt N$. The bound is exponential when the relaxed cutoff splits its pivot cohort.

**The [cost supplement](TAILS.md) explains the capacity boundary.** The single-user summability condition is necessary under any policy. Under the Whittle rule it suffices for finite cost at every fixed population with at least two attempts per slot. In the fixed-population result any number of classes is allowed. The $k$th largest score has every moment of order below $\min(k,M)$ where $M$ is the number of attempts. This range is sharp. With one attempt even finite mean cost can fail. Two identical users with 50% success and cost $2^n/[(n+2)(n+3)]$ have individual always-attempt mean cost $1/3$, yet even the best shared schedule has total expected slot cost growing like the logarithm of time. In a separate example with reliabilities 1/2 and 3/4, no higher cost moment exists under the individual geometric laws, yet the large-population gap to 269/300 is exponentially small.

**Sensor example.** If each penalty grows exponentially with base $a_i>1$, the exact condition for finite expected cost under the index is $a_i(1-p_i)<1$ at every user, even for a **single** scheduled attempt. The supplement gives the argument for the [Chang, Cao and Zheng](https://arxiv.org/abs/2308.07127v2) priority rule and a matrix error-covariance version. The [independent checks](scripts/moment_checks.py) use separate models of the ranking and time evolution.

Three details matter for interpretation.

- Earlier failures can lose priority. In the example with reliabilities 1/8 and 63/64, the less reliable class receives less mass at slot 252 than its failures alone at slot 251.
- The general proof initially contracts a recent positive excess over long blocks. Theorem 2 gives a shorter bound for a different width after a transient or immediately under condition (1). Without that condition one two-slot example increases the short width by a factor of 129/128.
- The square-root lower example concerns the relaxation. A matching lower bound relative to the optimal feasible scheduler remains open here. At perfect reliability a separate example sustains a 5/126 relative gap to a feasible optimum at every replication scale.

At an interior cut the long-run guarantee can coexist with slow initial convergence. For one synchronized start, Proposition 3 bounds the distance between the class count and a binomial law by 2^(−N/10) at every slot. With 1,000 users and 95% success the distance to stationarity is still about 0.385 at slot 52. This is a single-slot count result.

For the cost condition start at (U1) and the two examples in the paper. For the allocation proof start with equations (4)–(7) and the distinction between an entirely unserved cohort and an individual left idle within a split cohort. Equations (8)–(11) give a second route to the finite-population bounds. The appendix checks direct perturbations of the longer block. This is a candidate for independent mathematical and literature review. No measured device data are used.

## Reproduce offline

Use Python 3.10 or newer, with the standard library and assertions enabled. From this directory run

    python -B quickcheck.py
    python -B replay.py

The [quick check](quickcheck.py) verifies the two-slot width increase, the slow-class displacement, the two-user cost in slot 25 and four replications of the perfect-link example. The [full replay](replay.py) took about 90 seconds on the test machine. Expect the PASS lines recorded in the [transcript](evidence/replay.txt).

- [Model](scripts/model.py) and [reference checks](scripts/checks.py) compare cohort service with a second allocation formula. The [reference results](evidence/results.json) include 432 parameter combinations, 2,334 short blocks under (1), 5,600 labelled outcomes and nine pairs of binomial bounds on separate examples.
- [Window tests](scripts/windows.py) and [independent controls](scripts/window_controls.py) add 720 cut calibrations, 440 fluid histories and 28 finite histories. The [window evidence](evidence/windows.json) includes the 15,822 fluid and 1,424 noisy long blocks. The 3,560 comparisons with a restarted deterministic trajectory use all age-tail depths.
- [Synchronized starts](scripts/transient.py) and [results](evidence/transient.json) cover 72,779 small-system transitions and four numerical profile checks. To redraw the optional figure, use Matplotlib 3.10.8 and run `python -B scripts/figure.py`.
- [Separate calculation](scripts/profile_check.py) and [evidence](evidence/profile_check.json) check another 85,255 pairs of possible failure counts, plus 80 profile cases including reliabilities approaching one.
- [Six-user checks](scripts/tail_controls.py) and [four-user checks](scripts/tail_law.py) independently compare two calculations of the no-reset probabilities. The [six-user](evidence/tail_controls.json) and [four-user](evidence/tail_law.json) records report 61,479 matched masses in total. Omitting the idle correction breaks the comparison on 184 dates.
- [Capacity tests](scripts/tail_capacity.py) and [results](evidence/tail_capacity.json) check 66 horizons against an optimizing dynamic program and 59,956 suffix bounds under two attempts.
- [Ordered moments](scripts/ordered.py) and [results](evidence/ordered.json) test the adjusted sum in 271,755 cases, including tied priorities, and a separate 58,564 examples with three distinct link probabilities. The script also checks sharpness inequalities against distributions from four identical users.
- [Source ledger](SOURCES.md) distinguishes prior results, the proposed extension and the limits of the literature search.

## Editable materials

[Manuscript](paper.md) · [LaTeX source](paper.tex) · [Citation](CITATION.cff) · [Integrity manifest](SHA256SUMS)
