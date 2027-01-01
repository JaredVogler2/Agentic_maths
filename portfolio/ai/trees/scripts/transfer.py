"""Transport frozen decisions to the other checkpoint on held-out inputs."""
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path
import csv,io

from .empirical import source as rank_file,read,designs,marginals,TASKS,BUDGETS,shift
from .design import empirical_value,checked_flow
from .audit import full_lp
from .siblings import readtree


def row_distance(x,y):
    return max(sum(abs(F(a,sum(left))-F(b,sum(right))) for a,b in zip(left,right))/2
               for left,right in zip(x,y))


def gather(root):
    data=read(rank_file(root))
    with (root/'designs.csv').open(encoding='utf-8') as f:
        records={(x['task'],x['training_half'],int(x['budget']),x['method']):x
                 for x in csv.DictReader(f) if x['training_half']!='unseen'}
    samples={(name,h):(train,test) for name,h,train,test in designs(data) if h!='unseen'}
    assert len(samples)==10 and len(records)==200
    return data,records,samples


def summary(evidence):
    panels={'0.8B':gather(evidence),'2B':gather(evidence/'larger')}
    detail=io.StringIO()
    put=csv.writer(detail,lineterminator='\n').writerow
    put(('from','to','template','fit','budget','method','max_calibration_tv',
         'max_transfer_tv','within_ball','new_floor','native_floor','new_observed',
         'native_observed','delta_floor','delta_observed','tree_rank_strings'))
    report=['Matched prompts. Paths or positions with a different top-two-or-tail label.']
    for task in TASKS:
        small,big=[x[0][task] for x in panels.values()]
        difference=[sum(a!=b for a,b in zip(x,y)) for x,y in zip(small,big)]
        report.append(f"{task} {sum(t>0 for t in difference)}/128 {sum(difference)}/768")
    checks=inside=0
    data=defaultdict(list)
    for source,target in [('0.8B','2B'),('2B','0.8B')]:
        _,original,fit=panels[source]
        _,native,held=panels[target]
        for (name,h),(train,_) in fit.items():
            destination,test=held[name,h]
            q,r,z=map(marginals,(train,destination,test))
            tv0,tv=row_distance(q,r),row_distance(q,z)
            inside+=int(tv<=F(1,16))
            for b in BUDGETS:
                for method in ("robust","product","joint","tv"):
                    key=name,h,b,method
                    s,t=original[key],native[key]
                    g=readtree(s['tree_rank_strings'])
                    val=empirical_value(g,test)
                    # Independently count matching prefixes on each target example.
                    strings=s['tree_rank_strings'].split()
                    assert val==F(sum(''.join(str(x+1) for x in w).startswith(v)
                                      for w in test for v in strings),len(test))
                    floor=checked_flow(g,z)
                    assert full_lp(g,z)==floor<=val
                    assert abs(floor-F(s['training_robust']))<=shift(q,z)
                    if tv<=F(1,16):
                        assert F(s['tv_robust'])<=floor
                    other,obs=F(t['test_robust']),F(t['test_observed'])
                    data[source,('pooled' if name=='pooled' else 'within'),method].append(
                        (floor-other,val-obs))
                    put((source,target,name,h,b,method,tv0,tv,int(tv<=F(1,16)),
                         floor,other,val,obs,floor-other,val-obs,s['tree_rank_strings']))
                    checks+=1
    assert checks==400
    report.extend([f"Cross-size training-to-test histograms inside 1/16: {inside}/20.",
        "Frozen source-size policy minus refit target-size policy on target test inputs.",
        "source group method cases mean_floor W/T/L_floor mean_observed W/T/L_observed"])
    for (size,group,method),x in data.items():
        def fmt(array):
            pos=sum(w>0 for w in array)
            ties=array.count(0)
            return f"{sum(array)/len(array)} {pos}/{ties}/{len(array)-pos-ties}"
        report.append(f"{size} {group} {method} {len(x)} "+' '.join(fmt(v) for v in zip(*x)))
    return detail.getvalue(),'\n'.join(report)+'\n'


if __name__=='__main__':
    if not __debug__:
        raise SystemExit("Run without -O")
    print(summary(Path(__file__).resolve().parents[1]/'evidence')[1],end='')
