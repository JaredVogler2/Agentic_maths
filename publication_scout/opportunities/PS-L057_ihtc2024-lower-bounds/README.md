# PS-L057 IHTC-2024 integrated healthcare timetabling: certified lower bounds

**Status:** active · **Track(s):** P, O · **Ladder level:** 0 · **Label:** `LEAD` · **Portfolio role:** none

## The question
For the Integrated Healthcare Timetabling Competition 2024 benchmark (public i01-i30, test01-10, hidden instances),
compute certified lower bounds that close or substantially shrink the gap to the best-known competition solutions,
and prove optimality for as many instances as possible. Per the lead record (`../../raw_leads.json`, scout BHO-01,
checked 2026-10-02), Team Twente's preprint (Guericke et al., arXiv:2511.04685) reports the first lower bounds with
public-instance gaps 0.0-27.0% and no instance proven optimal. These figures come from the lead record and have not
been re-read in this folder.

## Why it matters
Hospital planners and the healthcare-timetabling OR community: a certified bound table would turn competition
results into a benchmark with known optimality gaps.

## Why an agent can win here (§5)
Per the lead record: verification is cheap and fully specified (official validator for upper bounds; LP/MIP dual
certificates, re-checkable in exact arithmetic, for lower bounds); the bottleneck is engineering scale. Not yet
tested here.

## Where things stand
No work yet. The folder was created by run claude/jolly-faraday-lg4yrx (2026-10-03), which planned a deep dive and
pilot but left only template files; `deep_dive.md` is still the blank template. Nothing has been searched, run or
verified in this folder.

## Findings
| finding | label | one-line claim |
|---|---|---|
| none | | |

## Next gate
Run the deep dive (openness gate, licence check, scores, decision), then the pilot: reproduce one published
solution with the official validator and compute one certified lower bound. Done when `deep_dive.md` records
GO / PARK / KILL.

## Existing material elsewhere in the repositories
None.
