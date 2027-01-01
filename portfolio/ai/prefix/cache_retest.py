"""Retest selected trace rows with Python-only algorithms.

Sample indices are one-based in each bundled mixed-size geometry file.
Credit: Liu, Yu and Yang, Harvard Madsys, LLM Prefix-Cache Block Traces.
See SOURCES.md for the CC BY 4.0 originals and transformations.
"""
from collections import Counter
from functools import lru_cache
import gzip
from hashlib import sha256
import json
from pathlib import Path
from cache_boundaries import first_dp,pool
from cache_joint import joint,solve
from cache_check import edges,order_score,slot

HERE=Path(__file__).resolve().parent


def geometry(line):
    raw=list(map(int,line.split()))
    n=raw[0]
    h=raw[3:3+n]
    assert len(raw)==3+n+n*(n-1)//2
    L=[[0]*n for _ in range(n)]
    for j in range(n):
        L[j][j]=h[j]
        for i in range(j):
            L[i][j]=L[j][i]=raw[3+n+j*(j-1)//2+i]
    return h,L


def token(h,L,caps,d,ideal,stats):
    """Independent interval packing in order of finishing times.

    At a partial permutation the retained gaps have their own fixed starts,
    ends and per-period capacities. New gaps all finish later. Treat the
    ones ending together by shortest gap first.
    """
    n=len(h)
    allbits=(1<<n)-1
    rows=edges(h,L)
    if d[0]==ideal:
        assert max(d)==min(d)
        return list(d)
    singles=[1<<i for i in range(n)]
    @lru_cache(None)
    def choices(v):
        prev=[i for i,b in enumerate(singles) if b&v]
        return sorted(((h[i]-max([0]+[L[i][j] for j in prev]))*(n-len(prev)),i)
                      for i,b in enumerate(singles) if not b&v)
    @lru_cache(None)
    def rest(v):
        if v==allbits:
            return 0
        return min(price+rest(v|singles[i]) for price,i in choices(v))
    assert rest(0)==ideal
    same=[sum(singles[j] for j in range(i)
              if h[i]==h[j] and all(L[i][k]==L[j][k] for k in range(n) if k not in (i,j)))
          for i in range(n)]
    best=[]
    for cap,upper in zip(caps,d):
        goal=min([upper]+best[-1:])
        def walk(v,order,rooms,cost):
            nonlocal goal
            if cost+rest(v)>=goal:
                return
            if v==allbits:
                _,_,_,(alternate,)=order_score(h,rows,order,[cap])
                assert alternate==cost
                stats['incumbent_orders']+=1
                goal=cost
                return
            for price,j in choices(v):
                nextbits=v|singles[j]
                if same[j]&~v or cost+price+rest(nextbits)>=goal:
                    continue
                room=list(rooms)
                retained=need=0
                for a in range(len(order)-1,-1,-1):
                    z=L[j][order[a]]
                    if z<=need:
                        continue
                    take=min([z-need]+room[a+1:])
                    for t in range(a+1,len(order)):
                        room[t]-=take
                    retained+=take
                    need=z
                newcost=cost+(n-len(order))*(h[j]-retained)
                if newcost+rest(nextbits)<goal:
                    room.append(cap-h[j])
                    stats['partial_orders']+=1
                    walk(nextbits,order+(j,),room,newcost)
        walk(0,(),[],0)
        best.append(goal)
    choices.cache_clear()
    rest.cache_clear()
    return best


def run(archive=HERE/'evidence',sample=None):
    if sample is None:
        sample=json.loads((archive/'cache_sample.json').read_text())
    stats=Counter()
    digest=sha256()
    for name,wanted in sample.items():
        seen=0
        with gzip.open(archive/(name+'.txt.gz'),'rb') as f:
            for idx,line in enumerate(f,1):
                if str(idx) not in wanted:
                    continue
                seen+=1
                h,L=geometry(line)
                H=max(h)
                caps=(H,101*H//100,5*H//4,2*H)
                (ideal,k,_,b,_,_),locked=first_dp(h,L,range(1,5),caps)
                assert pool(h,L)[0]==ideal
                answer=[ideal,k,b]+locked
                stats['rows_'+str(len(h))]+=1
                for j in range(1,4):
                    if len(h)==12 and k<=j:
                        answer.append(ideal)
                        stats['slot_equal_by_first_use']+=1
                    else:
                        answer.append(slot(h,L,j))
                        stats['unrestricted_slot_optima']+=1
                answer+=token(h,L,caps,locked[-4:],ideal,stats)
                rest,d,peaks=joint(h,L,2,caps,True)
                assert rest[0]==ideal
                mixed=[]
                for cap,start in zip(caps,d):
                    mixed.append(solve(h,L,2,cap,rest,start,stats))
                answer+=peaks+d+mixed
                stats['joint_minimum_work_and_unrestricted']+=len(caps)
                assert answer==wanted[str(idx)], (name,idx,answer,wanted[str(idx)])
                stats['unrestricted_token_optima']+=len(caps)
                stats['minimum_work_optima']+=len(locked)
                digest.update((' '.join(map(str,answer))+'\n').encode())
        assert seen==len(wanted)
    return dict(checks=dict(stats),digest=digest.hexdigest())


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    print(json.dumps(run(),indent=2))
