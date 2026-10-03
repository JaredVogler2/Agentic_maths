# PS-L066 search ledger

Explored regions, methods, and dead ends. Append-only.

## 2026-10-03

### Literature / openness (see `../literature/LITERATURE_NOTES.md`)
- Web searches (WebSearch, 2026-10-03): "optimal three-stage phase II design exact search Chen 1997"; "particle swarm
  optimization multi-stage phase II designs Simon optimal minimax"; "exact globally optimal multi-stage single-arm
  phase II design branch and bound integer programming binary endpoint"; "spherical coordinate particle swarm
  multi-stage phase II"; "Mander Thompson ... multi-stage single arm optimal design exact search"; "NCSS PASS
  Three-Stage"; "Grayling singlearm des_gs"; "Ensign Gehan Kamen Thall 1994"; "Ping-Yang Chen Weng Kee Wong 2025
  multi-stage" (extended); "exhaustive search optimal four-stage five-stage phase II 2025 2026 arXiv";
  "multi-stage ... integer programming OR branch-and-bound OR dynamic programming ... globally optimal";
  quoted-number search "2/19" "1/13" "0/8"; Hardwick & Stout "Optimal few-stage designs".
- APIs: Crossref, OpenAlex, Semantic Scholar (JCGS paper metadata); Europe PMC (no record); arXiv API (no
  preprint of the JCGS paper found); figshare API (found the T&F supplement + code: the key source).
- Not reachable: tandfonline.com full text (Cloudflare 403); Wiley full texts (Chen 1997, Ensign 1994);
  web.eecs.umich.edu (TLS/503).

### A1 exact branch-and-bound (`A1_exact_bnb/`)
- `kstage.c`: depth-first search over stage sizes and cumulative boundaries, float evaluation with tolerance,
  top-M candidate list; pruning P1 (power monotonicity), P2 (EN lower bound), P3 (final-stage EN monotone),
  P4 (minimal feasible final boundary), P5 (Neyman–Pearson upper bound on achievable power; added after the
  first minimax run at (0.2,0.35,0.05,0.1) took 145 s scanning infeasible N; with P5 infeasible N are rejected at
  the root).
- `certify.py`: exact rational decision on the candidate list; `run_batch.py`: all Table S1/S2 points.
- Classes: C (the source's parameterisation, increments 0 <= R_k − R_{k−1} <= n_k) and U (no increment cap).
- Optimal-design searches use N_K <= published N + 25 (certified range recorded per row as `Nmax_searched`).

### A2 published-design check (`A2_published_check/`)
- 112 PSO designs transcribed from Tables S1/S2; all 112 exactly feasible; EN values agree with the tables to
  rounding.

### Dead ends / notes
- First draft of pruning rule P2 used EN >= en_k + (K−k)·cont0 — INVALID (later stages can be reached with
  probability < cont0); replaced before any result was recorded by en_k + cont0 (only the next stage is reached
  with probability exactly cont0).
- Timing probe: K = 5, (0.4,0.55,0.1,0.1), N <= 110 without an upper bound did not finish in 600 s
  (see LOG); runs use the published EN as a valid upper bound.
