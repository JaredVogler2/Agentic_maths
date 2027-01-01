"""Create an aligned, anonymized resource and outcome panel from the 18 files."""
from decimal import Decimal as D
from collections import Counter,defaultdict
import csv,io,json
from datetime import datetime,timezone

SYSTEMS=('AGP_Qwen3.6 (SFT)','gpt-6-astra','Qwen3.8-Flash-Next')


def export(rows):
    assert Counter(r['model'] for r in rows)==dict(
        zip((*SYSTEMS,'Qwen3.6-35B-A3B'),(1700,1700,1700,895)))
    chosen=[r for r in rows if r['model'] in SYSTEMS]
    ordered={k:i+1 for i,k in enumerate(sorted({v['task'] for v in chosen}))}
    suites={k:i+1 for i,k in enumerate(sorted({v['suite'] for v in chosen}))}
    categories={k:i+1 for i,k in enumerate(sorted({v['category'] for v in chosen}))}
    assert len(ordered)==170
    observed=defaultdict(dict)
    counts=Counter()
    for r in chosen:
        assert r['protocol']=='vla_arena_uniform_v1' and not r['real_end']
        assert r['eval_rules']==dict(budget_end=True,context_cap_tokens=131072,image_cap=256)
        assert r['outcome'] in ('success','fail')
        a='ABC'[SYSTEMS.index(r['model'])]
        key=(ordered[r['task']],r['init_index'])
        assert a not in observed[key]
        observed[key][a]=r
        counts[a]+=int(r['outcome']=='success')
    assert counts==dict(A=977,B=1201,C=573)
    assert set(observed)=={(i,j) for i in range(1,171) for j in range(10,20)}
    assert len({r['episode'] for r in chosen})==1700
    buff=io.StringIO()
    put=csv.writer(buff,lineterminator='\n').writerow
    put('config init suite category system success calls steps wall_ms limit attempt errors'.split())
    excess_errors=[]
    for (i,j),pair in sorted(observed.items()):
        assert set(pair)==set('ABC')
        for k in ('task','suite','category','level','episode','step_limit'):
            assert len({r[k] for r in pair.values()})==1,k
        for a,r in sorted(pair.items()):
            x=r['official']
            limit=r['step_limit']
            assert limit==r['official_step_limit']==x['action_budget']
            assert 0<=x['steps_used']==x['take_action_cnt']<=limit
            if r['outcome']=='success':
                assert x['steps_used']==x['first_success_step']>0
            assert r['attempt'] in (1,2)
            assert r['timing']['total_wall_s']==r['total_wall_s']
            ms=D(str(r['total_wall_s']))*1000
            assert ms>0 and ms==int(ms)
            tools=r['tools']
            n=tools['calls']
            assert type(n)==int and n>=0
            assert n==sum(v for k,v in tools.items() if k not in ('calls','errors'))
            assert 0<=tools['errors']
            if tools['errors']>n:
                excess_errors.append((a,n,tools['errors'],r['outcome']))
            put([i,j,suites[r['suite']],categories[r['category']],a,int(r['outcome']=='success'),
                 n,x['steps_used'],int(ms),limit,r['attempt'],tools['errors']])
    assert excess_errors==[('C',38,50,'fail')]
    times={}
    for code,system in zip('ABC',SYSTEMS):
        t=[r['timing']['start_epoch_s'] for r in chosen if r['model']==system]
        times[code]=[datetime.fromtimestamp(f(t),tz=timezone.utc).isoformat() for f in [min,max]]
    return {'panel.csv':buff.getvalue(),'dates.json':json.dumps(times,indent=2,sort_keys=True)+'\n'}
