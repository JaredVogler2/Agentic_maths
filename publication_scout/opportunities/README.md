# Opportunities: one folder per opportunity, one folder per discovery

Rules: `prompts/DAILY_DISCOVERY_PROGRAM.md` §15.1. [Browse all project folders by field](../../problems/PORTFOLIO.md) · [Generated findings index](../INDEX.md).

## When a folder is created
An opportunity gets its own folder the first time any work is done on it beyond its one-line lead record: a deep dive,
a pilot, a computation, or a literature audit. Unworked leads stay as rows in `../raw_leads.json` until then.
Opportunities that predate this layout (P05 and its side results, T2-N01, T2-N02, TLE, ...) also get folders. See
"Existing material" below.

## Layout
```text
<PS-Lnnn>_<slug>/            the lead's permanent ID + a short lowercase-hyphenated slug; never renamed or moved
  opportunity.json           machine-readable card (template: ../templates/opportunity.json); update it every time
  README.md                  one-page summary, always current
  STATUS.md                  ladder level, label, kill criteria, next gate, level history
  LOG.md                     append-only, one dated entry per run that touched the folder
  lead.md                    the lead record and the comparative-advantage paragraph
  deep_dive.md               prior-art and feasibility audit (template: ../templates/deep_dive.md)
  literature/                sources, notes and searches for this opportunity
  reproduction/              REPRODUCTION.md and the baseline code
  work/                      SEARCH_LEDGER.md; code, data, experiments, raw results; one subfolder per attack
                             (A1_<method>/ ...)
  verification/              spec, definition-level checker, manifest, negative controls, verify_publication.sh
  red_team/                  adversarial reports
  findings/<Fnn>_<slug>/     one folder per discovery: FINDING.md plus the artifacts the claim needs
  manuscript/                paper draft, references, figures, tables, supplementary material
  expert_review/             HANDOFF_CHECKLIST.md, EXPERT_REVIEW_PACKET.md, AUTHOR_BRIEF.md, VENUE_FIT.md
  invention/                 track I only: OPPORTUNITY_BRIEF.md, CONCEPTION_MEMO.md, INVENTION_DISCLOSURE.md,
                             DISCLOSURE_LOG.md
```
Create subfolders only when they are needed. `opportunity.json`, `README.md`, `STATUS.md` and `LOG.md` are always
required. `tools/build_index.py --check` enforces this in CI.

## Status lives in the card, not in the path
Killed, parked and handed-off opportunities stay where they are. Their `status` field changes, so links in reports,
packets and PRs never break.

## Discoveries
Every discovery gets `findings/<Fnn>_<slug>/FINDING.md` (template: `../templates/FINDING.md`) and an entry in
`opportunity.json` → `findings`. If a discovery deserves to be a publication or invention candidate of its own (§8.4),
it is **promoted**:
1. Give it a new lead ID.
2. Create a new opportunity folder whose `origin` is `finding:<PS-Lnnn>/<Fnn>`.
3. Record the promotion in the finding's `## Promotion` section.

Nothing is moved.

## Existing material
Do not move artifacts that CI workflows, manifests, Lean builds or frozen packets reference; moving them would break a
verified snapshot. List them in `opportunity.json` → `canonical_paths` and in the README. New work goes in the folder.
Unreferenced material in the retired type folders (`DEEP_DIVES/pilots/`, ...) is moved into its opportunity folder
with `git mv`, after a `grep` confirms that nothing points to it.

## CI workflows
GitHub only runs workflows from `.github/workflows/`. An opportunity's publication gate is
`verification/verify_publication.sh` in its folder, plus `.github/workflows/<ps-lnnn>-publication.yml`, path-filtered
to `publication_scout/opportunities/<PS-Lnnn>_<slug>/**`.
