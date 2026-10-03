#!/usr/bin/env python3
"""Singular-based complex count + Hermite quadratic form real count (algorithm independent of Sturm/eigen-isolation).
Singular: standard basis (dp), vdim(I) = complex count with multiplicity, vdim(radical(I)) = distinct count,
then Hermite matrix H[i][j] = Tr(m_{b_i b_j}) over the monomial basis b of Q[x]/I.
Hermite's theorem: rank(H) = #distinct complex roots, signature(H) = #distinct real roots.
Signature computed exactly: charpoly of symmetric rational H (python-flint fmpq_mat), all eigenvalues real,
so Descartes' rule of signs is exact for #positive eigenvalues (and on p(-t) for #negative)."""
import sys, subprocess, os, json
from fractions import Fraction as F
import flint
here=os.path.dirname(os.path.abspath(__file__))

SING=r'''
ring r=0,(c1,s1,c2,s2,c3,s3),dp;
option(redSB);
LIB "primdec.lib";
ideal I=%s;
ideal G=std(I);
int D=vdim(G);
ideal R=std(radical(I));
int Dr=vdim(R);
ideal B=kbase(G);
int n=size(B);
print("VDIM "+string(D));
print("VDIMRAD "+string(Dr));
print("DIM "+string(dim(G)));
// trace of multiplication by f
proc tr(poly f, ideal G, ideal B)
{
  int n=size(B); number t=0; int k; int l; poly g; matrix cf;
  for(k=1;k<=n;k++){
    g=reduce(f*B[k],G);
    if(g!=0){ cf=coef(g,c1*s1*c2*s2*c3*s3);
      for(l=1;l<=ncols(cf);l++){ if(cf[1,l]==B[k]){ t=t+leadcoef(cf[2,l]); } } }
  }
  return(t);
}
int i; int j;
for(i=1;i<=n;i++){ for(j=i;j<=n;j++){ print("H "+string(i)+" "+string(j)+" "+string(tr(B[i]*B[j],G,B))); } }
quit;
'''
def trace_line_fix():
    pass

def main(params, tag):
    subprocess.run([sys.executable, f'{here}/gen.py', params, f'{here}/{tag}'], check=True)
    polys=open(f'{here}/{tag}.polys.txt').read().split()
    script=SING % ','.join(polys)
    open(f'{here}/{tag}.sing','w').write(script)
    out=subprocess.run(['Singular','-q',f'{here}/{tag}.sing'],capture_output=True,text=True).stdout
    open(f'{here}/{tag}.sing.out','w').write(out)
    D=Dr=dim=None; H={}
    for line in out.splitlines():
        t=line.split()
        if not t: continue
        if t[0]=='VDIM': D=int(t[1])
        elif t[0]=='VDIMRAD': Dr=int(t[1])
        elif t[0]=='DIM': dim=int(t[1])
        elif t[0]=='H': H[(int(t[1])-1,int(t[2])-1)]=F(t[3])
    res={'tag':tag,'krull_dim':dim,'vdim':D,'vdim_radical':Dr}
    if D is None or D<=0 or dim!=0:
        return res
    n=D
    assert len(H)==n*(n+1)//2, 'Hermite matrix incomplete (Singular error?)'
    M=flint.fmpq_mat(n,n)
    for (i,j),v in H.items():
        M[i,j]=flint.fmpq(v.numerator,v.denominator); M[j,i]=M[i,j]
    cp=M.charpoly()
    co=[F(int(c.p),int(c.q)) for c in cp.coeffs()]  # low->high
    # strip zero eigenvalues
    k=0
    while co[k]==0: k+=1
    nz=co[k:]
    def signchanges(seq):
        s=[x for x in seq if x!=0]; return sum(1 for a,b in zip(s,s[1:]) if (a>0)!=(b>0))
    pos=signchanges(nz)
    neg=signchanges([c*(-1)**i for i,c in enumerate(nz)])
    assert pos+neg==len(nz)-1, 'Descartes count inconsistent (should be exact for real-rooted poly)'
    res.update({'hermite_rank':n-k,'hermite_pos':pos,'hermite_neg':neg,'hermite_signature_n_real':pos-neg})
    return res
if __name__=='__main__':
    print(json.dumps(main(sys.argv[1],sys.argv[2])))
