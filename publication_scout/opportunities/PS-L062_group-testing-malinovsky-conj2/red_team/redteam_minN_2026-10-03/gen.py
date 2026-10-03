"""Instance generators for gscan. All p = k/M strictly inside (1-1/sqrt2, (3-sqrt5)/2), checked exactly:
k/M > 1-1/sqrt2  <=>  (M-k)^2*2 < M^2 ... i.e. q < 1/sqrt2 <=> 2 (M-k)^2 < M^2;
k/M < (3-sqrt5)/2 <=> q > (sqrt5-1)/2 <=> 2(M-k)+M > sqrt5 M... we use: p<(3-sqrt5)/2 <=> (3M-2k)^2 > 5 M^2 with 3M-2k>0."""
import sys, itertools, random

def inside(k, M):
    q = M - k
    return 2 * q * q < M * M and (3 * M - 2 * k) > 0 and (3 * M - 2 * k) ** 2 > 5 * M * M

def grid(M, step_k=1):
    return [k for k in range(1, M) if inside(k, M) and k % step_k == 0]

def emit(M, ks):
    assert all(inside(k, M) for k in ks)
    print(M, len(ks), *ks)

mode = sys.argv[1]
if mode == 'full':            # all multisets of size N from grid values (k/M), plus optional extra boundary values
    M, N = int(sys.argv[2]), int(sys.argv[3]); step = int(sys.argv[4])
    vals = [k for k in grid(M) if k % step == 0]
    extra = [int(x) for x in sys.argv[5].split(',')] if len(sys.argv) > 5 else []
    vals = sorted(set(vals + extra))
    for c in itertools.combinations_with_replacement(vals, N): emit(M, c)
elif mode == 'twothree':      # two- and three-valued vectors (all compositions)
    M, N, step, nv = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
    vals = [k for k in grid(M) if k % step == 0]
    for vs in itertools.combinations(vals, nv):
        for comp in itertools.product(range(1, N), repeat=nv):
            if sum(comp) != N: continue
            ks = []
            for v, c in zip(vs, comp): ks += [v] * c
            emit(M, ks)
elif mode == 'random':
    M, N, cnt, seed = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
    rnd = random.Random(seed); g = grid(M)
    for _ in range(cnt): emit(M, [rnd.choice(g) for _ in range(N)])
elif mode == 'pattern':       # j units at a, N-j units at b, all ordered pairs a != b on the grid
    M, N, step = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    js = [int(x) for x in sys.argv[5].split(',')]
    vals = [k for k in grid(M) if k % step == 0]
    for j in js:
        for a in vals:
            for b in vals:
                if a != b: emit(M, [a] * j + [b] * (N - j))
