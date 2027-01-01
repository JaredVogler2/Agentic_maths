# Reproducibility guide · Study 13

[Working paper](paper.pdf) · [One-page guide](validation.pdf) · [Code and instructions](README.md) · [Standalone ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/trees/study.zip)

## Claim for review

Which verification tree guarantees the most matched greedy tokens when rank frequencies are known but dependence across positions is unknown?

A first-exit linear program gives the sharp adverse depth. An optimal static tree uses an additive penalty threshold. The price of assuming independence can approach the smaller of the node budget and horizon.

**Example.** With 25 nodes and five first labels, the independence-optimal chain guarantees 1/3 matched tokens. Extending five chains to depth five guarantees 11/3 with the same rank frequencies.

## Evidence and scope

In January 2027 the project ran two pinned 2026 Qwen3.5 checkpoints on the same 512 generated prompts. Greedy target ranks were recorded at six positions even past a rejection. No serving kernel or realized latency was measured.

On 512 matched prompts, 508 six-position rank strings changed between Qwen3.5 sizes. Within templates, the robust tree transferred from the other size lost 70 comparisons and tied 10. Tests include 4,732 direct full-path programs.

The proof uses uncensored path ranks and equal node costs. The matched probe covers two small 2026 checkpoints in one family and four synthetic templates. It measures no latency gain.

**Verification boundary.** The replay uses the frozen rank tables, including the 2B repeat. Recomputing the ranks requires the pinned public checkpoints. The independent last-query checks share the text backbone. See [regeneration instructions](README.md).

## Reproduce the calculations

Extract the ZIP and enter its study directory. Python 3.12.14 was used with assertions enabled. The quick check uses only Python. For full replay, install the versions in [requirements.txt](requirements.txt) in an isolated environment. The replay uses saved ranks. Optional checkpoint regeneration has separate dependencies and hardware requirements.

```sh
python -B quickcheck.py
python -m pip install -r requirements.txt
python -B replay.py
```

Compare the [short output](checks/quickcheck.txt) and [full output](checks/replay.txt). The project ran both in fresh copies and checked that the files were unchanged. Exact rational decisions, floating-point illustrations and proof arguments have distinct roles. A successful run tests the supplied instances and implementation. It cannot establish an unrestricted proof or novelty.

On systems with GNU Coreutils, the following checks every file in the extracted directory against its recorded SHA-256 digest, apart from the manifest itself.

```sh
sha256sum -c SHA256SUMS
```

The [manuscript](paper.md) and [editable LaTeX](paper.tex) accompany the PDF. To rebuild the typeset manuscript locally, compile the LaTeX twice with XeLaTeX from the study folder. The edition uses Noto Serif, Noto Sans, Latin Modern Math and DejaVu Sans Mono.

## Open research questions

1. **Try to disprove the result.** Independently solve a full-path problem with missing outgoing ranks. Check the center order used under drift and whether a serving backend must include earlier siblings.
2. **Check the contribution.** Read the [source ledger](SOURCES.md) and seek overlapping statements, assumptions or counterexamples in revisions and unpublished manuscripts. The literature screen was selective.
3. **Develop the next test.** Prespecify disjoint workload families and calibration sizes. Recompute decisions on a different draft architecture and measure verified depth and elapsed time under the same scheduler. Include failures of transfer.

[Research origin and AI use](AI_USE.md) · [Citation metadata](CITATION.cff) · [Series evidence guide](https://github.com/JaredVogler2/Agentic_maths/blob/main/portfolio/ai/EVIDENCE.md)
