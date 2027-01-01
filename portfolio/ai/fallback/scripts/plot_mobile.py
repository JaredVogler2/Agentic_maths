"""Redraw matched-goal and mismatch-budget comparisons from the exact transcripts."""
import argparse
import csv
from fractions import Fraction as F
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1] / "evidence"
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("output", type=Path)
args = parser.parse_args()

with (ROOT / "mobile_plan.csv").open(encoding="ascii", newline="") as stream:
    primary = {(t["roles"], t["fill"], t["design"]): F(t["rate"])
               for t in csv.DictReader(stream) if t["benchmark"] == "AndroidWorld"}
info = [t.split() for t in (ROOT / "mobile_exploratory.txt").read_text().splitlines()
        if t.startswith(("DMG ", "MUG ")) and len(t.split()) == 16]
assert len(info) == 5
slopes = next(t.split()[6:] for t in (ROOT / "mobile_mismatch.txt").read_text().splitlines()
              if t.startswith("DMG "))
_, _, r, n, both, r_only, n_only, _ = map(F, info[0][-8:])
floor = r-(r+n)/4
used = [(1, both), (F(3, 4), r_only), (F(1, 4), n_only)]
full = [tuple(map(F, s.split("*"))) for s in slopes]

navy, teal, ochre, grid = "#153450", "#08796f", "#a25a0b", "#dce5ed"
mpl.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.6, "pdf.fonttype": 42,
                     "text.color": navy, "axes.labelcolor": navy,
                     "xtick.color": navy, "ytick.color": navy, "axes.titleweight": "bold"})
fig, (ax, bx) = plt.subplots(1, 2, figsize=(7.15, 3.12),
                             gridspec_kw={"width_ratios": [1.08, 1]})
fig.subplots_adjust(left=.12, right=.973, top=.74, bottom=.18, wspace=.305)
for a in (ax, bx):
    for loc in ("top", "left", "right"):
        a.spines[loc].set_visible(False)
    a.spines["bottom"].set_color(grid)
    a.set_axisbelow(True)
    a.tick_params(length=0, pad=4)
ax.set_title("A   Which pairings count?", fontsize=10, loc="left", pad=34)
ax.grid(axis="x", color=grid, linewidth=.6)
ax.axvline(25, color=ochre, ls=(0, (3, 2)), lw=1)
names = []
for i, row in enumerate(info):
    order, fill = row[:2]
    names.append("DMG" if i == 0 else f"MUG {fill}")
    u, v = map(F, row[8:10])
    for j, (group, pt, a, b, p, c) in enumerate((
        ("Same goal", "o", u, v, "matched", teal),
        ("Shared P", "s", primary[order, fill, "P_min"], primary[order, fill, "P_max"],
         "product", navy))):
        y = 4-i+(.115 if not j else -.115)
        ax.plot([100*float(a), 100*float(b)], [y, y], color=c, lw=1.8, solid_capstyle="round")
        ax.plot(100*float(primary[order, fill, p]), y, marker=pt, markersize=4.5,
                markeredgewidth=.55, markeredgecolor="white", color=c,
                label=group if i == 0 else None)
ax.legend(frameon=False, handlelength=1, loc="lower left", bbox_to_anchor=(-.05, 1.0),
          ncol=2, columnspacing=1.2, fontsize=8.1)
ax.set(yticks=[4, 3, 2, 1, 0], yticklabels=names, ylim=(-.51, 4.5), xticks=[15, 20, 25],
       xlim=(12.7, 27.7), xlabel="Recovery on eligible cases (%)")

bx.set_title("B   Best net total for DMG", fontsize=10, loc="left", pad=34)
bx.grid(axis="y", color=grid, linewidth=.6)
bx.axhline(0, color=ochre, ls=(0, (3, 2)), lw=1)
for name, sequence, c, ls in (("Reached", used, teal, "-"), ("Full", full, navy, (0, (4, 2)))):
    xx, yy = [0], [floor]
    for slope, width in sequence:
        if width:
            xx.append(xx[-1]+width)
            yy.append(yy[-1]+slope*width)
    cut = -floor/sequence[0][0]
    assert yy[-1] == 3 and cut <= xx[1]
    bx.plot([*map(float, xx), 28], [*map(float, yy), 3], lw=1.9, ls=ls, color=c, label=name)
    bx.plot([cut], [0], marker="o", markersize=4.5, color=ochre)
bx.legend(frameon=False, handlelength=1.6, loc="lower left", bbox_to_anchor=(-.05, 1.0),
          ncol=2, columnspacing=1.5, fontsize=8.1)
bx.set(xlim=(0,28), ylim=(-7.5,3.5), xticks=[0, 7, 14, 21, 28], yticks=[-7,-4,0,3],
       xlabel="Mismatched requests allowed per 348")
fig.savefig(args.output, metadata={"CreationDate": None, "ModDate": None})
