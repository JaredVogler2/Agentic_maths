"""Alternative recurrence checking the price over all positive compositions."""
import json
from fractions import Fraction as F
import quickcheck

def exact_prices(limit=128):
    # For a composition of n starting with m, rank cost is n plus the
    # suffix's rank cost and cross count adds m*(n-m).
    tables=[{0:0}]
    tested=ties=0
    code=quickcheck

    def trace(n,t):
        if n==0:
            yield ()
            return
        for m in range(1,n+1):
            suffix=tables[n-m].get(t-n)
            if suffix is not None and suffix+m*(n-m)==tables[n][t]:
                for rest in trace(n-m,t-n):
                    yield (m,)+rest

    tied={}
    for n in range(1,limit+1):
        best={}
        for m in range(1,n+1):
            extra=m*(n-m)
            for t,p in tables[n-m].items():
                try_t=t+n
                if best.get(try_t,-1)<p+extra:
                    best[try_t]=p+extra
                tested+=1
        tables.append(best)
        p=max(F(n+c,T) for T,c in best.items())
        argmax=[vec for T,c in best.items() if p*T==n+c for vec in trace(n,T)]
        qp,choices=code.price(n)
        assert (p,max(argmax))==(qp,choices)
        assert all(len(a)<=3 and tuple(sorted(a,reverse=True))==a for a in argmax)
        if len(argmax)>1:
            ties+=1
            tied[n]=argmax
    return dict(limit=limit,positive_compositions=2**limit-1,
                state_transitions=tested,states=sum(map(len,tables))-1,
                numbers_with_ties=ties,tied_maxima=tied)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit("Enable assertions for this check.")
    print(json.dumps(exact_prices(),indent=2,sort_keys=True))
