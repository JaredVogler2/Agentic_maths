"""Optional December voice comparison figure. Run from the study directory."""
from argparse import ArgumentParser
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

import voice

parser = ArgumentParser()
parser.add_argument("output", type=Path)
args = parser.parse_args()
data = voice.read()
dec = {k: (r, data["o_new"][k]) for k, r in data["g_new"].items()}
def omitted(h):
    return voice.total({k: tuple((*r[:2], *r[5][h][2:]) for r in pair) for k, pair in dec.items()})

strict = voice.total(voice.bins(dec, "I"))
loose = omitted(0)
raw = sum(a[0] - b[0] for a, b in dec.values())
navy, teal, ochre, grid = "#153450", "#08796f", "#a25a0b", "#dce5ed"
mpl.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.3, "pdf.fonttype": 42,
                     "text.color": navy, "axes.labelcolor": navy, "xtick.color": navy,
                     "ytick.color": navy, "axes.titleweight": "bold"})
fig, (left, right) = plt.subplots(1, 2, figsize=(7.25, 2.75))
fig.subplots_adjust(left=.182, bottom=.22, right=.972, top=.846, wspace=.38)
for ax in (left, right):
    ax.set_axisbelow(True)
    ax.grid(axis="y", color=grid, lw=.65)
    for loc in ("top", "left", "right"):
        ax.spines[loc].set_visible(False)
    ax.spines["bottom"].set_color(grid)
    ax.tick_params(length=0, pad=4)
left.set_title("A   Sharp lead ranges", loc="left", fontsize=10.2, pad=11)
rows = [("Interaction", strict),
        ("Generation", voice.total(voice.bins(dec, "G"))),
        ("Both", voice.total(voice.bins(dec, "IG"))),
        ("Skip tool misuse", omitted(4)),
        ("Skip nonresponse", loose)]
left.axvline(0, color=navy, lw=.8, ls=(0, (2, 2)))
for i, (label, (a, b)) in enumerate(rows):
    color = teal if a > 0 else ochre
    left.plot([a, b], [i, i], color=color, lw=2.15, marker="o", ms=4)
    for v, offset, align in ((a, -4, "right"), (b, 4, "left")):
        left.annotate(str(v).replace("-", "−"), xy=(v, i), xytext=(offset, 0),
                      textcoords="offset points", color=color, va="center", ha=align, fontsize=7.7,
                      bbox=dict(facecolor="white", edgecolor="none", pad=.75))
left.set(yticks=range(5), yticklabels=[row[0] for row in rows], xticks=[-200, 0, 200],
         ylim=(4.55, -.55), xlim=(-325, 403), xlabel="Credited successes, A minus B")
right.set_title("B   When is a reversal forced?", loc="left", fontsize=10.2, pad=11)
limit = strict[0] / (strict[0] - loose[0])
theta = [limit*i/1000 for i in range(1001)]
discount = [-raw / (strict[0]-raw+(loose[0]-strict[0])*t) for t in theta]
right.fill_between(theta, discount, 1, color="#D0EBE5", lw=0)
right.plot(theta, discount, color=teal, lw=1.8)
right.text(.038, .67, "A leads under\nevery linkage", color=teal, fontsize=8.3, weight="bold")
right.text(.309, .24, "No strict\nguarantee", color=navy, ha="center", fontsize=7.75)
right.annotate(f"{100*discount[0]:.2f}%", (0, discount[0]), (.012, .24), color=teal,
               arrowprops=dict(arrowstyle="-", color=teal, lw=.8))
right.annotate(f"{100*limit:.1f}%", (limit, 1), (.318, .85), color=teal, ha="center",
               arrowprops=dict(arrowstyle="-", color=teal, lw=.8))
right.set(xlim=(0, .36), ylim=(0, 1), xticks=[0, .1, .2, .3], yticks=[0, .25, .5, .75, 1],
          xlabel="Chance of ignoring nonresponse", ylabel="Discount without a pass")
right.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
right.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
fig.savefig(args.output, metadata={"CreationDate": None, "ModDate": None})
