#!/usr/bin/env python3
"""Exact rational pilot for the likely unordered-weight Kim 2022 variant at M=3.

For arbitrary positive g (not assumed ordered), test the local/global ratio move used by
A0/search_float: multiply the tail {m+1,...,M} by 2. If E[N] decreases, monotonicity in
x_m=log(g_{m+1}/g_m) fails. All arithmetic is Fraction via the canonical FMI solver.
"""
from fractions import Fraction as Q
import os, sys
HERE=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE,'..','A1_exact_fmi'))
from fmi import EN_exact

MU_SETS=[[Q(1),Q(1,2),Q(1,4)],[Q(1),Q(3,4),Q(1,2)],[Q(1),Q(1),Q(1)]]
LAM_SETS=[[a,b,c] for a in [Q(1,40),Q(1,20),Q(1,10)]
                    for b in [Q(1,40),Q(1,20),Q(1,10)]
                    for c in [Q(1,80),Q(1,40),Q(1,20)]]
G=[Q(1,4),Q(1,2),Q(1),Q(2),Q(4)]

n=0; violations=[]; min_positive=None; min_case=None; zeros=0
for mu in MU_SETS:
  for lam in LAM_SETS:
    if sum(l/m for l,m in zip(lam,mu)) >= 1: continue
    for g1 in G:
      for g2 in G:
        for g3 in G:
          g=[g1,g2,g3]; base=EN_exact(lam,mu,g)
          for m in (1,2):
            gp=g[:]
            for j in range(m,3): gp[j] *= 2
            delta=EN_exact(lam,mu,gp)-base; n += 1
            if delta < 0: violations.append((mu,lam,g,m,delta))
            elif delta == 0: zeros += 1
            elif min_positive is None or delta < min_positive:
              min_positive=delta; min_case=(mu,lam,g,m,delta)
print('comparisons',n)
print('violations',len(violations))
print('zeros',zeros)
print('min_positive',min_positive, float(min_positive) if min_positive else None)
print('min_case',min_case)
assert n == 20250
assert not violations
