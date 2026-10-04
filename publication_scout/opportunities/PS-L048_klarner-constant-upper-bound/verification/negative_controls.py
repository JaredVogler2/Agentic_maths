"""Mutated certificates must be rejected by check_cert.py."""
import json, subprocess, sys, copy
src=sys.argv[1]; c0=json.load(open(src)); n=0; rej=0
def run(c,label):
    global n,rej
    json.dump(c,open('/tmp/_mut.json','w'))
    r=subprocess.run([sys.executable,'check_cert.py','/tmp/_mut.json','A001168_bfile.txt'],capture_output=True,text=True)
    n+=1; ok=(r.returncode!=0); rej+=ok
    print("%-45s %s"%(label,"REJECTED (good)" if ok else "ACCEPTED (BAD)"))
# 1 claim a lower bound B with the same values: zeta = 100/450
c=copy.deepcopy(c0); c['zeta']=[100,449]; run(c,"zeta raised (claim 4.49)")
# 2 lower one value by 1e-6 for each variable in turn (subset)
for k in ['G','F','U','P','Z']:
    c=copy.deepcopy(c0); a,b=c['values'][k]; c['values'][k]=[a-b//10**6,b]; run(c,"value %s lowered by 1e-6"%k)
# 3 decrease an exact count (makes P smaller -> correction inconsistent)
c=copy.deepcopy(c0); c['exact_counts']['G'][-1]-=10**5; run(c,"count G(N) decreased by 1e5")
# 4 raise an exact count above Bui's recurrence value
c=copy.deepcopy(c0); c['exact_counts']['C'][-1]*=2; run(c,"count C(N) doubled")
# 6 (added after RT01 C1) fine-scale control: raise zeta by a relative 1e-11 (slack(ii) is ~1e-12, so this must fail)
c=copy.deepcopy(c0); a,b=c['zeta']; c['zeta']=[a*(10**11+1),b*10**11]; run(c,"zeta raised by relative 1e-11")
# 7 fine-scale control: lower every value by a relative 1e-10
c=copy.deepcopy(c0)
for k in c['values']:
    a,b=c['values'][k]; c['values'][k]=[a*(10**10-1),b*10**10]
run(c,"all values lowered by relative 1e-10")
# 5 wrong A(n)
c=copy.deepcopy(c0); c['A'][5]+=1; run(c,"A(6) off by one")
print("negative controls:",n,"run,",rej,"rejected"); assert n>0 and rej==n
