"""Plot exact held-out means from the transfer and subsampling evidence."""
from pathlib import Path
from fractions import Fraction as F
import csv


def plot():
    import matplotlib as mpl
    mpl.use('Agg')
    import matplotlib.pyplot as plt
    root=Path(__file__).resolve().parents[1]
    with (root/'evidence'/'refresh.csv').open(encoding='utf-8') as f:
        rows=list(csv.DictReader(f))
    navy,muted,teal,amber='#17384C','#466070','#006961','#A84819'
    mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'text.color':navy,
                         'axes.labelcolor':navy,'xtick.color':muted,'ytick.color':muted,'pdf.fonttype':42})
    fig,axes=plt.subplots(ncols=2,figsize=(7.5,3.48),sharey=True)
    fig.subplots_adjust(left=.077,right=.98,top=.718,bottom=.21,wspace=.13)
    labels=['64 prior','1','2','4','64']
    for idx,(a,key,title) in enumerate(zip(axes,['0.8B','2B'],['A   Calibrating 0.8B','B   Calibrating 2B'])):
        for spine in a.spines.values():spine.set_visible(False)
        a.set_axisbelow(True)
        a.set_xlim(-.42,4.42)
        a.set_ylim(1.25,3.12)
        a.set_xticks(range(5),labels)
        a.set_yticks([1.5,2,2.5,3])
        a.tick_params(axis='both',length=0,pad=4)
        a.set_xlabel('Calibration prompts',labelpad=6)
        a.grid(axis='y',color='#DFE7EB',lw=.65)
        a.axvspan(-.42,.42,color='#EDF2F4',zorder=-1)
        a.text(0,1.32,title,color=navy,fontweight='bold',fontsize=10.4,transform=a.transAxes)
        a.text(0,1.16,'Mean verified draft tokens',color=muted,transform=a.transAxes)
        for j,(method,tag,col) in enumerate([('product','Product',teal),('joint','Joint',amber)]):
            chosen=[r for r in rows if r['destination']==key and r['method']==method]
            assert len(chosen)==40
            series=[float(sum(F(r[v]) for r in chosen)/40)
                    for v in ('source_on_destination','new_1','new_2','new_4','native')]
            offset=(-.10 if j==0 else .10)
            a.plot([k+offset for k in range(5)],series,linestyle='none',marker='o' if not j else '^',
                   color=col,markersize=7.5,mec='white',mew=.72)
            x=.015+j*.339
            a.plot(x,1.045,marker='o' if not j else '^',color=col,ms=6,clip_on=False,transform=a.transAxes)
            a.text(x+.041,1.045,tag,color=col,va='center',transform=a.transAxes,fontsize=8.75)
    fig.savefig(root/'figures'/'refresh.pdf',metadata={'CreationDate':None,'ModDate':None})
    plt.close(fig)


if __name__=='__main__':
    plot()
