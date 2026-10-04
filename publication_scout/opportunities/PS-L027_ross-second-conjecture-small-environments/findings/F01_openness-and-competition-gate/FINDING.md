# F01 Openness and competition gate for the minimum-state question (2026-10-04)

Opportunity: PS-L027 · Date found: 2026-10-04 · Label: `OPEN_CONFIRMED_AS_OF_20261004` · Track(s): P

## Claim
As of 2026-10-04, no published or posted counterexample to Leskelä's Problem 1 (Queueing Systems 100 (2022) 213–215;
arXiv:2204.11856) with fewer than 64 environment states was found, and no lower bound on the number of states beyond
the classes covered by Ross (1978), Chang–Chao–Pinedo (1991) and Bäuerle–Rolski (1998) (reversible and stochastically
monotone chains; every 2-state chain) was found. Shmalo (arXiv:2609.25084v1, §9 and Remark 3.4) explicitly does not
assert minimality. Observed, not proved: a literature search can miss things. **Precision (RT01):** the minimum-state question is
*unaddressed* in print, not *posed* as an open problem by anyone. "Open" here means not answered in any source found.

## Evidence
`literature/sources.md` (S1, S2 read in full; S3–S9 abstract/metadata/summary), `deep_dive.md` §2.

## Verification
Single agent; correlated. Blocked: arXiv export API ("Rate exceeded"), OpenAlex (daily budget exhausted), Semantic
Scholar after two queries (HTTP 429). Theses not searched. GitHub repository read only through a WebFetch summary.

## Novelty
Novelty class (§10): literature identification of the status of the question; not a result.

## Caveats and open questions
**Competition is high.** S1 was produced by an AI pipeline ("Math Brain"; Claude- and ChatGPT-based agents are named in
its acknowledgments) and posted 2026-09-19 (arXiv v1, "Submitted on 19 Sep 2026"; corrected after RT01); rerunning its own cycle family at smaller m is trivial for that pipeline.

## Red team
RT01 (`red_team/RT01_20261004.md`) kept the label `OPEN_CONFIRMED_AS_OF_20261004` with two qualifications.

First, the question is unaddressed in print rather than posed as an open problem.

Second, these search gaps remain:
- theses were not searched;
- OpenAlex was blocked again (daily budget exhausted);
- Burman–Smith 1986 (Oper. Res. 34) was seen only as snippets, not in full;
- the Daley–Rolski light-traffic papers were not read;
- older literature on non-reversible variance-time curves was not searched.

RT01's own collision search (arXiv API by author and keyword, Semantic Scholar citations, web snippets) found no
collision. Its newest-first author query for Shmalo found no newer paper. Shmalo's v1 date is corrected from 18 to
19 Sep 2026.

## Provenance
claude/jolly-faraday-koc9k0, 2026-10-04, autonomous run. Private.

## Promotion
Not promoted.
