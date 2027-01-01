"""Optional plot from exact affine pieces. Python 3.12 and Matplotlib 3.10.8."""
from fractions import Fraction as F
from pathlib import Path
from polygons import partition,advance,piece_cost,WEIGHTS


def segments():
    current=[tuple(tuple(map(F,(v,u,v))) for v,u in ((0,-1),(5,-1),(5,6),(0,6)))]
    weights=[F(1)]
    for k in range(4):
        current=partition(current)
        if k>=2:
            def cost(z):
                return sum(p*piece_cost(v) for p,v in zip(weights,z[2:]))
            costs={v:cost(v) for poly in current for v in poly}
            edges=set()
            for row in current:
                for v,w in zip(row,row[1:]+row[:1]):
                    x,y=v[1]+1,w[1]+1
                    if x==y:
                        continue
                    slope=(costs[w]-costs[v])/(y-x)
                    edges.add((min(x,y),max(x,y),slope,costs[v]-slope*x))
            yield k,tuple(edges)
        if k<3:
            current=[tuple(map(advance,poly)) for poly in current]
            weights=[p*n/6 for p in weights for n in WEIGHTS]


def sample():
    grid=[F(i,200) for i in range(384,637)]
    lines={}
    for k,edges in segments():
        values=[min(m*t+b for x,y,m,b in edges if x<=t<=y) for t in grid]
        assert min(values)==(F(260,3) if k==2 else F(2386,27))
        lines[k]=list(map(float,values))
    return list(map(float,grid)),lines


def plot():
    import matplotlib as mpl
    mpl.use('Agg')
    import matplotlib.pyplot as plt
    navy,muted,teal,amber='#17384C','#466070','#006961','#AD4A18'
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'text.color':navy,
                         'axes.labelcolor':navy,'xtick.color':muted,'ytick.color':muted,
                         'pdf.fonttype':42})
    x,y=sample()
    fig=plt.figure(figsize=(7.35,3.52))
    ax=fig.add_axes([.095,.19,.66,.68])
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_xlim(2.07,3.10)
    ax.set_ylim(86.25,91.15)
    ax.set_yticks([87,88,89,90,91])
    ax.set_xticks([2.1,2.3,2.5,2.7,2.9,3.1])
    ax.tick_params(axis='both',length=0,pad=5)
    ax.set_xlabel('Fixed projection target  U',labelpad=7)
    ax.grid(axis='y',color='#E3E9EA',lw=.7)
    ax.set_axisbelow(True)
    ax.axvline(2.5,color='#CFDDDF',lw=.8)
    val=86.86725
    ax.axhline(val,color=navy,lw=1.1,ls=(0,(3,3)))
    for d,c in ((2,amber),(3,teal)):
        ax.plot(x,y[d],color=c,linewidth=2.1)
        ax.scatter([2.5],[min(y[d])],s=45,color=c,edgecolor='white',linewidth=1,zorder=5)
    ax.annotate('88.37',(2.5,min(y[3])),xytext=(0,10),textcoords='offset points',
                ha='center',color=teal,fontweight='bold')
    ax.annotate('86.67',(2.5,min(y[2])),xytext=(0,-13),textcoords='offset points',
                ha='center',color=amber,fontweight='bold')
    for text,y0,y1,c in [('Three steps',88.40,88.40,teal),
                        ('Constant order',val,87.47,navy),('Two steps',86.86,86.47,amber)]:
        ax.plot([3.10,3.135,3.16],[y0,y1,y1],lw=1,color=c,clip_on=False)
        ax.text(3.18,y1,text,ha='left',va='center',fontsize=9.2,color=c,fontweight='bold')
    ax.text(3.18,87.02,'86.87',ha='left',va='center',fontsize=9.1,color=navy)
    fig.text(.045,.935,'Smallest expected one-period cost over starting stocks',weight='bold',fontsize=11)
    out=Path(__file__).resolve().parents[1]/'figures'
    out.mkdir(exist_ok=True)
    fig.savefig(out/'window.pdf',metadata={'CreationDate':None,'ModDate':None})
    plt.close(fig)


if __name__=='__main__':
    plot()
