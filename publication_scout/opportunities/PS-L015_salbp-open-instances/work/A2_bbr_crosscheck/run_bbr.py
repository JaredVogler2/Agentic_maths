#!/usr/bin/env python3
"""Second solver: public BBR code (Sewell-Jacobson / Morrison et al., backtracking variant, from
assembly-line-balancing.de BBR-for-SALBP1.zip; built locally, path in env BBR_BIN) on the same pilot instances.
Instances are topologically renumbered (BBR requires i<j arcs and no <order strength> section); the solution is mapped
back and checked on the ORIGINAL instance by A1's independent checker. Usage: run_bbr.py [timelimit]"""
import json, os, subprocess, sys
sys.path.insert(0,'../A1_checker_cpsat'); sys.path.insert(0,'../A3_bbr_open_attempt')
from alb import read_alb
from check_salbp1 import check
BIN=os.environ.get('BBR_BIN','salb_bt'); TL=sys.argv[1] if len(sys.argv)>1 else '60'
rows=json.load(open('../A1_checker_cpsat/pilot_results.json')); out=[]; nchk=0
for r in rows:
    sz=r['set'][2:]; name=r['instance']
    path=f'../data/small data set_n=20/small data set_n=20/{name}.alb' if sz=='20' else f'../data/large data set_n=100/large data set_n=100/{name}.alb'
    subprocess.run([sys.executable,'../A3_bbr_open_attempt/renumber.py',path,'/tmp/_topo.alb'],check=True,capture_output=True)
    p=subprocess.run([BIN,'-b','1','-t',TL,'/tmp/_topo.alb'],capture_output=True,text=True,errors='replace')
    mp={int(a):int(b) for a,b in (l.split() for l in open('/tmp/_topo.alb.map'))}
    sol={}; ver=None; val=None
    lines=p.stdout.splitlines()
    try: start=next(i for i,l in enumerate(lines) if l.startswith('Solution with'))
    except StopIteration: start=None
    if start is not None:
        for l in lines[start+1:]:
            q=l.split()
            if len(q)==2 and q[0].isdigit() and q[1].isdigit(): sol[mp[int(q[0])]]=int(q[1])
            elif 'verified_optimality' in l: break
    for l in lines:
        if 'verified_optimality' in l:
            ver=int(l.split('verified_optimality =')[1].split(';')[0]); val=int(l.split('value =')[1].split(';')[0])
    m=None
    if sol:
        m,_,_=check(read_alb(path),sol); nchk+=1
    out.append(dict(instance=name,bbr_verified=ver,bbr_value=val,checked_m=m,cpsat_status=r['status'],cpsat_obj=r['obj'],cpsat_bound=r['bound'],xlsx=r['xlsx_opt_LB_UB']))
    print(out[-1],flush=True)
json.dump(out,open('bbr_crosscheck.json','w'),indent=1,default=str)
agree=sum(1 for o in out if o['cpsat_status']=='OPTIMAL' and o['bbr_verified']==1 and o['bbr_value']==o['cpsat_obj'])
both=sum(1 for o in out if o['cpsat_status']=='OPTIMAL' and o['bbr_verified']==1)
print(f"checked {nchk} BBR solutions with the independent checker; {agree}/{both} instances proved optimal by both solvers agree")
