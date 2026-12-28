"""Check the chord counts and interior erasures in Section 6 of OBLIQUE.md."""
from math import gcd

if not __debug__:
    raise RuntimeError("Enable assertions")

pairs = joint = divisible = sites = 0
for a in range(1, 46):
    for b in range(a+1):
        g = gcd(a, b)
        Q = a*a+a*b+b*b
        S = a+b
        if Q <= 144 or (b == 0 and a % 3):
            continue
        full = (a-b) % 3 == 0
        pairs += 1
        joint += g > 1
        divisible += full
        interior = 0
        deep = [0]*3
        lost2 = 0  # twice the number of eligible points dropped per coarse triangle
        for x in range(-b, a+1):
            for y in range(S+1):
                u, w = a*y-b*x, S*x+b*y
                dist = min(u, w, Q-u-w)
                if dist < 0:
                    continue
                residue = (x-y) % 3
                sites += 1
                interior += dist > 0
                if dist >= S + int(not full):
                    deep[residue] += 1
                elif full and residue:
                    lost2 += 2 if dist else 1
        assert 2*interior == Q-3*g+2
        if full:
            assert lost2 <= 4*S
            assert 3*(2*sum(deep[1:])+lost2) == 2*Q
            chosen = max(deep[1:])
        else:
            assert deep[0] == deep[1] == deep[2]
            assert 6*deep[0] >= Q-3*g+2-6*S
            assert (2*S+g)**2 <= 7*Q
            chosen = deep[0]
        assert max(0, Q-6*chosen)**2 <= 63*Q
print("Factors checked", pairs, "including", joint, "nonprimitive and", divisible, "divisible")
print("Closed triangle lattice sites including corners", sites)
print("All counts imply the stated uniform bound")
