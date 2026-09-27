#!/usr/bin/env python3
"""Re-run verify_lb.analytic (closed-form proof certificate, Lemma-2 bounds) with the EXACT M' (audit fix of m_prime)."""
import sys
sys.path.insert(0, "..")
import verify_lb
from audit_exact import floor_lamN_plus
verify_lb.m_prime = lambda N: floor_lamN_plus(N) + 1
lo, hi = int(sys.argv[1]), int(sys.argv[2])
bad = [N for N in range(lo, hi + 1) if not verify_lb.analytic(N)[0]]
print("analytic (exact M') N in [%d,%d]: failures %d %s" % (lo, hi, len(bad), bad[:20]))
print("N=376 (outside proof range):", verify_lb.analytic(376))
