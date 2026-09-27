#!/usr/bin/env python3
"""Cross-check audit_exact.floor_lamN_plus against 60-digit mpmath, and list N where verify_lb.m_prime is wrong."""
import sys, mpmath
mpmath.mp.dps = 60
from audit_exact import floor_lamN_plus
sys.path.insert(0, ".."); from verify_lb import m_prime
lam = (2 * mpmath.sqrt(10) - 4) / 9
wrong = []
for N in range(3, 200001):
    e = int(mpmath.floor(lam * N + mpmath.mpf(216) / 100))
    assert e == floor_lamN_plus(N), N
    if m_prime(N) != e + 1: wrong.append(N)
print("floor_lamN_plus agrees with mpmath for N in [3,200000]")
print("verify_lb.m_prime wrong at %d of these N; first: %s" % (len(wrong), wrong[:12]))
print("all wrong cases have repo value = exact+1:", all(m_prime(N) == floor_lamN_plus(N) + 2 for N in wrong))
print("wrong N in [377,3000]:", sum(377 <= N <= 3000 for N in wrong))
