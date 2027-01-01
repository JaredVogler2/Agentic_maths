"""Plot the two equal-area service curves on FD002."""
import argparse
from collections import Counter
import json
from pathlib import Path
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from service_area import matrices, curve, TRADES, ROOT

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("output", type=Path)
out = p.parse_args().output
profile = json.loads((ROOT/"evidence/distributions.json").read_text(encoding="ascii"))["FD002"]
trades = json.loads(TRADES.read_text(encoding="ascii"))["FD002"]["good_trades"]
offset, pair = matrices(Counter(dict(profile["truth_counts"])), trades)
navy, ochre, teal, grid = "#153450", "#a25a0b", "#08796f", "#dae3e9"
mpl.rcParams.update({"font.family":"DejaVu Sans", "font.size":8.6, "pdf.fonttype":42,
                     "text.color":navy, "axes.labelcolor":navy,
                     "xtick.color":navy, "ytick.color":navy})
fig, ax = plt.subplots(figsize=(7.1,2.55))
fig.subplots_adjust(left=.053, right=.976, bottom=.20, top=.825)
x = list(range(126))
for table, color, name, h in zip(pair, [ochre,teal], ["First assignment","Second assignment"], [15,68]):
    y = curve(table, offset)[:126]
    assert sum(y) == 1219
    ax.fill_between(x, 0, y, step="post", lw=0, color=color, alpha=.16)
    ax.step(x, y, where="post", lw=1.7, color=color)
    ax.plot(h, y[h], marker="o", color=color, ms=5)
    label_x = 34 if h==15 else 77
    label_y = y[h]-3 if h==15 else y[h]+14
    ax.text(label_x,label_y,name,weight="bold",color=color,fontsize=9.3)
    ax.text(label_x,label_y-5, f"{y[h]} misses at {h} cycles", color=color)
    ax.annotate("",xy=(h+.5,y[h]+1),xytext=(label_x-1,label_y-1),
                arrowprops={"arrowstyle":"-", "lw":.85, "color":color})
ax.set_title("Urgent engines missed in FD002",weight="bold",loc="left",fontsize=10.5,pad=10)
ax.text(1,1.085,"Both shaded areas equal 1,219 engine-cycles",transform=ax.transAxes,ha="right",fontsize=8.6)
ax.set(xlim=(0,125),ylim=(0,52),xlabel="Urgency threshold in remaining cycles",
       xticks=[0,15,30,45,60,75,90,105,120],yticks=range(0,51,10))
ax.tick_params(length=0,pad=4)
ax.set_axisbelow(True)
ax.grid(axis="y",color=grid,lw=.6)
for side in ["left","top","right"]:
    ax.spines[side].set_visible(False)
ax.spines["bottom"].set_color(grid)
fig.savefig(out, metadata={"CreationDate": None, "ModDate": None})
