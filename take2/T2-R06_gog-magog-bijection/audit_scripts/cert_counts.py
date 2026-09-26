import sys, time; sys.path.insert(0, '/home/user/Agentic_maths/src')
from p06 import gogmagog as gm
R='/home/user/Agentic_maths/results/P06/synth/r1/certs/'
for f in ['cb12_n6_k2.jsonl','cb12_n7_k2.jsonl']:
    t=time.time(); r=gm.check_certificate(R+f, enumerate_sets=True)
    print(f, 'ok=',r.get('ok'), 'errors=',r.get('errors')[:3] if r.get('errors') else [], {k:v for k,v in r.items() if k in ('n','k','count','pairs','num_pairs','sha256')}, f'{time.time()-t:.1f}s')
t=time.time()
row=[(n, gm.count_dp('gog',n,3), gm.count_dp('magog',n,3)) for n in range(3,13)]
print('(n,3) gog/magog DP:', row, f'{time.time()-t:.1f}s')
print('all equal:', all(a==b for _,a,b in row))
