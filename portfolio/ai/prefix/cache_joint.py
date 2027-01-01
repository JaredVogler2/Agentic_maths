"""Two constraints on the same cache. Exact small integer checks for JOINT.md."""
from collections import Counter
from functools import lru_cache
from itertools import combinations, permutations
import json
from random import Random

from cache_boundaries import compress, first_dp, resources
from cache_check import tree, explicit, random_tree, edges, order_score


def family(k, equal, H=100):
    """A size-minimal example of ideal orders blocked by the two limits jointly."""
    assert k>=2 and H%100==0
    h=[]
    branches=[]
    for _ in range(k-2):
        i=len(h)
        if equal:
            branches+= [(12,[i,i+1,i+2]),(98,[i,i+1])]
            h += [100]*3
        else:
            branches+=[(12,[i,i+1])]
            h += [20,100]
    x=len(h)
    if equal:
        branches+=[(30,range(x,x+5)),(40,range(x,x+3)),
                   (90,[x,x+1]),(60,[x+3,x+4])]
        h+=[100]*5
    else:
        branches+=[(30,[x,x+1,x+2]),(40,[x,x+1])]
        h+=[55,100,85]
    y=len(h)
    branches+=[(12,[y,y+1,y+2]),(90,[y,y+1])]
    h+=[100]*3
    return tree([t*H//100 for t in h],[(d*H//100,c) for d,c in branches])


def joint(h,L,k,caps,peaks=False):
    """First-use backward subset DP with both resources checked on every step."""
    n=len(h)
    stop=(1<<n)-1
    masks=compress(h,L)
    totals=[sum(a for a,b in masks if b&s) for s in range(stop+1)]
    rest=[0]*(stop+1)
    frontier=[[0]*4 for _ in rest] if peaks else None
    d=[[0]*len(caps) for _ in rest]
    for s in range(stop-1,-1,-1):
        rest[s]=10**15
        d[s]=[10**15]*len(caps)
        for i in range(n):
            if s>>i&1:
                continue
            next_s=s|(1<<i)
            value=(totals[next_s]-totals[s])*(n-s.bit_count())
            if peaks and value+rest[next_s]<rest[s]:
                frontier[s]=[10**15]*4
            rest[s]=min(rest[s],value+rest[next_s])
            slots,need=resources(masks,s,i,stop,h)
            if peaks and rest[s]==value+rest[next_s]:
                for j in range(slots-1,4):
                    frontier[s][j]=min(frontier[s][j],max(need,frontier[next_s][j]))
            if slots>k:
                continue
            for j,budget in enumerate(caps):
                if need<=budget:
                    d[s][j]=min(d[s][j],value+d[next_s][j])
    if peaks:
        return rest,d[0],[v if v<10**15 else -1 for v in frontier[0]]
    return rest,d[0]


def solve(h,L,k,budget,rest,upper,stats):
    """Exact unrestricted integer search. State = available LCP for each future request.

    A transition considers all useful spare path representatives and then
    removes individual end tokens if the chosen union exceeds the cap.
    Cache states with identical future LCPs are interchangeable.
    """
    n=len(h)
    goal=upper
    memory={}
    @lru_cache(None)
    def union(i,keep):
        # Total length of the union outside the current path.
        total=0
        for j,t in keep:
            if t>L[i][j]:
                others=[min(s,L[j][p]) for p,s in keep if p<j]
                total+=max(0,t-max([L[i][j]]+others))
        return total

    def frontier(i,bundle):
        # Maximal off-path prefixes only. Duplicate endpoints use one handle.
        return tuple((j,r) for j,r in bundle if r>L[i][j] and
                     not any(r<=min(L[j][p],s) and (s>r or p<j) for p,s in bundle))

    def candidates(i,old,left,slack):
        initial=frontier(i,tuple((j,old[j]) for j in left))
        before=union(i,initial)
        room=budget-h[i]
        if before-room>=slack:
            return
        reps=min(k-1,len(initial))
        levels=set()
        for choice in combinations(initial,reps):
            worth=union(i,choice)
            if before-min(worth,room)>=slack:
                continue
            if len(choice)==1 and worth>room:
                j,_=choice[0]
                choice=((j,L[i][j]+room),) if room else ()
                worth=room
            todo={choice}
            # Remove one terminal unit at a time. Ancestors shared by several
            # handles survive as long as at least one still uses them.
            while worth>room:
                next_level=set()
                for state in todo:
                    for a,(j,z) in enumerate(state):
                        new=frontier(i,state[:a]+((j,z-1),)+state[a+1:])
                        assert union(i,new)==worth-1
                        next_level.add(new)
                todo=next_level
                worth-=1
            levels.update(todo)
        for keep in sorted(levels,key=lambda t:-union(i,t)):
            vec=[0]*n
            for j in left:
                vec[j]=max([L[i][j]]+[min(z,L[j][p]) for p,z in keep])
            yield tuple(vec),before-union(i,keep)

    def search(s,old,paid):
        nonlocal goal
        if paid+rest[s]>=goal:
            return
        if (s,old) in memory and memory[s,old]<=paid:
            return
        memory[s,old]=paid
        available=[i for i in range(n) if not s>>i&1]
        if not available:
            goal=paid
            return
        for i in available:
            nxt=s|(1<<i)
            charge=paid+len(available)*(h[i]-old[i])
            slack=goal-charge-rest[nxt]
            if slack<=0:
                continue
            left=tuple(j for j in available if j!=i)
            for vec,loss in candidates(i,old,left,slack):
                # Each dropped useful token must later be paid at least once,
                # in addition to all first-use costs of the remaining requests.
                if charge+loss+rest[nxt]<goal:
                    search(nxt,vec,charge)
    search(0,(0,)*n,0)
    stats['visited_states']+=len(memory)
    union.cache_clear()
    return goal


def weak_core():
    """Complete arithmetic certificate for Theorem H from all 120 orders.

    All lengths here are core units. The auxiliary visits are handled by
    the separate analytic argument. Scaled upper schedules are also checked.
    """
    h,L=tree([901,801,150,901,794],[(533,[0,1]),(100,[2,3]),(530,[0,1,4])])
    fixed=[(530,'014'),(3,'01'),(100,'23'),(368,'0'),(268,'1'),
           (50,'2'),(801,'3'),(264,'4')]
    rows=edges(h,L)
    results=[]
    for order in permutations(range(5)):
        cost=0
        levels=[0]*5
        for width,group in fixed:
            steps=[order.index(int(i)) for i in group]
            cost+=width*(5-min(steps))
            for j in range(min(steps),max(steps)+1):
                levels[j]+=width
        value,k,b,_=order_score(h,rows,order,[])
        assert (value,b)==(cost,max(levels))
        results.append((cost,b,k,order))
    assert sum(a for a,_ in fixed)==2384
    top=sorted(r for r in results if r[1]<=902)
    assert min(results)==(6276,1001,2,(2,4,1,0,3))
    assert top[:2]==[(7234,901,3,(0,2,4,1,3)),(7238,901,2,(0,2,1,4,3))]
    missed=sorted(set(r[1] for r in results if r[0]<7234))
    assert missed[0]==1001
    for g in [9,10,50]:
        # Multiply by g to make all lengths integral.
        bigger=[v*g for v in h]+[g,901*g+1]*g
        stems=[(533*g,[0,1]),(100*g,[2,3]),(530*g,[0,1,4])]+[(1,[5+2*j,6+2*j]) for j in range(g)]
        x,X=tree(bigger,stems)
        A=902*g*(g+1)//2+g*g+2389*g
        for target,peak,slots,mid in [min(results)]+top[:2]:
            scheduled=tuple(range(5,len(x),2))+mid+tuple(range(6,len(x),2))
            cost,k,b,_=order_score(x,edges(x,X),scheduled,[])
            assert cost==g*(A+target) and k==g+slots and b==g*(1+peak)
        assert (g+1)*(missed[0]-902)>top[0][0]-min(results)[0]
    def listify(r):
        return [r[0],r[1],r[2],list(r[3])]
    return dict(orders=len(results),first=listify(min(results)),limited=listify(top[0]),
                next_limited=listify(top[1]),cheaper_peaks=missed,
                scaled_constructions=[9,10,50])


def run():
    stats=Counter()
    seed=47133
    rng=Random(seed)
    for n in range(3,7):
        for repeat in range(8):
            h,L=random_tree(n,rng,repeat%2)
            for k in (2,3):
                caps=[max(h),max(h)+1,2*max(h)]
                suffix,d=joint(h,L,k,caps)
                for b,D in zip(caps,d):
                    O=solve(h,L,k,b,suffix,10**15,stats)
                    _,other_d,other_o=explicit(h,L,k=k,cap=b)
                    assert (D,O)==(other_d,other_o)
                    stats['explicit_joint_optima']+=1
    examples=[]
    for eq in (False,True):
        for k in (2,3,4):
            h,L=family(k,eq)
            lo=122+12*(k-2)
            hi=140+12*(k-2)
            loss=10 if eq else 5
            weight=2 if k==2 else 1
            caps=list(range(lo,hi+2))
            (value,kmin,_,bmin,_,_),d=first_dp(h,L,[k],[lo])
            assert kmin<=k and bmin<=lo and d==[value,value]
            rest,locked=joint(h,L,k,caps)
            assert rest[0]==value
            unlocked=[]
            for b,D in zip(caps,locked):
                O=solve(h,L,k,b,rest,D,stats)
                assert D==value+loss*(b<hi)
                assert O==value+min(loss,weight*max(0,hi-b))
                stats['family_capacities']+=1
                unlocked.append(O)
            examples.append(dict(n=len(h),k=k,equal_height=eq,ideal=value,
                                 least_slots=kmin,least_tokens=bmin,capacities=caps,
                                 minimum_work=locked,unrestricted=unlocked))
    return dict(seed=seed,checks=dict(stats),families=examples,weak=weak_core())


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    print(json.dumps(run(),indent=2))
