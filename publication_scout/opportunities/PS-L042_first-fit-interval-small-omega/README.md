# PS-L042 First-Fit on interval graphs with small clique number

> **2026-10-03 update (run v7iv3b): PRIOR_ART_COLLISION, parked.** Gyárfás–Lehel, J. Graph Theory 12 (1988) p. 223, state f(2)=4, f(3)=7, f(4)=11 without proof ([F04](findings/F04_gyarfas-lehel-1988-states-ff4-11/FINDING.md)). Statements below that FF(4)=11 is not in the literature are superseded. What survives: a certified, CI-gated proof of f(4) <= 11 (apparently the first written proof); owner decides whether to reframe or park.

FF(w) = max number of colours First-Fit uses on an interval graph with clique number <= w (over all presentation
orders). Known: 4w-5 <= FF(w) <= 8w-9 (Li-Wu 2012 slides), lim FF(w)/w in [5, 8] (Kierstead-Smith-Trotter 2016).

This folder establishes, by a written reduction (deep_dive.md §3, Lemma C) plus exhaustive automaton search with
independently checked inductive-invariant certificates:
* FF(2) = 4, FF(3) = 7 (F01, F02; FF(3)=7 was stated without proof in Li-Wu's 2012 slides),
* FF(4) = 11 (F01, F03; sources inspected before this result stated only FF(4) >= 11; broader novelty audit remains open).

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
Caveat: all code and the reduction proof are agent-written; the Codex cross-model review and reproduction add evidence, but human review is pending.


## Reproduction gate and review

Run `python3 verification/verify_publication.py` from this folder. Requires Python 3, gcc and g++; no network or Python packages. Full mode regenerates and checks all three invariants, lower-bound witnesses and controls. `--quick` omits the width-4 upper bound and is not a substitute. Allow several minutes and roughly 1 GB RAM.

[Codex audit](expert_review/CODEX_REVIEW_2026-10-03.md): Lemma C survived review; the Smith thesis is accessible; broader novelty remains provisional. Level stays 7.
