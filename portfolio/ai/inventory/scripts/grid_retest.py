"""Direct likelihood recursion and independent path tests for LOTS.md."""
from fractions import Fraction as F
from itertools import product
from functools import cache
from pathlib import Path
import json

ROOT=Path(__file__).resolve().parents[1]/'evidence'


def bayes(g,q,delayed):
    """Minimize weighted total costs, with an intentionally looser action bound."""
    @cache
    def cost(t,x,a,b):
        if t==6:return 0
        current=((2*a+b)*x+(a+2*b)*abs(x-g))*3**(5-t)
        choices=range(g*(5-t)+1)
        if x or (t and delayed):
            # We see the outcome. Likelihood multipliers are unnormalized.
            return current+min(cost(t+1,x+j,2*a,b)+cost(t+1,max(x-g,0)+j,a,2*b)
                               for j in choices)
        # Blind step. The conditional future law is unchanged.
        return current+3*min(cost(t+1,j,a,b) for j in choices)
    a,b=q.denominator-q.numerator,q.numerator
    val=F(cost(0,0,a,b),6*g*3**6*(a+b))
    states=cost.cache_info().currsize
    cost.cache_clear()
    return val-(a*F(1,3)+b*F(707,1458))/(a+b),states


def path(g,initial,fine,word):
    stock=0
    y=[]
    loss=0
    seen=[]
    for t,d in enumerate(word):
        if t==0:order=initial
        elif t==2:order=g if seen[1] else int(fine)
        elif t==4:
            if fine:use=seen[3] and (seen[1] or seen[2])
            else:use=seen[3] if seen[1] else seen[2]
            assert use is not None
            order=g*int(use)
        else:order=0
        assert 0<=stock<=g
        y.append(stock)
        sales=min(stock,d*g)
        loss+=stock-sales+d*g-sales
        seen.append(None if stock==0 else int(sales>0))
        stock+=order-sales
    return sum(y),loss


def verify():
    report=json.loads((ROOT/'grid_game.json').read_text())
    count=0
    desc=0
    for record in report['minimax']+report['checks']:
        delayed=record['grid']=='delayed'
        g=1 if delayed else record['grid']
        q=F(record['prior'])
        v,states=bayes(g,q,delayed)
        desc+=states
        assert v==F(record['value'])
        if 'weight' in record:
            m=F(record['weight'])
            for i in (0,1):
                assert m*F(record['risks'][0][i])+(1-m)*F(record['risks'][1][i])==v
        count+=1
    tests=0
    for g in (7,8,13,29,30,31,63,80,97,384,1000,1000001):
        fine=g>=30
        w=F(67-F(153,g),332) if fine else F(49,332)
        upper=g-int(fine)
        mass=(g*w-1)/(upper-1)
        assert 0<=mass<=1
        for d in (1,2):
            r=F(d,3)
            h=1-r
            p=F(0)
            for j in (1,upper):
                sales,total=0,0
                for word in product((0,1),repeat=6):
                    y,fee=path(g,j,fine,word)
                    wgt=d**sum(word)*(3-d)**(6-sum(word))
                    sales+=wgt*y
                    total+=wgt*fee
                    tests+=1
                a=F(j,g)*sum(h**i for i in range(5))+r*(2+h)
                a+=(h+h*h+h**3)/g if fine else r*h**2
                assert F(sales,g*3**6)==a
                p+=F(total,6*g*3**6)*(mass if j==upper else 1-mass)
            regret=p-(F(1,3) if d==1 else F(707,1458))
            assert regret==F(38041+(F(5565,g) if fine else 186),484056)
    return dict(direct_bayes=count,scalar_states=desc,trajectories=tests)


if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    print(json.dumps(verify(),sort_keys=True))
