"""Standalone SrTiO3 P1 grid certificate checker. Python 3.12 + python-flint.
No optimizer, search code, floating point trigonometry or uploaded energies.
Proof and conventions in PROOF.md. Do not disable assertions.
"""
from collections import Counter
from functools import cache
from itertools import combinations_with_replacement,product
from flint import arb as R,ctx
import sys,json

ctx.prec=144
L=R("7.8")
pi=R.pi()
alpha=R("3.2")/L
charge=(-2,2,4)
rad=(135,118,42)  # hundredths of an angstrom
unit=R("14.399645351950543")
params={(0,0):("1388.77",".36262","175"),(0,1):("1952.39",".33685","19.22"),
        (0,2):("4590.7279",".261","0")}
shells=list(combinations_with_replacement(range(5),3))
pairs=list(combinations_with_replacement(range(3),2))
cube=list(product(range(-10,11),repeat=3))
cosines=[(pi*i/4).cos() for i in range(8)]


def shell(x): return tuple(sorted(min(t%8,(-t)%8) for t in x))
def dot(x,y): return sum(a*b for a,b in zip(x,y))
def sub(x,y): return tuple(a-b for a,b in zip(x,y))
orbits={d:[] for d in shells}
for x in product(range(8),repeat=3): orbits[shell(x)].append(x)


@cache
def fourier(k,d):
    return sum(cosines[dot(k,x)%8] for x in orbits[d])/len(orbits[d])


@cache
def dist(t): return L*R(t).sqrt()/8
@cache
def real(t): return (alpha*dist(t)).erfc()/dist(t)
@cache
def reciprocal(m): return (-(pi/(alpha*L))**2*m).exp()/(pi*L*m)


@cache
def kernel(d):
    lengths=Counter()
    waves=Counter()
    for x in cube:
        t=sum((8*a+b)**2 for a,b in zip(x,d))
        if t: lengths[t]+=1
        m=dot(x,x)
        if m: waves[m,dot(x,d)%8]+=1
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
for v in product((0,2,4,6),repeat=3):
    cnt=sum(a%4==2 for a in v)
    if cnt!=1: sites[{0:1,2:0,3:2}[cnt]].append(v)
N=list(map(len,sites))
assert N==[24,8,8]
cert=json.load(open(sys.argv[1]),parse_float=R)
assert len(cert["eq"])==6
bonus=R("0.001")
inc=R(0)
lower=R(0)
for p,(i,j) in enumerate(pairs):
    mu=cert["eq"][p]
    lower+=mu*N[i]*N[j]
    witness=Counter(shell(sub(x,y)) for x in sites[i] for y in sites[j])
    for d in shells:
        c=coefficient(i,j,d)
        inc+=c*witness[d]
        residual=c-mu-(bonus if not witness[d] else 0)
        for h,v,u in cert["cuts"]:
            assert 0<=h<34 and len(v)==3 and u>=0
            residual-=u*(1 if i==j else 2)*v[i]*v[j]*fourier(shells[h+1],d)
        if not any(d):
            assert witness[d]==(N[i] if i==j else 0)
            lower+=residual*witness[d]
        else:
            assert witness[d]<=cap(i,j,d)
            lower+=min(R(0),residual.lower())*cap(i,j,d)
print("nonnegative Fourier multipliers",len(cert["cuts"]))
print("candidate eV",inc)
print("penalized dual bound eV",lower)
print("separation eV at least",lower+bonus-inc)
assert lower+bonus-inc>R("0.0009")
print("PASS: every configuration using a new pair class costs strictly more")
