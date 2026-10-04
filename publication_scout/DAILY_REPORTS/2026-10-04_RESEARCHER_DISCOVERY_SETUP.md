# Researcher discovery-agent enhancement — 2026-10-04

## Objective

Close the gap between `EXPERT_REVIEW_READY` and Titan outreach by making expert identification, public professional
contact research, evidence-backed ranking, global-ledger clearance and first-wave selection part of the autonomous
publication workflow.

## Implemented

- Added `publication_scout/researcher_discovery/`:
  - protocol/readme;
  - candidate dossier template;
  - deterministic 100-point ranking validator;
  - CONTACT_LEDGER clearance helper;
  - first-wave selector with a basic institution-diversity guard;
  - tests and CI.
- Updated `HUMAN_HANDOFF_POLICY.md`: contact discovery is now mandatory autonomous handoff work.
- Updated `DAILY_DISCOVERY_PROGRAM.md`:
  - researcher discovery is event-driven when a result reaches `EXPERT_REVIEW_READY`;
  - every run scans the existing handoff backlog before drawing new research;
  - source/fit/contact evidence is required;
  - no guessed emails or people-search/data-broker contact data;
  - historical paper emails require current public-source reverification;
  - rank → ledger-clear → rerank → select 3–5 → personalize → Titan queue is the required sequence.
- Updated the handoff checklist and Titan queue provenance fields.
- Seeded P05 with five evidence-backed candidates from live public-source research:
  - 3 currently public-contact-qualified and selected for the first wave;
  - 2 high-fit historical contacts held for current-contact reverification.
- Initialized researcher-discovery backlog states for existing `EXPERT_REVIEW_READY` PS-L025 and PS-L055.
- PS-L055 explicitly coordinates with PS-L049 so the same IRDCS expert is not spammed with multiple similar outreach
  messages inside the global cooldown.

## Current P05 first wave

Three candidates are staged in
`opportunities/PS-L049_p05-irdcs-min-modulus-3/expert_review/SELECTED_REVIEWERS.json`.

No email is queued or sent yet. Remaining gates are:
1. private P05 external review repository/share URL;
2. Titan credentials/activation;
3. immediate recheck of each selected public contact source and CONTACT_LEDGER before queue creation.

## Public-contact evidence policy

Automatic outreach may use only a current public professional email from an institutional profile, author-maintained
academic/professional page, public ORCID/researcher profile, or recent publication/corresponding-author page.

The system must not guess addresses or use people-search/data-broker/private-contact sources.
