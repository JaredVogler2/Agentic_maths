"""Draw threshold per period from exact saved sequences. Matplotlib 3.10.8."""
import json
from pathlib import Path


def make():
    import matplotlib as mpl
    mpl.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.ticker import NullLocator
    root = Path(__file__).resolve().parents[1]
    obs = json.loads((root/'evidence'/'true_rate.json').read_text())
    navy, grey, teal, rust = '#17384C','#466070','#006961','#A74619'
    mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'text.color':navy,
        'axes.labelcolor':navy,'xtick.color':grey,'ytick.color':grey,'pdf.fonttype':42})
    fig, axes = plt.subplots(ncols=2,figsize=(7.45,3.12))
    fig.subplots_adjust(left=.056,right=.976,top=.746,bottom=.214,wspace=.222)
    for ax,key,header,c,lim,ticks in [
        (axes[0],'fixed','A   Demand 1, 2 or 66',2431/40,(45.5,66),[48,52,56,60,64]),
        (axes[1],'alternative','B   Demand 1, 2 or 3',7/12,(0,1.07),[0,.25,.5,.75,1])]:
        y=obs[key]['thresholds']
        x=list(range(1,len(y)+1))
        series=[v/i for i,v in zip(x,y)]
        for spine in ax.spines.values(): spine.set_visible(False)
        ax.set_axisbelow(True)
        ax.set_ylim(*lim)
        ax.set_yticks(ticks,[f'{a:g}' for a in ticks])
        ax.set_xscale('log',base=2)
        where=[1,2,4,8,16,32,64] if key=='fixed' else [1,4,16,64,256,512]
        ax.set_xticks(where, [str(i) for i in where])
        ax.xaxis.set_minor_locator(NullLocator())
        ax.set_xlim(.9,len(y)*1.07)
        ax.tick_params(axis='both',length=0,pad=4)
        ax.grid(axis='y',color='#E0E9EB',lw=.7)
        ax.set_xlabel('Lead time in periods',labelpad=6)
        ax.text(0,1.286,header,transform=ax.transAxes,fontsize=10.2,fontweight='bold')
        ax.text(0,1.115,'Threshold per period',transform=ax.transAxes,color=grey)
        ax.axhline(c,color=rust,lw=1.25,ls=(0,(4,3)))
        ax.plot(x,series,color=teal,lw=1.62)
        ax.scatter(where,[series[i-1] for i in where],color=teal,s=19,ec='white',lw=.6,zorder=5)
        ax.text(.99,c+(lim[1]-lim[0])*.037,'Limit  '+('60.775' if key=='fixed' else '7/12'),
                ha='right',va='bottom',color=rust,transform=ax.get_yaxis_transform(),
                fontsize=8.65,fontweight='bold')
    axes[0].annotate('192 / 4 = 48',xy=(4,48),xytext=(6,-2),textcoords='offset points',
                     fontsize=8.6,fontweight='bold',color=teal)
    fig.savefig(root/'figures'/'thresholds.pdf',metadata={'CreationDate':None,'ModDate':None})
    plt.close(fig)


if __name__=='__main__':
    make()
