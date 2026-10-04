"""Integer hat-sequences of Bui's system (equalities in the recurrences, hat(1)=exact(1)) vs exact counts."""
import sys; sys.path.insert(0,'../A2_enum')
from patterns import counts
from systems import SYS17, SYS6, SYS2
def hat(sy,init,N,Nmax):
    """sequences equal to init for n<=N and to the recurrence for N<n<=Nmax (exact integers)."""
    seq={S:[0]*(Nmax+1) for S in sy}
    for S in sy:
        for n in range(1,N+1): seq[S][n]=init[S][n-1]
    def conv(vs,n):
        if len(vs)==1: return seq[vs[0]][n] if n>=1 else 0
        return sum(seq[vs[0]][i]*conv(vs[1:],n-i) for i in range(1,n))
    for n in range(N+1,Nmax+1):
        done=set()
        while len(done)<len(sy):   # same-index dependencies (F=G+P etc.): resolve in dependency order
            prog=False
            for S,terms in sy.items():
                if S in done: continue
                deps={v for co,k,vs in terms if k==0 and len(vs)==1 for v in vs}
                if deps-done: continue
                tot=0
                for co,k,vs in terms:
                    if not vs: tot+= co if n==k else 0
                    elif n-k>=1: tot+=co*conv(vs,n-k)
                seq[S][n]=tot; done.add(S); prog=True
            assert prog,"cyclic"
    return seq
if __name__=="__main__":
    cnt=counts(sys.argv[1]); cnt['Fb']=cnt['F']; cnt['Gb']=cnt['G']; Nx=len(cnt['A'])
    for name,sy in (("SYS2",SYS2),("SYS6",SYS6),("SYS17",SYS17)):
        h=hat(sy,cnt,1,Nx)
        print(name)
        for S in sy: print(" ",S,"hat/exact:",["%.3f"%(h[S][n]/cnt[S][n-1]) if cnt[S][n-1] else ('0' if h[S][n]==0 else 'inf') for n in range(1,Nx+1)])
