import sympy as sp, pickle, random, collections
from fractions import Fraction as Fr
from derive import a,b,n
o=pickle.load(open('sym_n1_2.pkl','rb'))
f={k:sp.lambdify((a,b,n),o[k]) for k in ('Hs1','beta','coef1','forc1','kt')}
random.seed(11); N=80
res=collections.Counter(); ex=collections.defaultdict(list)
for _ in range(1500):
    bv=Fr(random.randint(1,400),random.randint(1,80)); 
    reg=random.choice(['A','B'])
    if reg=='A':
        av=Fr(random.randint(1,999),1000)
        if av<=bv: bv=av*Fr(random.randint(1,999),1000)
    else:
        av=bv+1+Fr(random.randint(1,999),1000)
    ktpos=all(f['kt'](av,bv,nn)>0 for nn in range(0,N+1)); ktneg=all(f['kt'](av,bv,nn)<0 for nn in range(1,N+1))
    win=[]
    for nn in range(2,N+1):
        aff=(f['beta'](av,bv,nn)*(av-bv)>=0 or nn==2) and f['Hs1'](av,bv,nn)>=0
        step=f['coef1'](av,bv,nn)>=0 and f['forc1'](av,bv,nn)<=0
        if not(aff or step): win.append(nn)
    key=(reg,'kt>0' if ktpos else ('kt<0' if ktneg else 'kt changes'),'window' if win else 'covered')
    res[key]+=1
    if win and len(ex[key])<4: ex[key].append((float(av),float(bv),win[:5]))
for k,v in sorted(res.items()): print(k,v,ex.get(k,''))
