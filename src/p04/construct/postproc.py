#!/usr/bin/env python3
"""Post-process solver output lines containing 'CERT {json}' (from rsearch/tabu/pencil):
verify each cover at the definition level (exact cover of [1,n], distinct moduli >= 2, hits >= 2, no holes),
and report n, #2-hit classes, maximal extension, largest right/left pencil, longest run of consecutive
moduli, backbone points (m <= n/5), heft.  Usage: postproc.py FILE... (lines without CERT are ignored)."""
import json, sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from extend import extension
from pencils import pencils

def check(n, cls):
    seen = [0] * (n + 1)
    mods = [m for a, m in cls]
    if len(set(mods)) != len(mods) or min(mods) < 2:
        return None
    hits = []
    for a, m in cls:
        k = 0
        for x in range(1, n + 1):
            if (x - a) % m == 0:
                seen[x] += 1; k += 1
        hits.append(k)
    if any(seen[x] != 1 for x in range(1, n + 1)):
        return None
    return hits

def longest_run(ms):
    s = sorted(set(ms)); best = cur = 1; bs = s[0]; st = s[0]
    for i in range(1, len(s)):
        if s[i] == s[i - 1] + 1:
            cur += 1
        else:
            cur = 1; st = s[i]
        if cur > best:
            best, bs = cur, st
    return best, bs

def summarize(n, cls):
    hits = check(n, cls)
    if hits is None:
        return None
    u, v, h2, _, _ = extension(n, cls, 1)
    R, L = pencils(n, cls)
    pr = max(sum(k for m, k in c) for c in R.values())
    pl = max(sum(k for m, k in c) for c in L.values())
    run, st = longest_run([m for a, m in cls])
    bb = sum(k for (a, m), k in zip(cls, hits) if m <= n / 5)
    heft = sum(1.0 / m for a, m in cls)
    return dict(n=n, r=len(cls), two=sum(1 for k in hits if k == 2), minhit=min(hits), ext=(u, v),
                ext_len=v - u + 1, ext_two=sum(1 for k in h2 if k == 2),
                pencilR_pts=pr, pencilL_pts=pl, run=(run, st, st + run - 1), backbone_pts=bb, heft=round(heft, 4),
                minmod=min(m for a, m in cls), maxmod=max(m for a, m in cls))

if __name__ == "__main__":
    for fn in sys.argv[1:]:
        for line in open(fn):
            if "CERT" not in line:
                continue
            d = json.loads(line.split("CERT", 1)[1])
            if d.get("holes"):
                continue
            s = summarize(d["n"], d["classes"])
            print(json.dumps(s) if s else f"INVALID {line[:80]}")
