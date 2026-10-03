# F02 FF(3) <= 7 (hence FF(3) = 7) and FF(2) <= 4, by a complete exhaustive search with an inductive-invariant certificate

Opportunity: PS-L042 · Date found: 2026-10-03 · Label: `VERIFIED_FINITE_RESULT` · Track(s): P

## Claim
First-Fit uses at most 7 colours on every interval graph with clique number <= 3 (any presentation order), and at most
4 colours when the clique number is <= 2. With F01: FF(2) = 4, FF(3) = 7. Status: computationally certified, conditional
on Lemma C of `deep_dive.md` §3.1 (a short written proof, agent-written, not yet checked by a human).

## Evidence
Lemma C (deep_dive.md §3.1): FF(w) >= k iff there is a "supported word" over {1..k} with columns of size <= w
containing colour k. The automaton of §3.2 decides this exactly (finite state space, no length bound).
Inductive invariants (§3.3): `verification/certs/invariant_w2k5.txt` (66 states, sha256 c50de209...),
`verification/certs/invariant_w3k8.txt` (7057 states, sha256 78a5cbc0...), produced by
`work/A2_automaton/ffauto.cpp` with restrict=0 (full alphabet, no pruning).

## Verification
* `verification/check_invariant.c` (C, own hash table, no code shared with the search, full alphabet, no WLOG):
  w=2,k=5 INVARIANT OK (15 start states, 260 transitions, 66 states); w=3,k=8 INVARIANT OK (92 start states, 41,022
  legal transitions, 7057 states).
* Independent re-implementations written in this session: `verification/ff_upper_bfs.py` (Python, frozensets) and
  `verification/ff_upper_bfs2.cpp` (C++, string keys). Both give REJECT with exactly 66 (w=2,k=5) and 7057 (w=3,k=8)
  reachable states, the same counts as the search; both ACCEPT w=2,k=4 and w=3,k=7 with witness words, and REJECT
  w=1,k=2 / ACCEPT w=1,k=1 (boundary tests FF(1)=1).
* Negative controls on the checker (`verification/invariant_negative_controls.sh`, log `verification/logs/`): deleting
  any of several states, adding an accepting state, checking the w3k8 file as (3,7) or (4,8), an empty file: all FAIL; semantic controls: the full reachable closure of the ACCEPT instance (3,7) (3903 states, 25 accepting, dumped by `verification/closure_dump.py`) FAILS (III), and with its accepting states removed FAILS (II); the (3,8) closure recomputed by closure_dump.py is byte-identical after sorting to the search's invariant and passes.
* Correlated-verification caveat: Lemma C, search and all checkers written by agents of the same model family; all
  implementations share the (written-out) reduction of Lemma C, which needs human review.

* Red team (2026-10-03, RT_F02, `red_team/RT_F02_2026-10-03.md`): verdict **CONFIRMED**. Own code
  (`red_team/F02_replicator/`, deficit-set encoding) reproduces 66 / 7057 reachable states and 260 / 41,022
  transitions. A different algorithm (backward least fixpoint over the entire state space: 1,598,170 states for
  (3,8), 682 for (2,5)) decides REJECT with no forward search. Both certificate files pass (I)-(III) under the
  red team's own transition function and equal its reachable sets exactly. The negative controls (wrong models,
  mutated certificates) behave correctly. The Lemma C "=>" proof was audited line by line and found correct, and
  its construction was also tested on 40,000 random interval families and orders. Novelty note: Li-Wu slide 14
  also states FF(2) = 4 as an equality. Smith 2010 is still unread (the new URL also returns 404), so the novelty
  class stays at most "new proof of a known result". Correlated-verification caveat applies.

## Novelty
Li-Wu 2012 slides (S2) state "FF(3) = 12 - 5 = 7" without a proof that we could find; no published proof located
(Crossref, arXiv API, WebSearch, 2026-10-03). Smith 2010 thesis unread (PDF 404). Novelty class (§10): new proof of a
known result (the value was stated; the certified upper-bound proof appears to be unpublished) — to be downgraded to
rediscovery if a published proof turns up.

## Caveats and open questions
Lemma C is a standard reduction but its write-up is agent-made; a human must check it.

## Provenance
Session 2, 2026-10-03. Reproduce: `g++ -O2 -o ffauto work/A2_automaton/ffauto.cpp && ./ffauto 3 8 400000000 0 inv.txt
&& gcc -O2 -o chk verification/check_invariant.c && ./chk 3 8 inv.txt`; or `python3 verification/ff_upper_bfs.py 3 8`.

## Promotion
Not promoted (part of the same note as F03).
