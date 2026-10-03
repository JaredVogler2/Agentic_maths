"""Task A: icosahedral fullerenes GC_{h,k}(C20), v = 20T, T = h^2+hk+k^2, h >= k >= 0. Resumable (results/ico.jsonl)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from goldberg import gc_transform, dodecahedron
from eval_core import evaluate, done_names
Tmax = int(sys.argv[1]) if len(sys.argv) > 1 else 60
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results', 'ico.jsonl')
os.makedirs(os.path.dirname(out), exist_ok=True)
D = dodecahedron()
pairs = sorted([(h*h+h*k+k*k, h, k) for h in range(1, 20) for k in range(0, h+1) if h*h+h*k+k*k <= Tmax])
done = done_names(out)
for T, h, k in pairs:
    name = f'ico_{h}_{k}'
    if name in done: continue
    g = gc_transform(D, h, k)
    r = evaluate(g, name, 'icosahedral GC_{h,k}(C20)', {'h': h, 'k': k, 'T': T}, out,
                 mip_tl=600 if T <= 30 else 400, bb_tl=900, cpsat_tl=120)
    print(name, r['v'], r['C_lower'], r['bound'], r['cert'], r.get('aut_order'), r['sec'], flush=True)
