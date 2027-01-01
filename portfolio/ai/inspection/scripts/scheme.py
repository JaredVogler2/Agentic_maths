"""Finite adversarial tests for Theorem 1e. Run with Python 3.10 or later."""
import json
from collections import Counter
from fractions import Fraction as F
from itertools import product, permutations
from math import prod, ceil
if __package__:
    from . import planner as alg
else:
    import planner as alg


def direct(root,numerators,den):
    """Truth-table completion. Returns integer masses under a product input law."""
    full=(1<<len(numerators))-1
    def value(node,x):
        if isinstance(node,alg.Module):
            return node.table[tuple(sum((x>>i)&1 for i in g) for g in node.groups)]
        return node.table[value(node.left,x),value(node.right,x)]
    truth=[value(root,x) for x in range(full+1)]
    mass=[prod(q if x>>i&1 else den-q for i,q in enumerate(numerators)) for x in range(full+1)]
    out=[]
    for s in range(full+1):
        possible={}
        for x,z in enumerate(truth):
            possible.setdefault(x&s,set()).add(z)
        totals=[0,0,0]
        for x,w in enumerate(mass):
            image=possible[x&s]
            totals[next(iter(image)) if len(image)==1 else 2]+=w
        out.append(tuple(totals))
    return out


def module(n, code):
    return alg.Module((tuple(range(n)),), {(i,):(code>>i)&1 for i in range(n+1)})


def regular(word):
    """Test the forbidden triple without referring to the objective."""
    for i in set(word):
        left=word.index(i)
        right=len(word)-word[::-1].index(i)
        if min(word[left:right])<i:
            return False
    return True


def exchange():
    counts=Counter()
    # Quotas of each date are fixed in each positive price group.
    # All labeled words are tested, even ones not obtained by swaps.
    for n in range(2,7):
        words=[]
        for w in product(range(4),repeat=n):
            prefix=tuple(sum(1<<i for i,t in enumerate(w) if t<=k) for k in range(3))
            words.append((w,tuple(w.count(i) for i in range(4)),prefix,regular(w)))
        for nums in [list(range(1,n+1)),[1+(2*i)//n for i in range(n)]]:
            for code in range(2,1<<(n+1),2):  # fix f(0)=0 by complementary symmetry
                mass=[v[-1] for v in direct(module(n,code),nums,n+1)]
                best={}
                proof={}
                for w,q,(s,t,u),ok in words:
                    val=2*mass[s]+5*mass[t]+3*mass[u]
                    if q not in best or val<best[q][0]:
                        best[q]=(val,w)
                    if ok and (q not in proof or val<proof[q]):
                        proof[q]=val
                    counts['assignments']+=1
                for key,(val,w) in best.items():
                    assert val==proof[key]
                    counts['objectives_with_fixed_quotas']+=1
                    if not regular(w):
                        counts['lexicographic_ties_requiring_care']+=1
                        assert len(set(nums))<len(nums)
    # An OR of three tests, labels 0 for the selected test and 1 for unused.
    # The lexicographically first optimal label vector is not regular.
    vals=[(1-p,w) for w in [(0,1,1),(1,0,1),(1,1,0)]
          for p in [[F(1,3),F(2,3),F(2,3)][w.index(0)]]]
    assert min(vals)==(F(1,3),(1,0,1)) and not regular(min(vals)[1])
    return dict(counts)


def compress():
    counts=Counter()
    for n in range(1,9):
        ell=3
        for step in (2,3):
            # Coarser blocks than (4) often permits, to exercise overlap.
            plans=dict(alg.describe_one(list(range(n)),step,2*ceil(n/step),ell,False))
            for word in product(range(ell+1),repeat=n):
                if not regular(word):
                    continue
                counts['group_words']+=1
                if ell in word:
                    l,r=word.index(ell),word[::-1].index(ell)
                else:
                    l,r=n,0
                assert l+r==sum(x<ell for x in word)
                labels=[ell]*n
                for ids,limit in ((list(range(n)),l),(list(reversed(range(n))),r)):
                    for i in range(0,limit,step):
                        t=min(word[j] for j in ids[i:min(i+step,limit)])
                        for j in ids[i:i+step]:
                            labels[j]=min(labels[j],t)
                chain=tuple(sum(1<<i for i,t in enumerate(labels) if t<=h) for h in range(ell))
                assert chain in plans
                assert plans[chain]<=ceil(F(l,step))+ceil(F(r,step))<=2+F(l+r,step)
                for h in range(ell):
                    assert all(b<=a for a,b in zip(word,labels))
                    extra=sum(b<=h<a for a,b in zip(word,labels))
                    assert extra<=4*ell*step
                    counts['positive_expansions']+=int(extra>0)
                    counts['dates']+=1
    # Actual coarse sizes from (4) and hundreds of thousands of unit-price
    # tests. Use intervals, so the check need not store the entire list.
    delta=F(1,12)
    K=ceil(1/delta**2)
    for levels in (1,2,5,10):
        for R in (F(1),F(13,12)**2,F(13,12)**8):
            eta=delta/(4*R)
            for logB in range(15,28):
                B=1<<logB
                used=price=extra=0
                for j in range(levels):
                    u=F(13,12)**j
                    sel=int(B/(levels*u))
                    l=sel//3
                    r=sel-l
                    step=max(1,int(eta*B/(4*K*levels*u)))
                    if step>1:
                        counts['coarse_groups']+=1
                        extra+=4*K*step*u
                    used+=ceil(F(l,step))+ceil(F(r,step))
                    price+=sel*u
                assert F(B,2)<price<=B and used<=ceil(2*levels+8*K*levels/eta)
                assert extra<=eta*B
                counts['budgets']+=1
    return dict(counts)


def compare():
    cases=[]
    bit=lambda i: alg.Module(((i,),),{(0,):0,(1,):1})
    either={(i,j):int(i or j) for i,j in product(range(2),repeat=2)}
    xor={(i,j):i^j for i,j in product(range(2),repeat=2)}
    typed=alg.Module(((0,1),(2,)),{(i,j):int(i==1 or i==2*j)
                                 for i,j in product(range(3),range(2))})
    for M,prices,nums in [
        (module(3,12),[1,2,2],[2,3,4]),(module(3,14),[0,2,3],[2,2,4]),
        (module(3,6),[F(7,5),F(3,2),F(9,8)],[1,4,3]),
        (module(3,8),[2,2,2],[3,1,1]), (typed,[2,3,2],[1,1,3]),
        (alg.Gate(bit(0),bit(1),either),[0,5],[4,1]),
        (alg.Gate(module(2,4),bit(2),xor),[2,2,3],[1,1,4]),
        (alg.Gate(module(2,6),bit(2),either),[1,1,1],[2,1,3]),
        (module(3,0),[3,2,1],[3,1,2]),(module(2,6),[0,0],[4,4])]:
        n=len(nums)
        p=tuple(F(x,5) for x in nums)
        laws=direct(M,nums,5)
        risk=alg.oracle(M,p)
        for s,law in enumerate(laws):
            assert tuple(x*5**n for x in risk(s))==law
        def cost(perm):
            total,s=0,0
            for i in perm:
                total+=prices[i]*laws[s][-1]
                s|=1<<i
            return F(total,5**n)
        opt=min(cost(a) for a in permutations(range(n)))
        perm,actual,bound=alg.plan(M,prices,p,direct=(len(cases)!=5))
        assert opt<=actual==cost(perm)<=bound<=2*opt
        cases.append(dict(order=list(perm),actual=str(actual),bound=str(bound),optimal=str(opt)))
    return cases


def windows():
    # Exhaustive choices of a short assignment compared with the trimmed
    # optimizer, with three disjoint modules. Powers and sums stay rational.
    tab=lambda code: {(i,j):(code>>(2*i+j))&1 for i,j in product(range(2),repeat=2)}
    v=alg.Module(((2,3),),{(0,):1,(1,):1,(2,):0})
    w=alg.Module(((4,),),{(0,):0,(1,):1})
    time=tuple(F(13,12)**i*3 for i in range(3))
    weights=(F(1,4), F(13,48), time[-1])
    choices=[]
    nums=[9,2,3,8,1]
    probs=tuple(F(q,11) for q in nums)
    c=(F(1),F(1),F(7,6),F(3,2),F(2))
    for labels in product(range(4),repeat=5):
        chain=tuple(sum(1<<i for i,t in enumerate(labels) if t<=j) for j in range(3))
        if all(sum(c[i] for i in range(5) if s>>i&1)<=t for t,s in zip(time,chain)):
            choices.append(chain)
    cases=0
    for t in (1,2,6,7,8,9,14):
        for u in (1,6,8,14):
            M=alg.Gate(alg.Gate(module(2,6),v,tab(t)),w,tab(u))
            laws=direct(M,nums,11)
            value=lambda x: sum(F(laws[s][-1],11**5)*h for h,s in zip(weights,x))
            reference=min(map(value,choices))
            got,chain=alg.solve_window(M,c,probs,time,weights,F(1,12),144,False,False)
            assert got==value(chain)<=F(13,12)*reference
            cases+=1
    return {'cases':cases,'feasible_assignments':len(choices)}


def cuts():
    # For a single trajectory with first certificate at the indicated date,
    # sum over every offset, including a second and third restart.
    counts=Counter()
    for q in (12,16,24):
        delta=F(1,q)
        r=1+delta
        K=q*q
        T=2*K+7
        scale=q**T
        dates=[(q+1)**j*q**(T-j) for j in range(T+1)]
        agg=[0]*(T+1)
        for win in alg.schedules(dates,K):
            assert all(len(b)<=K for b,_,_ in win)
            flat=[w for _,weights,_ in win for w in weights]
            assert len(flat)==T+1 and flat[-1]==0
            for j,h in enumerate(flat):
                agg[j]+=h
            counts['offsets']+=1
        prefix=K*scale
        for j in range(T+1):
            assert prefix<=(K+q)*dates[j]
            counts['completion_dates']+=1
            prefix+=agg[j]
    return dict(counts)


def run():
    return dict(exchange=exchange(),compress=compress(),end_to_end=compare(),
                merge=windows(),restarts=cuts())


if __name__=='__main__':
    assert __debug__
    print(json.dumps(run(),sort_keys=True,indent=2))
