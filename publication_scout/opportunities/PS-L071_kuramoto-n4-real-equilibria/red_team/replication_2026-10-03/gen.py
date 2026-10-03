#!/usr/bin/env python3
"""Generate integer-coefficient polynomial systems (msolve + Singular formats) for the K4 Kuramoto
equilibrium system  sum_{k!=i} b_ik sin(th_i - th_k) = P_i, i=1..3, th_4 = 0.
Written independently from the definition; (c_i, s_i) = (cos th_i, sin th_i).
sin(th_i - th_k) = s_i c_k - c_i s_k.  Node 4: c4=1, s4=0.
Usage: gen.py params.json outprefix"""
import sys, json
from fractions import Fraction as F
from math import lcm

def load(path):
    d = json.load(open(path))
    b = {tuple(sorted((int(k[0]), int(k[1])))): F(v) for k, v in d['b'].items()}
    P = [F(p) for p in d['P']]
    return b, P

def polys(b, P):
    # polynomial as dict monomial(tuple of 6 exps over c1,s1,c2,s2,c3,s3)->Fraction
    V = ['c1','s1','c2','s2','c3','s3']
    def var(name):
        e=[0]*6; e[V.index(name)]=1; return tuple(e)
    out=[]
    for i in (1,2,3):
        # circle
        p={}
        e=[0]*6; e[2*(i-1)]=2; p[tuple(e)]=F(1)
        e=[0]*6; e[2*(i-1)+1]=2; p[tuple(e)]=F(1)
        p[(0,)*6]=F(-1)
        out.append(p)
    for i in (1,2,3):
        p={}
        def add(m,c):
            p[m]=p.get(m,F(0))+c
        for k in (1,2,3,4):
            if k==i: continue
            bik=b[tuple(sorted((i,k)))]
            if k==4:
                # s_i*1 - c_i*0
                add(var(f's{i}'), bik)
            else:
                m1=[a+c for a,c in zip(var(f's{i}'),var(f'c{k}'))]
                m2=[a+c for a,c in zip(var(f'c{i}'),var(f's{k}'))]
                add(tuple(m1), bik); add(tuple(m2), -bik)
        add((0,)*6, -P[i-1])
        p={m:c for m,c in p.items() if c!=0}
        out.append(p)
    return V,out

def to_int(p):
    L=1
    for c in p.values(): L=lcm(L,c.denominator)
    return {m:int(c*L) for m,c in p.items()}

def fmt(V,p):
    terms=[]
    for m,c in sorted(p.items(),reverse=True):
        mon='*'.join(f'{V[j]}^{e}' if e>1 else V[j] for j,e in enumerate(m) if e)
        terms.append(f'({c})'+('*'+mon if mon else ''))
    return '+'.join(terms) if terms else '0'

if __name__=='__main__':
    b,P=load(sys.argv[1]); pre=sys.argv[2]
    V,ps=polys(b,P)
    ips=[to_int(p) for p in ps]
    with open(pre+'.ms','w') as f:
        f.write(','.join(V)+'\n0\n'+',\n'.join(fmt(V,p).replace('(','').replace(')','').replace('+-','-') for p in ips)+'\n')
    with open(pre+'.polys.txt','w') as f:
        f.write('\n'.join(fmt(V,p) for p in ips)+'\n')
