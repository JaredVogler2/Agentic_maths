# First-Fit review and reproduction — 2026-10-03

Status: finite result reproduced; no ladder promotion. Human review and broader novelty audit remain open.

## What was checked

Pinned source: Agentic_maths main `37ffe383c58393ffc29fb0880311d9924957c5db`.
Codex reviewed Lemma C and the search/checker sources, regenerated the unrestricted invariant,
and ran the new `verification/verify_publication.py` in full mode. This was a fresh execution
of the existing search, not a new independent upper-bound search implementation.

| width | forbidden colour | states | result |
|---|---|---|---|
| 2 | 5 | 66 | invariant accepted |
| 3 | 8 | 7,057 | invariant accepted |
| 4 | 12 | 4,876,733 | invariant accepted |

For width 4 the checker covered 793 start states and 34,371,727 legal transitions.
A new standard-library lower-bound checker replayed First-Fit and used an endpoint sweep:
8 intervals give 4 colours with clique 2; 19 give 7 with clique 3; 118 give 11 with clique 4.
Two corrupt invariants failed mathematically, ten malformed/invocation controls rejected cleanly,
and three positive search controls accepted. See `verification/logs/codex_full_20261003.log`.

## Proof audit

No blocking gap was found in Lemma C. In its forward direction, every supporting intersection
contains an endpoint from the representation, so endpoint sampling cannot lose a lower-colour
neighbour. Distinct intervals of one colour can merge into one sampled run when their endpoints
are consecutive in the sampled order; this is harmless: any interval contained in that run already
supplies every required lower colour somewhere within the run. This direction does not need a
one-to-one correspondence between input intervals and sampled runs.

In the reverse direction, intervals are created for maximal colour runs with integer endpoints.
At integer points occupancy is exactly the column. Between two consecutive integers every
covering interval also covers both endpoints, so no larger unsampled clique arises. Distinct runs
of a colour have disjoint intervals. Presenting by increasing colour therefore realizes the
supporting Grundy colouring via First-Fit. Empty gaps and singleton intervals cause no exception.

The automaton stores all lower colours seen during each current run. When a colour leaves,
its obligation is checked; remaining obligations depend only on stored masks. The full-alphabet
run uses `restrict=0`, avoiding reliance on the optional incomparability lemma. State counts
alone are not the proof: the invariant's initial-state coverage, transition closure and absence
of acceptance are checked separately.

## Tooling corrections

The old lower-certificate negative-control CLI ignored its Boolean result and could exit zero
after failure. It now propagates failure. The new gate explicitly checks process return codes
and expected result markers. The invariant parser now rejects invalid flags, duplicate colours,
out-of-range masks, malformed separators, absent/empty files and unsupported parameters; it limits
K to 16 to respect signed-short storage. The mathematical transition loop is unchanged.

## Smith thesis: access obstacle removed

David A. Smith, *The First-Fit Algorithm Uses Many Colors on Some Interval Graphs*, ASU, 2010.
Public PDF: https://d1rbsgppyrdqq4.cloudfront.net/s3fs-public/c7/29218/Smith_asu_0010E_10043.pdf

SHA-256: `c402feb1aceaf55487ddc78ca32dc7e36979d52fa6a3387798ddbb89e369fe68`.
The PDF has 68 pages. Inspection: contents, extracted-text searches, printed pp. 10–15
(results and walls), and pp. 56–57 (conclusion); not a line-by-line audit of the entire thesis.
These sections concern the asymptotic lower bound 5 and wall/cap constructions. I found no
statement of FF(4)=11 or its upper bound in the inspected material. This removes the access
blocker, not all novelty risk. The PDF is not redistributed in this repository.

Follow-up searches used exact-value, interval-graph, finite-automaton and Li–Wu phrasings.
No additional exact-value source was located. Search absence is not proof of openness.
The possible later Li–Wu publication and citation-chain review remain unfinished.

## Next review questions

1. Does the literature already contain FF(4)=11, or an equivalent wall-height theorem?
2. Does an interval-colouring expert accept both directions of Lemma C?
3. Is the computational presentation sufficient for the target journal?

The result is not labeled publication-ready. This review adds a different model family but all
reviewers remain AI agents; fresh execution and cross-model agreement do not replace human review.
