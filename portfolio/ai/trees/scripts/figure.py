"""Optional illustration of the five-label example. Tested with matplotlib 3.10.8."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory


def draw():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    from matplotlib.colors import LinearSegmentedColormap
    from matplotlib.lines import Line2D
    import numpy as np

    plt.rcParams.update({"font.size":8.5,"font.family":"DejaVu Sans","pdf.fonttype":42,
                         "text.color":"#163249","axes.labelcolor":"#163249",
                         "xtick.color":"#365165","ytick.color":"#365165"})
    a = np.outer([2,1,1,1,1],[2,1])
    b = np.array([[0,6],[3,0],[3,0],[3,0],[3,0]])
    assert np.array_equal(a.sum(1),b.sum(1)) and np.array_equal(a.sum(0),b.sum(0))
    fig,axes = plt.subplots(1,3,figsize=(7.1,2.65),
                            gridspec_kw={"width_ratios":[1.1,1.1,1.85]})
    fig.subplots_adjust(left=.08,right=.98,top=.80,bottom=.185,wspace=.45)
    cmap = LinearSegmentedColormap.from_list("teal",["#f1f4f4","#3b8b8c","#123f60"])
    for ax,table,name in zip(axes,[a,b],["Independence","Adverse coupling"]):
        ax.imshow(table,cmap=cmap,vmin=0,vmax=6,aspect="auto")
        for row in range(5):
            for col in range(2):
                n = table[row,col]
                ax.text(col,row,str(n)+"/18" if n else "0",ha="center",va="center",
                        color="white" if n>=3 else "#12344b",fontweight="bold")
        ax.set_xticks([0,1],["Common","Rare"])
        ax.set_yticks(range(5),range(1,6))
        ax.tick_params(length=0)
        ax.set_title(name,fontsize=9.5,fontweight="bold",pad=11)
        for edge in ax.spines.values():
            edge.set_visible(False)
        ax.add_patch(Rectangle((-.48,-.46),.96,.92,lw=2.0,
                               edgecolor="#df7628",facecolor="none"))
    axes[0].set_ylabel("First label")
    ax = axes[2]
    for spine in ax.spines.values():
        spine.set_visible(False)
    pos = [2.7,2.1,1.0,.4]
    data = [1/3+24*a[0,0]/18, 1+4*a[:,0].sum()/18,
            1/3+24*b[0,0]/18, 1+4*b[:,0].sum()/18]
    colors = ["#b95420","#155779"]*2
    ax.barh(pos,data,height=.43,color=colors)
    ax.set_xlim(0,6.75)
    ax.set_ylim(0,3.85)
    ax.set_yticks([])
    ax.set_xticks([0,2,4,6])
    ax.tick_params(axis="x",length=0)
    ax.xaxis.grid(color="#e0e8eb",linewidth=.7)
    ax.set_axisbelow(True)
    ax.set_title("Mean matched tokens",fontsize=9.5,fontweight="bold",pad=11)
    for p,txt in [(3.2,"Independence"),(1.52,"Adverse coupling")]:
        ax.text(0,p,txt,fontsize=8.3,weight="bold")
    for y,v in zip(pos,data):
        ax.text(v+.10,y,f"{v:.2f}",va="center",fontsize=8)
    fig.legend([Line2D([0],[0],linewidth=4,color=c) for c in colors[:2]],
               ["One chain, 25 levels","Five chains, 5 levels"],
               loc="lower center",ncol=2,frameon=False,fontsize=8,handlelength=1.5,
               bbox_to_anchor=(.50,-.015))
    out = Path(__file__).resolve().parents[1]/"figures"/"coupling.pdf"
    out.parent.mkdir(exist_ok=True)
    fig.savefig(out,metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)


if __name__ == "__main__":
    with TemporaryDirectory() as cache:
        os.environ["MPLCONFIGDIR"] = cache
        draw()
