"""Exact price, prefix orders, work budgets and block-exchange checks. Use --portable if no C++17 compiler is installed."""
from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory
from random import Random
from fractions import Fraction
from io import BytesIO
import gzip
import sys
import json
import os
import subprocess

import checks
import exchange
import quickcheck
import reference
import trace_summary as ts


def build(compiler,dirpath,prog):
    artifact=Path(dirpath)/(prog+'.exe')
    flags=['-std=c++17','-O2','-Wall','-Wextra','-pedantic']
    subprocess.run([compiler,*flags,str(ts.HERE/(prog+'.cpp')),'-o',str(artifact)],check=True)
    return str(artifact)


def run(compiler,portable):
    quickcheck.enumerate_cost()
    quickcheck.equal_height()
    checks.exact()
    checks.controls()
    for key in ('equal_integer','equal_cuts','equal_grid','equal_sharp','compositions'):
        cmd=[sys.executable,'-B',str(ts.EVIDENCE.parent/(key+'.py'))]
        raw=subprocess.check_output(cmd)
        assert json.loads(raw)==json.loads((ts.EVIDENCE/(key+'.json')).read_bytes())
        print('Verified',key,flush=True)
    audits=json.loads((ts.EVIDENCE/'traces.json').read_text())
    moves=json.loads((ts.EVIDENCE/'exchange.json').read_text())
    assert set(audits)==set(moves)=={'freeinference','chutes','start_chutes','start_freeinference'}
    count=brute=other=0
    with TemporaryDirectory() as d:
        if not portable:
            oracle=build(compiler,d,'oracle')
            search=build(compiler,d,'exchange')
        for name in sorted(audits):
            a=ts.summary(name,audits[name])['groups']
            g=moves[name]['groups']
            length=a['8_all']['batches']+a['12_all']['batches']
            count+=length
            lines=None
            if not portable:
                # Compare the whole cost tensor, not only derived averages.
                with gzip.open(ts.EVIDENCE/(name+'.txt.gz'),'rb') as file:
                    raw=file.read()
                with gzip.open(ts.EVIDENCE/(name+'_costs.txt.gz'),'rb') as file:
                    assert subprocess.check_output([oracle],input=raw).replace(b'\r\n',b'\n')==file.read()
                out=subprocess.check_output([search],input=raw).replace(b'\r\n',b'\n')
                assert exchange.stats(name,BytesIO(out))==moves[name]
                lines=out.splitlines()
            selected={info['first_max_row'] for info in a.values()}
            selected.update(info['worst_index'] for info in g.values() if info['worst_index'])
            maxima=selected.copy()
            selected.update(Random(93727).sample(range(1,length+1),32))
            if name=='freeinference':
                selected.add(19930)
                maxima.add(19930)
            for i,(h,L),values in ts.read_rows(name,selected):
                assert reference.subset(h,L)==values,(name,i)
                assert Fraction(values[1],values[2])<=quickcheck.price(len(h))[0]
                alg=exchange.block_exchange(h,L)
                if lines is not None:
                    assert alg==tuple(map(int,lines[i-1].split()))
                if i in maxima and len(h)==8:
                    assert reference.direct(h,L)==values,(name,i)
                    brute+=1
                if name=='freeinference' and i==19930:
                    assert values==(312,1372,1365,315,1365,1365,1504) and alg[-1]==0
                    assert reference.score(h,L,(5,7,4,1,6,3,0,2))==(315,1365)
                other+=1
            print(name,length,'windows.',a['8_all']['penalty'],'positive 8-request penalties.',flush=True)
    assert count==219626
    print('PASS',count,'cost records,',other,'independent backward solutions,',brute,'full enumerations.')
    subprocess.run([sys.executable,'-B',str(Path(__file__).with_name('cache_replay.py')),
                    '--sample' if portable else '--full'],
                   env={**os.environ,'CXX':compiler},check=True)
    if portable:
        print('Portable mode. Skipped compiled oracle and complete exchange replay.')
    else:
        print('PASS all cost columns and one-percent schedule statistics rebuilt from geometry.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    p=ArgumentParser(description=__doc__)
    p.add_argument('--compiler',default=os.environ.get('CXX','g++'))
    p.add_argument('--portable',action='store_true')
    args=p.parse_args()
    run(args.compiler,args.portable)
