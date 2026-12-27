"""Standalone SrTiO3 P1 grid certificate checker. Python 3.12 + python-flint.
No optimizer, search code, floating point trigonometry or uploaded energies.
Proof and conventions in PROOF.md. Do not disable assertions.
"""
from collections import Counter
from functools import cache
from itertools import combinations_with_replacement,product
from flint import arb as R,ctx
import sys,json

if not __debug__:
    raise SystemExit("Enable assertions")
ctx.prec=144
cert=json.load(open(sys.argv[1]),parse_float=R)
assert cert["version"]=="local-3"
r=cert["rep"]
assert r in range(2,7)
g=4*r
b=r**3
L=R("3.9")*r
pi=R.pi()
alpha=R("3.2")/L
charge=(-2,2,4)
rad=(135,118,42)  # hundredths of an angstrom
unit=R("14.399645351950543")
params={(0,0):("1388.77",".36262","175"),(0,1):("1952.39",".33685","19.22"),
        (0,2):("4590.7279",".261","0")}
shells=list(combinations_with_replacement(range(g//2+1),3))
pairs=list(combinations_with_replacement(range(3),2))
cube=list(product(range(-10,11),repeat=3))
cosines=[(2*pi*i/g).cos() for i in range(g)]


def shell(x): return tuple(sorted(min(t%g,(-t)%g) for t in x))
def dot(x,y): return sum(a*b for a,b in zip(x,y))
def sub(x,y): return tuple(a-b for a,b in zip(x,y))
orbits={d:[] for d in shells}
for x in product(range(g),repeat=3): orbits[shell(x)].append(x)


@cache
def fourier(k,d):
    return sum(cosines[dot(k,x)%g] for x in orbits[d])/len(orbits[d])


@cache
def dist(t): return L*R(t).sqrt()/g
@cache
def real(t): return (alpha*dist(t)).erfc()/dist(t)
@cache
def reciprocal(m): return (-(pi/(alpha*L))**2*m).exp()/(pi*L*m)


@cache
def kernel(d):
    lengths=Counter()
    waves=Counter()
    for x in cube:
        t=sum((g*a+b)**2 for a,b in zip(x,d))
        if t: lengths[t]+=1
        m=dot(x,x)
        if m: waves[m,dot(x,d)%g]+=1
    phi=sum(c*real(t) for t,c in lengths.items())
    phi+=sum(c*reciprocal(m)*cosines[q] for (m,q),c in waves.items())
    if not any(d): phi-=2*alpha/pi.sqrt()
    return phi+R("0 +/- 1e-38"),lengths


def coefficient(i,j,d):
    phi,lengths=kernel(d)
    e=unit*charge[i]*charge[j]*phi
    if (i,j) in params:
        a,rho,c=map(R,params[i,j])
        for t,w in lengths.items():
            if 39**2*t<=400**2:  # (39/40)*sqrt(t) <= 10
                e+=w*(a*(-dist(t)/rho).exp()-c/dist(t)**6)
    return e/2 if i==j else e


def cap(i,j,d):
    if not any(d): return 0
    if (i,j) in params and 390**2*dot(d,d)<(3*(rad[i]+rad[j]))**2: return 0
    return min(N[i]*N[j],min(N[i],N[j])*len(orbits[d]))


sites=[[],[],[]]
for v in product(range(0,g,2),repeat=3):
    cnt=sum(a%4==2 for a in v)
    if cnt!=1: sites[{0:1,2:0,3:2}[cnt]].append(v)
N=list(map(len,sites))
assert N==[3*b,b,b]

assert len(cert["eq"])==6
w,lam,nu=(cert[t] for t in ['packing','penalty','boundary'])
assert min(w,lam,nu)>=0
q=len(orbits[(0,0,4)])
threshold=4*b-2
ratio=R(2*q)/(2*b*b-threshold)
inc=R(0)
lower=threshold*lam-6*b*w-nu*((5*b-2)*q-ratio*threshold)
for p,(i,j) in enumerate(pairs):
    mu=cert["eq"][p]
    lower+=mu*N[i]*N[j]
    witness=Counter(shell(sub(x,y)) for x in sites[i] for y in sites[j])
    row=Counter()
    for h,v,u in cert["cuts"]:
        assert 0<=h<len(shells)-1 and len(v)==3 and u>=0
        row[shells[h+1]]+=u*(1 if i==j else 2)*v[i]*v[j]
    for d in shells:
        c=coefficient(i,j,d)
        inc+=c*witness[d]
        residual=c-mu
        if not witness[d]:
            residual-=lam+ratio*nu
        if i==j and d==(0,0,4):
            residual+=nu
        weight8={(0,0):{5:-2,6:-2},(0,2):{3:12,4:8,5:8},(2,2):{2:-5,6:-4}}
        residual+=w*weight8.get((i,j),{}).get(dot(d,d),0)/8
        residual-=sum(u*fourier(k,d) for k,u in row.items())
        if not any(d):
            assert witness[d]==(N[i] if i==j else 0)
            lower+=residual*witness[d]
        else:
            assert witness[d]<=cap(i,j,d)
            lower+=min(R(0),residual.lower())*cap(i,j,d)
print("grid",g,"candidate eV",inc)
print("gap lower bound eV",lower-inc)
assert lower-inc > R({2:"0.69625",3:"0.20714",4:"0.13502",5:"0.06751",6:"0.03388"}[r])
print("PASS")
