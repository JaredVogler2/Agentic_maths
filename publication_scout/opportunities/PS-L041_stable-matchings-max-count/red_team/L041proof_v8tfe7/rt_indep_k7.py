#!/usr/bin/env python3
"""k=7 (n=15): backtracking enumeration of all stable matchings vs {M_I : I ideal of H(98;7,8)} (no Birkhoff step: too large)."""
import time
from rt_indep_check import build, stable_all, ideals, M_of
k = 7; n = 15; R = 98; t0 = time.time()
MP, WP, swaps = build(k); S, _ = stable_all(MP, WP); Ids = ideals(k, R)
MI = {M_of(I, n, swaps) for I in Ids}
print(f"k=7 n=15: stable(backtrack)={len(S)} ideals={len(Ids)} distinct M_I={len(MI)} set-equal={set(S)==MI} ({time.time()-t0:.0f}s)")
