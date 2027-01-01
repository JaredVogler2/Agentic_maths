"""Independent fraction-based verification of every sign table."""
import csv
from collections import defaultdict
from decimal import Decimal as D
from fractions import Fraction as Q
from pathlib import Path
HERE=Path(__file__).resolve().parent


def rows(name):
    with (HERE/name).open() as f:
        yield from csv.DictReader(f)


def check_sources(report):
    # Compare stored point summaries, ignoring their bootstrap interval.
    found=set()
    data={(r['group'],r['arm']):r for r in rows('throughput.csv') if r['records']=='all'}
    for s in report.splitlines():
        v=s.split()
        if not v:continue
        if v[0].endswith(':'):
            group=v[0].rstrip(':')
        elif v[0]!='arm':
            arm=v[0]
            z=data[group,arm]
            assert v[1]==f"{D(z['tok_per_s']):.1f}"
            assert v[2]==f"{D(z['speedup_vs_off']):.2f}x"
            assert v[6]==f"{D(z['tok_per_pass']):.2f}"
            assert v[7]==f"{D(z['wall_speedup_vs_off']):.2f}x"
            assert v[8]==z['same_text_as_off']+'/'+z['n']
            found.add((group,arm))
    assert len(found)==8


def test():
    obs=defaultdict(dict)
    for r in rows('panel.csv'):
        a=r['arm']
        i=r['prompt']
        assert i not in obs[a]
        obs[a][i]=r
    assert all(len(p)==160 for p in obs.values()) and len(obs)==4
    expected={}
    n=0
    for r in rows('comparisons.csv'):
        x,y,kind,t,g=[r[k] for k in ('arm','baseline','comparison','time','group')]
        left=obs[x]
        right=obs[y]
        tallies=defaultdict(int)
        for i in left:
            u,v=left[i],right[i]
            if g not in (u['group'],'all'):continue
            if kind!='rate':
                if u['text_class']!=v['text_class'] or u['tokens']!=v['tokens']:continue
                if kind=='uncut' and '1' in (u['loop'],v['loop']):continue
            a,b=map(int,(u['tokens'],v['tokens']))
            xp,yp=map(int,(u['passes'],v['passes']))
            xt,yt=map(int,(u[t],v[t]))
            pass_rate=Q(a,xp)/Q(b,yp)
            speed=Q(a,xt)/Q(b,yt)
            p='less' if pass_rate>1 else 'same' if pass_rate==1 else 'more'
            c='fast' if speed>1 else 'equal' if speed==1 else 'slow'
            tallies[p+'_'+c]+=1
            if p=='less' and c=='slow':
                expected[x,y,g,kind,t,i]=pass_rate/speed
                for m in [1,5,10]:
                    if 1/speed>Q(100+m,100):
                        tallies['slow_above_'+str(m)]+=1
        for k in list(r)[6:15]+list(r)[16:19]:
            assert int(r[k])==tallies[k]
        assert int(r['n'])==sum(tallies[k] for k in list(r)[6:15])
        assert int(r['less'])==sum(tallies[k] for k in list(r)[6:9])
        if (x,y,kind,g,t)==('adaptive','ours','pair','all','decode_ns'):
            assert (r['less'],r['less_slow'],r['more_fast'])==('94','0','11')
        n+=1
    assert n==216
    for r in rows('costs.csv'):
        key=tuple(r[k] for k in ['arm','baseline','group','comparison','time','prompt'])
        assert expected.pop(key)==Q(r['pass_cost_ratio'])
    assert not expected
    return n


def replay():
    if __package__:
        from .audit import run
        from .sensitivity import run as perturb
    else:
        from audit import run
        from sensitivity import run as perturb
    for k,s in run().items():
        assert (HERE/k).read_text()==s
    assert (HERE/'sensitivity.csv').read_text()==perturb()
    n=test()
    print(f'PASS speed records, {n} directed comparisons and all rate reversals.')


if __name__=='__main__':
    if not __debug__:raise SystemExit('Run with assertions enabled.')
    replay()
