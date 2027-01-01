"""Optional numerical comparison of rank choices across two public formats.

Run from the study folder after compiling native_check.cpp. Dory's synthetic
cases 0 and 64 per template were chosen after the main rank tables were known.
Both lie at the start of their calibration halves. A second reader tokenizes
the same text. For direct comparison on the PyTorch trajectory the C++ pass
is forced with the original input and continuation tokens in memory.
"""
import csv
import gc
import hashlib
import io
import os
from pathlib import Path
import subprocess
import sys

OUT=Path(__file__).resolve().parents[1]/'evidence/dory'
EXPECTED='2639c877b28309e260f677b17e75cc6500ed64eefb7242d0e2e8ba3103dd6dcf'
TASKS=('sort','total','json','dispatch')
CASES=[(task,i) for task in TASKS for i in (0,64)]
HEAD=['task','example','tokenization_agreement','target_changes',
      'first_target_change','draft_rank_changes','pooled_rank_changes',
      'active_rank_changes']+['native_rank_'+str(i+1) for i in range(6)]


def generate(weights):
    import dory
    dory.configure()
    net=dory.Decoder(weights)
    cases=[]
    for tag,i in CASES:
        inputs=[net.tokens.encode(dory.prompt(tag,k),add_special_tokens=False).ids
                for k in range(i,i+dory.BATCH)]
        output,ranks=dory.measure(net,dory.torch.tensor(inputs))
        cases.append((dory.prompt(tag,i),inputs[0],output[0].tolist(),ranks[0].tolist()))
        print(tag,i,'ready',file=sys.stderr,flush=True)
    return cases


def native(binary,gguf,cases):
    with gguf.open('rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest()==EXPECTED
    with (OUT/'dory_ranks.csv').open() as f:
        ref={(r['task'],int(r['example'])):r for r in csv.DictReader(f)}
    assert len(cases)==len(CASES)
    src=bytearray()
    for i,((text,ids,target,ranks),key) in enumerate(zip(cases,CASES,strict=True)):
        r=ref[key]
        assert int(r['context_length'])==len(ids) and len(target)==7
        assert next((k for k,t in enumerate(target) if t in (2,11)),7)==int(r['end_position'])
        assert list(ranks)==[int(r['rank_'+str(j)]) for j in range(1,7)]
        msg=text.encode()
        src.extend((' '.join(map(str,[i,len(ids),*ids,*target,len(msg)]))+'\n').encode())
        src.extend(msg+b'\n')
    got={}
    for loops in (4,1):
        p=subprocess.run([str(binary),str(gguf),str(loops)],input=src,capture_output=True,
                         env={**os.environ,'OMP_NUM_THREADS':'1'})
        if p.returncode!=0:
            print(p.stderr.decode(errors='replace')[-2200:],file=sys.stderr)
            raise ValueError('native comparison did not run')
        for j,line in enumerate(p.stdout.decode().splitlines()):
            a,k,e,*scores=map(int,line.split(','))
            assert a==j and k==loops and len(scores)==7
            assert 1<=min(scores)<=max(scores)<=131072
            got[j,loops]=[e,scores]
        print(loops,'loops completed',file=sys.stderr,flush=True)
    result=io.StringIO()
    put=csv.writer(result,lineterminator='\n').writerow
    put(HEAD)
    for i,key in enumerate(CASES):
        eq,r=got[i,4]
        other,draft=got[i,1]
        assert eq==other
        changes=[j for j,n in enumerate(r) if n!=1]
        put([*key,eq,len(changes),min(changes,default=-1),
             *metrics(ref[key],draft[1:]),*draft[1:]])
    return result.getvalue()


def metrics(row,ranks):
    first=[int(row['rank_'+str(j)]) for j in range(1,7)]
    end=int(row['end_position'])
    raw=sum(a!=b for a,b in zip(first,ranks,strict=True))
    pooled=[int(min(3,a)!=min(3,b)) for a,b in zip(first,ranks,strict=True)]
    return raw,sum(pooled),sum(pooled[:end])


def summary(folder):
    with (folder/'dory_ranks.csv').open() as f:
        ref={(r['task'],int(r['example'])):r for r in csv.DictReader(f)}
    with (folder/'native.csv').open() as f:
        tab=csv.DictReader(f)
        assert tab.fieldnames==HEAD
        values=[list(map(int,list(row.values())[2:]))+[row['task'],int(row['example'])] for row in tab]
    assert len(values)==8
    for key,record in zip(CASES,values,strict=True):
        eq,n,i,a,b,c,*tail=record
        z=tail[:6]
        assert eq in (0,1) and 0<=n<=7 and (i==-1 if n==0 else 0<=i<=7-n)
        assert tuple(tail[-2:])==key and metrics(ref[key],z)==(a,b,c)
        assert min(z)>0 and max(z)<=131072
    sums=[sum(v[j] for v in values) for j in (0,1,3,4,5)]
    return 'Native tokenizer agreements, target changes, rank changes, pooled and active changes: '+str(sums)


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=4:
        raise SystemExit('python -B scripts/native_check.py HF_WEIGHTS GGUF NATIVE_BINARY')
    folder,model,exe=map(lambda x:Path(x).resolve(),sys.argv[1:])
    cases=generate(folder)
    gc.collect()
    measured=native(exe,model,cases)
    if measured!=(OUT/'native.csv').read_text():
        print(measured)
        raise ValueError('Native results differ from this CPU build.')
    print(summary(OUT))
