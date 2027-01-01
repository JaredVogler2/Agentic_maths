"""Optional chart redraw with matplotlib 3.10.8. Not required for the offline checks."""
from pathlib import Path
import csv
import os
from tempfile import TemporaryDirectory


def draw():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import PercentFormatter

    directory = Path(__file__).resolve().parents[1]
    with (directory / "evidence" / "trace_cases.csv").open(encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["B"] == "16"]
    with (directory / "evidence" / "current_cases.csv").open(encoding="utf-8") as f:
        rows.extend(dict(r,trace="free") for r in csv.DictReader(f))
    color = {"code": "#155270", "conv": "#b45429", "free":"#168065"}
    plt.rcParams.update({
        "pdf.fonttype": 42, "font.size": 8.7, "font.family": "DejaVu Sans",
        "text.color": "#142f40", "axes.labelcolor": "#21394a",
        "xtick.color": "#374f5a", "ytick.color": "#374f5a",
        "axes.spines.right": False, "axes.spines.top": False,
        "axes.spines.left": False, "axes.edgecolor": "#c1ced5"
    })
    fig, axes = plt.subplots(1, 2, figsize=(7.1, 3.25), sharey=True)
    for ax, rule, title, limit in zip(
        axes, ["+1", "2d"], ["One extra token", "Double the output limit"], [9,330]
    ):
        ax.grid(axis="y", color="#d7e0e4", linewidth=0.55)
        ax.set_axisbelow(True)
        for trace, name in (("code", "Code"), ("conv", "Conversation"), ("free", "FreeInference")):
            for gamma in ("1","4"):
                obs = [int(r["robust_pages"])-int(r["nominal_pages"]) for r in rows
                       if r["trace"] == trace and r["Gamma"] == gamma and r["cap_rule"] == rule]
                xx = list(range(limit+1))
                yy = [sum(y>x for y in obs)/len(obs) for x in xx]
                ax.step(xx, yy, where="post", linewidth=1.8, color=color[trace],
                        linestyle="-" if gamma=="1" else (0,(3,1.8)),
                        label=name + r", $\Gamma=" + gamma + "$")
        ax.set(xlim=(0,limit), ylim=(-0.025,1.035), yticks=[0,.25,.5,.75,1])
        ax.set_xticks(range(0,limit+1,1 if limit<10 else 55))
        ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
        ax.set_title(title,loc="left",fontsize=10,fontweight="bold",pad=8)
        ax.set_xlabel("Pages above nominal peak")
        ax.tick_params(axis="y",length=0)
    axes[0].set_ylabel("Cohorts over capacity")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", bbox_to_anchor=(.5,.0), ncol=3,
               frameon=False, fontsize=8.2, handlelength=2, columnspacing=1.2)
    fig.subplots_adjust(wspace=.12, left=.115, right=.975, top=.87, bottom=.34)
    output = directory / "figures" / "headroom.pdf"
    output.parent.mkdir(exist_ok=True)
    fig.savefig(output, metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)


if __name__ == "__main__":
    with TemporaryDirectory() as cache:
        os.environ["MPLCONFIGDIR"] = cache
        draw()
