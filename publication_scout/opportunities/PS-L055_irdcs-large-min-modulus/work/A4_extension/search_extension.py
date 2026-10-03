"""Reproduce bounded searches; OR-Tools 9.15.6755. Four workers may change witnesses/timing."""
import json,pathlib,time
from coarse_model import solve
for K,c,budget in [(45,12,40),(68,18,40),(72,19,40),(76,20,40),(80,21,40),(84,22,40),(88,23,40),(61,16,25),(65,17,25)]:
    start=time.monotonic()
    status,plan,ngadgets=solve(K,tl=budget,workers=4,minc=c)
    rec=dict(K=K,minc=c,status=status,plan=plan,ngadgets=ngadgets,elapsed=time.monotonic()-start)
    print(json.dumps(rec),flush=True)
    # Preserve archived evidence: reruns have a distinct filename.
    pathlib.Path(__file__).with_name('rerun_K%d.json'%K).write_text(json.dumps(rec,indent=2)+'\n')
