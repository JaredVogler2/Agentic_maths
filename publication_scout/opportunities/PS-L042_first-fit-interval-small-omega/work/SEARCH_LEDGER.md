# PS-L042 search ledger

| date | attack | what | parameters | result | files |
|---|---|---|---|---|---|
| 2026-10-03 | A1 SAT walls (session 1) | CNF for supported words of fixed length P with WLOG (prefix, incomparable consecutive columns) | w=3,k=8,P=64,128 | UNSAT, DRAT-trim VERIFIED (P=128). Only bounded-length; superseded by A2 (no length bound) | work/A1_sat_wall/wallsat.py |
| 2026-10-03 | A2 automaton (session 1) | exact reachability with incomparability restriction (Lemma L4, not used for proofs) | w=4,k=11 | ACCEPT, witness -> certificate w4k11.json (4909 intervals), shrunk to 118 | work/A2_automaton/ |
| 2026-10-03 | A2 automaton (session 1) | w=5,k=15 | state limit 3e7 | ABORT (state explosion) | - |
| 2026-10-03 | A2 automaton, full alphabet (session 2) | restrict=0, no pruning, dump invariant | w=2,k=5; w=3,k=8; w=4,k=12 | REJECT; 66; 7057; 4,876,733 states (25 s) | verification/certs/invariant_w*.txt (w4k12 not stored: 115 MB, sha256 e59af163..., sorted cec13767...) |
| 2026-10-03 | invariant check (session 2) | verification/check_invariant.c | same | INVARIANT OK, w4k12: 34,371,727 legal transitions, 63 s | verification/logs/upper_bounds_20261003.log |
| 2026-10-03 | independent re-implementations (session 2) | ff_upper_bfs.py (w<=3), ff_upper_bfs2.cpp (w<=4) | as above | identical reachable-state counts | verification/logs/upper_bounds_20261003.log |

Dead / open: FF(5) (>= 15 known; is it >= 16?) needs a smaller state space (dominance pruning as in ffauto.py,
or symmetry); not attempted in session 2.
