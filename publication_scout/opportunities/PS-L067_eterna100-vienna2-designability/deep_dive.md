# PS-L067 deep dive — Eterna100/Vienna 2 designability

Date: 2026-10-05
Run: research/run-2026-10-05-0018-psl067

## 1. Frozen statement and statement-fidelity check

The intake statement was not faithful enough to support a compute pilot. It combined:

1. the 19 Eterna100-V1 targets reported as unsolved by automated methods under ViennaRNA 1.x-era conditions;
2. the 19 modified Eterna100-V2 puzzles created so the benchmark would be compatible with ViennaRNA 2; and
3. the 18 original Eterna100 structures for which Zhou et al. provide formal undesignability certificates under the Turner model.

Those are different target sets and criteria. The current executable question therefore cannot be “settle the 19 residual Eterna100 targets under Vienna 2” until the exact target IDs, engine version, parameter file, dangles setting, and criterion (unique MFE, non-unique MFE, or ensemble probability) are frozen.

## 2. Prior-art / openness audit

| step | done? | source checked (2026-10-05) | finding |
|---|---|---|---|
| source posing the benchmark | yes | Koodli et al., bioRxiv DOI 10.1101/2021.08.26.457839, v2 | The paper distinguishes Eterna100-V1 from Eterna100-V2 and describes 19 modified puzzles for ViennaRNA 2. |
| exact engine definition | yes | eternagame/eterna100-benchmarking README | V1 is ViennaRNA 1.8.5 / Turner 1999 / dangles=1; V2 is ViennaRNA 2.1.9 or 2.6.4 / Turner 2004 / dangles=2. The README warns that a hybrid parameter/dangles setup is neither benchmark. |
| original formal undesignability result | yes | Zhou, Tang, Mathews & Huang, arXiv:2402.17206 | 18 Eterna100 puzzles are reported as undesignable with 24 unique minimal undesignable motifs; the work also reports 663 ArchiveII native structures with undesignable motifs. |
| current design algorithms | yes | Zhou, Mathews & Huang, arXiv:2603.02283 | FastDesign reports state-of-the-art Eterna100 performance for both MFE- and ensemble-oriented metrics. |
| current ensemble/designability work | yes | Zhou, Mathews & Huang, arXiv:2602.13610 | Probabilistic bounds are applied to Eterna100 and ArchiveII; ensemble designability is treated as a distinct problem. |
| independent current competitor | yes | Cazenave, arXiv:2606.07562 | Montparnasse reports solving all 100 Eterna100-V1 puzzles, but this does not by itself settle the V2 or formal-undesignability criteria. |
| benchmark repository/data | yes | eternagame/eterna100-benchmarking; Eterna collections 11331936 and 13874495 | Public benchmark files and a separate Vienna 2 collection are available. |
| recent collision / negative result | yes | Koodli v2 + benchmark README + current 2026 papers | The stated 19-target residual is not a single open target. The likely intended V2 set is explicitly redesigned for Vienna 2, while the 18-proof result concerns original structures. |

Source URLs:

- https://www.biorxiv.org/content/10.1101/2021.08.26.457839v2
- https://daslab.stanford.edu/assets/pdfs/Koodli_et_al_Eterna100V2_bioRxiv_2025.pdf
- https://github.com/eternagame/eterna100-benchmarking
- https://eternagame.org/collections/11331936
- https://eternagame.org/collections/13874495
- https://arxiv.org/abs/2402.17206
- https://arxiv.org/abs/2603.02283
- https://arxiv.org/abs/2602.13610
- https://arxiv.org/abs/2606.07562

Openness label: PRIOR_ART_COLLISION for the current lead statement; the broader exact classification problem remains OPENNESS_UNCONFIRMED until a corrected target table is frozen.

## 3. Feasibility and compute decision

No RNAfold/RNAsubopt pilot was launched. The governing brief requires novelty/statement fidelity before spending a work block or CPU time. A pilot on the current lead would risk reproducing a benchmark-definition error.

A valid future pilot would require a frozen TSV containing target ID, exact dot-bracket structure, criterion, ViennaRNA binary/version, parameter file hash, dangles setting, temperature, and tie handling. It would then run exact MFE folding and co-optimality checks for candidate designs, an independent checker for motif/rival certificates in integer dcal/mol, and a separate ensemble-probability metric.

## 4. Scores after the gate

| criterion | score | evidence |
|---|---:|---|
| Novelty opportunity | 0/5 | The current 19 residual V2 target is not a faithful single target set; V2 redesign and 18-puzzle undesignability are already separately documented. |
| Significance | 3/5 | A corrected benchmark audit could be useful, but the current statement does not identify a new theorem or unresolved instance. |
| Agent comparative advantage | 2/5 | Exact checking is feasible, but current public benchmark tooling and active 2026 methods already occupy the main route. |
| Verification strength | 5/5 | RNAfold and motif certificates can be independently checked once the target specification is fixed. |
| Compute feasibility | 4/5 | The corrected finite benchmark is small-medium. |
| Data accessibility | 4/5 | Benchmark code/data are public; licenses and exact versioning still need recording. |
| Time to first falsifiable result | 4/5 | A corrected target-table audit could be done quickly. |
| Minimum publishable unit | 2/5 | Only a reproducibility/correction note is apparent after the collision. |
| Prior-art saturation risk | 1/5 | Active 2024–2026 work directly covers undesignability and strong design performance. |
| Venue fit | 3/5 | A benchmark correction/reproducibility note could fit computational-biology venues. |
| Reproducibility | 5/5 | The route is executable from public benchmark files once frozen. |
| Human-expert dependency | 3/5 | Specialist review is still needed for RNA energy-model fidelity and novelty. |

Lead class: exact current-state audit / correction study. Track P only; no invention angle.

## 5. Decision

- Safety: PASS.
- Human-data/data-rights: PASS; no human data used.
- Employment-IP: no track-I work.
- Current decision: PARK at ladder 1, label PRIOR_ART_COLLISION / statement-fidelity failure.
- Kill/reopen criterion: reopen only if a corrected source audit identifies a specific target ID that is genuinely unresolved under a precisely frozen Vienna 2 criterion, or if the public benchmark/reproduction files contain a reproducible contradiction between the claimed V2 redesign status and the exact fold checker.
- Next falsifiable step if reopened: run the frozen target table through ViennaRNA 2.6.4 and an independent checker, with all ties and parameter hashes recorded.

No public disclosure, external contact, invention disclosure, or submission.
