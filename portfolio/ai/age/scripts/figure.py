"""Illustrate the synchronized transient. Matplotlib 3.10.8, standard-library calculations."""
from pathlib import Path
from math import log
from transient import distance


def draw():
    import matplotlib as mpl
    mpl.use("Agg")
    import matplotlib.pyplot as plt
    navy,muted,teal,amber='#17384C','#466070','#006961','#AD4A18'
    mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':9.2,'text.color':navy,
                         'axes.labelcolor':navy,'xtick.color':muted,'ytick.color':muted,'pdf.fonttype':42})
    fig,panels=plt.subplots(ncols=2,figsize=(7.45,3.45),gridspec_kw={'width_ratios':[1,1.2]})
    fig.subplots_adjust(wspace=.26,left=.067,right=.970,bottom=.20,top=.79)
    for a in panels:
        for spine in a.spines.values():
            spine.set_visible(False)
        a.set_ylim(-.05,1.05)
        a.set_yticks([0,.25,.5,.75,1],['0','.25','.50','.75','1'])
        a.tick_params(axis='both',length=0,pad=4)
        a.set_xlabel("Slots after the start",labelpad=7)
        a.grid(axis='y',color='#E0E9EB',lw=.7)
        a.set_axisbelow(True)
    a,b=panels
    p=.95
    t=list(range(61))
    bt=[(1-(-p)**k)/(1+p) for k in t]
    a.plot(t,bt,color='#AFCAC8',linewidth=.8)
    a.axhline(1/(1+p),color=navy,lw=1.1,ls=(0,(3,3)))
    a.plot(t[::2],bt[::2],lw=1.4,color=teal,marker='o',ms=2.7)
    a.plot(t[1::2],bt[1::2],lw=1.4,color=amber,marker='o',ms=2.7)
    a.set_xlim(-1.4,61)
    a.set_xticks([0,15,30,45,60])
    a.text(43,.75,'Odd slots',ha='center',color=amber)
    a.text(43,.23,'Even slots',ha='center',color=teal)
    a.text(0,1.23,'A   Share of class 1 polled',fontweight='bold',fontsize=10.3,transform=a.transAxes)
    a.text(0,1.085,'Fluid recursion, both links at 95%',color=muted,transform=a.transAxes)
    b.set_xlim(0,125)
    b.set_xticks([0,25,50,75,100,125])
    b.text(0,1.23,'B   Distance from stationarity',fontweight='bold',fontsize=10.3,transform=b.transAxes)
    b.text(0,1.085,'Binomial comparison, same reliability',color=muted,transform=b.transAxes)
    for n,color,pattern in ((100,amber,'--'),(1000,navy,'-.'),(10000,teal,'-')):
        y=[distance(n,p,k) for k in range(126)]
        b.plot(range(126),y,lw=1.9,color=color,ls=pattern)
        t=round(log(n/5/p)/(-2*log(p)))
        b.scatter(t,y[t],s=26,color=color,ec='white',lw=.8,zorder=5)
        b.annotate(f"{n:,}",xy=(t,y[t]),xytext=(5,6),textcoords='offset points',
                   ha='left',va='bottom',color=color,fontsize=8.8,fontweight='bold')
    out=Path(__file__).resolve().parents[1]/'figures'
    out.mkdir(exist_ok=True)
    fig.savefig(out/'polls.pdf',metadata={'CreationDate':None,'ModDate':None})
    plt.close(fig)


if __name__=='__main__':
    draw()
