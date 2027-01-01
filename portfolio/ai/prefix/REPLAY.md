# Replaying the scheduling study

Use Python 3.10 or newer from this folder with assertions enabled. No network or package install is required for the main tests. The complete compiled run uses a C++17 compiler such as GCC. Temporary executables are deleted at exit.

## Core tests

```sh
python -B quickcheck.py
python -B replay.py
```

The first checks the seven-leaf example by exhaustive enumeration, prints finite bounds, evaluates the five-group coefficient (0.1754765351) and verifies all 20 positive Bernstein coefficients by exact interpolation. The second also checks all partitions through size 40, the marginal inequalities at 10,015 sizes and 314 seeded trees under six budgets. It compiles [oracle.cpp](oracle.cpp) and [exchange.cpp](exchange.cpp), recalculates the full cost records and compares all seven fields per row. Expect 219,626 records, 160 independent backward solves and 19 complete eight-leaf enumerations. The additional finite-cache replays below can extend the full run to tens of minutes on a shared machine. You can set `--compiler clang++` or use a compiler path in CXX.

Without a compiler, `python -B replay.py --portable` recomputes the finite checks and the independent Python sample and verifies every archived geometry and cost stream against its digest and summary. It skips regenerating all compiled outputs and the full local policy comparison. The two modes state what they ran.

## What is stored

The files in [evidence](evidence/) are line-oriented ASCII compressed with gzip, plus JSON summaries and proof checks. All digests inside the JSON files cover the uncompressed byte streams with LF endings. A row index is one-based in the combined eight- and twelve-job file. Within an order, positions are numbered from zero. Filenames starting with `start_` refer to stable sorting by arrival. The other files are in supplied completion order.

- Each geometry row holds the job count, an interval overlap flag, a distinct positive session flag, one path length per job, then the lower triangle of pairwise common-prefix lengths by increasing row then column, excluding the diagonal. Units are archived blocks.
- Each corresponding `_costs` row holds minimum work, best latency at minimum work, unrestricted optimum latency, least work achieving that optimum, best latency at 1% extra work, best latency at 5% extra work and latency in the given order.
- [traces.json](evidence/traces.json) groups the above results by clock, source, request count and overlap criteria. The group ending in `concurrent_distinct` requires both flags. The `over_1pct` field counts zero-slack penalties over 1% of the optimum. The `penalty_at_1` field counts any remaining penalty after allowing 1% extra work.
- [exchange.json](evidence/exchange.json) covers the deterministic local policy. Its digest is over rows of initial latency, initial work, first-step latency, first-step work, final latency, final work and number of moves. Savings and exact hits are counted only when the constrained optimum beats the minimum-work schedule.

Both C++ programs are for the nonnegative, internally consistent geometries here, with 1 to 12 jobs, positive heights at most 100,000 and integral lengths. To make individual comparisons, compile either program with `g++ -O2 -std=c++17 oracle.cpp -o oracle` or replace the source and executable names for the exchange program. Supply decompressed geometry lines on standard input. The policy never receives the oracle's answers.

## Optional checks

Use an isolated Python environment. Install [requirements.txt](requirements.txt) for the versions used in preparation. Python 3.11 or later is recommended for these versions.

```sh
python -m pip install -r requirements.txt
python -B alltrees.py
python -B draw.py
```

The optional LP check runs 22,928 small floating-point optimizations using SciPy HiGHS. It tests the finite formula for free heights and repeats the search with equal heights. The plot is rebuilt from the cost streams. The proof uses neither a floating-point solution nor the plot.

To re-extract from the pinned public files, allow about 310 MB of downloads and stream decompression of over 20 GB. The converted records are compared in memory with the distributed geometry. The fetch command uses temporary files.

```sh
python -B trace_extract.py --fetch
```

For the alternate clock and an independent direct comparison, keep local copies of both files listed in [SOURCES.md](SOURCES.md). Substitute their containing directory for DATA.

```sh
python -B trace_extract.py --source-dir DATA
python -B arrival.py --source-dir DATA
python -B check_blocks.py --source-dir DATA
```

The first two commands validate the two input SHA-256 digests and use binary searches on block IDs. The last reads records with a separate parser, checks the reported equal prefix bytes in full, and compares the next block if both paths continue. It tests 2,518,000 pair occurrences in FreeInference and 3,965,396 in Chutes, including overlaps between windows. Earlier start times are buffered in memory when restoring global order. No future-access field, prompt or model endpoint is needed.

## Equal-height checks and the unrestricted comparison

These five Python programs are included in both replay modes. They require only the standard library.

- [Sharp limit](equal_sharp.py) uses exact rational arithmetic for the 20 polynomial coefficients in Section 2 of [the supplement](HEIGHT.md). It tests 274,625 adjacent pairs, 1,300 lists, 800 integrals and 480 trees. It also tests concavity 900 times by enumerating all consecutive partitions of small instances. The last comparison uses 50-digit decimal square roots with absolute tolerance `1e-40`. See [results](evidence/equal_sharp.json). To run these checks alone use `python -B equal_sharp.py`.
- [Integer bound](equal_integer.py) recomputes the 256-cubed lower integral for the separate finite bound in Section 5 of the supplement using exact integer arithmetic. Its smallest margin exceeds 0.009. See the [certificate summary](evidence/equal_integer.json).
- [Alternative grid](equal_grid.py) checks the same grid and a second grid with different dimensions and precision. It verifies the lower witness and the sign change in the optimization. See [results](evidence/equal_grid.json).
- [Cut test](equal_cuts.py) checks rational examples, including cases with pending work at the cut, and solves the small cases by subsets. See [results](evidence/equal_cuts.json).
- [Composition recurrence](compositions.py) maximizes the cross count for each exact rank cost through size 128. It independently checks the value and ties of the unrestricted price. See [results](evidence/compositions.json).

## Several saved paths and token budgets

The replay includes [the additional checks](CACHE_TESTS.md). To isolate them, run the following commands.

~~~sh
python -B cache_replay.py
python -B cache_replay.py --sample
python -B cache_replay.py --full
~~~

The first checks generated examples. The second also verifies the 141 selected historical groups with Python. The third adds the full C++17 computation on 219,626 groups. The latter uses the CXX environment variable or g++ by default. An environment override can also be supplied by the compiler option to replay.py. All these checks are offline. Reuse of the original geometry is documented in [the source notes](SOURCES.md).
