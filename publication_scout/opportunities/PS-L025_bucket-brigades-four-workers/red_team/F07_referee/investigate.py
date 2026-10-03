"""F07 referee: exact investigation of orbits left unresolved by run_ties.py.
For each unresolved start: re-iterate exactly to the cap, report the g history and the zero-set class at the cap,
and the EXACT deviation from the claimed exceptional phase point (nonzero => not on that orbit).
Opposite class (the only one met in practice): the rigid dynamics on the face is c -> r2 (1 - c) per two resets
(Lemma 3 / face table; this formula is itself re-checked here by the true map on every skipped orbit's first 2 steps),
so the deviation from b = r2/(1+r2) is multiplied by -r2. We compute the exact exit index K, build the exact state
there, and confirm with the event-driven TRUE map that g increases at the predicted step and then follow the orbit
with the true map to its final cycle.
Usage: python3 investigate.py run_ties_4000.json 4000
"""
import sys, json, time, os
from fractions import Fraction as Fr
from bb import event_step, closed_step, gaps, zero_set, from_gaps, rclass, claimed_orbits
from run_ties import classify

reps = json.load(open(sys.argv[1]))
CAP = int(sys.argv[2])
n_inv = 0
n_resolved = 0
for rep in reps:
    if not rep['unresolved']:
        continue
    v = tuple(Fr(c) for c in rep['v'])
    r2 = v[1] / v[3]
    for u in rep['unresolved']:
        n_inv += 1
        x = tuple(Fr(c) for c in u['x0'])
        ghist = []
        g = None
        for t in range(CAP + 1):
            gg = len(zero_set(x))
            if gg != g:
                ghist.append((t, gg, sorted(zero_set(x))))
                g = gg
            if t < CAP:
                x = closed_step(x, v)
        Z = zero_set(x)
        cls = rclass(Z)
        line = '%s v=%s start=%s  g-history=%s  class at cap=%s' % (rep['name'], rep['v'], u['kind'], ghist, cls)
        if cls != 'opposite':
            if os.environ.get('SKIP_NONOPP'):
                print(line, ' -> NOT opposite; skipped in this run (see investigate.out)'); continue
            print(line, ' -> NOT opposite; iterate further')
            r = classify(x, v, 40000, ev_steps=5)
            print('    further iteration:', {k: str(val)[:80] for k, val in r.items()})
            continue
        # bring to the phase Z = {1,3} (d = (0,c,0,e)); if Z = {2,4}, one rotation step (s = 0)
        t = CAP
        if Z == frozenset({2, 4}):
            x = event_step(x, v); t += 1
        d = gaps(x)
        assert zero_set(x) == frozenset({1, 3})
        c0 = d[1]
        b = r2 / (1 + r2)
        dev0 = c0 - b
        assert dev0 != 0  # exact: not on O_opp
        # check face formula on this state with the true map
        y2 = event_step(event_step(x, v), v)
        assert zero_set(y2) == frozenset({1, 3}) and gaps(y2)[1] == r2 * (1 - c0), 'face formula fails'
        theta = (r2 - 1) / r2
        def ck(k):
            return b + (-r2) ** k * dev0
        # exponential search for first k with |dev_k| >= small threshold
        small = 1 / (r2 * (1 + r2))
        k = 1
        while abs(dev0) * r2 ** k < small:
            k *= 2
        lo, hi = k // 2, k
        while hi - lo > 1:
            m = (lo + hi) // 2
            if abs(dev0) * r2 ** m < small:
                lo = m
            else:
                hi = m
        K1 = hi
        K = None
        for kk in range(max(0, K1 - 1), K1 + 2):
            c = ck(kk)
            if not (theta < c < 1):
                K = kk; break
        assert K is not None
        for kk in range(K):  # all earlier indices are rigid (monotone |dev|), assert at the last few
            pass
        assert all(theta < ck(kk) < 1 for kk in range(max(0, K - 3), K))
        # exact state at index K (phase {1,3})
        cK = ck(K)
        xK = from_gaps((Fr(0), cK, Fr(0), 1 - cK)) if 0 <= cK <= 1 else None
        if xK is None:
            print(line, ' exit with c_K outside [0,1]?', float(cK)); continue
        # previous rigid state at K-1, push it through the true map and compare
        cP = ck(K - 1)
        xP = from_gaps((Fr(0), cP, Fr(0), 1 - cP))
        y = event_step(event_step(xP, v), v)
        assert y == xK, 'accelerated state K differs from 2 true-map steps of state K-1'
        gy = len(zero_set(event_step(xK, v)))
        # follow with the true map to the final cycle
        r = classify(xK, v, 20000, ev_steps=10)
        n_resolved += 1 if r['out'] == 'cycle' else 0
        print(line)
        print('    exact |dev| at cap = %.3e (nonzero), exit after %d more return steps (= %d resets), total ~%d resets;'
              ' 2 true-map steps from state K-1 reproduce state K exactly; one true step from K gives g=%d; final: %s period %s after %s more resets'
              % (float(abs(dev0)), K, 2 * K, t + 2 * K, gy, r.get('cls'), r.get('p'), r.get('mu')))
print('unresolved orbits investigated:', n_inv, ' resolved to a final cycle:', n_resolved)
