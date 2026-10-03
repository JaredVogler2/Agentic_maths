#!/usr/bin/env python3
"""Red-team independent count: Singular (std, vdim, elimination of a random linear form) + PARI polsturm,
and msolve with a different variable order. Written independently of A3 scripts; reads only parameters JSON."""
import sys, json, subprocess, random, os
from fractions import Fraction
def load(path):
    d=json.load(open(path))
    b={k:Fraction(v) for k,v in d['b'].items()}
    P=[Fraction(p) for p in d['P']]
    return b,P
def eqs(b,P):
    # variables c1 s1 c2 s2 c3 s3 ; node 4: c=1,s=0. sin(ti-tk)= s_i c_k - c_i s_k
    c={1:'c1',2:'c2',3:'c3',4:'1'}; s={1:'s1',2:'s2',3:'s3',4:'0'}
    L=1
    for v in list(b.values())+P: L=L*v.denominator//__import__('math').gcd(L,v.denominator)
    out=[]
    for i in (1,2,3):
        out.append(f"{c[i]}^2+{s[i]}^2-1")
        terms=[]
        for k in (1,2,3,4):
            if k==i: continue
            key=f"{min(i,k)}{max(i,k)}"; B=int(b[key]*L)
            if k==4: terms.append(f"({B})*{s[i]}")
            else: terms.append(f"({B})*({s[i]}*{c[k]}-{c[i]}*{s[k]})")
        terms.append(f"({-int(P[i-1]*L)})")
        out.append("+".join(terms))
    return out
def singular(E,seed,tag):
    rng=random.Random(seed); co=[rng.randint(-50,50) or 7 for _ in range(6)]
    V=['c1','s1','c2','s2','c3','s3']
    u="+".join(f"({a})*{v}" for a,v in zip(co,V))
    scr=f"""ring r=0,(c1,s1,c2,s2,c3,s3,t),dp; option(redSB);
ideal I={','.join(E)},t-({u});
ideal G=std(I); print("vdim="+string(vdim(G)));
ideal J=eliminate(G,c1*s1*c2*s2*c3*s3);
print("nelim="+string(size(J)));
print("deg="+string(deg(J[1])));
write(":w {tag}_elim.txt", J[1]);
quit;"""
    open(f"{tag}.sing","w").write(scr)
    r=subprocess.run(["Singular","-q",f"{tag}.sing"],capture_output=True,text=True,timeout=1200)
    return r.stdout, co
def gp(tag):
    f=open(f"{tag}_elim.txt").read().strip().rstrip(';')
    scr=f"f={f};\nprint(\"poldegree=\",poldegree(f,t));\nprint(\"gcd_with_deriv_deg=\",poldegree(gcd(f,deriv(f,t)),t));\nprint(\"polsturm=\",polsturm(f));\nprint(\"nroots_realroots=\",#polrootsreal(f));\n"
    open(f"{tag}.gp","w").write(scr)
    r=subprocess.run(["gp","-q","-s","200000000",f"{tag}.gp"],input="",capture_output=True,text=True,timeout=600)
    return r.stdout
def msolve(E,tag):
    # different variable order than A3
    V=['s3','c3','s2','c2','s1','c1']
    import sympy as sp
    syms=sp.symbols(V)
    EE=[str(sp.expand(sp.sympify(e.replace('^','**')))).replace('**','^').replace(' ','') for e in E]
    open(f"{tag}.ms","w").write(",".join(V)+"\n0\n"+",\n".join(EE)+"\n")
    r=subprocess.run(["msolve","-f",f"{tag}.ms","-o",f"{tag}.msout","-t","2"],capture_output=True,text=True,timeout=1200)
    txt=open(f"{tag}.msout").read()
    return txt
if __name__=="__main__":
    path=sys.argv[1]; tag=sys.argv[2]
    b,P=load(path); E=eqs(b,P)
    print("params",{k:str(v) for k,v in b.items()},[str(p) for p in P])
    for seed in (101,202):
        o,co=singular(E,seed,f"{tag}_s{seed}"); print("Singular seed",seed,"u=",co,o.strip().replace("\n"," "))
        print("PARI:",gp(f"{tag}_s{seed}").strip().replace("\n"," "))
    txt=msolve(E,tag)
    # count real boxes: msolve output [0, [1, [ [box],[box] ...]]] ; count top-level solutions
    import re
    body=txt[txt.find('[1,'):] if '[1,' in txt else txt
    print("msolve raw head:",txt[:60].replace("\n"," "))
    open(f"{tag}_msolve_written.txt","w").write(txt)
