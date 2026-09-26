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

