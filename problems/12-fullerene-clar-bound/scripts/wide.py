"""Adapt the pinned search and independent verifier to 128 or 130 vertices."""
from pathlib import Path
import sys

src, out = map(Path, sys.argv[1:3])
order = int(sys.argv[3])

def edit(filename, edits):
    source = (src / filename).read_text()
    for old, new in edits:
        if source.count(old) != 1:
            raise ValueError(f"Expected one occurrence of {old!r} in {filename}")
        source = source.replace(old, new)
    (out / filename).write_text(source)

if order == 128:
    limit = ("n<128", "n<=128")
    full = ("Mask all=bit(n)-1;", "Mask all=n==128 ? ~Mask(0) : bit(n)-1;")
    edit("clar_sweep.cpp", [limit, full])
    edit("emit.cpp", [limit, full])
    edit("check_cover.cpp", [limit])
elif order == 130:
    limit = ("n<128", "n<=130")
    impl = (src / "clar_sweep.cpp").read_text()
    masks = impl[impl.index("using Mask ="):impl.index("struct Graph")]
    wide = Path(__file__).with_name("extra_bits.hpp").read_text()
    edit("clar_sweep.cpp",[limit, (masks,wide),
         ("next[128][3], nf[128]", "next[130][3], nf[130]"),
         ("adj[128], hex[64], incident[128][3], path[64]",
          "adj[130], hex[64], incident[130][3], path[65]"),
         ("seen[128]", "seen[130]"), ("buf[512]", "buf[520]")])
    edit("emit.cpp", [limit, ("labels[128]", "labels[130]")])
    edit("check_cover.cpp",[limit, ("nbr[128][4], part[128]", "nbr[130][4], part[130]"),
         ("sizes[128]={}, group[128]", "sizes[130]={}, group[130]")])
else:
    raise ValueError("Choose 128 or 130")
