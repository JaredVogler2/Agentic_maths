"""Redraw sharp sensitivity curves and an ordinary budget comparison."""
import argparse
from pathlib import Path
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from inputs import data, observations
from spectrum import links, costs, value, spectrum

args = argparse.ArgumentParser(description=__doc__)
args.add_argument("output", type=Path)
target = args.parse_args().output
navy, teal, ochre, grid = "#153450", "#08796f", "#a25a0b", "#dce5ed"
mpl.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5, "pdf.fonttype": 42,
                     "text.color": navy, "axes.labelcolor": navy,
                     "xtick.color": navy, "ytick.color": navy, "axes.titleweight": "bold"})
fig, (left, right) = plt.subplots(1, 2, figsize=(7.25, 2.88))
fig.subplots_adjust(left=.068, bottom=.204, right=.975, top=.843, wspace=.27)
for ax in (left, right):
    ax.set_axisbelow(True)
    ax.grid(axis="y", color=grid, lw=.65)
    for loc in ("top", "left", "right"):
        ax.spines[loc].set_visible(False)
    ax.spines["bottom"].set_color(grid)
    ax.tick_params(length=0, pad=3)
panels = data()
left.set_title("A   Largest reference lead", loc="left", fontsize=10.2, pad=10)
for (name, z), label, color, style in zip(panels.items(), ["GPT-4.1", "o4-mini", "Opus"], [navy, teal, ochre], ["-", "--", "-"]):
    a, b = observations(z)
    c = costs(links(a, b), len(b))
    x = sorted({0, 1} | {1/u for u in spectrum(c)})
    y = [100*float(value(len(a), c, t))/(4*sum(g[0] for g in z)) for t in x]
    left.plot(x, y, color=color, lw=1.9, marker="o", ms=3, label=label, ls=style)
left.set(xlim=(-.02, 1.03), ylim=(-.6, 36.5), xlabel="Allowed task variation (η)",
         xticks=[0,.25,.5,.75,1], xticklabels=["0",".25",".50",".75","1"],
         yticks=[0,10,20,30], yticklabels=["0%", "10%", "20%", "30%"])
left.legend(frameon=False, loc="upper left", fontsize=7.8, ncols=2, columnspacing=.8, handlelength=1.7)
right.set_title("B   Successful banking runs", loc="left", fontsize=10.2, pad=10)
for arm, label, color, style in zip(observations(panels["Opus"]),["Opus 4.7", "Opus 5"], [navy, teal], ["-", "--"]):
    x = list(range(75))
    y = [sum(r[2] <= t for _, r in arm) for t in x]
    right.step(x, y, where="post", color=color, lw=1.85, ls=style, label=label)
right.axvline(23, color=ochre, ls=(0, (3, 2)), lw=1.1)
right.plot([23,23],[44,101], "o", color=ochre, ms=4)
right.annotate("57 runs", (23, 72), xytext=(32, 38), fontsize=8.3, color=ochre,
               arrowprops=dict(arrowstyle="-", color=ochre, lw=.95))
right.set(xlim=(0,72), ylim=(-3,204), xlabel="Assistant tool-call cap", xticks=[0,15,30,45,60], yticks=[0,50,100,150,200])
right.legend(frameon=False, loc="upper left", fontsize=8.1)
fig.savefig(target, metadata={"CreationDate": None, "ModDate": None})
