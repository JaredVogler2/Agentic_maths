"""t-independent check of the K=45 coarse plan used by explicit_k45.py (prints every inequality of the proof)."""
from explicit_k45 import K, PAIRS_Z, PAIRS_W, TRIPLES, RUN, ABSORBER_LOW
used, cs = [], []
for X, Y in PAIRS_Z:
    assert Y >= 2 * X + 1 and 2 * Y - X >= K + 1, (X, Y)
    print('Z pair block (%2d,%2d): Y-2X-1=%2d >=0, 2Y-X-K-1=%2d >=0, c=%d' % (X, Y, Y - 2 * X - 1, 2 * Y - X - K - 1, Y - X))
    used += [X, Y]; cs.append(Y - X)
for X, Y in PAIRS_W:
    assert 2 * Y - X >= K and Y >= 2 * X + 2, (X, Y)
    print('W pair block (%2d,%2d): 2Y-X-K=%2d >=0, Y-2X-2=%2d >=0, c=%d' % (X, Y, 2 * Y - X - K, Y - 2 * X - 2, Y - X))
    used += [X, Y]; cs.append(Y - X)
wins = []
for S, D in TRIPLES:
    assert 2 * D >= S + 1 and S + 2 * D >= K + 1 and S >= D and S + D <= K - 2
    print('triple block S=%d D=%d: 2D-S-1=%d, S+2D-K-1=%d, S-D=%d, K-2-S-D=%d; blocks %d,%d; window %d'
          % (S, D, 2 * D - S - 1, S + 2 * D - K - 1, S - D, K - 2 - S - D, S, S - D, S + D))
    used += [S, S - D]; wins.append(S + D); cs.append(D)
s, e = RUN
assert sorted(wins) == list(range(s, e + 1)) and e - s + 1 >= 2
X = ABSORBER_LOW
assert s - 1 >= 2 * X + 4 and 2 * (s - 1) - X - 2 >= K and e + 1 <= K - 1
print('run [%d,%d]; absorber low blocks %d,%d; strict: s-1-2X-4=%d >=0, 2(s-1)-X-2-K=%d >=0; c=%d,%d'
      % (s, e, X, X + 1, s - 1 - 2 * X - 4, 2 * (s - 1) - X - 2 - K, s - 1 - X, e - X))
used += list(range(s - 1, e + 2)) + [X, X + 1]; cs += [s - 1 - X, e - X]
assert sorted(used) == list(range(K)), 'blocks'
assert len(set(cs)) == len(cs)
print('blocks: exact partition of 0..44;  coarse differences:', sorted(cs))
