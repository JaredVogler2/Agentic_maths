# Operations research, industrial engineering and AI

**Jared Vogler · 20 AI-assisted working papers · 1 January 2027**

The materials are open for independent verification and academic collaboration. The papers present proposed results. Publication priority and external review remain open.

| Series | Research areas | Review materials |
| --- | --- | --- |
| **[Studies 11–20](ai/)** | Inference scheduling, agent reliability, model evaluation, polling, lost sales, inspection and maintenance | [Evidence and model dates](ai/EVIDENCE.md) · [AI use](ai/AI_USE.md) · [Checksums](ai/SHA256SUMS) |
| **[Studies 01–10](#studies-01-to-10)** | Production, queues, reliability, appointment scheduling and selection theory | [Contributions](AUTHORSHIP.md) · [Checksums](SHA256SUMS) |

Each study has a paper, a one-page validation record, an editable manuscript and a downloadable ZIP. The original ten studies and their archive checksums are unchanged.

## Studies 01 to 10

### Operations research and industrial engineering

**Jared Vogler · 10 working papers · 31 December 2026**

This first series is open for independent review and academic collaboration. Each study presents a proposed result, a worked example and reproducible evidence. Open a **study title** for the research question, assumptions and the first proof step to challenge. The **validation** links open one-page summaries. Each **ZIP** contains a standalone copy of one study.

| No. | Study | Proposed contribution | Files |
| --- | --- | --- | --- |
| 01 | **[Bucket brigades](brigades/)** | Eventual periodicity for teams ordered by decreasing speed, including ties. | [Paper](brigades/paper.pdf) · [Validation](brigades/validation.pdf) · [ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/brigades/study.zip) |
| 02 | **[Waiting-time bounds](queues/)** | A comparison that fails at steps 6–25 but holds in steady state. | [Paper](queues/paper.pdf) · [Validation](queues/validation.pdf) · [ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/queues/study.zip) |
| 03 | **[Parallel-system reliability](parallel/)** | Integer-rate examples at 21 components and at 34 with equal total hazard. | [Paper](parallel/paper.pdf) · [Validation](parallel/validation.pdf) · [ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/parallel/study.zip) |
| 04 | **[Markov-modulated queues](modulation/)** | Proposed state thresholds for workload reversals in light traffic. | [Paper](modulation/paper.pdf) · [Validation](modulation/validation.pdf) · [ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/modulation/study.zip) |
| 05 | **[Component importance](runs/)** | Proposed first reversal length and the effect of uncertainty on the ranking. | [Paper](runs/paper.pdf) · [Supplement](runs/supplement.pdf) · [Validation](runs/validation.pdf) · [ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/runs/study.zip) |
| 06 | **[Deteriorating jobs](deterioration/)** | An exact scheduling rule for a family of arithmetic progressions. | [Paper](deterioration/paper.pdf) · [Validation](deterioration/validation.pdf) · [ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/deterioration/study.zip) |
| 07 | **[Appointment schedules](appointments/)** | A single switch between two sequences at a cost ratio near 4.00836. | [Paper](appointments/paper.pdf) · [Validation](appointments/validation.pdf) · [ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/appointments/study.zip) |
| 08 | **[Processor sharing](sharing/)** | An exact integer-weight target for approximating strict priority. | [Paper](sharing/paper.pdf) · [Validation](sharing/validation.pdf) · [ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/sharing/study.zip) |
| 09 | **[Tandem queues](tandem/)** | Two changes of preferred station along either axis in the same queue. | [Paper](tandem/paper.pdf) · [Validation](tandem/validation.pdf) · [ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/tandem/study.zip) |
| 10 | **[Planar Lipschitz selections](rain/)** | A proposed sharp four-site factor that depends on the allowed directions. | [Paper](rain/paper.pdf) · [Validation](rain/validation.pdf) · [ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/rain/study.zip) |

### Checks for Studies 01 to 10

The project reproduced **10 worked examples and 63 computational checks**, including regeneration of the field illustration for Study 10. Study 05 also includes a separate sensitivity analysis. For inputs, assumptions and exact outputs, follow the validation record on the study page.

These AI-assisted working papers have not undergone independent peer review. Reproduction tests the supplied implementation and evidence. It leaves open the general proofs, novelty and practical significance. The note numbers in each PDF follow the original archive and differ from the portfolio numbers.

### Reviewing a study in the first series

1. Read the one-page summary and try its worked example. Download the ZIP, extract it and run `python quickcheck.py` in the study directory. The example uses only the Python standard library.
2. Use the study’s `validation.md` for the full replay, assumptions and saved outputs. Each archive includes the paper, editable LaTeX, source notes, verification code and an integrity manifest.
3. Compare the proposal with prior work and identify any missing hypotheses or counterexamples. Academic leads are welcome to discuss independent verification and development of a manuscript.

[Contribution and AI disclosure](AUTHORSHIP.md) · [Citation metadata](CITATION.cff) · [Archive checksums](SHA256SUMS) · [Jared Vogler](https://github.com/JaredVogler2)
