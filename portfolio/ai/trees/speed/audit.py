"""Point-in-time comparison of target passes with measured time. No model weights."""
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction as F
import csv,io
from itertools import permutations
from statistics import median

HERE=Path(__file__).resolve().parent
ARMS=('off','alic-li','ours','adaptive')


def panel():
    p=defaultdict(dict)
    with (HERE/'panel.csv').open() as f:
        for raw in csv.DictReader(f):
            n=int(raw['prompt'])
            a=raw['arm']
            assert a in ARMS and a not in p[n]
            r={k:int(v) if k not in ('group','arm') else v for k,v in raw.items()}
            assert min(r[k] for k in ('passes','tokens','decode_ns','wall_ms'))>0
            p[n][a]=r
    assert set(p)==set(range(1,161))
    for row in p.values():
        assert set(row)==set(ARMS)
        assert len({(r['group'],r['shard']) for r in row.values()})==1
        assert all(r['loop'] in (0,1) for r in row.values())
    return [p[i] for i in sorted(p)]


def equal(rows,arms):
    return [v for v in rows if len({(v[a]['text_class'],v[a]['tokens']) for a in arms})==1]


def sign(a,b):
    return (a>b)-(a<b)


def writer(fields):
    f=io.StringIO()
    put=csv.writer(f,lineterminator='\n').writerow
    put(fields.split())
    return f,put


def contrast(rows,x,y,rate,key):
    table=Counter()
    savings=[]
    overhead=[]
    cost=[]
    for r in rows:
        a,b=r[x],r[y]
        m=a['tokens'] if rate else 1
        n=b['tokens'] if rate else 1
        first=sign(a['passes']*n,b['passes']*m)
        second=sign(a[key]*n,b[key]*m)
        table[first,second]+=1
        if first<0:
            factor=F(a[key]*n,b[key]*m)
            savings.append(factor)
            if second>0:
                z=F(a[key]*b['passes'],b[key]*a['passes'])
                assert z==factor*F(m*b['passes'],n*a['passes'])>1
                overhead.append((r[x]['prompt'],z))
                cost.append(z)
    result=[table[i,j] for i in (-1,0,1) for j in (-1,0,1)]
    assert sum(result)==len(rows)
    tail=[sum(100*f>100+t for f in savings) for t in [1,5,10]]
    prefix=[len(rows),*result,len(savings),*tail]
    extra=[f'{float(g(cost)):.6f}' if cost else '-' for g in (min,median,max)]
    return prefix+extra,overhead


def run():
    p=panel()
    q=equal(p,ARMS)
    main=equal(p,('adaptive','ours'))
    f,put=writer('arm baseline group comparison time n less_fast less_equal less_slow '
                 'same_fast same_equal same_slow more_fast more_equal more_slow '
                 'less slow_above_1 slow_above_5 slow_above_10 '
                 'pass_cost_ratio_min median max')
    h,each=writer('arm baseline group comparison time prompt pass_cost_ratio')
    a,aggregate=writer('group records arm n tokens passes decode_ns wall_ms same_text_as_off '
                       'tok_per_s tok_per_pass speedup_vs_off wall_speedup_vs_off')
    out=[]
    for group in ['all','agent','zh']:
        data=[v for v in p if group=='all' or v['off']['group']==group]
        for kind,rows in [('all',data),('identical',equal(data,ARMS))]:
            report={}
            for x in ARMS:
                n,k,t,w=[sum(r[x][m] for r in rows) for m in ('tokens','passes','decode_ns','wall_ms')]
                same=sum(r[x]['text_class']==r['off']['text_class'] for r in rows)
                record=[group,kind,x,len(rows),n,k,t,w,same]
                report[x]=[F(n*10**9,t),F(n,k),F(n*1000,w)]
                v,u,z=report[x]
                aggregate(record+[f'{float(r):.6f}' for r in [v,u,v/report['off'][0],z/report['off'][2]]])
        for y,x in permutations(ARMS,2):
            kept=equal(data,[x,y])
            same=sum(r[x]['text_class']==r[y]['text_class'] for r in data)
            clean=[v for v in kept if not v[x]['loop'] and not v[y]['loop']]
            out.append(f'{group} {x} vs {y}, same text {same}, same text and tokens {len(kept)}, no loops {len(clean)}')
            for kind,rows in [('pair',kept),('uncut',clean),('rate',data)]:
                for t in ['decode_ns','wall_ms']:
                    s,cost=contrast(rows,x,y,kind=='rate',t)
                    put([x,y,group,kind,t,*s])
                    for i,z in cost:each([x,y,group,kind,t,i,str(z)])
    primary,_=contrast(main,'adaptive','ours',False,'decode_ns')
    out.insert(0,'Primary fewer passes, slower decode: '+str(primary[3])+'/'+str(primary[10]))
    out.insert(1,f'Original IDs {len(p)}, pair matches {len(main)}, four-arm matches {len(q)}')
    return {'comparisons.csv':f.getvalue(),'costs.csv':h.getvalue(),
            'throughput.csv':a.getvalue(),'summary.txt':'\n'.join(out)+'\n'}


if __name__=='__main__':
    print(run()['summary.txt'],end='')
