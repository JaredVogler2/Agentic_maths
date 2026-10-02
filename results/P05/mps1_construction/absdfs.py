import itertools, sys
from absexplicit import parts
def splits_menu(k):
    P=parts(k)
    Fb=P['Fb1']+P['Fb2']
    base={'Fa':P['Fa'],'Fd':P['Fd'],'Fc':P['Fc'],'Fe':P['Fe'],'Fb':Fb}
    opts={}
    for name,seq in base.items():
        o=[('whole',[seq])]
        if name in ('Fa','Fe','Fb'):
            for a in (1,2,3):
                for b in (-1,0,1,2):
                    s=a*k+b
                    if 0<s<len(seq): o.append(((a,b),[seq[:s],seq[s:]]))
        opts[name]=o
    return opts
def dfs_all(k, pieces, limit=200000):
    E=set(range(-9*k-1,3*k+1)); n=len(pieces); res=[]
    used=set()
    def rec(x, rem, path):
        if not rem:
            res.append(tuple(path)); return
        for i in list(rem):
            for rv in (False,True):
                seq=pieces[i][::-1] if rv else pieces[i]
                ds=[y-(x+j) for j,y in enumerate(seq)]
                if any(d not in E or d in used for d in ds) or len(set(ds))<len(ds): continue
                used.update(ds); rem.remove(i); path.append((i,rv))
                rec(x+len(seq), rem, path)
                path.pop(); rem.add(i); used.difference_update(ds)
                if len(res)>=limit: return
    rec(0,set(range(n)),[])
    return res
def search(ks):
    found=[]
    menus={k:splits_menu(k) for k in ks}
    names=['Fa','Fd','Fc','Fe','Fb']
    choices=[range(len(menus[ks[0]][nm])) for nm in names]
    for combo in itertools.product(*choices):
        keys=[menus[ks[0]][nm][c][0] for nm,c in zip(names,combo)]
        sols=None
        for k in ks:
            m=menus[k]; pcs=[]; labels=[]
            okk=True
            for nm,key in zip(names,keys):
                ent=[e for e in m[nm] if e[0]==key]
                if not ent: okk=False; break
                for si,p in enumerate(ent[0][1]): pcs.append(p); labels.append((nm,si))
            if not okk: sols=set(); break
            ss={tuple((labels[i],rv) for i,rv in s) for s in dfs_all(k,pcs)}
            sols=ss if sols is None else sols&ss
            if not sols: break
        if sols:
            found.append((keys,sorted(sols)[:3],len(sols)))
            print(keys,len(sols),sorted(sols)[0],flush=True)
    return found
if __name__=='__main__':
    search([int(a) for a in sys.argv[1:]])
