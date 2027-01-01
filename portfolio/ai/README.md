# Operations research and AI

**Studies 11–20 · Jared Vogler · 1 January 2027**

[All 20 working papers](../README.md) · [Evidence and model dates](EVIDENCE.md) · [AI disclosure](AI_USE.md) · [Checksums](SHA256SUMS)

These are research candidates for independent review. Each folder includes the proposed argument, code, saved evidence, a short check and a longer replay. The one-page validation sheet identifies a first question to challenge. The study guide covers optional reconstruction from original sources.

## Choose a study

| Study | What to investigate | Downloads |
| :-- | :-- | :-- |
| **[11 · Prefix scheduling](prefix/)** | When total work must be minimal, the worst completion-time ratio grows linearly with one or two retained paths. A shared token budget of twice the longest path brings that growth down to square root. A separate 1% work allowance cut affected trace groups from 21,880 to 2,433. | [Paper](prefix/paper.pdf) · [Validation](prefix/validation.pdf) · [ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/prefix/study.zip) |
| **[12 · Memory limits for decoding](peak/)** | A single extra token can force up to about 36.34% of requests out of an optimally trimmed batch with unrestricted sharing. In a separate trace study, aggregate page counts reduced ambiguity about the need for extra memory from 21,207 batches to 187. | [Paper](peak/paper.pdf) · [Validation](peak/validation.pdf) · [ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/peak/study.zip) |
| **[13 · Speculative decoding](trees/)** | Moving a verification tree from Qwen3.5-2B to Dory 2.0 4B lost 1.544 matches per prompt against refitting. A first-choice chain came within 0.001 of the local mean on these four templates. | [Paper](trees/paper.pdf) · [Validation](trees/validation.pdf) · [ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/trees/study.zip) |
| **[14 · Status update scheduling](age/)** | Two noisy polling classes converge geometrically in the fluid model. In finite populations a second attempt per slot can change whether a cost is finite. | [Paper](age/paper.pdf) · [Validation](age/validation.pdf) · [ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/age/study.zip) |
| **[15 · Lost-sales inventory](inventory/)** | A fifth uncensored observation can raise average deployed cost by over 5% after refitting in a binary-demand example. In a separate sales-only model finer order sizes reduce the price of learning, with a plateau from sevenths through twenty-ninths in a six-period experiment. | [Paper](inventory/paper.pdf) · [Validation](inventory/validation.pdf) · [ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/inventory/study.zip) |
| **[16 · Branching inspections](inspection/)** | For independent unit-cost tests the sharp order is n / log² n on read-once AND/OR formulas. A proposed scheme for unequal test costs and a strong hardness result for almost equal prices address both Section 5 questions of Nielsen, Rohwedder and Schewior for symmetric rules. | [Paper](inspection/paper.pdf) · [Validation](inspection/validation.pdf) · [ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/inspection/study.zip) |
| **[17 · Third-attempt recovery](fallback/)** | Withholding whole task families reversed the gain from a backup rule on 2026 voice calls. The main December 28 mobile comparison gave the same stopping decision for both seed rules. Goal changes matter in interpreting apparent recoveries. | [Paper](fallback/paper.pdf) · [Validation](fallback/validation.pdf) · [ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/fallback/study.zip) |
| **[18 · Agent resource limits](gates/)** | In a robot simulation, a four-call cap tied 3–3 on held-out starting states. On the full panel, even a randomized monotone rule on calls and steps can retain at most 315.02 of 1,201 GPT-6 Astra successes on average if a Qwen fine-tune must lead by one. | [Paper](gates/paper.pdf) · [Validation](gates/validation.pdf) · [ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/gates/study.zip) |
| **[19 · Maintenance triage](triage/)** | In a 5,045-truck maintenance benchmark, a model flags 37 urgent trucks but the first 253 inspections include six. The same confusion matrix and 80 improved loss scores still allow every count from zero through 37. | [Paper](triage/paper.pdf) · [Validation](triage/validation.pdf) · [ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/triage/study.zip) |
| **[20 · Human and automated votes](calibration/)** | With task and verdict counts from a 1,472-attempt robot benchmark, a fixed list of 39 guarantees 17 recorded failures. Eleven equally likely lists guarantee 22.27 on average. Requiring twelve lowers it to 21.92. Separate tests measure what leaderboard totals conceal. | [Paper](calibration/paper.pdf) · [Validation](calibration/validation.pdf) · [ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/calibration/study.zip) |

## Where to begin

- **For an operations research seminar**, start with [the fifth inventory observation](inventory/fifth.pdf) and [the sales check](inventory/sales.pdf), the [inspection order](inspection/strong.pdf) with nearly equal test costs or [status updates](age/) with arbitrary starting ages.
- **For a systems lab**, check the [prefix tradeoff](prefix/), the [admission threshold](peak/) or [transfer across models](trees/). Each model has a distinct cost convention.
- **For reliability or evaluation**, compare [retry decisions](fallback/), [quality and resource gates](gates/), [urgent maintenance coverage](triage/) and [agreement with human votes](calibration/).

## Reviewing and citing the work

1. Read the working paper and the one-page review sheet. The guide in each folder identifies a possible falsification test, prior work and a next experiment.
2. Extract one ZIP. In that study folder run `python -B quickcheck.py`. Use the validation guide for the full reproduction environment and optional upstream data.
3. Cite the material with the exact revision and study number. The [citation file](CITATION.cff) covers these research materials. The [AI disclosure](AI_USE.md) describes how the work was developed.

These papers have not undergone independent peer review. No link implies endorsement by an institution, researcher, benchmark provider or model developer.
