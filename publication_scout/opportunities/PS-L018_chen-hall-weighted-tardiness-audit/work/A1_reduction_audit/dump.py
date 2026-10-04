import sys
from construct import *
def dump(jobs,P,ub):
    s=f"{len(jobs)} {P} {ub}\n"+"".join(f"{j['r']} {j['d']} {j['w']}\n" for j in jobs)
    return s
