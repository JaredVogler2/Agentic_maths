"""Draw omission frontiers and measured performance from the replay report."""
import argparse
from pathlib import Path
from fractions import Fraction
import json
from math import sqrt
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("output", type=Path)
out = p.parse_args().output
ROOT = Path(__file__).resolve().parents[1]
summary = json.loads((ROOT / "evidence/report.json").read_text(encoding="ascii"))["panels"]
navy, teal, ochre, violet, grid = "#153450", "#08796f", "#a25a0b", "#7760a6", "#dae3e9"
mpl.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.1, "pdf.fonttype": 42,
                     "text.color": navy, "axes.labelcolor": navy,
                     "xtick.color": navy, "ytick.color": navy, "axes.titleweight": "bold"})
fig, (a,b) = plt.subplots(1, 2, figsize=(7.35, 2.95), gridspec_kw={"width_ratios": [1.03,1]})
fig.subplots_adjust(left=.060, right=.978, bottom=.191, top=.82, wspace=.49)
for panel in (a, b):
    for pos in ("top", "left", "right"):
        panel.spines[pos].set_visible(False)
    panel.spines["bottom"].set_color(grid)
    panel.set_axisbelow(True)
    panel.tick_params(length=0, pad=4)
a.set_title("A   Least RMSE in cycles", loc="left", pad=13, fontsize=10)
for (name,r), color, style in zip(summary.items(), [navy, ochre, teal, violet], ["-","-", "--", "-."]):
    v = [sqrt(Fraction(z)) for z in r["constructions"]["mse_by_misses"]]
    x = [100*i/(len(v)-1) for i in range(len(v))]
    a.plot(x, v, label=name, color=color, lw=1.8, ls=style)
a.set(xlim=(0,100), ylim=(-.2,10.8), yticks=[0,2,4,6,8,10],
      xlabel="Share of urgent engines missed (%)", xticks=[0,25,50,75,100])
a.grid(axis="y", lw=.58, color=grid)
a.legend(loc="upper left", fontsize=7.3, handlelength=2, labelspacing=.26, frameon=False)
b.set_title("B   Misses across four cohorts",loc="left", pad=13, fontsize=10)
models = ["cnn_lstm_dualattn","functional_mlp","lgbm","lstm","transformer"]
for pos, model in enumerate(models):
    r = [d["runs"][model]["h15_k2"] for d in summary.values()]
    values = [sum(g["observed"] for g in r),sum(g["quartiles"]["common"] for g in r),
              sum(g["unrestricted"]["common"] for g in r)]
    b.plot([min(values),max(values)], [pos]*2, color=grid,lw=2.6)
    for v, col, shape, label in zip(values,[navy,teal,ochre],["o","s","^"],
                                  ["Observed", "Quartiles", "Scores"]):
        b.plot(v, pos, marker=shape, color=col, ms=5.3, label=label if pos==0 else None)
b.grid(axis="x", lw=.5, color=grid)
b.set(xlim=(0,105), xticks=[0,25,50,75,100], ylim=(4.5,-1.27), yticks=range(5),
      yticklabels=["CNN-LSTM","MLP","LightGBM","LSTM","Transformer"], xlabel="Misses out of 102 urgent engines")
b.legend(loc="upper left", fontsize=7.3, frameon=False, ncols=3, handlelength=.8,
         columnspacing=.81, handletextpad=.32, borderaxespad=.04)
fig.savefig(out, metadata={"CreationDate": None, "ModDate": None})
