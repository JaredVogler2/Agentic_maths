"""Optional figure source. Reads replay-verified point totals."""
import csv
from fractions import Fraction as F
from pathlib import Path
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D

root = Path(__file__).resolve().parent
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'pdf.fonttype':42})
with (root/'evidence'/'models.csv').open(encoding='ascii', newline='') as fp:
    rows = {r['model']: r for r in csv.DictReader(fp)}
fig, ax = plt.subplots(figsize=(6.6, 2.85))
fig.subplots_adjust(left=.21, right=.952, bottom=.22, top=.84)
blue, gold, ink, grey = '#76B9B5', '#BC4B26', '#183046', '#566C7F'
for y, key in enumerate('LAVDCG'):
    r = rows[key]
    l, u, j = (float(F(r[k])) for k in ('observed','ceiling','judge'))
    ax.plot([l,u],[y,y],color=blue,lw=6,solid_capstyle='butt')
    ax.plot([l,u],[y,y],'|',color='#226A70',ms=9,mew=1)
    if j > u or j < l:
        ax.plot([j,l if j<l else u],[y,y],color=gold,lw=1.15)
    ax.plot(j,y,marker='D',ms=5.5,mew=.75,mec='white',color=gold)
    if key=='G':
        ax.text(j+18,y,'686',va='center',color=gold,fontweight='bold')
    if key=='L':
        ax.text(j-18,y,'101.5',ha='right',va='center',color=gold,fontweight='bold')
ax.set(ylim=(-.5,5.5),xlim=(0,800),xticks=range(0,801,100))
ax.set_yticks(range(6), ('LLaMA-13B', 'Alpaca-13B', 'Vicuna-13B', 'GPT-3.5 Turbo', 'Claude v1','GPT-4'))
ax.grid(axis='x',color='#DFE7E9',linewidth=.6)
ax.set_axisbelow(True)
for side in ax.spines.values():
    side.set_visible(False)
ax.tick_params(length=0,labelcolor=ink,pad=5)
ax.set_xlabel('Points across 800 comparisons', color=grey, labelpad=5)
ax.legend([Line2D([],[],color=blue,lw=6),Line2D([],[],color=gold,lw=0,marker='D',markersize=5)],
          ['Feasible human score range','Automated score'],ncol=2,loc='lower center',
          bbox_to_anchor=(.48,1),frameon=False,fontsize=9,labelcolor=ink)
fig.savefig(root/'figures'/'ranges.pdf',metadata={'CreationDate':None,'ModDate':None})

# Panel endpoints under an identical fitted leaderboard
import json
fig, ax = plt.subplots(figsize=(6.75,2.85))
fig.subplots_adjust(left=.29,right=.97,top=.81,bottom=.22)
entries=[]
for size,m in [('140k',18927),('100k',18158)]:
    certificates=json.loads((root/'evidence'/f'arena_{size}_loss.json').read_bytes())
    for group in ('all','small'):
        def cost(sign):
            table=json.loads((root/'evidence'/f'arena_{size}_{group}_frontier.json').read_bytes())
            choice=certificates[group+str(sign)]['half_points']
            return sum(next(row[1 if sign==1 else 2] for row in choices if row[0]==y)
                       for (_,_,_,_,choices),y in zip(table,choice))
        entries.append((size,group,100*cost(1)/m,100*cost(-1)/m))
for i,(size,group,l,r) in enumerate(entries):
    color=ink if group=='small' else '#167D7E'
    ax.plot([l,r],[i,i],lw=1.4,linestyle=(0,(2,2)),color=color)
    ax.plot([l,r],[i,i],'o',ms=6.2,color=color)
    ax.text(l-2,i,f'{l:.1f}',ha='right',va='center',color=color,fontweight='bold')
    ax.text(r+2,i,f'{r:.1f}',ha='left',va='center',color=color,fontweight='bold')
ax.set_xlim(0,100)
ax.set_ylim(-.6,3.6)
ax.set_yticks(range(4),('140K   All seven judges','140K   Selected trio','100K   All eight judges','100K   Selected pair'))
ax.set_xticks(range(0,101,20))
ax.set_xlabel('Individual calls disagreeing with the human vote (%)',color=ink,labelpad=5)
ax.axhline(1.5,color='#DAE6E7',linewidth=.8)
ax.grid(axis='x',color='#DDE7E8',linewidth=.5)
ax.set_axisbelow(True)
for s in ax.spines.values():
    s.set_visible(False)
ax.tick_params(length=0,pad=6,labelcolor=ink)
fig.text(.04,.91,'Same scores for every model, different individual votes',size=11,color=ink,fontweight='bold')
fig.savefig(root/'figures'/'discord.pdf',metadata={'CreationDate':None,'ModDate':None})
