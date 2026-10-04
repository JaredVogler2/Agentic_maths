"""Independent exact check (pdef only) of non-optimal local optima for S1's suggested cyclic-shift descent (S1 Sec. 7).

Neighbourhoods of a schedule (a_0, a_1..a_n) with a_0 = max fixed:
  FLIP : the V-shape-preserving cyclic shifts a(a_r <- a_q) / a(a_r -> a_q) with m-conjugated indices = move one
         non-minimal element to its sorted slot in the other branch (n-1 neighbours);
  INS  : every cyclic shift a(a_r <- a_q), a(a_r -> a_q) for 1 <= r < q <= n (move one element anywhere), V-shaped or not;
  SWAP : every transposition.
For each instance the script enumerates all V-shapes, finds the global optimum, and lists the V-shapes that are local
optima for FLIP but not globally optimal; it then reports which of those are also INS- and SWAP-local optima.
Negative control: the global optimum must itself be a local optimum for all three (else the neighbourhood code is wrong),
and a deliberately non-local V-shape (the sorted, monotone one) must be rejected.
"""
from pdef import total_completion, v_shapes

INSTANCES = [list(range(10, 1, -1)),                       # S1 Example 1 (regular, N = 9)
             [97, 92, 87, 82, 65, 45, 37, 32, 28, 27, 26, 22, 19, 14, 3]]  # S1 Example 4 (N = 15)


def F(mx, s):
    return total_completion([mx] + list(s))


def flip_nbrs(s):
    mn = min(s); m = s.index(mn)
    L, R = s[:m], s[m + 1:]
    for x in L:
        L2 = [y for y in L if y != x]; R2 = sorted(R + [x])
        yield L2 + [mn] + R2
    for x in R:
        R2 = [y for y in R if y != x]; L2 = sorted(L + [x], reverse=True)
        yield L2 + [mn] + R2


def ins_nbrs(s):
    n = len(s)
    for i in range(n):
        for j in range(n):
            if i != j:
                t = list(s); x = t.pop(i); t.insert(j, x); yield t


def swap_nbrs(s):
    n = len(s)
    for i in range(n):
        for j in range(i + 1, n):
            t = list(s); t[i], t[j] = t[j], t[i]; yield t


def is_local(mx, s, nb):
    v = F(mx, s)
    return all(F(mx, t) >= v for t in nb(s))


total_checked = 0
for a in INSTANCES:
    mx = max(a); rest = [x for x in a if x != mx]
    vs = list(v_shapes(rest)); total_checked += len(vs)
    vals = {tuple(s): F(mx, s) for s in vs}
    opt = min(vals.values())
    optimal = [s for s in vs if vals[tuple(s)] == opt]
    assert all(is_local(mx, s, flip_nbrs) and is_local(mx, s, ins_nbrs) and is_local(mx, s, swap_nbrs) for s in optimal)
    mono = sorted(rest, reverse=True)
    assert not is_local(mx, mono, swap_nbrs)  # negative control
    bad = [s for s in vs if vals[tuple(s)] > opt and is_local(mx, s, flip_nbrs)]
    bad_ins = [s for s in bad if is_local(mx, s, ins_nbrs)]
    bad_swap = [s for s in bad if is_local(mx, s, swap_nbrs)]
    worst = max(bad, key=lambda s: vals[tuple(s)]) if bad else None
    print(f"N={len(a)} V-shapes={len(vs)} opt={opt} #FLIP-local non-optimal={len(bad)} of which INS-local={len(bad_ins)} "
          f"SWAP-local={len(bad_swap)}")
    if worst:
        print(f"   worst FLIP-local: {[mx] + worst} value={vals[tuple(worst)]} ratio-1={float(vals[tuple(worst)] / opt - 1):.4e}")
    if bad_ins:
        w = max(bad_ins, key=lambda s: vals[tuple(s)])
        print(f"   worst INS-local non-optimal: {[mx] + w} value={vals[tuple(w)]} ratio-1={float(vals[tuple(w)] / opt - 1):.4e}")
print(f"V_shapes_checked={total_checked}")
