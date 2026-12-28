# Research downloads · 28 December 2026

[All 12 problems](../../README.md) · [Review guide](../../records/EXTERNAL.md) · [Large research data](https://github.com/JaredVogler2/Agentic_maths/tree/a6134f14df098e9a6e4291e71403bc0c52529a90) · [SHA-256 checksums](SHA256SUMS)

**Start with [the complete study snapshot](snapshots/crystal-fullerene-review.zip)** for all twelve studies. The 521 files comprise 509 study files and 12 supporting records. After extracting the ZIP, run `python3 problems/records/verify.py`. For just one manuscript use the smaller packets below. On a ZIP file's GitHub page, choose **Download raw file**.

## Manuscripts and review packets

All four standalone ZIPs were rebuilt from [the indexed revision](https://github.com/JaredVogler2/Agentic_maths/tree/10dbb042adad12fcb1e94a58824428e07c36d6b5) and compared byte for byte with the retained copies. The manuscripts are AI-assisted drafts. External review, confirmation of priority and authorship decisions remain open. No journal submission has been made.

| Study | Paper | Download | Guide |
|---|---|---|---|
| 08 · State-limited phylogenies | [PDF](../../08-six-state-phylogenies/phylogenetics.pdf) | [Pre-submission packet](packets/phylogenetics-submission.zip) | [Supplement and checks](../../08-six-state-phylogenies/SUBMISSION.md) |
| 09 · Five-stage trial designs | [PDF](../../09-five-stage-designs/calendars.pdf) | [Review packet](packets/09-calendars-review.zip) | [Replay](../../09-five-stage-designs/external/START.md) |
| 10 · Selection under score uncertainty | [PDF](../../10-neural-operator-transfer/selection.pdf) | [Review packet](packets/10-selection-review.zip) | [Replay](../../10-neural-operator-transfer/external/START.md) |
| 11 · Energy bounds on a crystal grid | [PDF](../../11-crystal-grid/crystal.pdf) | [Review packet](packets/11-crystal-review.zip) | [Replay](../../11-crystal-grid/external/START.md) |

## Complete study snapshots

Each ZIP below preserves the files as they were at the indicated commit. The manifest inside a snapshot identifies the underlying evidence commit. The index and supporting records are added in the subsequent commit linked here.

| In order of publication | Files | Source revision |
|---|---:|---|
| [research-2026-12-28.zip](snapshots/research-2026-12-28.zip) | 366 | [fa398c08](https://github.com/JaredVogler2/Agentic_maths/tree/fa398c08c10159ba1c4cfd3ff2e2eb90634621fd/problems) |
| [research-followup.zip](snapshots/research-followup.zip) | 394 | [05f75a36](https://github.com/JaredVogler2/Agentic_maths/tree/05f75a363eb43644057aa166061375e00caa3b84/problems) |
| [parallel-research.zip](snapshots/parallel-research.zip) | 422 | [780f1a29](https://github.com/JaredVogler2/Agentic_maths/tree/780f1a292dd7b9de188add0c46b0fcc3ef0190be/problems) |
| [parallel-manuscripts.zip](snapshots/parallel-manuscripts.zip) | 452 | [2c9e44a0](https://github.com/JaredVogler2/Agentic_maths/tree/2c9e44a039762f3330596677f31278f46bf6685f/problems) |
| [research-review.zip](snapshots/research-review.zip) | 491 | [5c87870e](https://github.com/JaredVogler2/Agentic_maths/tree/5c87870ed368a9b02566dc2b7d60eef591c8b2a8/problems) |
| [crystal-fullerene-review.zip](snapshots/crystal-fullerene-review.zip) | 521 | [10dbb042](https://github.com/JaredVogler2/Agentic_maths/tree/10dbb042adad12fcb1e94a58824428e07c36d6b5/problems) |

## Additional material recovered during archiving

- **Study 09.** The [common error cap supplement](09-horizons/LIMITS.md) includes the [exact calculation](09-horizons/scripts/limits.py) and [rational endpoints](09-horizons/results/limits.txt). Both deterministic minimum horizons persist through 0.10023. This statement concerns sample size limits. The optimal expected sample size can change earlier. The restored script reproduced the log. This supplement sits outside the frozen review packets.
- **Verification transcripts.** [Earlier suite](logs/review-479.txt), [expanded suite](logs/review-509.txt) and [standalone crystal review](logs/crystal-packet.txt). Each covers the checks named in its log. The 479 and 509 counts refer to the hashed study files.
- **Working history.** [109 exploratory files](working-notes.zip) grouped by study include alternate searches, initial calculations and partial runs. Read the internal guide first. Source files are stored as text. These historical versions can depend on temporary paths. Use the documented study programs to verify results.
- **Generated data.** The [dedicated data branch](https://github.com/JaredVogler2/Agentic_maths/tree/research-data-2026-12-28) holds 38 compressed graph, cover and tree files, a streaming verifier and checksums. It includes earlier trials in separate folders. The published [data revision](https://github.com/JaredVogler2/Agentic_maths/tree/a6134f14df098e9a6e4291e71403bc0c52529a90) occupies about 701 MiB compressed.

From this directory run `sha256sum -c SHA256SUMS` to verify the packets, snapshots, logs, supplement and working archive. The data branch has its own checksums. Third-party articles and upstream datasets remain at their cited sources.
