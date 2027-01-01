"""Reproduce resource comparisons on the bundled CC BY 4.0 geometries.

Data credit: Yiyu Liu, Minlan Yu and Juncheng Yang, Harvard Madsys,
LLM Prefix-Cache Block Traces. See SOURCES.md in the study for the
originals and transformations. No network calls. A local compiler
with C++17 support is needed for complete regeneration.
"""
from collections import Counter
from hashlib import sha256
from itertools import zip_longest
from pathlib import Path
import gzip
import os
import json
import subprocess
import tempfile

HERE=Path(__file__).resolve().parent
NAMES=('freeinference','chutes','start_freeinference','start_chutes')
LEVELS=('100','101','125','200')


def solutions(room,source=HERE):
    out=Path(room)/'cache_oracle'
    subprocess.run([os.environ.get('CXX','g++'),'-O3','-std=c++17',str(source/'cache_oracle.cpp'),'-o',str(out)],check=True)
    return out


def run_oracle(oracle,data):
    process=subprocess.run([str(oracle)],input=data,capture_output=True,check=True)
    return process.stdout.splitlines()


def read(archive,name,oracle,external=None):
    data=gzip.decompress((archive/(name+'.txt.gz')).read_bytes())
    results=run_oracle(oracle,data) if external is None else external
    old=gzip.decompress((archive/(name+'_costs.txt.gz')).read_bytes())
    for index,(line,ref,new) in enumerate(zip_longest(data.splitlines(),old.splitlines(),results),1):
        raw=list(map(int,line.split()))
        n,overlap,distinct=raw[:3]
        h=raw[3:n+3]
        original=list(map(int,ref.split()))
        row=list(map(int,new.split()))
        assert n in (8,12) and len(row)==30
        assert row[3]==original[1] and row[11]==original[2]
        rec={}
        for j in range(3):
            rec[f'k{j+1}']=(row[3+j],row[11+j])
        for j,key in enumerate(LEVELS):
            rec['B'+key]=(row[7+j],row[14+j])
            rec['J'+key]=(row[22+j],row[26+j])
        yield index,n,overlap and distinct,max(h),row,rec,new


def aggregate(archive,name,oracle,external=None):
    stats={}
    digest=sha256()
    rows={}
    wanted=set()
    for idx,n,strict,H,row,rec,new in read(archive,name,oracle,external):
        digest.update(new+b'\n')
        rows[idx]=new
        ideal,kmin,bmin=row[:3]
        group=stats.setdefault(str(n),dict(totals=Counter(),threshold_slots=Counter(),
                                          models={},lower_to_higher={},examples={}))
        counts=group['totals']
        counts['groups']+=1
        if strict and counts['strict']==0:
            wanted.add(idx)
        counts['strict']+=int(bool(strict))
        counts['ideal']+=ideal
        group['threshold_slots'][str(kmin)]+=1
        for j in (100,101,105,110,125,150,200):
            counts[f'more_than_{j}pct']+=int(100*bmin>j*H)
        assert kmin<=4 and bmin>=H
        counts['incompatible_minima']+=int(row[18+kmin-1]>bmin)
        if row[18+kmin-1]>bmin:
            wanted.add(idx)
        for key,(d,o) in rec.items():
            assert d>=o>=ideal and (o==ideal)==(d==ideal)
            line=group['models'].setdefault(key,Counter())
            line['min_work_cost']+=d
            line['unrestricted_cost']+=o
            line['strict_penalties']+=int(d>o and strict)
            line['penalties']+=int(d>o)
            line['both_above_ideal']+=int(o>ideal)
            best=group['examples'].setdefault(key,[idx,d,o])
            if d*best[2]>o*best[1]:
                best[:]=idx,d,o
            if key.startswith('J'):
                x,y=rec['k2']
                u,v=rec['B'+key[1:]]
                assert d>=max(x,u) and o>=max(y,v)
                line['joint_min_work_higher']+=int(d>max(x,u))
                line['joint_unrestricted_higher']+=int(o>max(y,v))
                line['joint_only_penalty']+=int(d>o and x==y and u==v)
                if d>o and x==y and u==v:
                    wanted.add(idx)
        changes=[(p+a,p+b) for p in ('B','J') for a,b in zip(LEVELS,LEVELS[1:])]
        changes+= [('k1','k2'),('k2','k3')]
        for a,b in changes:
            x,y=rec[a]
            u,v=rec[b]
            assert u<=x and v<=y
            line=group['lower_to_higher'].setdefault(f'{a}_to_{b}',Counter())
            line['increased_ratio']+=int(x*v<u*y)
            line['new_penalty']+=int(x==y and u>v)
            line['cleared_penalty']+=int(x>y and u==v)
            line['same_min_work_cost_lower_unrestricted']+=int(x==u and v<y)
            if x*v<u*y:
                key=f'{a}_to_{b}_first_rise'
                if key not in group['examples']:
                    group['examples'][key]=[idx,x,y,u,v]
                if a.startswith('k') or (a.startswith('B') and x==y):
                    wanted.add(idx)
        assert rec['J200']==rec['k2']
    for group in stats.values():
        wanted.update(x[0] for x in group['examples'].values())
    stats['row_digest']=digest.hexdigest()
    sample={str(i):list(map(int,rows[i].split())) for i in sorted(wanted)}
    return stats,sample


def run(archive=HERE/'evidence',sample=None):
    if sample is None:
        sample=json.loads((archive/'cache_sample.json').read_text())
    reports={}
    with tempfile.TemporaryDirectory() as room:
        executable=solutions(room)
        for name in NAMES:
            reports[name],chosen=aggregate(archive,name,executable)
            assert sample[name]==chosen,name
    return reports


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    print(json.dumps(run(),indent=2))
