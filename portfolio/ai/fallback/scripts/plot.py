"""Redraw the retail sensitivity figure from the public rational certificates."""
import argparse
from fractions import Fraction as F
import json
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt

from model import CERT

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("output", type=Path)
args = p.parse_args()
data = json.loads(CERT.read_text(encoding="ascii"))
navy, teal, ochre, grid = "#153450", "#08796f", "#a25a0b", "#dce5ed"
mpl.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.6, "pdf.fonttype": 42,
                     "text.color": navy, "axes.labelcolor": navy,
                     "xtick.color": navy, "ytick.color": navy, "axes.titleweight": "bold"})
fig, (ax, bx) = plt.subplots(1, 2, figsize=(7.15, 2.63),
                             gridspec_kw={"width_ratios": [1.02, 1]})
fig.subplots_adjust(left=.081, right=.976, top=.81, bottom=.221, wspace=.33)
for a in (ax, bx):
    for loc in ("top", "left", "right"):
        a.spines[loc].set_visible(False)
    a.spines["bottom"].set_color(grid)
    a.set_axisbelow(True)
    a.tick_params(length=0, pad=4)
ax.set_title("A   Allowed matching laws", fontsize=10, loc="left", pad=14)
ax.grid(axis="x", color=grid, linewidth=.6)
ax.axvline(50, color=ochre, ls=(0, (3, 2)), lw=1)
for y, r in enumerate("PBU"):
    lo, hi = [float(F(v["recovery"]))*100 for v in data["bounds"]["retail_O_"+r]]
    ax.plot([lo, hi], [y]*2, lw=3, color=teal, solid_capstyle="round")
    ax.text(lo-.85, y, f"{lo:.1f}", ha="right", va="center", fontsize=8)
    ax.text(hi+.85, y, f"{hi:.1f}", ha="left", va="center", fontsize=8)
ax.set(yticks=[0, 1, 2], yticklabels=["P", "B", "U"], ylim=(-.5, 2.5),
       xticks=[35, 40, 45, 50, 55, 60, 65], xlim=(32, 66), xlabel="Recovery among eligible cases (%)")
bx.set_title("B   Holding all pairs fixed", fontsize=10, loc="left", pad=14)
bx.grid(axis="y", color=grid, linewidth=.6)
bx.axhline(50, color=ochre, ls=(0, (3, 2)), lw=1)
for side, color in [(1, teal), (-1, navy)]:
    x, y = [], []
    for k, cert in data["distance"][str(side)].items():
        x.append(float(sum(F(cert["primal"].get(str(j), "0")) for j in range(64,128))/16))
        y.append(float(91+side*F(k))/185*100)
    bx.plot(x+[.75], y+[y[-1]], color=color, lw=1.9)
bx.plot([3/32], [50], marker="o", markersize=4.5, color=ochre)
bx.annotate("3/32", (3/32, 50), xytext=(.04, 51.65), color=ochre,
            arrowprops={"arrowstyle": "-", "color": ochre, "lw": .9})
bx.set(xlim=(0,.75), ylim=(46.1,52.28), xlabel="Total variation from product matching",
       yticks=[47,48,49,50,51,52], yticklabels=[f"{i}%" for i in range(47,53)],
       xticks=[0,.25,.5,.75], xticklabels=["0",".25",".50",".75"])
fig.savefig(args.output, metadata={"CreationDate": None, "ModDate": None})
