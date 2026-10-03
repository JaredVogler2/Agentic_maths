# Drive the C++ checker over schedule JSONs (deep-dive's and red-team SAT ones) + mutation negative controls.
import json,subprocess,sys,random,os,glob
random.seed(4242)
def run(inst,starts,ms):
    open('/tmp/rt_st.txt','w').write(' '.join(map(str,starts)))
    p=subprocess.run(['./chk',inst,'/tmp/rt_st.txt',str(ms)],capture_output=True,text=True); return p.returncode==0,p.stdout.strip()
files=sys.argv[1:]; npass=nfail=0; mut_total=mut_rej=0
for f in files:
    o=json.load(open(f)); inst=o['instance']
    ROOT='/home/user/Agentic_maths/publication_scout/opportunities/PS-L014_cv-rcpsp-certified-closure'
    for base in ('',ROOT,os.path.dirname(os.path.abspath(f))):
        c=os.path.join(base,inst) if base else inst
        if os.path.exists(c): inst=c; break
    else: raise SystemExit('instance not found '+inst)
    ok,msg=run(inst,o['starts'],o['makespan']); print('PASS' if ok else 'FAIL',os.path.basename(f),msg)
    npass+=ok; nfail+=not ok
    S=o['starts']; n=len(S); d=[int(x) for x in open(inst).read().split()]
    muts=[]
    # 1 claim makespan-1
    muts.append(('claim-1',S,o['makespan']-1))
    # 2 drop one start
    muts.append(('drop',S[:-1],o['makespan']))
    # 3..6 random activity shifted earlier by 1..3 (keeps claimed ms) - may stay feasible; count only if checker differs from brute truth
    for t in range(6):
        j=random.randrange(1,n-1); S2=list(S); S2[j]=max(0,S2[j]-random.randint(1,3))
        if S2!=S: muts.append(('shift%d'%j,S2,o['makespan']))
    # 7 all starts at zero
    muts.append(('zeros',[0]*n,o['makespan']))
    for name,S2,ms in muts:
        ok2,msg2=run(inst,S2,ms); mut_total+=1; mut_rej+= (not ok2)
        print('   mut',name,'REJECTED' if not ok2 else 'accepted',msg2[:70])
print('CHECKED %d schedules: %d PASS %d FAIL; mutations %d, rejected %d'%(npass+nfail,npass,nfail,mut_total,mut_rej))
