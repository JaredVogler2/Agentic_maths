"""Exact two-probability finite-horizon regret games. Integer arithmetic."""
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
from math import gcd
import json


class Game:
    """The two Bernoulli probabilities are low/den and high/den, symmetric.
    The holding cost and penalty are both one. Empty pipeline, no training.
    """
    def __init__(self,lead,horizon,g,high,den,full):
        self.lead=lead
        self.T=horizon
        self.g=g
        self.high=high
        self.low=den-high
        self.den=den
        self.full=full
        self.scale=g*den**horizon*horizon
        assert 0<self.low<high
        self.query_count=0
        self.states=0

    def solve(self,q,record=None):
        """Return minimizers' costs conditional on each probability."""
        g,T,L,a,b,c=self.g,self.T,self.lead,self.low,self.high,self.den
        full=self.full
        w=q.numerator
        v=q.denominator-w
        self.query_count+=1
        power=[c**t for t in range(T+1)]
        weights={}
        for j in range(-T,T+1):
            i=max(0,j)
            k=i-j
            u=v*(a**i)*(b**k)
            z=w*(b**i)*(a**k)
            d=gcd(u,z)
            weights[j]=u//d,z//d
        @lru_cache(None)
        def next_cost(t,pipeline,excess):
            if t==T:return 0,0
            x=pipeline[0]
            hid=(not full and x==0) or (full=="delayed" and t<L)
            # At most one unit can be sold in each remaining period.
            # Pending earlier units arrive no later than this new order.
            hi=min(g*(T-t-L),g*(T-t)-sum(pipeline))
            u,z=weights[excess]
            opt=None
            for j in range(max(0,hi)+1):
                nxt=pipeline[1:]+(j,)
                left=next_cost(t+1,(nxt[0]+x,)+nxt[1:],excess if hid else excess-1)
                right=next_cost(t+1,(nxt[0]+max(0,x-g),)+nxt[1:],excess if hid else excess+1)
                i=x*power[T-t-1]
                k=abs(x-g)*power[T-t-1]
                lo=b*(left[0]+i)+a*(right[0]+k)
                high=a*(left[1]+i)+b*(right[1]+k)
                score=u*lo+z*high
                if opt is None or score<opt:
                    opt=score
                    val=lo,high
                    if record is not None:record[t,pipeline,excess]=j
            return val
        result=next_cost(0,(0,)*L,0)
        self.states+=next_cost.cache_info().currsize
        next_cost.cache_clear()
        return result

    def minimax(self):
        """Maximize the concave Bayes envelope using two supporting lines."""
        left=self.solve(F(0))
        right=self.solve(F(1))
        low,high=left[0],right[1]
        assert low==self.low*self.scale//self.den
        r=F(self.high,self.den)
        slope=2*r-1
        if slope*((1-r)**(-self.lead)-1)<=1:
            y=[]
            for t in range(self.T-self.lead):
                y.append(1-r*sum(y[-self.lead:]))
            assert high==self.scale*(r-slope*sum(y)/self.T)
        def excess(x):return x[0]-low,x[1]-high
        x=excess(left)
        y=excess(right)
        for _ in range(100):
            if x[0]==x[1]:
                q=F(0)
                y=x
                break
            if y[0]==y[1]:
                q=F(1)
                x=y
                break
            assert x[1]>x[0] and y[0]>y[1]
            q=F(y[0]-x[0],x[1]-x[0]-y[1]+y[0])
            assert 0<q<1
            z=excess(self.solve(q))
            def value(p):return (1-q)*p[0]+q*p[1]
            assert value(x)==value(y)>=value(z)
            if value(x)==value(z):break
            if z[0]==z[1]:
                x=y=z
                break
            if z[1]>z[0]:x=z
            else:y=z
        else:raise AssertionError('Too many support lines')
        mix=F(1) if x==y else F(y[0]-y[1],x[1]-x[0]+y[0]-y[1])
        equal=[(mix*x[j]+(1-mix)*y[j])/self.scale for j in range(2)]
        assert 0<=mix<=1 and equal[0]==equal[1] and equal[0]>=0
        assert equal[0]==((1-q)*x[0]+q*x[1])/self.scale
        return dict(lead=self.lead,horizon=self.T,grid=self.g,high=str(r),
                    full=self.full,prior=str(q),weight=str(mix),value=str(equal[0]),
                    risks=[[str(F(k,self.scale)) for k in p] for p in [x,y]],
                    calls=self.query_count,states=self.states)


def run():
    # Eight finite grids and one delayed-observation oracle. The two boundary
    # points only require testing a given prior, avoiding a full envelope search.
    values=[]
    for g in range(1,8):
        record=Game(1,6,g,2,3,False).minimax()
        assert F(record['value'])==[F(13327,140697),F(90895,1008936),
            F(108385,1271376),F(479,5832),F(235,2916),F(58,729),F(38227,484056)][g-1]
        values.append(record)
    endpoints=[]
    q=F(211,332)
    for g in (0,29,30):
        game=Game(1,6,max(g,1),2,3,False if g else 'delayed')
        a,b=game.solve(q)
        bayes=((1-q)*a+q*b)/game.scale
        regret=bayes-((1-q)*F(1,3)+q*F(707,1458))
        assert regret==F(38041,484056)+F([0,186,F(5565,30)][(0,29,30).index(g)],484056)
        endpoints.append(dict(grid=g or 'delayed',prior=str(q),bayes=str(bayes),
                              value=str(regret),states=game.states))
    return dict(minimax=values,checks=endpoints)


if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    print(json.dumps(run(),sort_keys=True,indent=2))
