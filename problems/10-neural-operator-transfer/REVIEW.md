# Verification guide for randomized model selection

[Manuscript](selection.pdf) · [LaTeX](selection.tex) · [Prior note](UNCERTAINTY.md) · [External review](external/START.md) · [Sources](SOURCES.md) · [Research log](README.md)

**28 December 2026 UTC.** The mathematical question concerns improvement on every allowed realization of one measured performance table. The comparator can choose a fixed model after seeing that table. It faces the same systems and the same scores as the lottery. One draw selects one model. The system can respond to the probabilities but cannot respond to the draw.

## Review the claims

| Claim | Suggested check | Limit |
|---|---|---|
| Theorem 1 | For each comparator and challenged row, check the clipping formula at all ties and at both ends. A second candidate requires a strict ordering of two lower endpoints, hence contributes at most once per unordered pair. | The bound counts rows before deduplication. Tightness of that count is open. |
| Propositions 2–3 | Expand the minimum of four linear expressions. Test the two opposite endpoint choices for two models, then the two endpoints and midpoint in the three-model example. | Rankings stay constant **within** each system. The identities of the worst systems may change. |
| Theorem 4 | Check that the recession cone rules out zero scale and that the multiplier equality has the sign of the minimization objective. For the segment and box example check the stated dual weights on all columns. | This assumes independent choices of row polytopes. The general LP has an analytic derivation. The [joint-score audit](POLYTOPES.md) checks 40 two-system instances and 16 full benchmark games. |
| Tables 1–2 | Compare rational policies and dual upper bounds against both constructions, and separately check the adverse table at each policy using normalized variables. | The perturbation radii are sensitivity assumptions. The system collection has five members and both regimes use real test scores. |
| Section 5.3 | Enumerate all 512 complete endpoint tables and check the two adverse tables with rational arithmetic. | The three-model example renormalizes the panel after restricting columns. It needs a separate certificate from the ten-model games. |

An internal reader rechecked the endpoint threshold, piecewise signs and dual formulation and suggested the unordered-pair count. Internal reviews can share errors. The [prior study](https://github.com/JaredVogler2/Agentic_maths/tree/780f1a292dd7b9de188add0c46b0fcc3ef0190be/problems/10-neural-operator-transfer) has already been public. AI agents performed the analysis, implementation, literature checks and writing. Before submission, human authors need to validate the proofs and data terms, examine closely related work, establish authorship and contributions, and confirm funding, competing interests and venue disclosure requirements. No submission has been made.

## Reproduce offline

Run in this directory with Bash and Python 3.12, assertions enabled. These first checks need only the standard library. No output from diff means the replay matches.

```bash
set -euo pipefail
python3 -B scripts/reduced.py | diff -u results/reduced.txt -
python3 -B scripts/three_systems.py | diff -u results/three_systems.txt -
```

[reduced.py](scripts/reduced.py) builds the shorter game from the [integer scores](results/panel.csv) and checks each [archived certificate](results/uncertain.json) at its policy. It also reconstructs the earlier upper witnesses using [uncertain.py](scripts/uncertain.py). Both use the earlier bounds and experiment definitions. The [log](results/reduced.txt) gives all 16 full-box results, the separate endpoint test, exact small examples and 1,200 reproducible synthetic comparisons. The one-system and two-model subsets overlap. The [three-system test](scripts/three_systems.py) is standalone.

With NumPy and SciPy installed, `bash external/replay.sh` also solves the [joint-score LP](scripts/polytope_audit.py) and compares the original 1,270 adversary programs and endpoint checks with the integer panel. The optional source comparison below independently checks the transcription.

## Compare against both sources and a separate optimization

The project JSON is pinned to a revision, the source paper to arXiv version 2. Table 1 was converted with Poppler's layout option. The checker compares the reported decimal strings as rational numbers. The digest of the PDF used here was `042ce7adc8444587957b1253ccea6d625497af2af0068052b34b3ac94992853b`. Regenerated PDFs and other text extraction versions may change the layout. Check the table manually if that happens. The JSON digest is enforced by the parser. The final numerical comparison uses NumPy 2.3.5 and SciPy 1.17.0.

```bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
d=$(mktemp -d)
curl -fsSL https://raw.githubusercontent.com/realpdebench/realpdebench.github.io/0e0e8e0dc01876cef7a284b7e734d5e5615cb791/docs/assets/data/benchmark_results.json -o "$d/bench.json"
curl -fsSL https://arxiv.org/pdf/2601.01829v2 -o "$d/hu.pdf"
sha256sum "$d/hu.pdf" "$d/bench.json" results/panel.csv
pdftotext -layout "$d/hu.pdf" "$d/hu.txt"
python3 -B scripts/reduced.py --sources "$d/bench.json" "$d/hu.txt" > "$d/check"
head -n 1 "$d/check"
tail -n +2 "$d/check" | diff -u results/reduced.txt -
python3 -B scripts/uncertain.py "$d/bench.json" results/uncertain.json | diff -u results/uncertain.txt -
python3 -B scripts/check_uncertain.py "$d/bench.json" | diff -u results/check_uncertain.txt -
```

All 100 RMSEs agreed. The separate [normalized programs](scripts/check_uncertain.py) checked the adversary at the 16 specified policies across 1,270 programs. The exact dual inequalities establish policy optimality. The JSON SHA-256 is `22c12e235d7335668787055757e287cf5137e3021c0220e0c8721c7a3fbc5811`. The extract SHA-256 is `faf698c932df3f146cf58d491c955a1df91d609497711738e2854f1922ba203f`.

## Rebuild the paper

The bibliography and TikZ figure are inline. The reference build uses pdfTeX 1.40.26, TeX Live 2025/dev on Debian with Latin Modern and the packages named in the preamble. The fixed date permits a byte comparison between clean builds in that environment. Other package versions may change the bytes.

```bash
set -euo pipefail
out=$(mktemp -d)
export SOURCE_DATE_EPOCH=1798416000 FORCE_SOURCE_DATE=1
for pass in 1 2 3; do
  pdflatex -no-shell-escape -halt-on-error -interaction=nonstopmode \
    -output-directory="$out" selection.tex >"$out/pass-$pass.log"
done
cmp selection.pdf "$out/selection.pdf"
pdfinfo "$out/selection.pdf"
pdftoppm -png -scale-to 980 "$out/selection.pdf" "$out/page"
```

Two clean builds matched. Inspect the sign reversal on page 4, both tables on page 6, and the reference links on page 8.
