# Reproduction guide

The aggregate proof check runs offline. Reconstructing the local data-dependent bounds is separate. The separate source checks below require the Python packages pinned in [requirements.txt](requirements.txt) and an internet connection for retrieval. The optimization searches are optional and can find different equally valid witnesses.

## Reconstruct from pinned public records

~~~sh
python -m pip install -r requirements.txt
python -B arena/extract_arena.py --fetch
python -B extract.py --fetch
python -B draw.py
~~~

The first converter reads 17 Parquet files from the fixed Soft-Elo revision, approximately 38 MB. It checks the release checksums and reconstructs both published shared ID lists from the per-judge eligibility flags. It checks orientation, unique sources in each panel, the matched preferences and every derived aggregate. The second reads two MT-Bench Parquet files, checks their digests and compares both full response records on every matched row. Neither tool saves or prints response text. A local cache also works via `--source-dir PATH` instead of `--fetch`. Supply the Soft-Elo directory with its original data and subsets subdirectories, or the MT-Bench directory containing the original Parquet files. Only the final drawing command rewrites the figure PDFs.

## Decode the evidence

Every Arena aggregate refers to an all-judge intersection. There are no source IDs in the tables. Labels order models lexicographically. Judge indices follow the header of the corresponding point table.

- The ties, raw and direction tables have one row per unordered pair. The first two columns are candidates and n is battles. Subsequent entries count **quarter points for the first candidate**. The lo and hi columns sum per-battle minima and maxima. The named judge columns sum that judge's awards.
- Pattern files count tuples of **quarter points** for the automated judges. Parse the tuple as a string so leading zeroes survive. Agreement files count the masks of judges matching the human choice. Bit zero denotes the first judge. Agreement and disagreement use the primary recoding of weak votes to ties. A mask of zero means none match.
- The selection files list chosen judges and a vector of attainable half-point totals in sorted pair order. Frontier rows contain the two zero-based model indices, human half points for the first endpoint, number of battles and triples of attainable half points, minimum errors and maximum errors. These functions are recomputed from the source records. They do not require any particular judge assignment to be released.
- The four [weak-vote witnesses](evidence/weak_panels.json) use quarter-point totals per pair in sorted order. [weak.py](arena/weak.py) checks all attainable sums by Boolean polynomial multiplication, verifies candidate balances and rules out all smaller groups by common cuts.
- The loss witnesses give one price per candidate and one attainable half-point sum per pair. Keys ending in 1 denote minimum error and those ending in -1 denote maximization through the negative objective. The small group is the same group named in the selection witness. The all group permits every available judge.
- The summary records unnormalized point distance. Threshold rows give the largest retained fraction at zero or 1% tolerance. Their last column is the tolerated error. Mixture certificates give rational weights on judges and on subsets of the ordered models. All archived fractions use integer or numerator/denominator strings.
- Historical scores contain one row per question, turn and pair. W and L are a win and a loss for the first named candidate. T is a tie and I an inconsistent automated judgment. The last columns are the human counts for win, tie, loss. In the witness file a positive number moves half a point per changed call from the first named candidate to the second. The flows file gives explicit feasible first-endpoint awards for each sensitivity test.

## Common histograms and the shared vote rule

The [interval checker](arena/disagreement.py) tests all eight endpoint assignments with a subset-sum argument and a bit-set calculation. The [histogram certificate](evidence/histogram.json) gives human tie totals in sorted candidate order, integer prices and a scale. Its edge rows list first-candidate losses, ties and wins, then local minimum and maximum disagreements and the largest scaled width minus prices. The [offline check](arena/histogram.py) checks feasibility of the counts by bit sets, verifies score and tie constraints, totals the price bound and verifies the interval. Recomputing the human tie counts, each local disagreement extremum and the local price maximum requires the original records.

[Signature data](evidence/signature.json) and [common tolerance](evidence/common.json) give rational outputs in sorted oriented pattern order and prices in sorted candidate order, with 100K first when both panels are present. The [exact calculation](arena/signature.py) checks the minimum panel size under the tie convention and all nine randomized rule objectives. The optional searches below write alternate JSON certificates inside the arena directory and leave the archived evidence unchanged. The second search lifts a numerical solution to rational form using binding margin rows and equality of the two scaled distances. The reported value is certified by the lower bound even if another solver finds a different basis.

~~~sh
python -B arena/find_signature.py
python -B arena/find_common.py
python -B arena/histogram.py --source-dir /path/to/SoftElo
python -B arena/direct_raw.py /path/to/SoftElo
~~~

The two original-data retests require a local copy of the pinned Soft-Elo files, including data and subsets. The histogram test can instead fetch them with the option `--fetch`. The [alternative script](arena/direct_raw.py) reads the 17 files, assembles each matched panel from published IDs, checks each orientation and accumulates price terms directly from the individual votes. It verifies the unconstrained, exact-match, combined and minimax calculations without using the aggregate CSV files or rebuilding a linear program. All tolerance comparisons refer to the distance between expected point totals and observed human totals. The expectation precedes the absolute value.

## Optional searches

~~~sh
python -B arena/discover.py
python -B arena/threshold.py
python -B arena/find_selection.py
python -B arena/search_loss.py
python -B search_witness.py
~~~

These search for blend witnesses, contamination thresholds, smallest feasible committees, disagreement extrema and MT-Bench witnesses respectively. The fourth script solves eight sparse integer programs and can take several minutes. Different solver versions may return different assignments or bases. The release check uses the archived witnesses with exact arithmetic, including the one-vote correction in the 140K case. It does not use the solver's optimality flag.

## Independent retests

For the disagreement endpoints we first used a count model with one choice variable per candidate pair, human verdict, available verdict set and selected outcome. We retested with an alternative formulation that enumerates the achievable sums within each pair, then chooses one entry from each pair's frontier. The results coincided. The proof bounds then ruled out better integer solutions. The archived search uses the second formulation. Other controls include a bit-set sum versus a direct interval calculation, an exhaustive small-panel enumeration for the flow algorithm, and a second direct enumeration of 9,261 ballot tables. The historical analysis cross-checks subset inequalities against a separate augmenting-path implementation.

This is internal reproduction within one AI-assisted project. Independent external peer review is pending.
