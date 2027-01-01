# Operations research and AI

**Studies 11–20 · Jared Vogler · 1 January 2027**

[All 20 working papers](../README.md) · [Evidence and model dates](EVIDENCE.md) · [AI disclosure](AI_USE.md) · [Checksums](SHA256SUMS)

These are research candidates for independent review. Each folder includes the proposed argument, code, saved evidence, a short check and a longer replay. The one-page validation sheet identifies a first question to challenge. The study guide covers optional reconstruction from original sources.

## Choose a study

| Study | What to investigate | Downloads |
| :-- | :-- | :-- |
| **[11 · Prefix scheduling](prefix/)** | Minimum-work scheduling can inflate total completion time linearly in workload size. A 1% allowance cut the affected trace groups from 21,880 to 2,433. | [Paper](prefix/paper.pdf) · [Validation](prefix/validation.pdf) · [ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/prefix/study.zip) |
| **[12 · Memory limits for decoding](peak/)** | One extra token can displace about the square root of a batch. Sharp prompt thresholds limit the loss to one or two requests. | [Paper](peak/paper.pdf) · [Validation](peak/validation.pdf) · [ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/peak/study.zip) |
| **[13 · Speculative decoding](trees/)** | A tree can improve the guaranteed number of verified tokens while losing observed matches. Even a small local refit helped in a matched two-size experiment. | [Paper](trees/paper.pdf) · [Validation](trees/validation.pdf) · [ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/trees/study.zip) |
| **[14 · Status update scheduling](age/)** | Two noisy polling classes converge geometrically in the fluid model. In finite populations a second attempt per slot can change whether a cost is finite. | [Paper](age/paper.pdf) · [Validation](age/validation.pdf) · [ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/age/study.zip) |
| **[15 · Lost-sales inventory](inventory/)** | For a specified four-value history and a two-period lead, any nonnegative fifth observation reverses the choice between constant orders and projected inventory after refitting. The pattern occurred for 12 of 7,422 eligible warehouse items. | [Paper](inventory/paper.pdf) · [Validation](inventory/validation.pdf) · [ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/inventory/study.zip) |
| **[16 · Branching inspections](inspection/)** | For independent unit-cost tests the sharp order is n / log² n on read-once AND/OR formulas. A proposed scheme for unequal test costs and a strong hardness result for almost equal prices address both Section 5 questions of Nielsen, Rohwedder and Schewior for symmetric rules. | [Paper](inspection/paper.pdf) · [Validation](inspection/validation.pdf) · [ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/inspection/study.zip) |
| **[17 · Third-attempt recovery](fallback/)** | Pairwise reports can leave a third attempt undecided. On 2026 voice data, withholding each task family before choosing backups changed a net gain of 3.75 to a loss of 1.25. | [Paper](fallback/paper.pdf) · [Validation](fallback/validation.pdf) · [ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/fallback/study.zip) |
| **[18 · Agent resource limits](gates/)** | A voice benchmark comparison reverses under a quality rule, across every admissible assignment of the missing links. | [Paper](gates/paper.pdf) · [Validation](gates/validation.pdf) · [ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/gates/study.zip) |
| **[19 · Maintenance triage](triage/)** | Given the same error ceilings, keeping all five forecasts linked to each engine cuts the worst total from 488 to 401 missed cases. Full quartile histograms cut it to 99. | [Paper](triage/paper.pdf) · [Validation](triage/validation.pdf) · [ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/triage/study.zip) |
| **[20 · Human and automated votes](calibration/)** | Matching human summaries can conceal 300 to 918 differing choices among 1,530 comparisons in a 2026 legal reasoning benchmark under the stated constraints. | [Paper](calibration/paper.pdf) · [Validation](calibration/validation.pdf) · [ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/calibration/study.zip) |

## Where to begin

- **For an operations research seminar**, start with [the fifth inventory observation](inventory/fifth.pdf) and [the sales check](inventory/sales.pdf), the [inspection order](inspection/strong.pdf) with nearly equal test costs or [status updates](age/) with arbitrary starting ages.
- **For a systems lab**, check the [prefix tradeoff](prefix/), the [admission threshold](peak/) or [transfer across model sizes](trees/). Each model has a distinct cost convention.
- **For reliability or evaluation**, compare [retry decisions](fallback/), [quality and resource gates](gates/), [urgent maintenance coverage](triage/) and [agreement with human votes](calibration/).

## Reviewing and citing the work

1. Read the working paper and the one-page review sheet. The guide in each folder identifies a possible falsification test, prior work and a next experiment.
2. Extract one ZIP. In that study folder run `python -B quickcheck.py`. Use the validation guide for the full reproduction environment and optional upstream data.
3. Cite the material with the exact revision and study number. The [citation file](CITATION.cff) covers these research materials. The [AI disclosure](AI_USE.md) describes how the work was developed.

These papers have not undergone independent peer review. No link implies endorsement by an institution, researcher, benchmark provider or model developer.
