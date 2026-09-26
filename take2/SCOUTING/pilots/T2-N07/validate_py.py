#!/usr/bin/env python3
"""Independent cross-check (python, different enumeration) of the GP search routines in cubic5_lib.gp."""
import re, math
from sympy import divisors
def load(fn):
    s=open(fn).read().strip()
    return set(tuple(int(t) for t in m.split(',')) for m in re.findall(r'\[(-?\d+, -?\d+, -?\d+)\]', s))
isq=lambda n: n>=0 and math.isqrt(n)**2==n
ok=True
# V1: y^2 z + y z^2 = x^3+x^2+3x+c0, |x|<=300; independent: y runs over divisors of f(x), z from the quadratic
for c0 in range(0,4):
    S=set()
    for x in range(-300,301):
        f=x**3+x*x+3*x+c0
        if f==0: continue
        for d in divisors(abs(f)):
            for y in (d,-d):
                disc=y**4+4*y*f
                if isq(disc):
                    r=math.isqrt(disc)
                    for num in (-y*y+r,-y*y-r):
                        if num%(2*y)==0:
                            z=num//(2*y); assert y*y*z+y*z*z==f; S.add((x,y,z))
    G=load(f'validate_yz_c0_{c0}.txt'); G=G|{(x,z,y) for (x,y,z) in G}  # gp lists each {y,z} once (y>=z)
    print('V1 c0',c0,'python',len(S),'gp',len(G),'equal',S==G); ok&=(S==G)
# V2: 2x^3+3xy^2+z^3+z^2+a0=0, |z|<=300; independent: brute-force x in a range (no divisors), y from y^2
for a0 in (-1,0,2,3):
    S=set()
    for z in range(-300,301):
        N=-(z**3+z*z+a0)
        B=int(round(abs(N)**(1/3)))+2
        for x in range(-B,B+1):
            if x==0: continue
            num=N-2*x**3
            if num%(3*x)==0 and isq(num//(3*x)):
                y=math.isqrt(num//(3*x)); S.add((x,y,z))
    G=load(f'validate_e2_a{a0}.txt')
    print('V2 a0',a0,'python',len(S),'gp',len(G),'equal',S==G); ok&=(S==G)
# V3: (3x-1)y^2+xz^2=x^3+a; independent per-x brute force over y, restricted to |x|<=2000, 0<=y<=400
for a in (3,-3,5,-5):
    S=set()
    for x in range(-2000,2001):
        A,B,C=3*x-1,x,x**3+a
        if x==0: continue
        for y in range(0,401):
            r=C-A*y*y
            if r%B==0 and isq(r//B): S.add((x,y,math.isqrt(r//B)))
    G={t for t in load(f'validate_e4_a{a}.txt') if abs(t[0])<=2000}
    print('V3 a',a,'python',len(S),'gp(|x|<=2000)',len(G),'equal',S==G); ok&=(S==G)
print('ALL OK' if ok else 'MISMATCH')
