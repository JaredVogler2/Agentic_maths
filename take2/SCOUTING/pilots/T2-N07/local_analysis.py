#!/usr/bin/env python3
"""T2-N07 pilot: local (mod m) analysis of the five Grechuk-Ratcliffe Table-1 equations.
For each modulus m, list the residues x mod m for which the equation has a solution (y,z) mod m.
A residue class of x that is not listed cannot contain an integer solution (necessary condition only).
Usage: python3 local_analysis.py > local_analysis.out
"""
import itertools, math, sys

def f1(x): return x**3 + x**2 + 3*x - 1      # E1: yz(y+z) = f1(x)
def f3(x): return 3*x**3 + x**2 + x - 1      # E3
def f5(x): return 6*x**3 + x**2 + 1          # E5

def allowed_yz(f, m):
    V = {(y*y*z + y*z*z) % m for y in range(m) for z in range(m)}
    return [x for x in range(m) if f(x) % m in V]

def allowed_E2(m):
    # 2x^3 + 3x y^2 + z^3 + z^2 + 1 = 0
    Z = {(z**3 + z*z + 1) % m for z in range(m)}
    sq = {(y*y) % m for y in range(m)}
    out = []
    for x in range(m):
        A = {(3*x*s) % m for s in sq}
        t = (-2*x**3) % m
        if any(((t - a) % m) in Z for a in A):
            out.append(x)
    return out

def allowed_E4(m):
    # (3x-1) y^2 + x z^2 = x^3 - 2
    sq = {(y*y) % m for y in range(m)}
    out = []
    for x in range(m):
        A = {((3*x-1)*s) % m for s in sq}
        B = {(x*s) % m for s in sq}
        t = (x**3 - 2) % m
        if any(((t - a) % m) in B for a in A):
            out.append(x)
    return out

EQS = {'E1': lambda m: allowed_yz(f1, m), 'E3': lambda m: allowed_yz(f3, m),
       'E5': lambda m: allowed_yz(f5, m), 'E2': allowed_E2, 'E4': allowed_E4}
MODS = [2, 4, 8, 16, 32, 64, 128, 3, 9, 27, 81, 243, 5, 25, 7, 49, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43]

if __name__ == '__main__':
    for name, fun in EQS.items():
        dens = 1.0
        print(f'== {name}')
        for p in sorted({min(q for q in range(2, m+1) if m % q == 0) for m in MODS}):
            best = max(m for m in MODS if m % p == 0 and all(m % q for q in range(2, p)))
        for m in MODS:
            a = fun(m)
            note = ''
            if len(a) < m:
                note = '  <-- restricted'
            print(f'  mod {m:4d}: {len(a):4d}/{m:<4d} allowed' + (f' : {a}' if len(a) <= 24 else '') + note)
            if len(a) == 0:
                print(f'  ** LOCAL OBSTRUCTION mod {m} **')
        sys.stdout.flush()
