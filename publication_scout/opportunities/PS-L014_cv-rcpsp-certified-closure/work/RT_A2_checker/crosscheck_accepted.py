# Re-generate the RNG-identical mutations, and for every mutation the C++ checker ACCEPTED, confirm with the
# deep-dive's stdlib checker (a different implementation) that the mutated schedule is genuinely feasible.
import json,random,sys,subprocess,os
sys.path.insert(0,'../../verification'); from check_schedule import check
random.seed(4242); tot=agree=0
ROOT='/home/user/Agentic_maths/publication_scout/opportunities/PS-L014_cv-rcpsp-certified-closure'
for f in sys.argv[1:]:
    o=json.load(open(f)); inst=o['instance']
    for base in ('',ROOT,os.path.dirname(os.path.abspath(f))):
        c=os.path.join(base,inst) if base else inst
        if os.path.exists(c): inst=c; break
    S=o['starts']; n=len(S); muts=[('claim-1',S,o['makespan']-1),('drop',S[:-1],o['makespan'])]
    for t in range(6):
        j=random.randrange(1,n-1); S2=list(S); S2[j]=max(0,S2[j]-random.randint(1,3))
        if S2!=S: muts.append(('shift%d'%j,S2,o['makespan']))
    muts.append(('zeros',[0]*n,o['makespan']))
    for name,S2,ms in muts:
        open('/tmp/rt_st2.txt','w').write(' '.join(map(str,S2)))
        cpp=subprocess.run(['./chk',inst,'/tmp/rt_st2.txt',str(ms)],capture_output=True).returncode==0
        try:
            ok,msg,m2=check(inst,S2); py= ok and m2==ms
        except AssertionError: py=False
        tot+=1; agree+=(cpp==py)
        if cpp!=py or cpp: print(os.path.basename(f),name,'cpp',cpp,'py',py)
print('CROSS-CHECK: %d mutated schedules judged by both checkers, %d agree'%(tot,agree))
