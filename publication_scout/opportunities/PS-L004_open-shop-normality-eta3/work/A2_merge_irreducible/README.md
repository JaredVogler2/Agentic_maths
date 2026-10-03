# A2: merge-irreducible enumeration (rigorous reduction from the merge lemma, finding F07)

`irr_screen.c` = A1's `enum_screen.c` plus pruning of mergeable job pairs (see the header comment). Output format as in A1.
Result: pruning by about 3x only; it does not reach N = 7 or 8 within the time box. It is kept as a cross-check.
`consistency.py` checks that every abnormal instance from A1 is irreducible or merges to an abnormal instance
(both oracles).
