"""Render the fair-point sensitivity graphic directly from the integer gradient."""

from radius import exact, support
from fractions import Fraction as F
from matplotlib import use, rcParams

use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

k = 33
n, i, j = support(k)
d, grad = exact(k)
norm = sum(abs(x) for x in grad)
main = abs(grad[i - 1]) + abs(grad[j - 1])
sides = sum(
    abs(grad[site - 1]) for site in range(i - k, j + k + 1) if site not in [i, j]
)
outer = norm - main - sides
parts = [float(F(q, norm)) for q in (main, sides, outer)]
print("Importance of pair, neighboring positions, remainder", parts)
assert 0.322 < parts[0] < 0.323 and 0.677 < parts[1] < 0.678 and parts[2] < 1e-6
ink, green, orange = "#17334C", "#00716B", "#B64B1E"
rcParams.update(
    {
        "pdf.fonttype": 42,
        "text.color": ink,
        "xtick.color": ink,
        "ytick.color": ink,
        "axes.edgecolor": "#c0cbd2",
        "axes.spines.right": False,
        "axes.spines.top": False,
        "axes.titleweight": "bold",
    }
)
fig, axes = plt.subplots(
    1, 2, figsize=(8.9, 2.3), width_ratios=(1.5, 1), layout="constrained"
)
a, b = axes
xx = list(range(-34, 35))
yy = [float(F(grad[i + t], norm)) for t in xx]
a.bar(xx, yy, color=[orange if abs(t) == 1 else green for t in xx], width=0.88)
a.set_xticks(
    [-34, -20, 0, 20, 34], labels=["1,024", "1,038", "1,058", "1,078", "1,092"]
)
a.set_title("Signed share of total absolute sensitivity", loc="left", fontsize=10)
a.yaxis.set_major_formatter(PercentFormatter(1, 0))
a.axhline(0, color=ink, lw=0.6)
a.set_ylim(-0.2, 0.2)
for t, txt in [(-1, "1,057"), (1, "1,059")]:
    a.annotate(
        txt,
        xy=(t, yy[t + 34]),
        xytext=(t * 11, yy[t + 34] * 0.84),
        ha="center",
        va="center",
        fontsize=9,
        arrowprops=dict(arrowstyle="-", color=orange, lw=1),
        color=orange,
    )
b.set_title("Distance to a tie", loc="left", fontsize=10)
numbers = [float(F(d * 10**316, q)) for q in [norm, norm - main, main]]
bars = b.barh([2, 1, 0], numbers, color=[ink, green, orange], height=0.6)
b.set_yticks([2, 1, 0], ["All", "Others", "Pair"])
b.bar_label(bars, labels=[f"{v:.3f}" for v in numbers], padding=4, fontsize=9)
b.set_xticks([0, 1, 2, 3])
b.set_xlim(0, 3.32)
b.set_xlabel(r"Maximum change in units of $10^{-316}$", fontsize=9, color=ink)
fig.savefig(
    "sensitivity.pdf",
    bbox_inches="tight",
    pad_inches=0.06,
    metadata={"CreationDate": None},
)
