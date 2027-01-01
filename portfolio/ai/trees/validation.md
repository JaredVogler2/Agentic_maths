# Reproducibility guide · Study 13

[Working paper](paper.pdf) · [One-page guide](validation.pdf) · [Code and instructions](README.md) · [Standalone ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/trees/study.zip)

## Claim for review

Which verification tree guarantees the most matched greedy tokens when rank frequencies are known but dependence across positions is unknown?

A first-exit linear program gives the sharp adverse depth. An optimal static tree uses an additive penalty threshold. The price of assuming independence can approach the smaller of the node budget and horizon.

**Example.** With 25 nodes and five first labels, the independence-optimal chain guarantees 1/3 matched tokens. Extending five chains to depth five guarantees 11/3 with the same rank frequencies.

## Evidence and scope

The January 2027 runs recorded six successive greedy-path ranks after an anchor on two Qwen3.5 models and the December 22 Dory 2.0 release. The synthetic panel uses 512 identical user messages. A cross-family comparison changes tokenization, draft, wrapper and target. The rank tests have no throughput or accuracy measurement. A separate analysis uses recorded RWKV times on 160 prompts.

On 512 synthetic prompts, moving the Qwen3.5-2B tree to Dory 2.0 4B cost 1.544 matches on average against a local fit. Transfer won 3 settings, tied 20 and lost 17. Even the most favorable training ties left a mean loss of 0.619.

Four templates, six positions and equal node costs. A single template accounts for 87% of the loss. An unfitted first-choice chain came within 0.001 of the mean after refitting on Dory. The study measures no serving speed or answer quality.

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

1. **Try to disprove the result.** Inspect the shift-total root choices and the most favorable optima in hindsight. Recheck the rank labels independently of the first-exit calculation.
2. **Check the contribution.** Read the [source ledger](SOURCES.md) and seek overlapping statements, assumptions or counterexamples in revisions and unpublished manuscripts. The literature screen was selective.
3. **Develop the next test.** Repeat the test on another problem family and measure end-to-end verification time. Retain the first-choice chain and impose any mandatory sibling rule.

[Research origin and AI use](AI_USE.md) · [Citation metadata](CITATION.cff) · [Series evidence guide](https://github.com/JaredVogler2/Agentic_maths/blob/main/portfolio/ai/EVIDENCE.md)
