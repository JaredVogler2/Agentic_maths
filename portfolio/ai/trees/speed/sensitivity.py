"""Follow-up sensitivity of paired signs to unknown timing errors. No probabilities."""
from fractions import Fraction
from statistics import median
if __package__:
    from .audit import equal,panel,writer
else:
    from audit import equal,panel,writer


def run():
    f,out=writer('clock group n shorter tie longer min_radius median_radius max_radius '
                 'percent robust_shorter robust_longer can_tie')
    a,b='adaptive','ours'
    pp=equal(panel(),(a,b))
    for t in ('decode_ns','wall_ms'):
        data=[(r[a]['passes']-r[b]['passes'],r[a][t],r[b][t]) for r in pp]
        count=0
        for j,group in enumerate(('fewer','same','more')):
            tt=[(x,y) for d,x,y in data if (d>0)-(d<0)==j-1]
            n=len(tt)
            count+=n
            base=[sum(x<y for x,y in tt),sum(x==y for x,y in tt),sum(x>y for x,y in tt)]
            radii=[Fraction(y-x,y+x) for x,y in tt]
            absolute=list(map(abs,radii))
            bounds=[str(g(absolute)) for g in (min,median,max)]
            assert n==sum(base)
            for h in [0,1,2,5,10]:
                s=Fraction(h,100)
                w=sum(x>s for x in radii)
                l=sum(x < -s for x in radii)
                assert w==sum((100+h)*x < (100-h)*y for x,y in tt)
                assert l==sum((100+h)*y < (100-h)*x for x,y in tt)
                if not h:assert [w,n-w-l,l]==base
                out([t,group,n,*base,*bounds,h,w,l,n-w-l])
        assert count==122
    return f.getvalue()


if __name__=='__main__':
    if not __debug__:raise SystemExit('Run with assertions enabled.')
    print(run(),end='')
