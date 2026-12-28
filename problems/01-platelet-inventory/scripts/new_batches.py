"""Paired simulation with unseen training streams and two fresh evaluation batches."""
import csv
import ctypes as ct
import itertools
from pathlib import Path
import subprocess
import sys
import tempfile
import numpy as np
from train_m8 import sample, streams, train

# The final two arrays are used only in scoring, never in fitting.
def batches(offset):
    a = streams(offset)
    a[-2] = np.vstack([sample([0]*100, k) for k in (29001, 39001)])
    a[-1] = np.vstack([np.random.RandomState(k).random((100,100,20))
                       for k in (29002, 39002)])
    return a

with tempfile.TemporaryDirectory() as tmp:
    lib = f'{tmp}/rollout.so'
    subprocess.run(['g++','-O3','-std=c++17','-shared','-fPIC',
                    str(Path(__file__).with_name('rollout.cpp')),'-o',lib],check=True)
    fn = ct.CDLL(lib).run
    fn.restype = None
    out = csv.writer(sys.stdout, lineterminator='\n')
    out.writerow(['setup','expiry','mult','offset','batch','original','repaired','delta','paired_se'])
    for offset in (600, 800, 1000):
        for case in itertools.product((10,100),(5,20,80),(0,1,2,4,8,16)):
            a,b = [train(fn,*case,offset,mode,stream_factory=batches)[-1] for mode in (0,1)]
            for k, start in enumerate([0,100],1):
                x,y = a[start:start+100],b[start:start+100]
                z = y-x
                out.writerow([*case,offset,k,*[f'{v:.8f}' for v in
                             (x.mean(), y.mean(), z.mean(), z.std(ddof=1)/10)]])
            sys.stdout.flush()
