"""Explicit split absorber by interval reversals."""
from split_abs import sets
from gadgets import h_of
def rev_sigma(t, cuts):
    # cuts: boundaries a0=0<a1<...<am=2t ; sigma reverses each [a_i, a_{i+1}-1]
    s=[0]*(2*t)
    for a,b in zip(cuts,cuts[1:]):
        for x in range(a,b): s[x]=a+b-1-x
    return s
def check(t, s):
    h=h_of(t); B,Tp=sets(t); Bs=set(B)
    dB=sorted(s[x]-x for x in range(2*t) if s[x] in Bs)
    dT=sorted(s[x]-x for x in range(2*t) if s[x] not in Bs)
    return dB==list(range(-h,h+1)) and dT==list(range(-h,h+1))
def find(t):
    h=h_of(t); out=[]
    for a1 in range(1,t):
        for a3 in range(t+1,2*t):
            cuts=[0,a1,t,a3,2*t]
            if check(t,rev_sigma(t,cuts)): out.append((a1,a3))
    return out
if __name__=='__main__':
    for t in [5,7,11,13,17,19,23,25,29,31,35,37,41,43,47,49]:
        h=h_of(t); f=find(t)
        print(t, t%6, 'h',h, 'solutions (a1,a3):', [(a1,a3,a1-h,a3-t-h) for a1,a3 in f])
