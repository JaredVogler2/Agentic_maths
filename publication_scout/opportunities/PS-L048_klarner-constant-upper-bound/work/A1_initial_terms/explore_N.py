"""Float exploration (not a proof): growth threshold of Bui's systems when the first N terms of every sequence are
replaced by exact brute-force counts (work/A2_enum)."""
import sys; sys.path.insert(0,'../A2_enum')
from patterns import counts
from systems import SYS17, SYS6, SYS2
from threshold import correction, evalp
def iterate0(sy,z,cor,P,it=200000,cap=1e6):
    v={S:evalp(P[S],z) for S in sy}; cz={S:evalp(cor[S],z) for S in sy}
    for _ in range(it):
        nv={}
        for S,terms in sy.items():
            tot=cz[S]
            for co,k,vs in terms:
                p=co*z**k
                for x in vs: p*=v[x]
                tot+=p
            nv[S]=tot
        d=max(abs(nv[S]-v[S]) for S in sy); v=nv
        if max(v.values())>cap: return None
        if d<1e-14: return v
    return None
def thr(sy,init,N,lo=0.2,hi=0.26,steps=34):
    cor=correction(sy,init,N); P={S:[0]+list(init[S][:N]) for S in sy}
    for _ in range(steps):
        mid=(lo+hi)/2
        if iterate0(sy,mid,cor,P) is None: hi=mid
        else: lo=mid
    return lo
if __name__=="__main__":
    cnt=counts(sys.argv[1]); cnt['Fb']=cnt['F']; cnt['Gb']=cnt['G']
    Ns=[int(a) for a in sys.argv[3:]]
    sy={'17':SYS17,'6':SYS6,'2':SYS2}[sys.argv[2]]
    for N in Ns:
        z=thr(sy,cnt,N); print("N=%2d zeta*~%.7f bound~%.5f"%(N,z,1/z),flush=True)
