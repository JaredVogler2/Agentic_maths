"""Read the pinned RWKV-Agent-Lab measurements, retaining no prompt or text."""
from decimal import Decimal
from pathlib import Path
from hashlib import sha256
from collections import Counter
from urllib.request import Request,urlopen
import json,io,csv,sys
HERE=Path(__file__).resolve().parent
REV='76411237b0b98c0d14de69ae0cd186d2d0353477'
ROOT='https://huggingface.co/datasets/RWKV-Agent-Lab/rwkv7-g1n-mtp-speed-eval/resolve/'+REV+'/'
ARMS=('off','alic-li','ours','adaptive')
FILES=[f'results/speed160/{arm}/results_{j}.jsonl' for arm in ARMS for j in range(2)]
FILES+=['results/speed160_report.txt']


def read(name,base):
    if base:return (Path(base)/name).read_bytes()
    with urlopen(Request(ROOT+name,headers={'User-Agent':'scientific verification'}),timeout=60) as f:
        assert f.status==200
        data=f.read(4_000_001)
        assert len(data)<4_000_001
        return data


def collect(base=None):
    refs=[]
    raw={k:{} for k in ARMS}
    shard={}
    for name in FILES:
        b=read(name,base)
        refs.append(dict(path=name,sha256=sha256(b).hexdigest(),bytes=len(b)))
        if name.endswith('.txt'):
            report=b.decode()
            continue
        a=name.split('/')[2]
        j=int(name.split('_')[-1].split('.')[0])
        lines=b.decode().splitlines()
        assert len(lines)==80
        for ln in lines:
            r=json.loads(ln,parse_float=Decimal)
            i=r['id']
            assert i not in raw[a] and r['arm']==a
            assert r['tokens']>0 and r['passes']>0 and r['seconds']>0 and r['wall']>0
            assert shard.setdefault(i,j)==j
            raw[a][i]=r
    idx=list(raw['off'])
    assert len(idx)==160 and all(set(raw[a])==set(idx) for a in ARMS)
    assert Counter(r['set'] for r in raw['off'].values())=={'agent':120,'zh':40}
    buff=io.StringIO()
    put=csv.writer(buff,lineterminator='\n').writerow
    put('prompt shard group arm text_class tokens passes decode_ns wall_ms loop'.split())
    def units(u,m):
        x=Decimal(u)*m
        assert x==int(x)
        return int(x)
    for n,i in enumerate(idx,1):
        codes={}
        assert len({(raw[a][i]['set'],raw[a][i]['source']) for a in ARMS})==1
        for a in ARMS:
            r=raw[a][i]
            code=codes.setdefault(r['text'],len(codes))
            put([n,shard[i],r['set'],a,code,r['tokens'],r['passes'],
                 units(r['seconds'],10**9),units(r['wall'],1000),int('loop_cut' in r)])
    return {'sources.json':json.dumps(refs,sort_keys=True,indent=2)+'\n',
            'panel.csv':buff.getvalue()},report


def verify(folder=None):
    files,report=collect(folder)
    for name,data in files.items():
        if (HERE/name).read_text()!=data:raise ValueError(name)
    from check import check_sources
    check_sources(report)
    print('PASS all eight RWKV result files, identity classes and the published point estimates.')


if __name__=='__main__':
    if not __debug__:raise SystemExit('Run with assertions.')
    verify(*sys.argv[1:])
