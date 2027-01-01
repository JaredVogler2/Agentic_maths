"""Implement the dated December-checkpoint comparison on disjoint fits and tests."""
import ast
import csv
import io
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations
from math import comb
from pathlib import Path

from .design import checked_flow, empirical_value, empirical_tree, product_tree
from .audit import full_lp
from .empirical import TASKS,BUDGETS,marginals,shift,D,K
from .transfer import gather, readtree, row_distance
from .refresh import subset_means,nominees
from .dory_retest import archived,compare_primary

HERE=Path(__file__).resolve().parents[1]
PAIRS=(('2B','Dory'),('0.8B','Dory'),('Dory','2B'),('Dory','0.8B'))
RULES=('robust','product','joint','tv')
SIZES=(1,2,4)


def shared_prompts():
    # Parse the actual generators without importing either model dependency.
    # Compare everything that selects the user text, keeping the wrappers separate.
    def tree(name):
        body=ast.parse((HERE/'scripts'/(name+'.py')).read_text('utf-8')).body
        f,=[v for v in body if isinstance(v,ast.FunctionDef) and v.name=='prompt']
        assert isinstance(f.body[-1],ast.Return)
        value=f.body[-1].value
        assert isinstance(value,ast.BinOp) and isinstance(value.left,ast.BinOp)
        assert isinstance(value.left.left,ast.Constant)
        assert value.left.left.value.endswith('<|im_start|>user\n')
        assert isinstance(value.left.right,ast.Name) and value.left.right.id=='text'
        assert isinstance(value.right,ast.Constant) and value.right.value.startswith('<|im_end|>')
        return [ast.dump(v) for v in f.body[:-1] if not isinstance(v,ast.Import)]
    assert tree('qwen')==tree('dory')


def strword(w):
    return ''.join(str(t+1) for t in w)


def small_check(train,test,masses):
    """Independently fit every ungrouped single and pair. Score the whole tree."""
    totals=Counter()
    words=Counter(map(strword,test))
    for m in (1,2):
        for sub in combinations(train,m):
            q=marginals(sub)
            for b in BUDGETS:
                for tag,g in [('product',product_tree(q,b)),('joint',empirical_tree(sub,K,b))]:
                    count=sum(n for v in map(strword,g) for w,n in words.items() if w.startswith(v))
                    totals[tag,m,b,count]+=1
    assert totals==Counter({k:v for k,v in masses.items() if k[1]<=2})
    return sum(totals.values())


def mean(col):
    return sum(col,F(0))/len(col)


def fmt(col):
    return f'{mean(col)} {sum(t>0 for t in col)}/{col.count(0)}/{sum(t<0 for t in col)}'


def destinations(folds):
    """Uniform sampling without replacement from each Dory calibration half."""
    groups=sets=spot=ungrouped=0
    fresh={}
    for (name,h),(train,test) in folds.items():
        if name=='pooled':continue
        assert len(train)==len(test)==64
        masses=Counter()
        for m in SIZES:
            counts=Counter()
            scores,(distinct,n,k)=subset_means(train,test,m,counts)
            assert n==comb(64,m)
            groups+=distinct
            sets+=n
            spot+=k
            for (method,b,v),frequency in counts.items():
                masses[method,m,b,v]+=frequency
            for (method,b),score in scores.items():
                hist={v:y for (kind,j,v),y in counts.items() if (kind,j)==(method,b)}
                assert sum(hist.values())==n
                assert F(sum(v*y for v,y in hist.items()),64*n)==score
                fresh[name,h,b,method,m]=(score,hist)
        ungrouped+=small_check(train,test,masses)
    assert len(fresh)==8*5*2*3
    return fresh,(sets,groups,spot,ungrouped)


def compare(panels,tie_csv):
    lines=[]
    for key in ['2B','0.8B']:
        lines.append(f'Changed paths /512 and positions /3072: {key} versus Dory')
        paths=positions=0
        for name in TASKS:
            a,z=(panel[0][name] for panel in [panels[key],panels['Dory']])
            differences=[sum(k!=j for k,j in zip(x,y,strict=True))
                         for x,y in zip(a,z,strict=True)]
            new=sum(d>0 for d in differences)
            paths+=new
            positions+=sum(differences)
            lines.append(f'{name} {new} {sum(differences)}')
        lines.append(f'all {paths} {positions}')
    table=io.StringIO()
    put=csv.writer(table,lineterminator='\n').writerow
    put(('from','to','task','direction','budget','method','tv_both_train','tv_src_to_test',
         'transfer_floor','local_floor','delta_floor','transfer','local','delta_observed',
         'transfer_low','transfer_high','transfer_count','local_low','local_high','local_count',
         'delta_min','delta_max','source_tree','local_tree'))
    robust={}
    for row in csv.DictReader(io.StringIO(tie_csv)):
        if row['limit']!='exact' or row['objective']!='primary':continue
        k=row['from'],row['to'],row['task'],row['direction'],int(row['budget']),row['method']
        if 'Dory' in k[:2]:
            assert k not in robust
            robust[k]=row
    assert len(robust)==320
    by=defaultdict(list)
    cross={}
    checks=inside=0
    for source,target in PAIRS:
        _,old,source_folds=panels[source]
        _,native,folds=panels[target]
        for (name,h),(train,test) in folds.items():
            if name=='pooled':continue
            start=source_folds[name,h][0]
            assert len(start)==len(train)==len(test)==64
            a,f,z=map(marginals,(start,train,test))
            calib,tv=row_distance(a,f),row_distance(a,z)
            inside+=int(tv<=F(1,16))
            old_limits={(v,b):g for v,b,g in nominees(start,test)}
            new_limits={(v,b):g for v,b,g in nominees(train,test)}
            for b in BUDGETS:
                for method in RULES:
                    base=(name,h,b,method)
                    key=(source,target,*base)
                    s,t=old[base],native[base]
                    g,l=readtree(s['tree_rank_strings']),readtree(t['tree_rank_strings'])
                    value=empirical_value(g,test)
                    observed=empirical_value(l,test)
                    assert F(t['test_observed'])==observed
                    for choice,reward in [(s,value),(t,observed)]:
                        labels=choice['tree_rank_strings'].split()
                        assert 64*reward==sum(strword(w).startswith(v) for w in test for v in labels)
                    floor=checked_flow(g,z)
                    assert floor==full_lp(g,z)<=value
                    baseline=F(t['test_robust'])
                    assert checked_flow(l,z)==baseline<=observed
                    assert abs(floor-F(s['training_robust']))<=shift(a,z)
                    if tv<=F(1,16):assert floor>=F(s['tv_robust'])
                    diff,delta=floor-baseline,value-observed
                    if method in ('robust','tv'):
                        row=robust.pop(key)
                        assert F(row['chosen_gap'])==delta
                        lo,hi,n=[F(row['transfer_'+i]) for i in ('min','max','count')]
                        x,y,r=[F(row['local_'+i]) for i in ('min','max','count')]
                    else:
                        lo,hi,n=old_limits[method,b]
                        x,y,r=new_limits[method,b]
                    assert lo<=value<=hi and x<=observed<=y
                    by[source,target,method].append((floor,baseline,diff,value,observed,delta,lo-y,hi-x))
                    cross[key]=(value,observed)
                    put((*key,calib,tv,floor,baseline,diff,value,observed,delta,
                         lo,hi,n,x,y,r,lo-y,hi-x,s['tree_rank_strings'],t['tree_rank_strings']))
                    checks+=1
    assert not robust and len(cross)==checks==640
    lines.extend([f'Transfer LP checks {checks}. Within original 1/16 radius {inside}/32.',
                  'All differences are transferred minus local on the same held-out destination.',
                  'Hindsight limits over all primary-optimal trees at the exact budget.',
                  '40 cells per line. The first line of data is the planned primary comparison.',
                  'from to method floor local_floor delta_floor W/T/L observed local delta W/T/L low high'])
    for key,values in by.items():
        assert len(values)==40
        a,b,c,d,e,f,g,h=zip(*values)
        lines.append(' '.join(map(str,(*key,mean(a),mean(b),fmt(c),mean(d),mean(e),fmt(f),mean(g),mean(h)))))
    return table.getvalue(),'\n'.join(lines)+'\n',cross


def recalibration(panels,cross):
    table=io.StringIO()
    put=csv.writer(table,lineterminator='\n').writerow
    put(('from','to','task','direction','budget','method','size','transfer','refit_64',
         'subset_mean','gain_vs_transfer','gain_vs_full','count','worse_than_transfer',
         'tie_transfer','beats_transfer','worst_subset','best_subset'))
    by=defaultdict(list)
    lines=['Verification by destination. Each panel has 8 training halves.',
           'target subsets groups controls direct_checks']
    for target,(_,native,folds) in panels.items():
        fresh,stats=destinations(folds)
        lines.append(' '.join(map(str,(target,*stats))))
        for source,(_,old,original) in panels.items():
            if target==source:continue
            for (name,h,b,method,m),(score,hist) in fresh.items():
                key=(name,h,b,method)
                test=folds[name,h][1]
                base=empirical_value(readtree(old[key]['tree_rank_strings']),test)
                fitted=F(native[key]['test_observed'])
                assert fitted==empirical_value(readtree(native[key]['tree_rank_strings']),test)
                if 'Dory' in (source,target):
                    assert cross[source,target,*key]==(base,fitted)
                losses=sum(n for v,n in hist.items() if v<64*base)
                ties=hist.get(64*base,0)
                total=sum(hist.values())
                wins=total-losses-ties
                assert min(losses,ties,wins)>=0
                put((source,target,*key,m,base,fitted,score,score-base,score-fitted,
                     total,losses,ties,wins,F(min(hist),64),F(max(hist),64)))
                by[source,target,method,m].append((base,fitted,score,score-base,
                                                   F(wins,total),F(ties,total),F(losses,total)))
    assert len(by)==36
    lines.extend(['Local product or joint fit on a uniform m-subset versus the full source fit.',
                  '40 cells each. W/T/L on cell means and then on individual subsets.',
                  'Relative gain = (subset - transferred)/(full - transferred) for positive denominator.',
                  'from to method m transfer full subset diff W/T/L Pr_W Pr_T Pr_L rel_gain'])
    for key,values in by.items():
        assert len(values)==40
        t,f,s,d,w,e,l=zip(*values)
        x,y,z=map(mean,(t,f,s))
        gain=(z-x)/(y-x) if y>x else 'na'
        assert mean(w)+mean(e)+mean(l)==1
        lines.append(' '.join(map(str,(*key,x,y,z,fmt(d),mean(w),mean(e),mean(l),gain))))
    return table.getvalue(),'\n'.join(lines)+'\n'


def run(folder):
    shared_prompts()
    dory=folder/'dory'
    compare_primary(archived(dory),dory/'dory_ranks.csv')
    panels={key:gather(root) for key,root in
            [('2B',folder/'larger'),('0.8B',folder),('Dory',dory)]}
    table,output,cross=compare(panels,(folder/'all_ties.csv').read_text('utf-8'))
    fresh,report=recalibration(panels,cross)
    return table,output,fresh,report


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=1:raise SystemExit('Run without -O')
    t,o,f,r=run(HERE/'evidence')
    print(o+r,end='')
