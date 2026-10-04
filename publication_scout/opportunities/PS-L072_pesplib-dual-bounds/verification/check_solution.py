#!/usr/bin/env python3
"""Definition-level PESP solution checker (PS-L072), written from the PESPlib page definition.
Instance line: N; O; T; L; U; W  (activity, origin event, target event, lower, upper, weight), period T=60.
Solution line: N; D  (activity, duration = periodic tension x_a).
Feasible iff (1) every activity has exactly one duration, (2) L_a <= x_a <= U_a, (3) the tensions are periodic:
there is an event potential pi with x_a == pi[T_a] - pi[O_a] (mod 60) for every activity.
Objective = weighted slack sum_a W_a (x_a - L_a).  Pure integer arithmetic.
(3) is checked by BFS over an undirected spanning forest assigning pi, then testing every activity."""
import sys
from collections import defaultdict, deque
PERIOD = 60

def read_rows(path, ncol):
    rows = []
    for line in open(path):
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        parts = [int(p) for p in line.split(';')]
        assert len(parts) == ncol, (path, line)
        rows.append(parts)
    return rows

def check(inst_path, sol_path, verbose=True, complete_zero_weight=False):
    acts = read_rows(inst_path, 6)
    sol = read_rows(sol_path, 2)
    dur = {}
    for n, d in sol:
        if n in dur:
            return False, 'duplicate activity %d in solution' % n
        dur[n] = d
    ids = [a[0] for a in acts]
    assert len(set(ids)) == len(ids), 'duplicate activity id in instance'
    if set(dur) - set(ids):
        return False, 'solution lists activities not in instance'
    missing = [a for a in acts if a[0] not in dur]
    if missing and not complete_zero_weight:
        return False, 'solution activity set differs from instance (%d vs %d)' % (len(dur), len(ids))
    if any(a[5] != 0 for a in missing):
        return False, 'an omitted activity has nonzero weight'
    listed = [a for a in acts if a[0] in dur]
    adj = defaultdict(list)
    for n, o, t, l, u, w in listed:
        x = dur[n]
        if not (l <= x <= u):
            return False, 'activity %d: x=%d outside [%d,%d]' % (n, x, l, u)
        adj[o].append((t, x)); adj[t].append((o, -x))
    pi = {}
    for root in sorted(adj):
        if root in pi:
            continue
        pi[root] = 0
        dq = deque([root])
        while dq:
            v = dq.popleft()
            for nb, x in adj[v]:
                if nb not in pi:
                    pi[nb] = (pi[v] + x) % PERIOD
                    dq.append(nb)
    events = set(a[1] for a in acts) | set(a[2] for a in acts)
    if missing:
        # completion: omitted (zero-weight) activities need a duration in [l,u] congruent to pi_t - pi_o.
        # Valid only if the listed activities connect all events (pi then unique up to a constant per component;
        # here we require ONE component so the omitted activities' tensions are determined).
        comps = 0
        seen = set()
        for r in adj:
            if r in seen: continue
            comps += 1; st = [r]; seen.add(r)
            while st:
                v = st.pop()
                for nb, _ in adj[v]:
                    if nb not in seen: seen.add(nb); st.append(nb)
        if comps != 1 or seen != events:
            return False, 'listed activities do not connect all events (%d comps, %d/%d events)' % (comps, len(seen), len(events))
        for n, o, t, l, u, w in missing:
            x = l + ((pi[t] - pi[o] - l) % PERIOD)
            if x > u:
                return False, 'omitted activity %d has no feasible duration' % n
            dur[n] = x
        if verbose:
            print('completed %d omitted zero-weight activities' % len(missing))
    nviol = 0
    for n, o, t, l, u, w in acts:
        if (pi[t] - pi[o] - dur[n]) % PERIOD != 0:
            nviol += 1
    if nviol:
        return False, '%d activities violate periodicity' % nviol
    obj = sum(w * (dur[n] - l) for n, o, t, l, u, w in acts)
    if verbose:
        print('checked %d activities, %d events; feasible; weighted slack = %d' % (len(acts), len(pi), obj))
    return True, obj

if __name__ == '__main__':
    czw = '--complete-zero-weight' in sys.argv
    args = [a for a in sys.argv if not a.startswith('--')]
    sys.argv = args
    ok, res = check(sys.argv[1], sys.argv[2], complete_zero_weight=czw)
    print('RESULT', ok, res)
    if len(sys.argv) > 3:
        assert ok and res == int(sys.argv[3]), 'objective mismatch vs claimed %s' % sys.argv[3]
        print('MATCHES CLAIMED', sys.argv[3])
