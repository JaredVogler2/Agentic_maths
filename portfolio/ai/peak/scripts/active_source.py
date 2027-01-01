"""Exploratory disjoint 32-way overlap cohorts, after SHARING_PLAN.md.

First pass: choose the groups by start time, before processing their page
identities. Second pass: reconstruct only the selected geometric records.
"""
import gzip,hashlib,json,sys
from collections import Counter
from pathlib import Path
from tempfile import TemporaryFile
if __package__:
    from .shared_source import BASE,ROOT,SIZE,FILES,data,geometry
else:
    from shared_source import BASE,ROOT,SIZE,FILES,data,geometry


def choose(lives):
    """Greedy simultaneous grouping, with strictly positive common duration.

    Ties use completion order. No claim of maximality or realism.
    Only the two times and supplied row position enter the choice.
    """
    selected={}
    waiting=[]
    n=0
    for start,end,index in sorted(lives,key=lambda r:(r[0],r[2])):
        if start>=end:continue
        waiting=[(u,j) for u,j in waiting if u>start]
        waiting.append((end,index))
        if len(waiting)==SIZE:
            for u,j in waiting:
                assert j not in selected
                selected[j]=n
            waiting.clear()
            n+=1
    return selected


def extract(folder,name):
    import zstandard as z
    path=folder/(name+'.lcp.zst')
    c=Counter()
    live=[(r[0],r[1],i) for i,r in enumerate(data(path,name,c))]
    chosen=choose(live)
    assert len(chosen)%SIZE==0
    counts=dict(eligible=len(live),nonempty=sum(int(x<y) for x,y,i in live),
                assigned=len(chosen),unused=len(live)-len(chosen),groups=len(chosen)//SIZE)
    del live
    groups=[]
    audit=Counter()
    pending={}
    check=Counter()
    with TemporaryFile() as trace:
        enc=z.ZstdCompressor(level=1)
        dec=z.ZstdDecompressor()
        for i,r in enumerate(data(path,name,check)):
            if i not in chosen:continue
            k=chosen.pop(i)
            # Compress only until this group's last row appears. IDs and
            # timestamps are not exported.
            e=enc.compress(r[5])
            entry=(r[:5],trace.tell(),len(e))
            trace.write(e)
            rows=pending.setdefault(k,[])
            rows.append(entry)
            if len(rows)==SIZE:
                end=trace.tell()
                current=[]
                for meta,start,size in rows:
                    trace.seek(start)
                    current.append(meta+(dec.decompress(trace.read(size)),))
                trace.seek(end)
                assert max(u[0] for u in current)<min(u[1] for u in current)
                info=geometry(current,audit,True)
                assert info[:2]==b'1 '
                groups.append(info)
                del pending[k]
    assert c==check and not chosen and not pending
    assert len(groups)==counts['groups'] and audit['full_prefix_pairs']==len(groups)*(SIZE-1)
    counts['over_context_groups']=audit['over_context_groups']
    raw=b''.join(sorted(groups))
    return raw,dict(counts=counts,geometry_sha256=hashlib.sha256(raw).hexdigest(),
                    source_url=BASE+path.name,source_sha256=FILES[name][2])


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit('Run python -B scripts/active_source.py TRACE_DIRECTORY')
    for tag in FILES:
        b,report=extract(Path(sys.argv[1]),tag)
        assert b==gzip.decompress((ROOT/'overlap'/(tag+'.txt.gz')).read_bytes())
        assert report==json.loads((ROOT/'overlap'/(tag+'.json')).read_text())
        print('PASS overlapping groups',tag,report['counts'])
