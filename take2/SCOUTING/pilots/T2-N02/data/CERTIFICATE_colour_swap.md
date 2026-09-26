# Certificate: the colour-swap clause of Pham's Conjecture 3.1.4 fails (T2-N02)

Label: VERIFIED_FINITE_RESULT (two independent implementations). Novelty: NO_PRIOR_ART_FOUND / NOVELTY_REQUIRES_EXPERT_REVIEW.

Definitions: B(mu) = (mu_i - 1 : mu_i >= 2) U {l(mu)}. n = C(m,2) + r, 0 <= r < m. Recurrent partitions
lambda_i = (m-i) + eps_i (i = 1..m, zero part dropped), eps in {0,1}^m, sum eps = r; B shifts eps cyclically.
Necklace word eps_1...eps_m, B = 1, W = 0. O_N = basin of the cycle of N (cycle elements included).

| necklace N | m | r | n | |O_N| | check 1 (backward DFS, bsorb.c) | check 2 (forward enumeration of ALL p(n) partitions, fwd.c) | check 3 (pure-Python backward) |
|---|---|---|---|---|---|---|---|
| BBWBWW | 6 | 3 | 18 | 65 | 65 | 65 (all 385 = p(18) partitions) | 65 |
| BBWWBW | 6 | 3 | 18 | 80 | 80 | 80 | 80 |
| (BBWBWW)^2 | 12 | 6 | 72 | 1950 | 1950 | 1950 (all 5,392,783 = p(72) partitions; all 80 orbits at n=72 agree) | 1950 |
| (BBWWBW)^2 | 12 | 6 | 72 | 3040 | 3040 | 3040 | 3040 |

swap(BBWBWW) = WWBWBB, whose rotation by 4 is BBWWBW, so P' = BBWWBW is the colour swap of P = BBWBWW.
Conjecture 3.1.4 with k = 2 forces c_P = 1950/65 = 30 and c_{P'} = 3040/80 = 38, contradicting c_P = c_{P'}.
Changing the reading direction or the colour convention maps the pair {P, P'} to itself, so the contradiction
does not depend on conventions. (Further k: 65*30^(k-1) and 80*38^(k-1) for k <= 5, exact.)
Reproduce: `./bsorb neck BBWBWWBBWBWW`, `./bsorb neck BBWWBWBBWWBW`, `./fwd 72 | grep -E "WWBBWBWWBBWB|WWBWBBWWBWBB"`
(fwd prints the least rotation under W < B), `python3 validate.py 60 100` (checks n = 18 among n <= 60).
