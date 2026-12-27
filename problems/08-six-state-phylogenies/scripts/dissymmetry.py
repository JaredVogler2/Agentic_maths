"""Cross-check the census without a centroid. Run with assertions enabled."""
from pathlib import Path
from itertools import product
import ast

results = Path(__file__).resolve().parent.parent / "results"
if not __debug__:
    raise RuntimeError("Python assertions must be enabled")

# B(x) is a branch rooted at a cut edge, with x counting leaves.
# It is a leaf or an unordered pair of branches. Use integer Burnside counts.
b = [0, 1]
for n in range(2, 29):
    ordered = sum(b[i]*b[n-i] for i in range(1, n))
    fixed = b[n//2] if n % 2 == 0 else 0
    assert (ordered+fixed) % 2 == 0
    b.append((ordered+fixed)//2)

primary = (results/'census.txt').read_text().splitlines()
secondary = (results/'verified_window.txt').read_text().splitlines()
centroid = (results/'count_window.txt').read_text().splitlines()
assert len(primary) == len(secondary) == len(centroid) == 10
total = 0
for n, p, s, c in zip(range(19, 29), primary, secondary, centroid, strict=True):
    ordered = sum(b[i]*b[n-i] for i in range(1, n))
    identity = sum(b[i]*b[j]*b[n-i-j] for i, j in product(range(1, n), repeat=2)
                   if i+j < n)
    swaps = sum(b[i]*b[n-2*i] for i in range(1, n) if 2*i < n)
    cycles = b[n//3] if n % 3 == 0 else 0
    assert (identity + 3*swaps + 2*cycles) % 6 == 0
    # Vertex-rooted (pendant or internal) + edge-rooted - directed-edge-rooted
    vertices = b[n-1] + (identity + 3*swaps + 2*cycles)//6
    unrooted = vertices + b[n] - ordered
    assert p.startswith(f'{n} total {unrooted} by cherries ')
    assert c.startswith(f'{n} total {unrooted} up to 8 cherries ')
    bins = ast.literal_eval(c.split('by cherry count ')[1])
    assert list(map(int, p.split('by cherries ')[1].split(' trials')[0].split())) == [
        bins[i] for i in range(2, n//2+1)]
    assert sum(bins.values()) == unrooted
    assert s == (f'{n} leaves, {unrooted} nonisomorphic shapes, '
                 f'{unrooted} unique convex realizations, 0 failures')
    print(n, unrooted)
    total += unrooted
print('Agreed across dissymmetry, centroid counts, generator and verifier:', total)
