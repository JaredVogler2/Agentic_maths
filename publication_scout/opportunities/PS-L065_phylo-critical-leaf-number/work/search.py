"""Search for defining sets of ceil((n-3)/(r-1)) r-state characters for every binary tree shape with n leaves.

Characters are taken as chi_B (components of T - B) for blocks B of internal edges, |B| <= r-1 (WLOG, see
verification/SPEC.md).  Positive certificates: 5-point quartet closure of Q(C) equals Q(T) (sound).  For trees where
random search fails, the tight case (m(r-1) = n-3) is searched exhaustively over all partitions into matchings of
size r-1, with closure failures resolved by the exact SAT check.

usage: python3 search.py r n [tries] [seed] [exhaustive_if_tight(0/1)]
writes results/r{r}_n{n}.jsonl (one line per shape) and a summary line.
"""
import sys, json, time, random, pickle, itertools, os
sys.setrecursionlimit(10000)
import numpy as np
from phylo import TreeData, all_shapes, sat_alternative, canon


def adjacent(e, f):
    return len(set(e) & set(f)) > 0


def random_partition(ie, m, cap, rng, attempts=200):
    for _ in range(attempts):
        order = ie[:]; rng.shuffle(order)
        blocks = [[] for _ in range(m)]
        ok = True
        for e in order:
            cand = [i for i in range(m) if len(blocks[i]) < cap and not any(adjacent(e, f) for f in blocks[i])]
            if not cand:
                ok = False; break
            # prefer blocks with fewest edges within distance 2 (spread edges out)
            rng.shuffle(cand)
            blocks[rng.choice(cand)].append(e)
        if ok:
            return blocks
    return None


def closure_defines(td, blocks):
    labs = [td.char_from_edges(B) for B in blocks if B]
    known = td.quartets_of_chars(labs)
    # consistency: every 2+2 pattern of a convex character is T's resolution (checked via convexity)
    cl = td.closure(known)
    return bool(cl.all()), known


def tight_partitions(ie, k):
    """All unordered partitions of ie into blocks of size exactly k, each a matching."""
    ie = list(ie)
    def rec(rest):
        if not rest:
            yield []
            return
        e0 = rest[0]
        others = [f for f in rest[1:] if not adjacent(e0, f)]
        for comb in itertools.combinations(others, k - 1):
            if any(adjacent(a, b) for a, b in itertools.combinations(comb, 2)):
                continue
            blk = [e0, *comb]
            remaining = [f for f in rest[1:] if f not in comb]
            for p in rec(remaining):
                yield [blk] + p
    return rec(ie)


def main():
    r, n = int(sys.argv[1]), int(sys.argv[2])
    tries = int(sys.argv[3]) if len(sys.argv) > 3 else 200
    seed = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    exh = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    m = -(-(n - 3) // (r - 1))
    tight = m * (r - 1) == n - 3
    rng = random.Random(seed)
    sample = int(sys.argv[6]) if len(sys.argv) > 6 else 0
    targeted = len(sys.argv) > 7 and sys.argv[7] == 'targeted'
    pk = f'targeted_n{n}.pkl' if targeted else next((f'shapes_upto{k}.pkl' for k in range(n, 30) if os.path.exists(f'shapes_upto{k}.pkl')), '')
    S = (pickle.load(open(pk, 'rb')) if os.path.exists(pk) else all_shapes(n)) if (not sample or targeted) else None
    shapes = S[n] if (not sample or targeted) else None
    if sample and not targeted:
        # uniform random labelled unrooted binary trees (uniform edge choice at each leaf insertion), seed-controlled
        from phylo import attach, edges
        srng = random.Random(1000 + seed)
        shapes = []
        for _ in range(sample):
            t = [[3], [3], [3], [0, 1, 2]]
            for k in range(3, n):
                t = attach(t, k, srng.choice(edges(t)))
            shapes.append(t)
    os.makedirs('results', exist_ok=True)
    out = open(f'results/r{r}_n{n}' + (('_targeted' if targeted else f'_sample{sample}_s{seed}') if sample else '') + '.jsonl', 'w')
    t0 = time.time(); nd = 0; nund = 0; nunk = 0
    for si, adj in enumerate(shapes):
        td = TreeData(adj, n)
        found = None; k = 0
        for k in range(1, tries + 1):
            blocks = random_partition(td.ie, m, r - 1, rng)
            if blocks is None:
                continue
            ok, _ = closure_defines(td, blocks)
            if ok:
                found = blocks; break
        rec = {'shape': si, 'canon': canon(adj, n), 'r': r, 'n': n, 'm': m}
        if found:
            rec.update(status='DEFINABLE', tries=k, blocks=[[list(e) for e in B] for B in found]); nd += 1
        elif tight and exh:
            # exhaustive over all tight partitions
            cnt = 0; cnt_sat = 0; status = 'NOT_DEFINABLE'
            for p in tight_partitions(td.ie, r - 1):
                cnt += 1
                ok, known = closure_defines(td, p)
                if ok:
                    status = 'DEFINABLE'; rec['blocks'] = [[list(e) for e in B] for B in p]; break
                alt = sat_alternative(td, known)
                cnt_sat += 1
                if alt is None:
                    status = 'DEFINABLE'; rec['blocks'] = [[list(e) for e in B] for B in p]; rec['via'] = 'SAT'; break
            rec.update(status=status, partitions_checked=cnt, sat_calls=cnt_sat)
            if status == 'DEFINABLE': nd += 1
            else: nund += 1
        else:
            rec.update(status='UNRESOLVED', tries=tries); nunk += 1
        out.write(json.dumps(rec) + '\n'); out.flush()
    summ = dict(r=r, n=n, m=m, tight=tight, shapes_checked=len(shapes), definable=nd, not_definable=nund,
                unresolved=nunk, tries=tries, seed=seed, sample=sample, seconds=round(time.time() - t0, 1))
    print(json.dumps(summ))
    with open('results/summary.jsonl', 'a') as f:
        f.write(json.dumps(summ) + '\n')


if __name__ == '__main__':
    main()
