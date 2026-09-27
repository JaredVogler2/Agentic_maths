import sys, json, pickle
sys.path.insert(0, '.')
from typesys import *
mus = [int(a) for a in sys.argv[1].split(',')]
Ls = [int(a) for a in sys.argv[2].split(',')]
out = sys.argv[3]
lib = library(mus)
def log(s):
    print(s, flush=True)
alive, found = fixpoint(lib, Ls, 30.0, log)
pickle.dump((alive, found), open(out + '.pkl', 'wb'))
with open(out + '.txt', 'w') as f:
    for T in sorted(alive, key=lambda T: (-T[1], -len(T[0]))):
        L, res = found[T]
        f.write(f'{fmt_type(T)}  L={L}  ' + ' '.join(f'{k}{d}:{r}' + (f'[{fmt_type(U)}]' if U else '') for k, d, r, U in res) + '\n')
log('DONE')
