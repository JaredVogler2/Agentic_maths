"""Stream the two public .lcp.zst files. Keep only within-window geometry and two flags."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen
import gzip, struct, tempfile, sys

HERE=Path(__file__).resolve().parent
FILES={
    'freeinference': (327548,656240179,'39f75bbba1ce912546517802719ef7742d0db7fa53dcbc66681bba090aa5d1f7'),
    'chutes': (515817,603642254,'da57f89c74db817c121d24d3d6e4bc415eb7dd54aa72548c6971a991bd99970b')}
BASE='https://huggingface.co/datasets/harvardMadsys/2026_prefixcache/resolve/ba89a343a048073dda72617bb6087910da6214d0/'


def blocks(file, name):
    import zstandard as zstd
    rows, count, digest=FILES[name]
    with file.open('rb') as source:
        h=sha256()
        while b:=source.read(1<<20):
            h.update(b)
        assert h.hexdigest()==digest, name
    total=0
    with file.open('rb') as source,zstd.ZstdDecompressor().stream_reader(source) as f:
        header=f.read(8192)
        fields=struct.unpack_from('<QQ11q',header)
        assert (fields[0]==struct.unpack_from('<Q',header,8184)[0]==0x6c63700000000001)
        assert fields[1:5]==(1,1,rows,count) and fields[11]==16
        maxlen=fields[8]
        last=-1
        for index in range(rows):
            start,end,session,n=struct.unpack_from('<qq24xI4xI',f.read(68))
            assert start<=end and end>=last and 0<n<=maxlen
            last=end
            data=f.read(16*n)
            assert len(data)==16*n
            total+=n
            yield (start,end,session,n,data)
        assert not f.read(1) and count==total


def shared(a,b):
    # PrefixSim dense block identifiers include the entire ancestry.
    # Binary search the last shared entry and use no next-access information.
    n=min(a[3],b[3])
    x,y=a[4],b[4]
    if x[:8]!=y[:8]:
        return 0
    low,high=0,n
    while high-low>1:
        i=(low+high)//2
        k=i*16
        if x[k:k+8]==y[k:k+8]:
            low=i
        else:
            high=i
    return low+1


def geometry(batch):
    n=len(batch)
    overlap=int(max(r[0] for r in batch)<min(r[1] for r in batch))
    distinct=int(len({r[2] for r in batch})==n and all(r[2]>0 for r in batch))
    values=[n,overlap,distinct]+[r[3] for r in batch]
    for i,b in enumerate(batch):
        for a in batch[:i]:
            d=shared(a,b)
            values.append(d)
    return (' '.join(map(str,values))+'\n').encode('ascii')


def rows(file,name):
    # Primary: every non-overlapping group of 8 in supplied completion order.
    # Secondary: the first 12 in each run of 192, including a usable final group.
    group=[]
    sample=[]
    for i,r in enumerate(blocks(file,name)):
        group.append(r)
        if i%192<12:
            sample.append(r)
        if i%8==7:
            yield geometry(group)
            group=[]
        if i%192==11:
            yield geometry(sample)
            sample=[]


def main():
    parser=ArgumentParser(description=__doc__)
    loc=parser.add_mutually_exclusive_group(required=True)
    loc.add_argument('--fetch',action='store_true')
    loc.add_argument('--source-dir',type=Path)
    args=parser.parse_args()
    for name in FILES:
        fname=name+'.lcp.zst'
        with tempfile.TemporaryDirectory() as temp:
            if args.fetch:
                file=Path(temp)/fname
                with urlopen(BASE+fname,timeout=180) as f,file.open('wb') as out:
                    while block:=f.read(1<<20):
                        out.write(block)
                        assert out.tell()<400_000_000
            else:
                file=args.source_dir/fname
            with gzip.open(HERE/'evidence'/(name+'.txt.gz'),'rb') as reference:
                for i,line in enumerate(rows(file,name)):
                    assert line==reference.readline(), (name,i)
                assert not reference.read(1)
                print('PASS',name,'geometry for',i+1,'windows')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    main()
