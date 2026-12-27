"""Adversarial smoke tests on one record. Args: checker, planar_code, witness."""
from pathlib import Path
import sys
import subprocess
import resource
from tempfile import TemporaryDirectory

if not __debug__:
    raise RuntimeError("Assertions required")
resource.setrlimit(resource.RLIMIT_CORE, (0,0))
with open(sys.argv[2],"rb") as f:
    head=f.read(16)
    n=head[-1]
    first=head+f.read(4*n)
with open(sys.argv[3],"rb") as f:
    labels=f.read(n)
assert len(labels)==n
with TemporaryDirectory() as tmp:
    graph=Path(tmp)/"graph"
    proof=Path(tmp)/"proof"
    def accepts(g,p):
        graph.write_bytes(g)
        proof.write_bytes(p)
        return subprocess.run([sys.argv[1],str(n),"1",graph,proof],
                              stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0
    assert accepts(first,labels)
    assert not accepts(first,labels[:-1])
    assert not accepts(first,labels+b'x')
    assert not accepts(first[:-1],labels)
    # Exchange two assignments while preserving the size of every group.
    j=1
    assert labels[0]!=labels[j] and labels.count(labels[1])==2
    partner=labels.index(labels[1],2)
    assert partner+1 not in first[16:19]
    other=bytearray(labels)
    other[0],other[j]=other[j],other[0]
    assert not accepts(first,other)
    print(f"Order {n}. Valid record accepted. Truncated graph, short proof, extra byte and invalid exchange 0/{j} rejected.")
