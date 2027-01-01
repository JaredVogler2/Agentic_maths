"""Transform two 2026 block traces for the shared-prefix stress test.

Source: Harvard Madsys, LLM Prefix-Cache Block Traces, CC BY 4.0.
Group by completion, suppress IDs and timestamps, and retain only
two flags, token counts and within-batch common-prefix lengths.
The archive is reproducible with zstandard and Python 3.12.
"""
from collections import Counter
from functools import cmp_to_key
import gzip
import hashlib
from itertools import pairwise
import json
from pathlib import Path
import struct
import sys

FILES={
 'freeinference': (327548,656240179,'39f75bbba1ce912546517802719ef7742d0db7fa53dcbc66681bba090aa5d1f7'),
 'chutes': (515817,603642254,'da57f89c74db817c121d24d3d6e4bc415eb7dd54aa72548c6971a991bd99970b')}
VERSION='ba89a343a048073dda72617bb6087910da6214d0'
BASE='https://huggingface.co/datasets/harvardMadsys/2026_prefixcache/resolve/'+VERSION+'/'
ROOT=Path(__file__).resolve().parents[1]/'evidence/sharing'
SIZE=32


def data(path,source,counts):
    import zstandard
    n,blocks,want=FILES[source]
    with path.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=want:raise ValueError('Trace digest')
    with path.open('rb') as raw,zstandard.ZstdDecompressor().stream_reader(raw) as f:
        header=f.read(8192)
        a=struct.unpack_from('<QQ11q',header)
        assert a[0]==struct.unpack_from('<Q',header,8184)[0]==0x6c63700000000001
        assert a[1:5]==(1,1,n,blocks) and a[11]==16
        total=0
        prev=None
        for _ in range(n):
            start,end,session,size,x,y=struct.unpack_from('<qq24xI4xIii',f.read(68))
            assert start<=end and (prev is None or end>=prev)
            prev=end
            assert 0<=size<=a[8]
            b=f.read(16*size)
            assert len(b)==16*size
            total+=size
            counts['rows']+=1
            if min(x,y)<0:
                counts['missing']+=1
            elif min(x,y)==0:
                counts['zero']+=1
            elif size<x//16:
                counts['short']+=1
            else:
                counts['kept']+=1
                counts['length_check']+=int(size==(x+15)//16)
                counts['over_context_kept']+=int(x+y+1>262144)
                yield start,end,session,x,y,b
        assert counts['rows']==n and not f.read(1) and total==blocks


def common(a,b):
    # Identifiers include ancestry. Restrict both strings to full pages.
    left=0
    right=min(a[3],b[3])//16
    if not right or a[5][:8]!=b[5][:8]:return 0
    left=1
    while left<right:
        p=(left+right+1)//2
        k=16*(p-1)
        if a[5][k:k+8]==b[5][k:k+8]:left=p
        else:right=p-1
    return left


def order(a,b):
    k=common(a,b)
    if k==min(a[3],b[3])//16:
        u=(a[3]//16,a[3],a[4])
        v=(b[3]//16,b[3],b[4])
    else:
        u,v=a[5][16*k:16*k+8],b[5][16*k:16*k+8]
        assert u!=v
    return int(u>v)-int(u<v)


def geometry(group,counts,all_blocks=False):
    assert len(group)==SIZE
    overlap=max(x[0] for x in group)<=min(x[1] for x in group)
    distinct=len(set(x[2] for x in group if x[2]))==SIZE
    sorted_rows=sorted(group,key=cmp_to_key(order))
    adj=[0]
    for a,b in pairwise(sorted_rows):
        n=common(a,b)
        if all_blocks:
            # Optional exact recheck using adjacent 64-bit array slices.
            import numpy as np
            k=min(a[3],b[3])//16
            x,y=(np.frombuffer(row[5],dtype='<u8',count=2*k)[::2] for row in (a,b))
            assert (x[:n]==y[:n]).all()
            assert n==k or int(x[n])!=int(y[n])
            counts['full_prefix_pairs']+=1
        adj.append(n)
    v=[int(overlap),int(distinct)]
    for r,n in zip(sorted_rows,adj,strict=True):
        v.extend((r[3],r[4],n))
        counts['over_context_groups']+=int(r[3]+r[4]+1>262144)
    return (' '.join(str(x) for x in v)+'\n').encode('ascii')


def extract(folder,name,all_blocks=False):
    c=Counter({k:0 for k in ['rows','missing','zero','short','kept','length_check',
                          'over_context_kept','over_context_groups']})
    batch=[]
    groups=[]
    for r in data(folder/(name+'.lcp.zst'),name,c):
        batch.append(r)
        if len(batch)==SIZE:
            groups.append(geometry(batch,c,all_blocks))
            batch.clear()
    if all_blocks:assert c.pop('full_prefix_pairs')==len(groups)*(SIZE-1)
    assert c['rows']==sum(c[k] for k in ('missing','zero','short','kept'))
    assert c['kept']==len(groups)*SIZE+len(batch)
    c['unused']=len(batch)
    c['groups']=len(groups)
    # Do not retain cohort chronology.
    raw=b''.join(sorted(groups))
    return raw,dict(counts=dict(c),geometry_sha256=hashlib.sha256(raw).hexdigest(),
                     source_url=BASE+name+'.lcp.zst',source_sha256=FILES[name][2])


if __name__=='__main__':
    if not __debug__ or len(sys.argv) not in (2,3) or (len(sys.argv)==3 and sys.argv[2]!='--verify-prefixes'):
        raise SystemExit('python -B scripts/shared_source.py TRACE_DIRECTORY [--verify-prefixes]')
    for name in FILES:
        raw,table=extract(Path(sys.argv[1]),name,len(sys.argv)==3)
        assert raw==gzip.decompress((ROOT/(name+'.txt.gz')).read_bytes())
        assert table==json.loads((ROOT/(name+'.json')).read_text())
        print('PASS upstream reconstruction',name,table['counts'])
