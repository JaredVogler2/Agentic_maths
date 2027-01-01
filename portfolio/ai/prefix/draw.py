"""Optional redraw. Plot exact required headroom from the two retained geometries."""
import gzip
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator,FixedFormatter

from trace_summary import EVIDENCE
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'pdf.fonttype':42})
fig,axs=plt.subplots(1,2,figsize=(6.7,2.95),sharey=True)
fig.subplots_adjust(left=.104,right=.966,top=.76,bottom=.236,wspace=.12)
blue='#085D72'
amber='#B14B24'
navy='#182F44'
grey='#596D7D'
for ax,(path,label) in zip(axs,[('freeinference','FreeInference'),('chutes','Chutes')]):
    for prefix,color,style in [('',blue,'-'),('start_',amber,'--')]:
        name=prefix+path
        headroom=[]
        with gzip.open(EVIDENCE/(name+'.txt.gz')) as f, gzip.open(EVIDENCE/(name+'_costs.txt.gz')) as y:
            for raw,row in zip(f,y):
                if raw.startswith(b'8 '):
                    w,d,o,h,*_=map(int,row.split())
                    if d>o:
                        headroom.append((h-w)*100/w)
        headroom.sort()
        n=len(headroom)
        upper=[100*(n-i-1)/n for i in range(n)]
        xs=[.001]+headroom+[max(100,headroom[-1])]
        ys=[100]+upper+[0]
        ax.step(xs,ys,where='post',lw=1.6,ls=style,color=color)
        if not prefix:
            pct=100*sum(x>1 for x in headroom)/n
            ax.scatter(1,pct,color=blue,edgecolor='white',s=28,zorder=5)
            ax.annotate(f'{pct:.1f}%',(1,pct),xytext=(8,8),textcoords='offset points',
                        color=blue,fontsize=8.2,fontweight='bold')
    ax.axvline(1,color='#96AEB7',lw=.85,zorder=0)
    ax.set_xscale('log')
    ax.set_xlim(.001,100)
    ax.set_ylim(0,104)
    ax.set_title(label,loc='left',color=navy,fontweight='bold',fontsize=10,pad=6)
    ax.xaxis.set_major_locator(FixedLocator([.001,.01,.1,1,10,100]))
    ax.xaxis.set_major_formatter(FixedFormatter(['0.001','0.01','0.1','1','10','100']))
    ax.minorticks_off()
    ax.tick_params(color='#9BAAB2',labelcolor=grey,labelsize=8,length=2)
    ax.yaxis.grid(True,color='#DAE1E3',lw=.6)
    ax.set_axisbelow(True)
    for s in ('top','left','right'):
        ax.spines[s].set_visible(False)
    ax.spines['bottom'].set_color('#B0C3C9')
axs[0].set_ylabel('Penalized groups still affected (%)',fontsize=8.5,color=navy)
fig.text(.532,.052,'Extra work allowed per group (%)',fontsize=9,color=navy,ha='center')
fig.legend([axs[0].lines[0],axs[0].lines[1]],['Completion order','Arrival order'],
           loc='upper center',ncol=2,frameon=False,fontsize=8.4,labelcolor=navy)
out=Path(__file__).resolve().parent/'figures'
out.mkdir(exist_ok=True)
fig.savefig(out/'allowance.pdf',metadata={'CreationDate':None,'ModDate':None})
