"""One possible reachable-branch inspection of the d=1, r=2 tree."""
from pathlib import Path

def draw():
    import matplotlib as mpl
    mpl.use("Agg")
    import matplotlib.pyplot as plt
    ink,note,teal,red,dim,blue='#17384C','#486071','#00786A','#B64822','#B9C9CE','#2452A1'
    mpl.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"text.color":ink,"pdf.fonttype":42})
    fig=plt.figure(figsize=(7.4,3.76))
    ax=fig.add_axes([.028,.045,.944,.915])
    ax.set_xlim(-.6,10.95)
    ax.set_ylim(-.63,5.92)
    ax.axis('off')
    x=lambda i,k:(8/2**k)*(i+.5)-.5
    y=[5.50,4.55,2.80,1.05]
    tests=[]
    def segment(a,b,mode):
        tests.append(mode)
        style={'pass':(teal,2.5,'-'),'fail':(red,2.1,'-'),'skip':(dim,1.,(0,(3,2))),
               'query':(blue,3.1,'-')}[mode]
        ax.plot([a[0],b[0]],[a[1],b[1]],color=style[0],lw=style[1],
                ls=style[2],solid_capstyle='round',zorder=2 if mode!='skip' else 1)
        if mode=='fail':
            u,v=[(r+s)/2 for r,s in zip(a,b)]
            ax.scatter([u],[v],marker='X',s=78,c=red,ec='white',lw=.75,zorder=5)
    def node(P,mode='pass',r=23):
        c=teal if mode=='pass' else dim
        ax.scatter(*P,s=r,ec=c,fc=c if mode=='pass' else 'white',lw=1,zorder=4)
    def label(y,top,bot):
        ax.text(8.1,y+.17,top,ha='left',va='center',weight='bold',fontsize=10.1)
        ax.text(8.1,y-.16,bot,ha='left',va='center',color=note,fontsize=8.8)
    node((x(0,0),y[0]),r=49)
    for i,out in enumerate(['fail','pass']):
        v=(x(i,1),y[1])
        segment((x(0,0),y[0]),v,out)
        node(v,out,34)
    for k in (2,3):
        for i in range(2**k):
            v=(x(i,k),y[k])
            w=(x(i,k),y[k]+.69)
            u=(x(i//2,k-1),y[k-1])
            a,b={(2,2):('pass','pass'),(2,3):('pass','fail'),
                 (3,4):('fail','skip'),(3,5):('pass','pass')}.get((k,i),('skip','skip'))
            segment(u,w,a)
            segment(w,v,b)
            node(w,a,16)
            node(v,b,30)
    for i in range(8):
        v=(i,.27)
        segment((i,y[3]),v,'query' if i==5 else 'skip')
        if i==5:
            ax.scatter(*v,s=208,fc=blue,ec='white',lw=.7,zorder=4)
            ax.text(*v,'?',ha='center',va='center',weight='bold',color='white',fontsize=9,zorder=6)
        else:
            node(v,'skip',21)
    assert len(tests)==34 and tests.count('pass')==6 and tests.count('fail')==3
    assert tests.count('query')==1 and tests.count('skip')==24
    label(5.02,'One test per branch','One parent reached')
    label(3.55,'Two tests per branch','One parent reached')
    label(1.83,'Two tests per branch','One parent reached')
    label(.51,'Final tests','One result needed')
    for i,(name,col,marker) in enumerate([('Pass',teal,'o'),('Failure',red,'X'),
                                          ('Skipped',dim,'o'),('Decisive test',blue,'s')]):
        u=[-.02,2.21,4.58,7.23][i]
        ax.plot([u-.18,u+.18],[-.38,-.38],color=col,
                lw=1.7,ls='--' if i==2 else '-')
        ax.scatter(u,-.38,c=col if i!=2 else 'white',s=42,marker=marker,ec=col,zorder=6)
        ax.text(u+.34,-.38,name,ha='left',va='center',fontsize=9.2,color=ink)
    out=Path(__file__).resolve().parents[1]/'figures'
    out.mkdir(exist_ok=True)
    fig.savefig(out/'branch.pdf',metadata={'CreationDate':None,'ModDate':None})
    plt.close(fig)


if __name__=='__main__':
    draw()
