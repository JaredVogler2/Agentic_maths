"""Greatest fixed point with sound drops: a type is dropped only when CP-SAT *proves* (INFEASIBLE) that it has no
template over the currently alive types for every L in the list. UNKNOWN keeps the type alive (retried with a longer
limit). Output: fp_exact.txt (survivors with one template each) and fp_exact.log (every drop with its statuses)."""
import sys, pickle, time
sys.path.insert(0, '.')
import importlib; _mod = importlib.import_module(sys.argv[2] if len(sys.argv) > 2 else "typesys"); template = _mod.template; fmt_type = _mod.fmt_type; library = _mod.library
from multiprocessing import Pool

mus = [2, 3, 4, 5, 6]
OUT = sys.argv[3] if len(sys.argv) > 3 else "fp_exact"
Ls = [int(a) for a in sys.argv[1].split(',')] if len(sys.argv) > 1 else [12, 36, 72]
lib = library(mus)

def job(args):
    T, cand, tl = args
    sts = []
    for L in Ls:
        st, res = template(T, cand, L, tl)
        sts.append(st)
        if st == 'SAT':
            return T, 'SAT', (L, res), sts
    return T, ('UNSAT' if all(s == 'UNSAT' for s in sts) else 'UNKNOWN'), None, sts

def main():
    alive = set(lib); found = {}
    tl = float(sys.argv[4]) if len(sys.argv) > 4 else 20.0
    rnd = 0
    log = open(OUT + '.log', 'w')
    with Pool(4) as pool:
        while True:
            rnd += 1
            todo = [T for T in alive if not (T in found and all(U in alive for (_, _, _, U) in found[T][1] if U))]
            if not todo:
                break
            cand = sorted(alive, key=lambda T: (T[-1], sorted(T[0])))
            unknown = []
            drops = []
            for T, st, r, sts in pool.imap_unordered(job, [(T, cand, tl) for T in todo], chunksize=1):
                if st == 'SAT':
                    found[T] = r
                elif st == 'UNSAT':
                    drops.append(T)
                    log.write(f'round {rnd}: drop {fmt_type(T)} statuses {sts}\n'); log.flush()
                else:
                    found.pop(T, None)
                    unknown.append(T)
            for T in drops:
                alive.discard(T); found.pop(T, None)
            log.write(f'round {rnd} done: todo {len(todo)} drops {len(drops)} unknown {len(unknown)} alive {len(alive)} tl {tl}\n'); log.flush()
            if not drops:
                if not unknown:
                    break
                tl *= 3
                if tl > 600:
                    log.write('giving up on unknowns: ' + '; '.join(fmt_type(T) for T in unknown) + '\n')
                    break
    pickle.dump((alive, found), open(OUT + '.pkl', 'wb'))
    with open(OUT + '.txt', 'w') as f:
        for T in sorted(alive, key=lambda T: (-T[-1], -len(T[0]))):
            if T in found:
                L, res = found[T]
                f.write(f'{fmt_type(T)}  L={L}  ' + ' '.join(f'{k}{d}:{r}' + (f'[{fmt_type(U)}]' if U else '') for k, d, r, U in res) + '\n')
            else:
                f.write(f'{fmt_type(T)}  UNDECIDED\n')
    log.write('DONE\n')

if __name__ == '__main__':
    main()
