"""Optional source reconstruction for the SCANIA capacity audit.

Input is the official Scania CV AB Component X, v3 (CC BY 4.0)
https://doi.org/10.5878/bnh5-ka77. No test labels are read until both
forecast lists are frozen. Output is aggregated, without vehicle identifiers.
"""
from pathlib import Path
from decimal import Decimal
from itertools import groupby
from collections import Counter
from random import Random
from array import array
from argparse import ArgumentParser
from urllib.request import urlopen
import csv,hashlib,json,os
for key in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[key]="1"
import numpy as np
import sklearn
from sklearn.ensemble import ExtraTreesClassifier

SOURCE = "https://api.researchdata.se/dataset/2024-34/3/file/data/"
FILES = {
    "train_operational_readouts.csv":(1219209878,"e01cb0bd87dfab4c9dbad215d51d81282fc0d413be96d6f819ea872fb7a3c715"),
    "train_tte.csv":(345412,"d8c2379ed7c95a575dd869730b2b3b96d660317f49e57de300518ff3b08d53a5"),
    "validation_operational_readouts.csv":(215593159,"1e1597eec866588c2ad95eb923555ad719c64b3697d9140f9cec6809349809af"),
    "validation_labels.csv":(38742,"ad876c95c3696f4cfca2d76212ad6bb3cac6b2d2950a4aeaf218ee8b1548d08c"),
    "test_operational_readouts.csv":(214897259,"81f2709cd339e0ff561f5fd3188d7f431680e32400bd788814880d7759615ba1"),
    "test_labels.csv":(38682,"60f923051d4ba1bef4c81166cf9e8ca01daf3b7a29c73016c6f48a23dcfa0223"),
}
SCALE = 10**9


def verify(folder, name, download):
    size,digest = FILES[name]
    path = folder/name
    if download and not path.exists():
        folder.mkdir(parents=True,exist_ok=True)
        tmp = path.with_suffix(".part")
        with urlopen(SOURCE+name,timeout=180) as r, tmp.open("xb") as f:
            while block:=r.read(1<<20):
                f.write(block)
        verify_file(tmp,size,digest)
        tmp.rename(path)
    verify_file(path,size,digest)


def verify_file(path,size,digest):
    if path.stat().st_size != size:
        raise RuntimeError("Unexpected file size "+str(path))
    h = hashlib.sha256()
    with path.open("rb") as f:
        while block:=f.read(1<<20):
            h.update(block)
    if h.hexdigest()!=digest:
        raise RuntimeError("Unexpected checksum "+str(path))


def rows(path):
    with path.open(encoding="ascii", newline="") as f:
        it = csv.reader(f)
        next(it)
        for r in it:
            yield r


def features(seq,idx):
    def values(line):
        v = [float(x) if x else -1.0 for x in line.split(b",")]
        assert len(v)==105
        return [x if x>=0 else -1. for x in v]
    age,raw = seq[idx]
    current = values(raw)
    change = [-1.]*len(current)
    if idx:
        last,prev=seq[idx-1]
        before=values(prev)
        dt = float(age-last)
        assert dt>0
        change = [(v-u)/dt if v>=u>=0 else -1. for u,v in zip(before,current)]
    return [float(age)]+current+change


def observations(directory,split):
    train = split=="train"
    times = ({i:(Decimal(t),int(event)) for i,t,event in rows(directory/"train_tte.csv")}
             if train else None)
    rng = Random(19)
    stats=Counter()
    xs=array("f")
    ys=[]
    ids=[]
    known=set()
    with (directory/f"{split}_operational_readouts.csv").open("rb") as f:
        header=next(f).strip().split(b",")
        assert len(header)==107 and header[:2]==[b"vehicle_id",b"time_step"]
        for key,group in groupby(f,lambda s:s.split(b",",1)[0]):
            idx=key.decode("ascii")
            assert idx not in known
            known.add(idx)
            seq=[]
            for line in group:
                _,t,v=line.strip().split(b",",2)
                seq.append((Decimal(t.decode("ascii")),v))
            assert all(seq[i][0]<seq[i+1][0] for i in range(len(seq)-1))
            stats["readouts"]+=len(seq)
            stats["vehicles"]+=1
            if train:
                stop,event=times[idx]
                pool=[[] for _ in range(5)]
                for j,(tm,_) in enumerate(seq):
                    rem=stop-tm
                    if rem<=0:
                        stats["at_or_after_stop"]+=1
                        continue
                    if not event and rem<=48:
                        stats["near_censor"]+=1
                        continue
                    label=sum(rem<=d for d in (48,24,12,6))
                    pool[label].append(j)
                use=[(label,rng.choice(slots)) for label,slots in enumerate(pool) if slots]
                if not use:
                    stats["without_eligible_row"]+=1
            else:
                use=[(-1,len(seq)-1)]
            for label,j in use:
                xs.extend(features(seq,j))
                ids.append(idx)
                ys.append(label)
                stats["used"]+=1
                stats["first_readout"]+=int(j==0)
    if train:
        assert known==set(times)
        stats["classes"]=list(map(int,np.bincount(ys,minlength=5)))
    return np.frombuffer(xs,dtype=np.float32).reshape((-1,211)),ys,ids,known,header,dict(stats)


def labels(directory,split,ids):
    table={i:int(v) for i,v in rows(directory/f"{split}_labels.csv")}
    assert len(table)==len(ids) and set(table)==set(ids)
    return np.array([table[i] for i in ids],dtype=int)


def posterior(scores,target,dev_size):
    """Class intercept adjustment. Use validation class totals only."""
    scores=scores+1e-6
    scale=np.ones(5)
    for it in range(1000):
        p=scores[:dev_size]*scale
        p/=p.sum(axis=1,keepdims=True)
        cur=p.sum(axis=0)
        if np.max(np.abs(cur-target))<1e-8:
            break
        scale*=target/cur
        scale/=scale[0]
    else:
        raise AssertionError("class balancing did not converge")
    est=scores*scale
    est/=est.sum(axis=1,keepdims=True)
    # Round and allocate the remainder, preserving row sums.
    grid=est*SCALE
    value=np.floor(grid).astype(np.int64)
    for i,j in enumerate(SCALE-value.sum(axis=1)):
        frac=grid[i]-value[i]
        bump=np.argsort(-frac,kind="stable")[:j]
        value[i,bump]+=1
    assert (value.sum(axis=1)==SCALE).all()
    return value


def train_models(directory,download=False):
    for name in FILES:
        if name!="test_labels.csv":
            verify(directory,name,download)
    tr,y,_,A,h,s0=observations(directory,"train")
    va,_,iv,B,h1,s1=observations(directory,"validation")
    te,_,it,C,h2,s2=observations(directory,"test")
    assert h==h1==h2
    assert set.isdisjoint(A,B) and set.isdisjoint(B,C) and set.isdisjoint(A,C)
    assert (len(A),len(B),len(C))==(23550,5046,5045)
    assert (s0["readouts"],s1["readouts"],s2["readouts"])==(1122452,196227,198140)
    val=labels(directory,"validation",iv)
    counts=np.bincount(val,minlength=5)
    frozen={}
    for name,num in (("with_change",211),("snapshot",106)):
        model=ExtraTreesClassifier(n_estimators=96,max_features="sqrt",
                    min_samples_leaf=12,random_state=19,n_jobs=1,bootstrap=False)
        model.fit(tr[:,:num],y)
        assert list(model.classes_)==[0,1,2,3,4]
        raw=model.predict_proba(np.vstack((va[:,:num],te[:,:num])))
        frozen[name]=posterior(raw,counts,len(iv))
        del model

    # The source test labels enter only from this point.
    verify(directory,"test_labels.csv",download)
    test=labels(directory,"test",it)
    info={"train":s0,"validation":s1,"test":s2,"numpy":np.__version__,
          "scikit_learn":sklearn.__version__}
    scored={}
    for name,p in frozen.items():
        scored[name]={"validation":(val.tolist(),p[:len(iv)].tolist()),
                      "test":(test.tolist(),p[len(iv):].tolist())}
    return info,scored


def reconstruct(folder,download):
    from scania import summarize,check_view
    info,scored=train_models(folder,download)
    profiles={}
    summary={}
    for name,obj in scored.items():
        profiles[name]={}
        summary[name]={}
        for split,(y,p) in obj.items():
            v,extra=summarize(y,p)
            check_view(v)
            profiles[name][split]=v
            summary[name][split]=extra
    return {"source":info,"profiles":profiles,"summary":summary}


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Run without optimization")
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--data",type=Path,required=True,
                        help="Directory holding the six official v3 CSVs")
    parser.add_argument("--download",action="store_true",
                        help="Fetch missing CSVs from researchdata.se, up to 1.65 GB")
    args=parser.parse_args()
    result=reconstruct(args.data,args.download)
    ref=Path(__file__).resolve().parents[1]/"evidence"/"scania_profiles.json"
    archived=json.loads(ref.read_text())
    for k in ("numpy","scikit_learn"):
        if result["source"][k]!=archived["source"][k]:
            print("Version mismatch",k,result["source"][k],"vs",archived["source"][k])
        del result["source"][k],archived["source"][k]
    assert result==archived
    print("PASS SCANIA v3 checksums, disjoint fleets, fits, ranks and aggregate profiles")
