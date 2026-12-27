"""Reuse train_m8.run interface on all 36 settings at one seed offset."""
import ctypes as ct
from itertools import product
from pathlib import Path
import subprocess,sys,tempfile
from train_m8 import main
with tempfile.TemporaryDirectory() as tmp:
    lib=f'{tmp}/rollout.so'
    subprocess.run(['g++','-O3','-std=c++17','-shared','-fPIC',str(Path(__file__).with_name('rollout.cpp')),'-o',lib],check=True)
    run=ct.CDLL(lib).run
    run.restype=None
    main(run,product((10,100),(5,20,80),(0,1,2,4,8,16)),[int(sys.argv[1])],sys.argv[2])
