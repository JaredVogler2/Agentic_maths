# PS-L012 log

## 2026-10-04 (run claude/jolly-faraday-yp0iq0, role: discovery)
- Created the folder. Novelty gate: Sgall 1998 survey Table 1 (full text) gives deterministic LB/UB for m = 4..7
  (1.7310/1.7333, 1.7462/1.7708, 1.7730/1.8000, 1.7910/1.8229), LBs for m ≥ 4 due to CvVW 1994; Megow–Wiese 2013
  repeats them; Semantic Scholar scan of 108 citing works of Rudin–Chandrasekaran 2003 finds no later m = 5..7
  improvement (F01). Blocked: CvVW 1994, R–C 2003, Tan–Li 2015, BCG 2025 full texts (owner tasks).
- Pilot A1: C++ exact adversary game + independent Python checker; reproduced 3/2, 5/3, 1.70 (m = 4, 5) (F02);
  restricted search does not reach 1.7069 (m = 4) or 1.72/1.746 (m = 5) before the memory wall (F03). ~0.15 CPU-h.
- Decision: PARK; ladder 0 → 1 → 2; kill criteria K1–K3 pre-registered.
