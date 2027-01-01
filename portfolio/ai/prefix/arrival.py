"""Alternate clock. Group globally by start with original row as a stable tie breaker."""
from argparse import ArgumentParser
from gzip import open as gzopen
from pathlib import Path
from trace_extract import FILES, HERE, blocks, geometry


def batches(file,name):
    starts=[v[0] for v in blocks(file,name)]
    order=sorted(range(len(starts)),key=starts.__getitem__)
    rank=[-1]*len(order)
    for i,j in enumerate(order):
        rank[j]=i
    # Generate the two sets of windows in the same *rank* order as trace_extract.
    # Delay an early-completing record until all earlier start ranks have appeared.
    pending={}
    pos=kept=0
    group=[]
    sample=[]
    for j,r in enumerate(blocks(file,name)):
        pending[rank[j]]=r
        kept+=16*r[3]
        if kept>4_000_000_000:
            raise MemoryError('Too many out-of-order blocks')
        while pos in pending:
            v=pending.pop(pos)
            kept-=16*v[3]
            group.append(v)
            if pos%192<12:
                sample.append(v)
            if pos%8==7:
                yield geometry(group)
                group=[]
            if pos%192==11:
                yield geometry(sample)
                sample=[]
            pos+=1
    assert not pending and pos==len(starts) and kept==0


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--source-dir',required=True,type=Path)
    args=parser.parse_args()
    for name in FILES:
        paths=HERE/'evidence'/('start_'+name+'.txt.gz')
        with gzopen(paths,'rb') as f:
            for j,row in enumerate(batches(args.source_dir/(name+'.lcp.zst'),name)):
                assert row==f.readline(), (name,j)
            assert not f.read(1)
        print('PASS arrival-time regrouping:',name,j+1)
