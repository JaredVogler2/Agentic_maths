# Reproducibility guide · Study 11

[Working paper](paper.pdf) · [One-page guide](validation.pdf) · [Code and instructions](README.md) · [Standalone ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/prefix/study.zip)

## Claim for review

How much delay can a scheduler incur by refusing all repeated work when it retains only the last request path?

The sharp worst ratio grows as 0.1835 times n and is computable from at most three integer triples. At equal depths the worst ratio divided by the square root of n has a sharp limit of about 0.1754765351. Any fixed positive extra-work allowance bounds the ratio.

**Example.** Seven leaves split into groups of 4, 2 and 1 give total delay 210,032 at minimum work versus 110,039 unrestricted. The ratio 1.908705 approaches the sharp value 21/11 as the long tails grow.

## Evidence and scope

The 2026 Harvard Madsys release supplies two prefix traces. The primary experiment groups consecutive completions in eights. A second analysis uses arrival order. Requests in a group are treated as ready together and the retained prefix starts empty. The loss is measured in modeled block work and completion cost.

Checks cover 215,307 partitions through size 40, 20 exact polynomial coefficients and 20,772 cut comparisons after pruning. Across 105,420 groups of eight in two 2026 traces, allowing 1% extra work cuts the number with a latency penalty from 21,880 to 2,433.

This is a serial offline cost model with one retained path. The traces supply shapes. Actual queueing, multiple resident paths, decoding and device latency could change the operational effect.

**Verification boundary.** The offline checks start from supplied derived observations. Reconstructing them from the upstream releases is a separate operation. The [study guide](README.md) and [sources](SOURCES.md) specify the inputs and available controls.

## Reproduce the calculations

Extract the ZIP and enter its study directory. Python 3.12.14 was used with assertions enabled. The quick check uses only Python. Full replay uses a C++17 compiler. A Python-only subset is available with `python -B replay.py --portable`.

```sh
python -B quickcheck.py
python -B replay.py
```

Compare the [short output](checks/quickcheck.txt) and [full output](checks/replay.txt). The project ran both in fresh copies and checked that the files were unchanged. Exact rational decisions, floating-point illustrations and proof arguments have distinct roles. A successful run tests the supplied instances and implementation. It cannot establish an unrestricted proof or novelty.

On systems with GNU Coreutils, the following checks every file in the extracted directory against its recorded SHA-256 digest, apart from the manifest itself.

```sh
sha256sum -c SHA256SUMS
```

The [manuscript](paper.md) and [editable LaTeX](paper.tex) accompany the PDF. To rebuild the typeset manuscript locally, compile the LaTeX twice with XeLaTeX from the study folder. The edition uses Noto Serif, Noto Sans, Latin Modern Math and DejaVu Sans Mono.

## Open research questions

1. **Try to disprove the result.** Check the three-triple reduction and the limiting coefficient for equal path lengths. Compare the exact solution with the exchange rule where local improvement stops early.
2. **Check the contribution.** Read the [source ledger](SOURCES.md) and seek overlapping statements, assumptions or counterexamples in revisions and unpublished manuscripts. The literature screen was selective.
3. **Develop the next test.** Hold a ready set and cache capacity fixed on a replay server. Measure completion time, tail latency and prefill work under three work allowances. Analyze arrivals separately.

[Research origin and AI use](AI_USE.md) · [Citation metadata](CITATION.cff) · [Series evidence guide](https://github.com/JaredVogler2/Agentic_maths/blob/main/portfolio/ai/EVIDENCE.md)
