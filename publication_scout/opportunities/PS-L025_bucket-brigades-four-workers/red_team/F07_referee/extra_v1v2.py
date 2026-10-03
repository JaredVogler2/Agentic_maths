"""F07 referee side test (outside Theorem A'): top tie v1 = v2. Same harness as run_ties.run_vector."""
from fractions import Fraction as Fr
import run_ties as R
VS = {'E01': (3, 3, 2, 1), 'E02': (2, 2, Fr(3, 2), 1), 'E03': (3, 3, 3, 1), 'E04': (2, 2, 2, 1), 'E05': (4, 4, 4, 3),
      'E06': (5, 5, 2, 1), 'N01': (2, 2, 1, 1), 'N02': (3, 3, 1, 1)}
for i, (n, v) in enumerate(VS.items()):
    v = tuple(Fr(c) for c in v)
    try:
        rep = R.run_vector((n, v, 3000, 77 + i))
        print(n, [str(c) for c in v], rep['orbits'], rep['counts'], 'bad', len(rep['bad']), 'unres', len(rep['unresolved']), flush=True)
        for b in rep['bad'][:3]:
            print('   BAD', b['kind'], b['r'].get('cls'), b['r'].get('p'), b['r'].get('state')[:120], 'mu', b['r'].get('mu'), 't0', b['r'].get('t0'))
    except AssertionError as e:
        print(n, [str(c) for c in v], 'ASSERTION', str(e)[:300], flush=True)
