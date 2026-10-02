"""Scan n: does [1,n] have an IRDCS whose classes all have 2 or 3 points? (then min modulus >= (n+1)/4)"""
import sys, json, time
from pairs import solve
lo, hi, tl = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3])
for n in range(lo, hi + 1):
    t = time.time(); st, sol = solve(n, 2, h3=True, tl=tl)
    print(json.dumps({"n": n, "status": st, "secs": round(time.time() - t, 1),
                      "minmod": min((c[1] - c[0] for c in sol), default=None), "classes": sorted(sol)}), flush=True)
