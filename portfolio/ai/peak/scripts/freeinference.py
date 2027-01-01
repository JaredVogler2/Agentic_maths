"""Optional FreeInference validation from the pinned public CC BY 4.0 trace.

The offline replay already has the length pairs. If called with no file
argument, only the four necessary columns and Parquet metadata are read.
Use Python 3.12 and pyarrow 23.0.1. See SOURCES.md for attribution.
"""
import hashlib
import io
import sys
from collections import defaultdict
from pathlib import Path
from statistics import median
from urllib.request import Request, urlopen

REV = "f65ece8f88f53e3d4e86766b565b8bc3f79344b1"
URL = ("https://huggingface.co/datasets/harvardMadsys/freeinference_agentic_trace/resolve/"
       + REV + "/release/2026-08-30_2026-09-05/processed/requests.parquet")
SIZE = 1817646481
SHA = "e8f4f987f00442348ac09b1d6dc8865cf3dde299944423d54402f620244d3a6a"
COLS = ["model", "prompt_tokens", "completion_tokens", "start_ms"]
MODELS = ("deepseek-v4-flash", "diffusiongemma", "glm-5.2", "glm-5.3",
          "glm-5.3-flash", "kimi-k2.7-code", "minimax-m3", "qwen3.6-35b")
EXTRACTS = Path(__file__).resolve().parents[1] / "evidence" / "freeinference"


class Remote(io.RawIOBase):
    """Parquet seekable read adapter. No raw trace file is stored."""
    pos = 0

    def readable(self):
        return True

    def seekable(self):
        return True

    def seek(self, offset, whence=0):
        self.pos = (0,self.pos,SIZE)[whence] + offset
        return self.pos

    def tell(self):
        return self.pos

    def read(self,n=-1):
        end = SIZE if n < 0 else min(self.pos+n,SIZE)
        if end <= self.pos:
            return b""
        if end-self.pos > 20_000_000:
            raise ValueError("Unexpectedly large column")
        r = f"{self.pos}-{end-1}"
        with urlopen(Request(URL, headers={"Range": "bytes="+r}), timeout=90) as f:
            if f.status != 206 or f.getheader("Content-Range") != f"bytes {r}/{SIZE}":
                raise ValueError("Range reads unsupported. Supply the local Parquet file.")
            b = f.read(end-self.pos)
        if len(b) != end-self.pos:
            raise ValueError("Range truncated")
        self.pos = end
        return b


def extract(table):
    data = defaultdict(list)
    for i,(label,p,g,t) in enumerate(zip(*(table[c].to_pylist() for c in COLS))):
        if label not in MODELS or p < 1 or g < 0 or t < 1:
            raise ValueError("Unexpected trace row")
        if g:
            data[label].append((t,i,p,g))
    gaps = []
    for label in MODELS:
        ordered = sorted(data[label])
        gaps.extend(ordered[k+31][0]-ordered[k][0] for k in range(0,len(ordered)-31,32))
        yield label, "prompt,generated\n" + "".join(f"{p},{g}\n" for _,_,p,g in ordered)
    # Keep only aggregate spans. No individual timestamp enters the package.
    stats = (len(gaps), min(gaps), median(gaps), sorted(gaps)[(95*len(gaps)-1)//100],
             sum(span <= 10000 for span in gaps))
    if stats != (5946, 16782, 167624.5, 1439135, 0):
        raise ValueError("Cohort time spans differ")
    print("Groups, minimum/median/p95 span in ms, groups within ten seconds", *stats)


def check(filename=None):
    import pyarrow.parquet as pq
    if filename:
        with open(filename, "rb") as f:
            if hashlib.file_digest(f,"sha256").hexdigest() != SHA:
                raise ValueError("Source digest mismatch")
        src = filename
    else:
        src = Remote()
    table = pq.ParquetFile(src).read(columns=COLS,use_threads=False)
    if len(table) != 190544:
        raise ValueError("Source row count mismatch")
    for name,pairs in extract(table):
        if pairs != (EXTRACTS/(name+".csv")).read_text(encoding="utf-8"):
            raise ValueError("Length extract differs for " + name)
    print("All eight model-specific length extracts match.")


if __name__ == "__main__":
    check(sys.argv[1] if len(sys.argv)>1 else None)
