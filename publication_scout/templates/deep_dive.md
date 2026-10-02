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
| recent preprints (arXiv 2024–2026) | | | |
| theses / dissertations | | | |
| code and data repositories | | | |
| author pages / errata | | | |
| negative results that could rule out the idea | | | |

Openness label: `OPEN_CONFIRMED_AS_OF_YYYY-MM-DD` / `OPENNESS_UNCONFIRMED` / `PRIOR_ART_COLLISION`.

## 3. Feasibility pilot
What was run (script path under this folder's `work/`, parameters, seed, runtime) and what it showed. Pilots are
exploratory, never results.

## 4. Scores (0–5, each with one evidence sentence)

| criterion | meaning of 5 | meaning of 0 |
|---|---|---|
| Novelty opportunity | a clearly documented, recently confirmed gap | known / solved |
| Significance / impact if correct | resolving it would matter to a recognised community or a named beneficiary | cosmetic |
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

Competition (2024–2026) is recorded separately and enters through "Novelty opportunity" and "Prior-art saturation".

## 5. Decision
Gates (pass/fail): safety (§3.1), data ethics (§3.2), IP and employment (§3.5), licenses.

`GO` / `KEEP_SCOUTING` / `PARK` / `KILL`, with the reason and the kill criteria that would stop the project. Copy the
decision into `STATUS.md` and `opportunity.json`.