# Red team (independent): convert Firsching rational realizations to integer homogeneous coordinates.
# Point x (rational, R^4) -> (L, L*x) with L = lcm of denominators > 0. Orientation signs of 5x5 determinants of
# rows (1, x) are preserved because each row is scaled by a positive factor.
# Output per polytope: tag nverts then nverts*5 integers.
import sys, math
from fractions import Fraction as Fr
out = open(sys.argv[2], 'w'); n = 0
for line in open(sys.argv[1]):
    line = line.strip()
    if not line: continue
    if ':' in line: tag, rest = line.split(':', 1)
    else: tag, rest = 'i%d' % (n + 1), line
    rest = rest.strip()
    assert rest.startswith('[[') and rest.endswith(']]'), line[:80]
    pts = [[Fr(t.strip()) for t in r.split(',')] for r in rest[2:-2].split('], [')]
    toks = []
    for p in pts:
        assert len(p) == 4
        L = 1
        for f in p: L = L * f.denominator // math.gcd(L, f.denominator)
        toks += [str(L)] + [str(int(f * L)) for f in p]
    out.write('%s %d %s\n' % (tag.strip(), len(pts), ' '.join(toks))); n += 1
print('polytopes converted:', n)
