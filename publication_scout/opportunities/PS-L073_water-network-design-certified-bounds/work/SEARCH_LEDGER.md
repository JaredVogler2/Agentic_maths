# PS-L073 search ledger

## 2026-10-04 (claude/jolly-faraday-yp0iq0)
- Instance data: MINLPLib waternd_* (.gms, CC-BY 4.0), downloaded 2026-10-04 into `work/data/`; reference points into
  `work/data/sol/`. sha256 (.gms):
  - blacksburg 609cd3b10300f020c72ec752a909942b1058ae925f1d334fcfea6ed49b9687c1
  - fossiron 8d69782d101e852d4a994a71514b530cd9050991420b1d836996ec5090280a04
  - fosspoly0 b3cc450d2026973aa97d53584bf090f98762304811b264c7551527a1381fd8fc
  - fosspoly1 ae3322525770b0885c67307b09a6d2f5e88803c1cc5d0e4d8914c104ed7d5b33
  - hanoi 1598eb08e266e2d2b2f2d5faafc222ef4d92afc73b40a65a1e05f9671e7c6afb
  - modena 1b68c192aa2fb89d4c3a431550672f2822468e795ae3a19acbbd467077aa202e
  - pescara 6dae7af1a160f1127e0e1070e9d35873e07caea49c6b6a0f1841763c24b0e58a
  - shamir 11aa11de7ead159f1a6acbcc7f9a714e6841170d2c6ea25c909f56357d5fcd14
- Model convention (read from the .gms): SignPower(q,1.852) = K_a (1.27323954473516·A)^2.435 (h_i - h_j), i.e.
  h_i - h_j = q|q|^0.852 / (K_a D^4.87). For shamir (L = 1000 m, C = 130) K = 0.76849192909955, consistent with
  K = C^1.852 / (10.7 L): 130^1.852/10700 = 0.7684919290995509, matching all printed digits (10.67 would give
  0.77065), so the constant is 10.7 (computed in this run; the file itself does not name it). S1 uses D^4.8704 and 10.7: not identical to MINLPLib.
- A1 (content/co-content MICP + OA, HiGHS, `work/A1_oa_micp/`): shamir first relaxation 383,000 (44 s), then about
  60-70 s per iteration with no-good cuts; see F04. Dead end for large instances on this hardware.
- Reference-point audit: 11 points, 8 feasible, 3 fosspoly1 points infeasible by 5-7 m (F02, F03).
- Not tried: SCIP (not installed; pip `pyscipopt` would bring SCIP 9 — next step if reopened), WaterModels.jl data,
  Balerma.
