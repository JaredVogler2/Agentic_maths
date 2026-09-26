"""Greedy / randomized shrinking of the KMNS expansion: replace McGee 5-poles by 3-vertex tree 5-poles where girth >= 7
survives. Uncolourability of every expansion is implied by 'Q has no NZ Z2^2-flow' (checked in run_kmns.py)."""
import random, sys, time, itertools, json
from snarklib import *
from kmns import *

def has_short_cycle(n, E, limit=7):
    adj = [[] for _ in range(n)]
    for a, b in E: adj[a].append(b); adj[b].append(a)
    for s in range(n):
        dist = {s: 0}; par = {s: -1}; q = [s]
        for v in q:
            if dist[v] >= 3: break
            for w in adj[v]:
                if w == par[v]: continue
                if w in dist:
                    if dist[v] + dist[w] + 1 < limit: return True
                else: dist[w] = dist[v] + 1; par[w] = v; q.append(w)
    return False

Q = build_Q(); n, E, W, par = Q
PM, PT = pole_mcgee(), pole_tree()
tree_perms = []
seen = set()
for p in itertools.permutations(range(5)):
    key = tuple(sorted([tuple(sorted((p.index(0), p.index(1)))), tuple(sorted((p.index(3), p.index(4))))])) + (p.index(2),)
    if key not in seen: seen.add(key); tree_perms.append(list(p))
print('distinct tree attachments:', len(tree_perms))
seed = int(sys.argv[1]) if len(sys.argv) > 1 else 0
tries = int(sys.argv[2]) if len(sys.argv) > 2 else 20
tlimit = float(sys.argv[3]) if len(sys.argv) > 3 else 240
rng = random.Random(seed)
best = None; t0 = time.time(); hist = []
for t in range(tries):
    if time.time() - t0 > tlimit: break
    poles = {s: PM for s in W}; perms = {s: [0, 1, 2, 3, 4] for s in W}
    order = W[:]; rng.shuffle(order)
    for s in order:
        cand = tree_perms[:]; rng.shuffle(cand)
        for p in cand:
            poles[s] = PT; perms[s] = p
            gn, gE = expand(Q, poles, perms)
            if not has_short_cycle(gn, gE): break
        else:
            poles[s] = PM; perms[s] = [0, 1, 2, 3, 4]
    gn, gE = expand(Q, poles, perms)
    ntree = sum(1 for s in W if poles[s] is PT)
    hist.append(ntree)
    if best is None or gn < best[0]:
        best = (gn, gE, {s: ('T' if poles[s] is PT else 'M', perms[s]) for s in W})
        print('try %d: trees=%d n=%d (%.1fs)' % (t, ntree, gn, time.time() - t0), flush=True)
print('tries done:', len(hist), 'tree-count histogram:', {k: hist.count(k) for k in sorted(set(hist))})
gn, gE, choice = best
st = check_struct(gn, gE); print('best:', st['raw'].replace('\n', ' | '))
ok, col, dt = colour_sat(gn, gE); print('best 3-edge-colourable (cadical195):', ok, '%.2fs' % dt)
open('kmns_shrunk_best.edges', 'w').write(to_edgelist_text(gn, gE, 'T2-N05 pilot: KMNS expansion with tree 5-poles where possible; n=%d' % gn))
json.dump({str(k): v for k, v in choice.items()}, open('kmns_shrunk_best_choice.json', 'w'))
