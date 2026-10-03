# F03 FF(4) <= 11 (hence FF(4) = 11), by a complete exhaustive search with an inductive-invariant certificate

Opportunity: PS-L042 · Date found: 2026-10-03 · Label: `VERIFIED_FINITE_RESULT` · Track(s): P

## Claim
First-Fit uses at most 11 colours on every interval graph with clique number <= 4, in every presentation order.
With F01 (explicit 118-interval certificate reaching colour 11): FF(4) = 11. In particular the answer to "is
FF(4) >= 12?" is no. Status: computationally certified, conditional on Lemma C of `deep_dive.md` §3.1 (agent-written
proof, pending human review).

## Evidence
Lemma C (deep_dive.md §3.1) reduces "FF(4) >= 12" to reachability of an accepting state in the finite automaton of
§3.2 (k=12, columns = nonempty subsets of {1..12} of size <= 4, 793 letters). `work/A2_automaton/ffauto.cpp`
(restrict=0: full alphabet, no pruning) explores all 4,876,733 reachable states in 25 s and finds no accepting state;
it writes the reachable set as an inductive invariant (115 MB; not committed; sha256 of the file as written
e59af16319e744d5710bc45913cd1442dea64a438e34e4ab6a5abcbfc3b56045, of its `LC_ALL=C sort` output
cec137674fcae8b45f7eb83bce043ec6d0504d809bea89e24da911f386875588; regenerate with the README command).

## Verification
* `verification/check_invariant.c` (shares no code with the search; full alphabet; does not use the search's
  incomparability lemma): (I) all 793 start states present, (II) all 34,371,727 legal transitions out of the
  4,876,733 states stay inside, (III) no accepting state: INVARIANT OK (63 s). Log:
  `verification/logs/upper_bounds_20261003.log`.
* Independent re-implementation `verification/ff_upper_bfs2.cpp` (written in session 2, different data structures,
  BFS): REJECT with exactly 4,876,733 reachable states (3,867,249,269 transitions tried, 117 s), the same count as the search and as the invariant file.
* Negative controls (`verification/invariant_negative_controls.sh`): a w4k12 invariant with one state deleted FAILS;
  the w4k12 file checked as (4,11) FAILS; further controls on the w3k8 invariant all FAIL (see F02).
* Correlated-verification caveat: Lemma C, search and all checkers written by agents of the same model family.
  All implementations rely on the same reduction (Lemma C), which therefore needs human review.

## Novelty
Li-Wu 2012 slides (S2, slide 16) give "FF(4) >= 16 - 5 = 11", i.e. only a lower bound; general upper bound
FF(4) <= 8*4 - 9 = 23. No source stating FF(4) = 11 or FF(4) <= 22 was found (WebSearch with "FF(4)", "clique size 4",
Grundy-number phrasings; arXiv API; Crossref; 2026-10-03). Not inspected: Smith 2010 ASU thesis (PDF 404), any later
Li-Wu paper (none located). Novelty class (§10): ~~new result~~ **new proof of a known result** (2026-10-03 re-audit, F04: Gyárfás–Lehel 1988, p. 223, state f(4) = 11 without proof; this certificate is apparently the first written proof of f(4) <= 11, pending specialist confirmation).

## Caveats and open questions
* Lemma C needs a human check (it is the standard wall reduction plus its routine converse).
* FF(5): known >= 15 (Li-Wu); the naive automaton exceeded 3e7 states for k=15 (session 1). Open here.
* The 115 MB invariant is regenerated, not stored; the checker must be re-run on the regenerated file.

## Provenance
Session 1 (2026-10-03) wrote the search and checker and ran a first w4k12 invariant (4,876,733 states, same count);
session 2 (2026-10-03) re-ran search + checker from scratch, wrote the independent re-implementations and controls.
Reproduce: see README.md (about 2 minutes on one core).

## Promotion
Not promoted; F02 + F03 together form the candidate note "FF(3) = 7 and FF(4) = 11".
