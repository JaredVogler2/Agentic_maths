# Publication handoff setup — 2026-10-04

**Branch:** `publication-handoff-automation-20261004`
**Purpose:** implement the owner's 2026-10-04 instruction to automate expert review/collaboration outreach while keeping the owner focused on discovery rather than lead-author administration.

## Changes

- Added `publication_scout/HUMAN_HANDOFF_POLICY.md`.
- Added global `publication_scout/CONTACT_LEDGER.csv`.
- Added reusable review-package, review-guide, provenance and outreach-state templates.
- Added `publication_scout/tools/build_review_package.py`: allow-list export only, secret-pattern rejection, SHA-256 manifest, package provenance, and frozen-claim drift checks.
- Updated `prompts/DAILY_DISCOVERY_PROGRAM.md` with §20 and changed the prior blanket no-contact rule to the narrow, policy-gated owner authorization.
- Recorded the owner's live-chat authorization in `publication_scout/HUMAN_INPUT.md`.
- Staged PS-L049/P05 as the first concrete claim-specific review package:
  - private intended repo: `JaredVogler2/review-PS-L049-p05-irdcs-min-modulus-3`;
  - validated theorem-artifact commit: `a2b0b34`; frozen review-package source snapshot: `9da8802e16cba46a141d63254a62b74eb0071f5b`;
  - `v0.1-review` allow-list manifest;
  - external README, review guide, research provenance, outreach brief and outreach state;
  - exported claim-bearing paths are required to remain byte-equivalent to the frozen review-package source snapshot before export; the separately validated theorem artifact remains pinned to `a2b0b34`.
- Updated PS-L049 opportunity status/index/master status to `handoff_staged`.

## Autonomy boundary

Automatically permitted after the gate: targeted first-contact email, one unanswered-thread follow-up, routine technical replies from frozen evidence, sending versioned artifacts, referral requests/contacts, and routing objections back into research.

Owner-only: authorship guarantees/order, corresponding-author commitment, public release/preprint, journal/conference submission, IP/legal/contract terms, money and employment-sensitive commitments.

The system must seek real scholarly collaboration, not honorary authorship.

## Remaining external setup

1. Create the private standalone GitHub review repository from the staged P05 package. The current GitHub connector can modify repositories but does not expose repository creation.
2. Connect an owner-authorized Titan-compatible mail transport. No mailbox credentials are stored in GitHub.
3. After 1-2, identify 3-5 high-fit covering-system experts and start the first outreach wave under the new policy.

No external email was sent and no repository was made public in this setup run.
