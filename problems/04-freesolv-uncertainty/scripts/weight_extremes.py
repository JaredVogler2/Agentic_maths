"""python scripts/weight_extremes.py v031.txt database.txt (Python 3.12).
Paired GAFF release sensitivity on the identical-SMILES intersection.
"""
from hashlib import sha256
from pathlib import Path
import sys


def load(path, expected_digest, width):
    raw = Path(path).read_bytes().replace(b"\r\n", b"\n")
    assert sha256(raw).hexdigest() == expected_digest
    rows = [[v.strip() for v in line.split(";")] for line in raw.decode().splitlines()
            if line and not line.startswith("#")]
    assert all(len(r) == width for r in rows)
    assert len(rows) == len({r[0] for r in rows})
    return {r[0]: r for r in rows}


old = load(sys.argv[1], "cdd7d3a71c8672eed1474e4362bbd0d264c59436def6feb37bee273c1354a197", 11)
new = load(sys.argv[2], "2d13f095713bc39b85f85dd7b4e5483fbb12fc694bf253bb1d92a4c4d484f260", 10)
assert len(old) == 643 and len(new) == 642 and new.keys() < old.keys()
assert all(old[k][2:5] == v[2:5] and old[k][7] == v[7] and old[k][-1] == v[-1]
           for k, v in new.items())
from fractions import Fraction as F
from itertools import groupby

note='Experimental uncertainty not presently available, so assigned a default value.'
exclude={'mobley_6195751','mobley_6688723'}
base,den=F(0),F(0)
changes=[]
for key,r in sorted(new.items()):
    if old[key][1]!=r[1]:
        continue
    ref=F(r[3])
    delta=abs(F(r[5])-ref)-abs(F(old[key][5])-ref)
    w=1/F(r[4])**2
    base+=w*delta
    den+=w
    if r[-1]==note and key not in exclude and F(r[4])!=F('0.60'):
        dw=F(25,9)-w
        changes.append((delta,dw,key,r[7]))
print('alternate weights',len(changes),'file gap',f'{float(base/den):.9f}')
assert base>0

def extreme(mods,direction):
    # At a candidate ratio v, each switch changes the residual by n - v*d.
    v=base/den
    for _ in range(len(mods)+2):
        take=[(n,d) for n,d in mods if direction*(n-d*v)>0]
        ans=(base+sum(n for n,d in take))/(den+sum(d for n,d in take))
        if ans==v: break
        assert direction*(ans-v)>0
        v=ans
    bound=direction*(base-v*den)+sum(max(0,direction*(n-v*d)) for n,d in mods)
    assert bound==0
    return v,len(take)

individual=[(dw*z,dw) for z,dw,k,src in changes]
grouped=[]
for src,group in groupby(sorted(changes,key=lambda x:x[3]),key=lambda x:x[3]):
    data=list(group)
    grouped.append((sum(dw*z for z,dw,k,s in data),sum(dw for z,dw,k,s in data)))
for label,mods in [('record',individual),('source',grouped)]:
    print(label,'switches',len(mods))
    for direction in [-1,1]:
        v,num=extreme(mods,direction)
        print('min' if direction<0 else 'max',f'{float(v):.9f}', 'switches used',num)
        if label=='source':
            exhaustive=[(base+sum(n for i,(n,d) in enumerate(mods) if mask>>i&1))/
                        (den+sum(d for i,(n,d) in enumerate(mods) if mask>>i&1))
                        for mask in range(1<<len(mods))]
            assert v==(min if direction<0 else max)(exhaustive)
v=base
for i,(n,d) in enumerate(sorted(individual),1):
    if n>=0: break
    prev=v
    v+=n
    if v<0:
        print('first negative numerator',i,'previous nonnegative',prev>=0)
        break
if v>=0: print('no reversal with any subset')

# Audit the three-switch witness in all subsets of size at most two.
from itertools import combinations
assert all(base+sum(n for n,d in subset)>0 for k in range(3)
           for subset in combinations(individual,k))
ranked=sorted((dw*z,key,dw) for z,dw,key,s in changes)
v=(base+sum(n for n,k,d in ranked[:3]))/(den+sum(d for n,k,d in ranked[:3]))
assert v<0
print('three-switch witness',*[k for n,k,d in ranked[:3]],f'{float(v):.9f}')
