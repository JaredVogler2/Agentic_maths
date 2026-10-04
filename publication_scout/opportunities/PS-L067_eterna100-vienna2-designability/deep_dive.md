> Template only (0vi36n checkpoint, 2026-10-04); no deep dive has been written yet.

# Deep-dive template (`prompts/DAILY_DISCOVERY_PROGRAM.md` §8.1, §8.2, §12)

One file per opportunity: `opportunities/<PS-Lnnn>_<slug>/deep_dive.md`. Every score needs one sentence of evidence
that cites a source, a pilot or a computation. Scores without evidence are not allowed.

## 1. Frozen statement
Exact question, definitions, quantifiers, parameter ranges, and what counts as a solution / partial result.

## 2. Prior-art audit (§12)
| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | | | |
| strongest current work | | | |
| papers citing the strongest work (OpenAlex/Semantic Scholar list checked) | | | |
| exact equations / distinctive numbers searched | | | |
| equivalent formulations / older terminology | | | |
| recent preprints (last 24 months) | | | |
| theses / dissertations | | | |
| code and data repositories | | | |
| author pages / errata | | | |
| negative results that could rule out the idea | | | |
| source that poses the question verbatim (quote it) | | | |
| competition: the list's forum and AI-contribution pages, recent AI-assisted preprints (date checked) | | | |
| "assume it is already solved": the 2–3 most likely theses, proceedings or surveys read in full | | | |

Openness label: `OPEN_CONFIRMED_AS_OF_YYYYMMDD` / `OPENNESS_UNCONFIRMED` / `PRIOR_ART_COLLISION`. This audit is done
before the pilot spends more than one work block or about 1 CPU-hour (brief §8.1).

## 3. Feasibility pilot
What was run (script path under this folder's `work/`, parameters, seed, runtime) and what it showed. Pilots are
exploratory, never results.

## 4. Scores (0–5, each with one evidence sentence)

| criterion | meaning of 5 | meaning of 0 |
|---|---|---|
| Novelty opportunity | a clearly documented, recently confirmed gap | known / solved |
| Significance / impact if correct (scale in brief §8.2) | answers a question posed in print by others, disproves a published conjecture, or sets a certified record in a maintained table (quote the source) | cosmetic |
| Agent comparative advantage (§5) | a clear reason an agent with compute succeeds where the field has not | needs a major new theory |
| Verification strength | exact certificates checkable independently in seconds | unverifiable numerics |
| Compute feasibility | meaningful progress on 4 CPUs in hours | needs clusters / months |
| Data accessibility | synthetic or public data suffice | proprietary / wet lab |
| Time to first falsifiable result | hours | months |
| Path to minimum publishable unit | a narrow result is publishable even if the main goal fails | all-or-nothing |
| Prior-art saturation risk (5 = low risk) | little prior work, easy to audit | crowded, high rediscovery risk |
| Venue fit | several realistic venues accept this contribution type | none |
| Reproducibility | a third party reproduces the core result from a clean checkout in minutes | not reproducible |
| Human-expert dependency (5 = low dependency) | reviewable without specialised human work | needs heavy domain-expert work first |

Competition (last 24 months, with the date checked) is recorded separately and enters through "Novelty opportunity" and
"Prior-art saturation".

Lead class (brief §5.1): <class>. Gates for track P: comparative advantage ≥ 3 and verification strength ≥ 3 (brief
§8.2). EV per run, ordinal, with the reasoning: <P(correct and novel) × value × P(terminal) / expected remaining runs>.

## 5. Decision
Gates (pass/fail): safety (§3.1), data ethics (§3.2), IP and employment (§3.5), licenses.

High-ceiling test (brief §5.1): which items hold. If significance is 4 or 5 and most items hold, add the problem to the
`## High-ceiling shortlist` in `CANDIDATE_MATRIX.md` (brief §8.5).

Track I only: eligibility class and testbed (brief §2.4); provenance class (brief §3.6); does the owner's employment-IP
scope cover the field (brief §3.5)? A candidate with weak eligibility, no testbed or no route to owner conception is
decided on its track-P or track-O value (brief §8.2).

`GO` / `KEEP_SCOUTING` / `PARK` / `KILL`, with the reason and the kill criteria that would stop the project. Copy the
decision into `STATUS.md` and `opportunity.json`.