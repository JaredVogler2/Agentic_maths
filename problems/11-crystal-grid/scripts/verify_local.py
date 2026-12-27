"""Independent interval audit of the Fourier certificates. Python-flint 0.9.
Usage: python verify_local.py CERTIFICATE. See GRID_SERIES.md for the proof.
"""
from flint import ctx, arb
from itertools import combinations_with_replacement as cwr, product, permutations
from collections import Counter
from functools import cache
import json
from itertools import combinations
import sys

if not __debug__:
    raise ValueError("Assertions required")
ctx.prec=160
J=json.load(open(sys.argv[1]), parse_float=arb)
r=J.get("rep",2)
assert r in (2,3,4,5,6) and J['version']=='local-3'
g=4*r
b=r**3
M=4*b-2
L=arb(39)*r/10
penalty=J.get('bonus',J.get('penalty',arb(1)/1000))
assert penalty>=0
q=(-2,2,4)
N=[3*b,b,b]
pi=arb.pi()
D=list(cwr(range(2*r+1),3))
cos=[(2*pi*i/g).cos() for i in range(g)]
# Product of sign averages, followed by all axis permutations.
@cache
def transform(h,x):
    a,b,c=x
    return sum(cos[a*i%g]*cos[b*j%g]*cos[c*k%g]
               for i,j,k in permutations(D[h+1]))/6

# Change alpha*L from 3.2 to 4. Subtract the change of the zero mode,
# an energy-neutral constant, so either set of equality weights works.
@cache
def reciprocal(t):
    return (-t*(pi/4)**2).exp()/(pi*L*t)

@cache
def direct(t):
    x=arb(t).sqrt()*39/40
    return (4*x/L).erfc()/x

@cache
def green(x):
    u,v,w=x
    lengths=Counter((i*g+u)**2+(j*g+v)**2+(k*g+w)**2
                    for i,j,k in product(range(-4,5), repeat=3))
    lengths.pop(0,None)
    real=sum(n*direct(t) for t,n in lengths.items())
    # Sum the nonnegative octant, grouping the other octants by signs.
    wave=arb(0)
    for i in range(14):
        for j in range(14):
            xy=cos[i*u%g]*cos[j*v%g]*(2 if i else 1)*(2 if j else 1)
            wave+=xy*sum(reciprocal(i*i+j*j+k*k)*cos[k*w%g]*(2 if k else 1)
                         for k in range(14) if i or j or k)
    self_energy=0 if any(x) else 8/L/pi.sqrt()
    # pi/L * (1/3.2^2 - 1/4^2)
    return (real+wave-self_energy+pi/L*9/256+arb("0 +/- 1e-39"),
            {t:n for t,n in lengths.items() if 1521*t<=160000})

def pair(i,j,x):
    kernel,short=green(x)
    value=arb("14.399645351950543")*q[i]*q[j]*kernel
    if i==0:
        A,R,C=map(arb,[("1388.77",".36262","175"),("1952.39",".33685","19.22"),
                         ("4590.7279",".261","0")][j])
        for t,mult in short.items():
            distance=arb(t).sqrt()*39/40
            value+=mult*(A*(-distance/R).exp()-C/distance**6)
    return value/2 if i==j else value

# Each occupied basis residue generates b sites. For an oriented displacement
# each matching ordered basis pair contributes b. No atom index file is used.
basis=[[(0,2,2),(2,0,2),(2,2,0)],[(0,0,0)],[(2,2,2)]]
orbit=Counter(tuple(sorted(min(t,g-t) for t in y)) for y in product(range(g),repeat=3))
assert sorted(orbit)==D
# Exhaust every subset with mutually separated neighbors. Work in half
# weights so the search uses integers. Check the common-center counts.
def sq(x): return sum(a*a for a in x)
def dist2(x,y): return sum((a-b)**2 for a,b in zip(x,y))
def packable(options):
    return max([0]+[(3 if sq(x)==3 else 2)+packable(
        [y for y in options[i+1:] if dist2(x,y)>=8])
        for i,x in enumerate(options)])
V=[v for v in product(range(-2,3),repeat=3) if 3<=sq(v)<=5]
assert len(V)==38 and packable(V)==12
for x,y in combinations(V,2):
    d=dist2(x,y)
    if d in (5,6):
        assert sum(tuple(c+a-b for c,a,b in zip(z,x,y)) in V for z in V)=={5:2,6:8}[d]
packing=J.get("packing",arb(0))
assert packing>=0
P=list(cwr(range(3),2))
assert len(J['eq'])==6
ref=arb(0)
# Periodicity cut, with the off-support indicator handled in the same way
# as the separate count multiplier. See PERIOD.md.
boundary=J['boundary']
assert boundary>=0
qshift=3 if r==2 else 6
K=2*qshift
fraction=arb(K)/(2*(b-1)**2)
penalty+=boundary*fraction
bound=penalty*M-6*b*packing-boundary*(5*b*qshift-K)
for (i,j),mu in zip(P,J['eq'],strict=True):
    bound+=mu*N[i]*N[j]
    counts=Counter(tuple((a-b)%4 for a,b in zip(A,B))
                   for A in basis[i] for B in basis[j])
    # Combine each nonnegative rank-one expansion by frequency.
    weights=Counter()
    for h,z,w in J["cuts"]:
        assert 0<=h<len(D)-1 and len(z)==3 and w>=0
        weights[h]+=w*z[i]*z[j]*(1 if i==j else 2)
    total=0
    for d in D:
        c=pair(i,j,d)
        freq=b*orbit[d]*counts[tuple(t%4 for t in d)]
        total+=freq
        ref+=freq*c
        rem=c-mu-sum(weight*transform(h,d) for h,weight in weights.items())
        # Add w times LHS - 6b, a nonpositive quantity.
        if (i,j)==(0,2):
            rem+=packing*{3:arb(3)/2,4:1,5:1}.get(sq(d),0)
        if (i,j)==(0,0):
            rem-=packing*{5:arb(1)/4,6:arb(1)/4}.get(sq(d),0)
        if (i,j)==(2,2):
            rem-=packing*{2:arb(5)/8,6:arb(1)/2}.get(sq(d),0)
        if i==j and d==(0,0,4):
            rem+=boundary
        if freq==0:
            rem-=penalty
        if not any(d):
            assert freq==(N[i] if i==j else 0)
            bound+=rem*freq
        else:
            cap=min(orbit[d]*N[i],orbit[d]*N[j],N[i]*N[j])
            if i==0 and 130**2*sum(t*t for t in d)<(135+[135,118,42][j])**2:
                cap=0
            assert 0<=freq<=cap
            bound+=cap*min(arb(0),rem.lower())
    assert total==N[i]*N[j]
print("grid",g,"formula units",b,"minimum off-support count",M,"multipliers",len(J["cuts"]))
print("reference eV",ref)
print("nontranslate lower bound eV",bound)
print("gap lower bound eV",bound-ref)
assert abs(ref*8/b+arb("1267.35732966675453287113602679279393"))<arb("1e-28")
assert bound>ref
print("PASS")
