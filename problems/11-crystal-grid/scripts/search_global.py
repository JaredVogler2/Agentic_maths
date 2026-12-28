"""Optional search for the comparison in GLOBAL.md."""
import sys
import numpy as np
from search_tubes import solve

if __name__ == "__main__":
    nodes = np.loadtxt(sys.argv[1])
    assert nodes.shape == (651, 3) and np.all((nodes >= 0) & (nodes <= np.pi+1e-10))
    solve(7, 24, nodes, anchor_slack=.007, wave_slack=.001,
          path=sys.argv[2], corner=True, cluster=True)
