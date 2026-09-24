"""P02: rational Diophantine septuple (seven nonzero, pairwise distinct rationals a_i with
a_i*a_j + 1 a rational square for all 21 pairs).

Frozen statement, conventions and known results: research/P02_FROZEN_STATEMENT.md.

Modules of the foundation layer (standard library only, exact arithmetic):
    regular -- regular extensions (pair -> triple -> quadruple -> quintuple), Euler's
               construction, closed forms for e_+ e_-, the induced curve
               y^2 = (ax+1)(bx+1)(cx+1) with its exact group law, and the integral monic
               model used with PARI.
    known   -- the known boundary objects (Gibbs 1999 sextuple, almost-septuples, ...)
               as exact data with provenance, plus a DKMS-type sextuple family re-derived
               here; known_sextuples() / known_almost_septuples() list everything the
               repository knows.

Tests: python3 tests/p02/test_known.py.  Nothing is imported here on purpose (the
package also holds CLI scripts that are run directly).
"""
