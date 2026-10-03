# PS-L007 reproduction of published baselines

Target: the published lower bounds 4/3 (m = 2; Kellerer et al. 1997, Azar–Regev 2001) and 19/14 (m = 3: Gabay–
Brauner–Kotov 2017; m = 4: Gabay et al., Böhm et al. 2017), all restated in Böhm–Simon 2022 Table 2.

Method: own solver `work/A1_minimax/bs.cpp` (game G(m, S, T) from the definition; see header comment), then the
independent checker `verification/check_tree.py`.

```
cd work/A1_minimax && g++ -O2 -std=c++17 -o bs bs.cpp
./bs 2 3 4 -1 tree_m2_4_3.txt        # adversary wins, 5 nodes (Böhm–Simon Table 2: 5)
./bs 3 14 19 -1 tree_m3_19_14.txt    # adversary wins, 160-node DAG, 0.83 s
./bs 4 14 19 -1 tree_m4_19_14.txt    # adversary wins, 182-node DAG, 40 s
cd ../.. && python3 verification/check_tree.py work/A1_minimax/tree_m3_19_14.txt
```

| m | t/g | published | ours | time | checker |
|---|---|---|---|---|---|
| 2 | 4/3 | yes (5 nodes) | yes (5 nodes) | < 0.01 s | VALID |
| 3 | 4/3 | yes | yes (6) | < 0.01 s | VALID |
| 3 | 19/14 | yes (2 s, S7 Table 1) | yes (160-node DAG) | 0.83 s | VALID |
| 4 | 19/14 | yes (18 s parallel, S7) | yes (182-node DAG) | 40 s | VALID |
| 3 | 22/16 | no (S7) | no (algorithm wins) | 3.0 s | n/a |
| 3 | 26/19 | no (S7) | no | 34.5 s | n/a |

Published tree sizes for m = 3 (S1 Table 1: 5080 nodes for 45/33; earlier 19/14 trees were printed in a 6-page
appendix) are not directly comparable to our DAG node counts.
