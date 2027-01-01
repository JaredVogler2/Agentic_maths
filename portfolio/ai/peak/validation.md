# Reproducibility guide · Study 12

[Working paper](paper.pdf) · [One-page guide](validation.pdf) · [Code and instructions](README.md) · [Standalone ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/peak/study.zip)

## Claim for review

How many requests can a safe launch lose if a few outputs exceed their nominal lengths?

One extra token can cost about the square root of a batch with private pages. Unlimited sharing can raise the worst loss to about 36.34% of the batch. For fixed lengths, aggregate page counts can certify whether a reserve is needed.

**Example.** For 32 jobs with 16 tokens per page, one private page initially and no prompt floor, two deadlines allow losses of 5 with private prompts or 8 with unlimited sharing. With more deadlines, unlimited sharing permits 12.

## Evidence and scope

FreeInference and Chutes traces from 2026 supply request lengths and prefix relationships for 25,612 hypothetical batches of 32. A nominal memory budget is supplied per batch. Grouping by completion does not imply simultaneous service. The trace results are separate from the worst-case constructions.

In 25,612 groups, the reserve decision was ambiguous for 21,207 given lengths and budget alone and 187 with all release counts. A rule fixed from the lengths and budget reproduced the conservative decision using 12.63% of available counts.

The 2026 traces supply reconstructed simultaneous launches and the budget for each. No group required two omissions. At fixed capacity sharing cannot reduce feasibility. The count study is exploratory.

**Verification boundary.** The offline checks start from supplied derived observations. Reconstructing them from the upstream releases is a separate operation. The [study guide](README.md) and [sources](SOURCES.md) specify the inputs and available controls.

## Reproduce the calculations

Extract the ZIP and enter its study directory. Python 3.12.14 was used with assertions enabled. Both checks use the Python standard library. Optional source reconstruction and plotting may require other software as specified in the study guide.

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

1. **Try to disprove the result.** Check the integer recurrence with unrestricted sharing. Try to distinguish two trees with the same release counts and different reserves.
2. **Check the contribution.** Read the [source ledger](SOURCES.md) and seek overlapping statements, assumptions or counterexamples in revisions and unpublished manuscripts. The literature screen was selective.
3. **Develop the next test.** Run a prospective test on actual admission groups. Keep capacity fixed across policies and log the pages that remain shared at release.

[Research origin and AI use](AI_USE.md) · [Citation metadata](CITATION.cff) · [Series evidence guide](https://github.com/JaredVogler2/Agentic_maths/blob/main/portfolio/ai/EVIDENCE.md)
