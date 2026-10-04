"""Exact small-n check of Bui's inequalities (2412.20143 Thm 1; 2511.00461v2 Lemma 1 and Lemma 'full')
against brute-force occurrence counts."""
import sys; sys.path.insert(0,'../A1_initial_terms')
from patterns import counts
from systems import SYS2, SYS6, SYS17
path=sys.argv[1]; cnt=counts(path); N=len(cnt['A'])
cnt['Fb']=cnt['F']; cnt['Gb']=cnt['G']
def val(S,n): return cnt[S][n-1] if 1<=n<=N else 0
def conv(vs,n):
    if len(vs)==1: return val(vs[0],n)
    return sum(val(vs[0],i)*conv(vs[1:],n-i) for i in range(1,n))
def rhs(terms,n):
    tot=0
    for co,k,vs in terms:
        if not vs: tot+= co if n==k else 0
        else: tot+=co*conv(vs,n-k)
    return tot
print("counts n=1..%d"%N)
for k in ['A']+sorted(x for x in cnt if x not in('A','Fb','Gb')): print(k,cnt[k])
nchk=0; bad=0; tight=[]
for name,sy in (("2412.20143 Thm1",SYS2),("2511 Lemma1",SYS6),("2511 Lemma full",SYS17)):
    for S,terms in sy.items():
        for n in range(1,N+1):
            l=val(S,n); r=rhs(terms,n); nchk+=1
            if l>r: bad+=1; print("VIOLATION",name,S,n,l,r)
            if n>=2 and l==r: tight.append((name,S,n))
# A(n) <= G(n)
for n in range(1,N+1):
    nchk+=1
    if cnt['A'][n-1]>cnt['G'][n-1]: bad+=1; print("VIOLATION A<=G",n)
print("checked",nchk,"inequality instances, violations:",bad)
print("equalities at n>=2:",len(tight), sorted(set((a,b) for a,b,c in tight)))
assert nchk>0 and bad==0
