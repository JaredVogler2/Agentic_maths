"""Optional pinned public model download. Requires 1.8 GB free disk space.

Only files named in qwen.FILES are read. Existing correct files are retained.
No file is overwritten on a digest mismatch. Store the weights outside Git.
"""
from pathlib import Path
from urllib.request import Request, urlopen
import hashlib
import sys
from qwen import FILES, REV


def verify(p, expected):
    with p.open("rb") as f:
        if hashlib.file_digest(f,"sha256").hexdigest()!=expected:
            raise ValueError("Verify local file: "+str(p))


def main():
    if len(sys.argv)!=2:
        raise SystemExit("Run python -B scripts/fetch_qwen.py DIRECTORY_OUTSIDE_GIT")
    folder = Path(sys.argv[1])
    folder.mkdir(exist_ok=True,parents=True)
    base = f"https://huggingface.co/Qwen/Qwen3.5-0.8B/resolve/{REV}/"
    for name,digest in FILES.items():
        path = folder/name
        if path.is_file():
            verify(path,digest)
            continue
        partial = path.with_name(name+".partial")
        size = {"config.json":2907,"tokenizer.json":12807982}.get(name,1746942600)
        offset = partial.stat().st_size if partial.is_file() else 0
        while offset<size:
            stop = min(offset+2**26,size)
            interval = f"{offset}-{stop-1}"
            request = Request(base+name,headers={"Range":"bytes="+interval})
            with urlopen(request,timeout=120) as f:
                if f.status==200 and offset==0:
                    stop = size
                elif f.status!=206 or f.getheader("Content-Range")!=f"bytes {interval}/{size}":
                    raise ValueError("Unexpected server range")
                with partial.open("ab") as out:
                    while offset<stop:
                        block = f.read(min(2**22,stop-offset))
                        if not block:
                            raise ValueError("Incomplete transfer")
                        out.write(block)
                        offset+=len(block)
                print(name,offset,size,flush=True)
        verify(partial,digest)
        partial.rename(path)
    print("Verified pinned config, tokenizer and safetensors.")


if __name__=="__main__":
    main()
