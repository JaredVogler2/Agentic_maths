"""Rebuild the sufficient statistics offline. Requires pyarrow. See ROBOT.md."""
from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict
from hashlib import sha256
import json,csv,io,sys

HERE=Path(__file__).resolve().parent
REV='5588cd3d5b02f7b2b68f71275e5506cd9814ab18'
BASE='https://huggingface.co/datasets/vnmoorthy/robot-rollout-judging/resolve/'+REV+'/'
FILES={
    'data/labels/test.parquet':'b6e041de648a041e230d53bf5eee0f6a655c394eb715b5497686f60dd2c1a937',
    'baselines/claude-sonnet-5-5.jsonl':'d4616492f0387691d41f93605c1b3fb390a7eb10d09fc79161645e8d772c5387',
    'baselines/gpt-5.4-mini-2026-03-17.jsonl':'c780abd057e032ba80bd352d27deac65d83f32de1c8a67f22b38b740a2344abe'
}


def extract(folder):
    import pyarrow.parquet as pq
    paths=[]
    for name,h in FILES.items():
        path=folder/name
        if not path.exists():
            path=folder/Path(name).name
        assert sha256(path.read_bytes()).hexdigest()==h,name
        paths.append(path)
    labels={}
    fields=['rollout_id','task','run_id','success']
    for row in pq.read_table(paths[0],columns=fields).to_pylist():
        key,task,run,pos=[row[k] for k in fields]
        assert key and key not in labels and task and run and type(pos) is bool
        labels[key]=(task,run,int(not pos))
    assert len(labels)==1472
    forecasts=[]
    for j,p in enumerate(paths[1:]):
        pred={}
        for line in p.read_text().splitlines():
            row=json.loads(line,parse_float=F)
            key=row['rollout_id']
            assert key not in pred
            call=row['success']
            c=F(row['confidence'])
            assert type(call) is bool and 0<=c<=1 and 'p_success' not in row
            pred[key]=(int(call),c if call else 1-c)
        assert pred.keys()==labels.keys()
        tp=sum(pred[k][0] and not labels[k][-1] for k in pred)
        fp=sum(pred[k][0] and labels[k][-1] for k in pred)
        n=sum(map(lambda v:v[-1],labels.values()))
        rec=F(tp,len(labels)-n)
        check=[(rec+1-F(fp,n))/2,rec,F(fp,tp+fp)]
        assert [round(v*1000) for v in check]==[[920,898,165],[731,528,274]][j]
        forecasts.append(pred)
    counts=defaultdict(lambda:[0,0])
    run_code={key:i+1 for i,key in enumerate(sorted({(t,r) for t,r,_ in labels.values()}))}
    for key,(task,run,failed) in labels.items():
        group=(task,run_code[task,run],*forecasts[0][key],*forecasts[1][key])
        counts[group][0]+=1
        counts[group][1]+=failed
    table=io.StringIO()
    put=csv.writer(table,lineterminator='\n').writerow
    put('task run a p_a b p_b attempts failures'.split())
    for g in sorted(counts):
        put([*g,*counts[g]])
    return table.getvalue()


if __name__=='__main__':
    if len(sys.argv)==1:
        for name in FILES:
            print(BASE+name)
    else:
        assert extract(Path(sys.argv[1]))==(HERE/'pairs.csv').read_text()
        print('PASS exact reconstruction of paired score groups and baseline verdict metrics.')
