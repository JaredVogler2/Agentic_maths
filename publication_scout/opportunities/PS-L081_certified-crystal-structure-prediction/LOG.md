# PS-L081 log

Append-only. One dated entry for every run that touched this folder.

## 2026-10-03 (claude/jolly-faraday-rc4neg)
- Did: created the folder; novelty/competition gate (Semantic Scholar 54 citing works, GNT-CSP full text, Koshoji,
  CRYSIM, Adamson CCIS; OpenAlex rate-limited, Springer paywalled); cloned lrcfmd/ipcsp (MIT, last commit
  2023-05-15); wrote own energy model and exhaustive enumerator (A1), orbit-file audit (A2), HiGHS orbit IP (A3),
  independent checker with second enumeration and negative controls (verification/).
- Found: F01-F06 (see README). Compute ~0.6 CPU-h on <= 2 cores.
- Decision: PARK (comparative-advantage gate 2 < 3).
- Next: none unless owner wants a track-O note or an upstream report of F04/F05 (public action).

## 2026-10-03 (claude/jolly-faraday-rc4neg) finalizer
- Read `red_team/RED_TEAM_2026-10-03.md` (verdict SURVIVES_WITH_CORRECTIONS) and checked each issue.
- Major 1 (PARK reason / comparative advantage 2): ACCEPTED. Re-ran the red team's `dfs2.cpp` (inspected: only count
  and closeness pruning, no energy bound) on the exported MgAl2O4_4 and SrTiO3_5 models: identical Emin and counts in
  3.4 s / 3.3 s (`work/FZ_verify/`). Gurobi times 5326.1 s and 5263.5 s confirmed in ipcsp `typical_results/
  summary.txt`; spinel top-2 levels match `typical_results/MgAl2O4_4/energies.txt` up to the constant -0.0143 eV GULP
  offset. Comparative advantage 2 -> 3; novelty 2 -> 1; compute feasibility 2 -> 3; prior-art saturation 3 -> 2. PARK
  kept, reason rewritten (low novelty/significance, P1 hard for everyone, chemist needed). Added F07.
- Major 2 (K1 defective): ACCEPTED. ipcsp ships `CO8G196.json` and no `CO8G216.json`; the summary lists MgAl2O4_3 with
  group 196 (F23); 120 feasible allocations. K1 replaced by a P1 instance (SrTiO3 Z=8, g=8) reported unsolved by Gurobi
  in 24 h in arXiv:2604.23921.
- Minor issues: added S14-S18 to `literature/sources.md`, a §2 row in deep_dive, and a caveat to F06. Checked the
  red team's citations via the arXiv API and Crossref: the Larsen et al. PRL 120, 256101 (2018) entry had the wrong arXiv
  ID (the correct one is 1712.07427; 1704.02887 is Bétermin and Knüpfer, an unrelated paper). The authors are P. M. Larsen,
  K. W. Jacobsen and J. Schiøtz. Added the hard-core well-posedness point to deep_dive §1 and K3 (F08). Added the origin-choice note
  to F05 and the scope note to F03. Significance kept at 2 for track P, noting that a track-O note could reach 3.
- Found a further inconsistency: "13 of 16 Table-1 rows non-P1" (discovery) vs 15 of 16 in ipcsp summary.txt;
  recorded in deep_dive §4 and lead.md (Nature Table 1 not re-read).
- Ladder level stays 2, label REPRODUCED_BASELINE, status parked. All verification is agent-written (correlated).
  Compute this step: < 0.01 CPU-h.
