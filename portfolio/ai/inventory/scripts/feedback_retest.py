"""Second check via exact Bellman inequalities. No policy enumeration."""
from fractions import Fraction as Q
from itertools import combinations
from math import gcd, lcm
from pathlib import Path
import json


def signed_normal(u,v):
    c,z = v[1]-u[1], u[0]-v[0]
    den = lcm(c.denominator,z.denominator)
    a,b = int(c*den),int(z*den)
    d = gcd(a,b)
    assert d>0
    return a//d,b//d


def prepare(g,L):
    states=[]
    for dividers in combinations(range(g+L),L):
        cuts=(-1,)+dividers
        states.append(tuple(b-a-1 for a,b in zip(cuts,cuts[1:])))
    actions=[]
    for u in states:
        acts=[]
        for q in range(g+1):
            if q+sum(u)>g:
                break
            target=[]
            for demand in (0,g):
                nxt=list(u)+[q]
                leftover=max(0,nxt[0]-demand)
                target.append(states.index((nxt[1]+leftover,)+tuple(nxt[2:])))
            acts.append(target)
        actions.append(acts)
    return states,actions


def bracket(row,states,actions,normal):
    # With any potential the least and greatest row residuals bound
    # the optimal average reward. The relaxed iteration below is used
    # only to find a convenient potential.
    r=Q(row["alpha"])
    a,b=r.numerator,r.denominator
    L,g=row["L"],row["g"]
    p,q=normal
    reward=[p*g*b*int(v[0]>0)+q*(b+L*a)*v[0] for v in states]
    scale=g*b
    norm=max(1,abs(p)+abs(q))
    pairs=[(Q(c),Q(z)) for c,z in row['polygon']]
    value=max(p*c+q*z for c,z in pairs)
    target=value*scale
    den=10**13
    h=[0]*len(states)
    for k in range(1,65537):
        w=[]
        for i,acts in enumerate(actions):
            w.append(reward[i]*den*b+max((b-a)*h[j]+a*h[t] for j,t in acts))
        offsets=[t-b*u for t,u in zip(w,h)]
        low,high=min(offsets),max(offsets)
        if k==1 or k%16==0:
            scaled=target*(den*b)
            assert low<=scaled<=high
            if (high-low)*10**7<=norm*scale*den*b:
                break
        z=[(v+b*t)//(2*b) for v,t in zip(w,h)]
        h=[t-z[0] for t in z]
    width=Q(high-low,norm*scale*den*b)
    return k,width


def run():
    base=Path(__file__).resolve().parents[1]/'evidence'
    rows=json.loads((base/'feedback.json').read_text())['records']
    jobs=normals=passes=0
    max_steps=0
    max_width=Q(0)
    for row in rows:
        st,acts=prepare(row["g"],row["L"])
        assert len(st)==row["states"]
        points=[(Q(c),Q(z)) for c,z in row['polygon']]
        assert max(c for c,z in points)==Q(row['C'])
        norm={(1,0),(-1,0),(0,1),(0,-1)}
        for u,v in zip(points,points[1:]+points[:1]):
            a,b=signed_normal(u,v)
            assert max(a*c+b*z for c,z in points)==a*u[0]+b*u[1]
            norm.add((a,b))
        for n in norm:
            k,w=bracket(row,st,acts,n)
            max_steps=max(max_steps,k)
            max_width=max(max_width,w)
            normals+=1
            passes+=int(w<=Q(1,10**7))
        jobs+=1
    assert passes==normals and max_width<=Q(1,10**7)
    return dict(models=jobs,supports=normals,maximum_steps=max_steps,
                all_brackets_width_at_most='1/10000000 in l1-normalized reward')


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    base=Path(__file__).resolve().parents[1]/'evidence'
    assert run()==json.loads((base/'feedback_retest.json').read_text())
    print("PASS independent finite Bellman enclosures")
