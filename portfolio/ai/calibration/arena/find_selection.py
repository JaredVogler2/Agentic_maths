"""Optional MILP search for a hard assignment. Verification uses only integers."""
from itertools import combinations
from pathlib import Path
import json
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from ballots import data, limits, relaxed


def find(size):
    g,h,outcomes = data(size)
    edges = sorted(h)
    incid = np.zeros((g.m,len(edges)))
    for i,(u,v) in enumerate(edges):
        incid[u,i],incid[v,i] = 1,-1
    target = incid@np.array([h[e] for e in edges])
    for k in range(1,g.J+1):
        for S in combinations(range(g.J),k):
            bands = {e:limits(outcomes[e],S) for e in edges}
            if relaxed(g,h,bands):
                continue
            a,b,step = np.array([bands[e] for e in edges]).T
            r = milp(np.zeros(len(edges)), integrality=1, bounds=Bounds(0,(b-a)//step),
                     constraints=LinearConstraint(incid*step,target-incid@a,target-incid@a))
            if r.success:
                y = a+step*np.rint(r.x).astype(int)
                assert np.all(incid@y==target)
                return {'judges':[g.names[j] for j in S], 'half_points':y.tolist()}
            if r.status!=2:
                raise RuntimeError(r.message)
    raise RuntimeError('No exact hard assignment found')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,help='Optional directory for new files')
    args = parser.parse_args()
    for size in ('100k','140k'):
        witness = find(size)
        print(size,witness['judges'])
        if args.out:
            with (args.out/f'arena_{size}_selection.json').open('x') as fp:
                fp.write(json.dumps(witness,separators=(',',':'))+'\n')
