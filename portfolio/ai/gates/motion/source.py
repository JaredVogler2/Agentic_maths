"""Optional source verification. Uses PyArrow 23.0.1. Read no conversations, instructions or images."""
from pathlib import Path
from hashlib import sha256
from urllib.request import Request,urlopen
import argparse,io,json,time
import pyarrow.parquet as pq

HERE=Path(__file__).resolve().parent
VERSION='0286d531c69037c3a23f25784cc010a58eb20375'
URL='https://huggingface.co/datasets/Agent-as-Policy/agent-as-policy-sim/resolve/'+VERSION+'/'
FIELDS=['model','task','suite','category','episode','level','init_index','attempt',
        'protocol','outcome','total_wall_s','official','tools','step_limit',
        'official_step_limit','real_end','timing','eval_rules','tokens']
FILES=[f'vla_arena/data/eval-{i:04d}.parquet' for i in range(18)]


def read(name,inputs=None):
    if inputs is not None:
        return (inputs/name).read_bytes()
    for k in range(4):
        try:
            with urlopen(Request(URL+name,headers={'User-Agent':'scientific reproducibility check'}),
                         timeout=120) as f:
                if f.status!=200:raise IOError(f.status)
                data=f.read(256_000_001)
                if data[:4]!=b'PAR1' or data[-4:]!=b'PAR1' or len(data)>256_000_000:
                    raise IOError('truncated or oversized file')
                return data
        except OSError:
            if k==3:raise
            time.sleep(1+k)


def reduce(name,inputs=None,second=False):
    b=read(name,inputs)
    pf=pq.ParquetFile(io.BytesIO(b))
    if second:
        rows=[r for batch in pf.iter_batches(batch_size=113,columns=FIELDS,use_threads=False)
                for r in batch.to_pylist()]
    else:
        rows=pf.read(columns=FIELDS,use_threads=False).to_pylist()
    assert len(rows)==pf.metadata.num_rows and all(set(r)==set(FIELDS) for r in rows)
    record=dict(name=name,sha256=sha256(b).hexdigest(),size=len(b),episodes=len(rows))
    return record,rows


def rebuild(inputs=None):
    from convert import export
    refs=json.loads((HERE/'sources.json').read_text())
    raw=[]
    for name,ref in zip(FILES,refs,strict=True):
        info,rows=reduce(name,inputs)
        if info!=ref:raise ValueError('Changed source '+name)
        raw+=rows
    for k,s in export(raw).items():
        if s!=(HERE/k).read_text():raise ValueError('Changed output '+k)
    print('PASS source checksums and reconstructed scalar panel.')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--inputs',type=Path,help='use a local copy preserving vla_arena/data/ paths')
    rebuild(p.parse_args().inputs)
