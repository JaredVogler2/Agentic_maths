"""Verify all reported common prefixes directly against the initial block IDs.

This uses no binary search and does not assume that IDs encode earlier blocks.
One metadata pass obtains arrival ranks, the other checks both clocks.
"""
from argparse import ArgumentParser
from pathlib import Path
from gzip import open as gzopen
import struct

from trace_extract import HERE,FILES


def read(file):
    import zstandard
    with file.open('rb') as raw,zstandard.open(raw,'rb') as src:
        header=src.read(8192)
        count=struct.unpack_from('<q',header,24)[0]
        for i in range(count):
            record=src.read(68)
            t,u=struct.unpack_from('<qq',record)
            label,_,n=struct.unpack_from('<III',record,40)
            b=src.read(16*n)
            assert len(b)==16*n
            yield t,u,label,n,b
        assert not src.read(1)


def verify(group,f):
    n=len(group)
    row=list(map(int,f.readline().split()))
    assert len(row)==3+n+n*(n-1)//2
    s=[e[0] for e in group]
    t=[e[1] for e in group]
    ids={e[2] for e in group}
    assert row[:3]==[n,int(max(s)<min(t)),int(len(ids)==n and 0 not in ids)]
    assert row[3:3+n]==[e[3] for e in group]
    k=3+n
    for j,b in enumerate(group):
        for a in group[:j]:
            d=8*row[k]
            x,y=a[4],b[4]
            assert 0<=d<=min(len(x),len(y))
            assert x[:d]==y[:d]
            if d<min(len(x),len(y)):
                assert x[d:d+8]!=y[d:d+8]
            k+=1


def check(folder,name):
    file=folder/(name+'.lcp.zst')
    starts=[e[0] for e in read(file)]
    expected,_,_=FILES[name]
    assert len(starts)==expected
    ranking=[0]*len(starts)
    for k,i in enumerate(sorted(range(len(starts)),key=lambda j:(starts[j],j))):
        ranking[i]=k
    clock=[{},{}]
    cursor=[0,0]
    pairs=0
    with gzopen(HERE/'evidence'/(name+'.txt.gz'),'rb') as comp, \
         gzopen(HERE/'evidence'/('start_'+name+'.txt.gz'),'rb') as start:
        for i,(t,u,label,n,v) in enumerate(read(file)):
            ids=memoryview(v).cast('Q')[::2].tobytes()
            item=t,u,label,n,ids
            for z,fileobj in enumerate((comp,start)):
                active=clock[z]
                j=i if not z else ranking[i]
                active[j]=item
                p=cursor[z]
                # A new eight-row group begins at p. Also need twelve at a 192 boundary.
                while p+7 in active and all(q in active for q in range(p,p+8)):
                    long=p%192==0 and p+12<=expected
                    if long and any(q not in active for q in range(p+8,p+12)):
                        break
                    batch=[active.pop(q) for q in range(p,p+8)]
                    verify(batch,fileobj)
                    pairs+=28
                    if long:
                        verify(batch+[active[q] for q in range(p+8,p+12)],fileobj)
                        pairs+=66
                    p+=8
                cursor[z]=p
        assert not comp.read(1) and not start.read(1)
        assert cursor==[expected//8*8]*2
    print('PASS',name,pairs,'direct prefix checks across both clocks',flush=True)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--source-dir',type=Path,required=True)
    args=parser.parse_args()
    for name in FILES:
        check(args.source_dir,name)
