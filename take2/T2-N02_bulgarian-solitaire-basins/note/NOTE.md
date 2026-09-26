# Bulgarian solitaire basin growth: data, a counterexample to the (superseded) colour-swap clause, and the reverse-swap symmetry

T2-N02 note package. Status: IN PROGRESS (being written 2026-09-26). Package label: NOVELTY_REQUIRES_EXPERT_REVIEW.

## 0. PRIOR-ART ALERT (found 2026-09-26 by the note writer; read first)

The earlier take2 records (`../README.md`, `../../SCOUTING/verify_T2-N02.md`) say the orbit-size conjecture appears
only in Pham's senior thesis and that the later papers contain nothing on orbit sizes. That is WRONG. Checked in the
full PDF texts on 2026-09-26:

1. N. Pham, arXiv:2208.14496v1 (2022-08-30), Section 6, Conjecture 6.2 = thesis Conjecture 3.1.4, with the
   colour-swap clause (P' = P with colours swapped).
2. N. Pham, INTEGERS 23 (2023), Paper A58 (published 2023-08-04), Section 7, Conjecture 1: the clause now reads
   "when P' is obtained from P by reversing the letters of P swapping black beads to white beads and vice versa,
   then c_P = c_P'", i.e. the reverse-swap dual P*. The acknowledgement thanks Son Nguyen "for his revision regarding
   the dual necklace P' by swapping the beads in Conjecture 1".
3. A. J. Harris, S. Nguyen, Australas. J. Combin. 93(2) (2025) 224-273 (arXiv:2308.05321v1, 2023-08-10),
   Section 6: Conjecture 6.1 (growth law), Conjecture 6.2 (c_P = c_{P*}), Conjecture 6.4; Appendix Tables 1-5:
   c_P and |O_P| for ALL primitive necklaces of length 4..8, "verified for" k <= 2..6. Table 3 lists
   BBWBWW: c = 30, 65*30^(k-1) and WWBWBB (= colour swap of BBWBWW, a rotation of BBWWBW): c = 38, 80*38^(k-1).

Consequences: the colour-swap counterexample (F1) is a counterexample to a SUPERSEDED wording (thesis 2022 and
arXiv v1); the published version already uses P*. The constants c_P for |P| <= 8 (F2) are published (Harris-Nguyen
appendix); our computation is an independent re-verification with a modestly extended k range. The refined
conjecture c_P = c_{P*} (F3) is Harris-Nguyen Conjecture 6.2 and Pham (2023) Conjecture 1, not ours.
