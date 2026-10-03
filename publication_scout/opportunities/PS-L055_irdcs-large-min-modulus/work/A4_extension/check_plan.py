"""Exact finite check of hypotheses of Theorem M gadget lemmas; no solver."""
import collections,json,pathlib

def check(rec):
    K=rec['K']; blocks=[]; differences=[]
    windows={False:[],True:[]};runs={False:[],True:[]}
    for name,args in rec['plan']:
        mirror=name in ('MTQ','ABSMA')
        if name in ('PZ','PW'):
            X,Y=args
            assert 0<=X<Y<K
            if name=='PZ':assert Y>=2*X+1 and 2*Y-X>=K+1
            else:assert Y>=2*X+2 and 2*Y-X>=K
            bs=[X,Y];ds=[Y-X]
        elif name in ('TQ','MTQ'):
            S,D=args
            assert 2*D>=S+1 and S+2*D>=K+1 and S>=D and S+D<=K-2
            bs=[S,S-D,S+D];ds=[D];windows[mirror].append(S+D)
        elif name in ('ABSA','ABSMA'):
            s,e,X,tag=args
            assert tag=='g1' and e>=s+1
            assert s-1>=2*X+4 and 2*(s-1)-X-2>=K
            bs=[X,X+1,s-1,e+1];ds=[s-1-X,e-X]
            runs[mirror].append((s,e))
        else:raise ValueError(name)
        if mirror:bs=[K-1-b for b in bs]
        blocks+=bs;differences+=ds
    assert collections.Counter(blocks)==collections.Counter(range(K))
    assert len(set(differences))==len(differences)
    for mirror in (False,True):
        expected=[w for s,e in runs[mirror] for w in range(s,e+1)]
        assert collections.Counter(windows[mirror])==collections.Counter(expected)
        for s,e in runs[mirror]:assert s-1 not in windows[mirror] and e+1 not in windows[mirror]
    assert min(differences)==rec['minc']
    return dict(K=K,coarse_differences=sorted(differences),coarse_classes=len(differences),all_hypotheses=True)

if __name__=='__main__':
    out=[]
    for p in sorted(pathlib.Path(__file__).parent.glob('extension_K*.json')):
        r=json.loads(p.read_text())
        if r['status']=='FEAS':out.append(check(r))
    print(json.dumps(out,indent=2))
