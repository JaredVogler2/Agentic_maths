# PS-L042 First-Fit on interval graphs with small clique number

FF(w) = max number of colours First-Fit uses on an interval graph with clique number <= w (over all presentation
orders). Known: 4w-5 <= FF(w) <= 8w-9 (Li-Wu 2012 slides), lim FF(w)/w in [5, 8] (Kierstead-Smith-Trotter 2016).

This folder establishes, by a written reduction (deep_dive.md §3, Lemma C) plus exhaustive automaton search with
independently checked inductive-invariant certificates:
* FF(2) = 4, FF(3) = 7 (F01, F02; FF(3)=7 was stated without proof in Li-Wu's 2012 slides),
* FF(4) = 11 (F01, F03; previously only FF(4) >= 11 was stated).

Layout: `literature/SOURCES.md` (sources), `deep_dive.md` (lemma, proofs, scores, decision), `findings/` (F01-F03),
`verification/` (checkers, certificates, logs), `work/` (search code; A1 SAT, A2 automaton), `work/SEARCH_LEDGER.md`.

Quick reproduction (about 2 minutes, one core):
```
g++ -O2 -o /tmp/ffauto work/A2_automaton/ffauto.cpp
gcc -O2 -o /tmp/chkinv verification/check_invariant.c
/tmp/ffauto 4 12 400000000 0 /tmp/inv_w4k12.txt   # REJECT, 4876733 states, writes invariant (115 MB)
/tmp/chkinv 4 12 /tmp/inv_w4k12.txt                # INVARIANT OK
python3 verification/check_ff_certificate.py verification/certs/w4k11_min.json   # ACCEPT
```
Caveat: all code and the reduction proof are agent-written (same model family); human review pending.
