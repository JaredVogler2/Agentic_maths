"""Independent local inequalities and delayed-tail replay. Standard library."""
from fractions import Fraction as F
from itertools import product


def sign_checks():
    # All quantities in units of individual users. Exact eighths suffice.
    own=other=backward=0
    N=6
    for p0,P0 in product([1,2,4,6,7],repeat=2):
        if p0>P0:
            continue
        p,P=F(p0,8),F(P0,8)
        q=1-P
        for a in range(N+1):
            for A in range(a,N+1):
                m=N-a
                for T in range(a+1):
                    for y in range(p0*A+1):
                        # Slow birth upper estimate and both tail branches.
                        older=T+F(y,8)
                        next_tail=older-p*min(a,older)
                        assert next_tail<=q*a+P*A
                        own+=1
                for T in range(m,N+1):
                    for y in range(P0*(N-A),8*N+1):
                        # Fast birth lower estimate and partner service.
                        older=T+F(y,8)
                        next_tail=older-P*min(m,older)
                        assert N-next_tail<=q*a+P*A
                        other+=1
        # Every feasible older success count with adversarial next allocation.
        for a,T,b in product(range(N+1),repeat=3):
            for ok in range(min(a,T)+1):
                noise=P*min(a,T)-ok
                slack=max(0,q*a-b)
                z=T-a
                znext=T-ok-b
                assert znext<=max(z,q*z)+abs(noise)+slack
                assert q*max(0,-z)<=max(0,-znext)+abs(noise)+slack
                backward+=1
    return own,other,backward


def cutoff_check():
    # All feasible upper-band masses, with both class orders in each band.
    n=8
    count=0
    for gamma,cap in product(range(1,n),repeat=2):
        for u,v in product(range(gamma+1),range(n-gamma+1)):
            for topfirst,bottomfirst in product([0,1],repeat=2):
                groups=[(0,u),(1,v)]
                below=[(0,gamma-u),(1,n-gamma-v)]
                if topfirst:
                    groups.reverse()
                if bottomfirst:
                    below.reverse()
                left=cap
                slow=0
                for cls,size in groups+below:
                    num=min(size,left)
                    slow+=num if cls==0 else 0
                    left-=num
                assert slow<=max(u,cap-v)
                assert slow>=min(u,cap-v)
                count+=1
    return count


def old_cut_check():
    # Three labelled users, two selections per slot, p_min=3/4 and B=3.
    # Exhaust every possible success pattern without independence assumptions.
    B=3
    count=above=on=0
    for weights in ((1,1),(1,3),(3,1),(2,3)):
        cls=(0,1,1)
        def L(b):
            return max(weights)*b//min(weights)
        R=L(B)
        K=L(R+B)
        def key(i):
            return weights[cls[i]]*ages[i],-cls[i],-i
        for initial in product((1,R+1,K+B+1),repeat=3):
            for flags in range(1<<6):
                ages=list(initial)
                count+=1
                total=0
                attempted=[]
                for u in range(B):
                    order=sorted(range(3),key=key,reverse=True)
                    success=set()
                    for bit,i in enumerate(order[:2]):
                        attempted.append(ages[i])
                        if flags & (1<<(2*u+bit)):
                            success.add(i)
                    total+=len(success)
                    ages=[1 if i in success else x+1 for i,x in enumerate(ages)]
                old=sum(x>R+B for x in ages)
                if old>=2:
                    on+=1
                    assert min(attempted)>B and total<=3
                if total>3:
                    above+=1
                    assert old<2
                    bound=key(sorted(range(3),key=key,reverse=True)[1])[0]
                    assert bound<=max(weights)*(R+B)
                    assert min(weights)*(K+1)>bound
    return count,above,on


def witness():
    # Recompute from the tails alone in units 1/(5*64^t). The integer
    # scores are 128 times the corresponding linear-cost indices.
    depth=40
    priority=[(512*j+32*j*(j-1),1,j) for j in range(1,depth+1)]
    priority+=[(128*j+63*j*(j-1),0,j) for j in range(1,depth+1)]
    priority.sort()
    s=[2]+[0]*depth
    f=[3]+[0]*depth
    rates=[]
    for t in range(253):
        i=j=0
        cap=64**t
        for _,slow,age in priority:
            if slow:
                i+=1
                assert i==age
            else:
                j+=1
                assert j==age
            if s[i]+f[j]<=cap:
                a=cap-f[j] if slow else s[i]
                break
        else:
            raise AssertionError("Cut not found")
        # All omitted ranks are higher than the cutoff at every step.
        assert i<depth and j<depth
        assert 0<=a<=cap
        rates.append(F(a,5*cap))
        s=[128*cap]+[64*x-8*min(x,a) for x in s[:-1]]
        f=[192*cap]+[64*x-63*min(x,cap-a) for x in f[:-1]]
    gap=F(7,8)*rates[-2]-rates[-1]
    assert F(76363,10**8)<gap<F(76364,10**8)
    return float(rates[-2]),float(rates[-1]),float(gap)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError("Enable Python assertions for this check.")
    print("Slow, fast and backward comparisons",*sign_checks())
    print("Cut tests",cutoff_check())
    print("Labelled histories, reset surplus and old-tail cases",*old_cut_check())
    print("Slow attempts at slots 251 and 252, displaced mass lower bound",*witness())
