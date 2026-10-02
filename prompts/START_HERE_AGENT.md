> **Superseded 2026-10-02.** Scheduled and autonomous runs follow `prompts/DAILY_DISCOVERY_PROGRAM.md` (read it in full
> and follow §1) and resume from `publication_scout/MASTER_STATUS.md`. Do not follow the instructions below, do not read
> the whole repository on that basis, and do not use or update `RESEARCH_STATUS.md` as a resume point; it is a legacy
> log. This file is kept for history.

# START HERE — Instruction to a Coding/Research Agent

Read this entire repository before acting.

Then execute `prompts/00_MASTER_ORCHESTRATOR.md`, `prompts/00_NOVELTY_AND_OPENNESS_GATE.md`, and `prompts/00_VERIFICATION_PROTOCOL.md`.

Do not ask the human to choose a problem unless there is a genuine resource constraint requiring a decision. Triage the portfolio yourself using current evidence and begin with the highest expected-value computational target.

Create code and results in this repository. Keep each experiment reproducible. Commit useful intermediate infrastructure even when a search fails. Never hide negative results: bounded failures are valuable for avoiding duplicated work.

At the end of every run update a concise `RESEARCH_STATUS.md` containing:
- active target;
- exact current objective;
- current open-status check date;
- methods attempted;
- strongest result;
- verification status;
- compute spent;
- next three experiments;
- blockers.

The governing principle is: **search broadly, verify cheaply, falsify aggressively, claim conservatively.**
