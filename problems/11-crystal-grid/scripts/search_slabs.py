"""Optional 705-node search for the weights in SLABS.md."""
import sys
import numpy as np
from search_tubes import solve

if __name__ == "__main__":
    nodes = np.loadtxt(sys.argv[1], dtype=int)
    assert nodes.shape == (705, 3)
    assert np.all((nodes >= 0) & (nodes <= 1536))
    assert np.all((nodes % 384 == 0).any(axis=1))
    solve(6, 128, nodes / 1536 * np.pi, anchor_slack=.02, wave_slack=.003,
          path=sys.argv[2], corner=True)
