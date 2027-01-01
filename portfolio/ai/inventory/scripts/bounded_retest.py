"""Independent integer retests for the bounded-demand supplement.

Reverses and kills the unreflected path to compute thresholds. The other
checks use exact integer pairs for expressions involving the square root of two.
"""
from collections import Counter
from itertools import product
import json


def independent_thresholds(max_lead=1024):
    # X=3,5,-1 with masses 1,1,14 over 16.
    # f_L(b)=u(b)-L+(1+u(0))*sum_{j<=L}Pr(B_j^b=0).
    # Reverse the steps. The last probability equals that an unreflected
    # walk killed on its first positive value ends at or below -b.
    def u3(b):
        return 8*b-3 if b else 4

    occ=[0]*(max_lead+14)
    row=[1]
    den=1
    roots=[]
    witnesses=[]
    for j in range(1,max_lead+1):
        # Index = -S_j at the end of a walk yet to be killed.
        nxt=[0]*(j+1)
        for k,w in enumerate(row):
            nxt[k+1]+=14*w
            if k>=3:
                nxt[k-3]+=w
            if k>=5:
                nxt[k-5]+=w
        row=nxt
        den*=16
        suffix=0
        for k in range(j,-1,-1):
            suffix+=row[k]
            occ[k]=16*occ[k]+suffix

        def num(i):
            return (u3(i)-3*j)*den+7*occ[i]

        # Beyond j no reversal survives at or below -b. A crossing
        # exists by j+12 even for j=1, since u(j+12)-j>10.
        b=next(i for i in range(j+13) if num(i)>30*den)
        assert b>0 and num(b-1)<=30*den<num(b)
        roots.append(b)
        if j in (128,256,512,1024):
            # Lower/upper rational enclosures in units of 1e-9.
            def bounds(i):
                f=10**9*num(i)
                return [f//(3*den),-((-f)//(3*den))]
            witnesses.append([j,b,bounds(b-1),bounds(b)])
    return dict(thresholds_by_lead=roots,scale=10**9,crossings=witnesses)


def sign(a,b):
    """Sign of a + b sqrt(2) for integer a,b."""
    if b==0:
        return (a>0)-(a<0)
    if b<0:
        return -sign(-a,-b)
    return 1 if a>=0 or a*a<2*b*b else -1


def nonlattice_word_test():
    # Steps +3,-1,+sqrt(2),-sqrt(2) with probabilities 1,7,1,1 over 10.
    # Exact returns have even length. r=4 makes demand nonnegative.
    # Return words have the same terminal atom and gcd 2.
    jumps=((3,0),(-1,0),(0,1),(0,-1))
    words=[(0,1,1,1),(2,0,3,1,1,1)]
    zero=(0,0)
    counts=Counter()
    for n in range(1,9):
        for seq in product(range(4),repeat=n):
            sx=sum(jumps[j][0] for j in seq)
            sy=sum(jumps[j][1] for j in seq)
            if sx==sy==0:
                assert n%2==0
            for a,b in [zero,(1,0),(3,-2),(0,1)]:
                states=[(a,b)]
                for j in seq:
                    x,y=jumps[j]
                    a+=x
                    b+=y
                    exact_tie=(a,b)==zero
                    if sign(a,b)<0:
                        a,b=zero
                    states.append((a,b))
                counts['prefixes']+=1
                if exact_tie:
                    counts['exact_ties']+=1
                    first=zero not in states[1:-1]
                    shifted=zero not in states[1+((n-1)%2):-1]
                    assert first==shifted
                    wrong=zero not in states[1+((n-1)%4):-1]
                    counts['wrong_d_control']+=int(wrong!=first)
                    hits=sum(int(len(w)<=n and seq[-len(w):]==w
                                 and states[-len(w)-1]==zero) for w in words)
                    assert hits<=1
                    counts['credited_words']+=hits
    assert counts['wrong_d_control'] and counts['credited_words']
    return dict(counts)


def small_stock_words():
    # For X=2,-3,-sqrt(2), take u copies of +2 followed by 2v
    # copies of -sqrt(2). The terminal stock is 2/(u+v sqrt(2)).
    u,v=1,0
    results=[]
    for k in (1,3,6,12,24,48):
        while u<2*10**k:
            u,v=3*u+4*v,2*u+3*v
        assert u*u-2*v*v==1 and v>0
        assert sign(2*u,-2*v)>0 and sign(2*u*10**k-1,-2*v*10**k)<0
        results.append([k,u,2*v])
    return results


def reduction_test(jumps):
    # Unit or half-unit reduction arriving at slot L (zero based).
    # Integer pairs store twice the stock. Compare the full and cut
    # trajectories pathwise with the minimum stock since delivery.
    counts=Counter()
    zero=(0,0)
    for L in range(1,5):
        for path in product(jumps,repeat=2*L):
            for b in (0,1,2,3,4,7,10):
                for delta2 in (1,2):
                    full=cut=(2*b,0)
                    lower=(delta2,0)
                    for t,(x,y) in enumerate(path):
                        a=full[0]+2*x
                        z=full[1]+2*y
                        full=zero if sign(a,z)<0 else (a,z)
                        a=cut[0]+2*x-delta2*int(t==L)
                        z=cut[1]+2*y
                        cut=zero if sign(a,z)<0 else (a,z)
                        if t<L:
                            assert full==cut
                            continue
                        if sign(full[0]-lower[0],full[1]-lower[1])<0:
                            lower=full
                        gain=(full[0]-cut[0],full[1]-cut[1])
                        assert gain==lower
                        counts['window_endings']+=1
                        if lower==(delta2,0):
                            counts['full_savings']+=1
                        elif lower!=zero:
                            counts['false_strict_positivity']+=1
    return dict(counts)


def run():
    integer=reduction_test(((3,0),(5,0),(-1,0)))
    irrational=reduction_test(((2,0),(-3,0),(0,-1)))
    assert integer.get('false_strict_positivity',0)==0
    assert irrational['false_strict_positivity']>0
    return dict(thresholds=independent_thresholds(),mixed=nonlattice_word_test(),
                short_words=small_stock_words(),integer_savings=integer,
                irrational_savings=irrational)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run without -O to keep verification active.')
    print(json.dumps(run(),indent=2))
