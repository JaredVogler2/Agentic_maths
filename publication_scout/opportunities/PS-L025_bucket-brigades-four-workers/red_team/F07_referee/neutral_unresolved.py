"""Replay neutral.py's RNG to recover the start left unresolved at v = (101/100,1,1,1) and follow it exactly."""
import random, time
from fractions import Fraction as Fr
from bb import closed_step, zero_set, rclass, gaps
from run_ties import classify, rand_state
rng = random.Random(11)
NEU = [(2, 1, 1, 1), (3, 1, 1, 1), (Fr(101, 100), 1, 1, 1), (7, 2, 2, 2), (1000, 1, 1, 1), (Fr(3, 2), 1, 1, 1)]
for v in NEU:
    [Fr(rng.randint(1, 10**6 - 1), 10**6) for _ in range(10)]
for j, v in enumerate(NEU):
    v = tuple(Fr(c) for c in v)
    for i in range(100):
        mode = 'coinc' if i % 5 == 4 else ('big' if i % 10 == 3 else 'plain')
        x0 = rand_state(rng, mode)
        if j != 2:
            continue
        r = classify(x0, v, 4000)
        if r['out'] == 'cycle':
            continue
        print('unresolved start', [str(c) for c in x0], 'class at 4000:', r['cls'], 'g since t =', r['t0'], flush=True)
        t = time.time()
        r2 = classify(x0, v, 60000, ev_steps=30)
        print('  extended to 60000 resets:', {k: str(val)[:100] for k, val in r2.items()}, 'secs', round(time.time() - t))
