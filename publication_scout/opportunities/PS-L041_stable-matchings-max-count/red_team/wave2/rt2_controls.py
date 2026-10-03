"""PS-L041 red team wave 2: negative controls and listing comparison, driving rt2_dfs / rt2_heap."""
import subprocess, random, os, tempfile
D = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(D, '../../findings/F06_helix-family-odd-orders')
def rd(p):
    rows = [list(map(int, l.split())) for l in open(p) if l.strip() and not l.startswith('#')]
    n = rows[0][0]; return n, rows[1:n+1], rows[n+1:2*n+1]
def wr(n, A, B):
    fd, p = tempfile.mkstemp(suffix='.txt', dir=D); 
    with os.fdopen(fd, 'w') as f:
        f.write(f'{n}\n' + ''.join(' '.join(map(str, r)) + '\n' for r in A + B))
    return p
def run(b, p, *a): return subprocess.run([os.path.join(D, b), p, *a], capture_output=True, text=True).stdout
random.seed(20261003)
fails = 0
for n in (11, 13, 15, 17, 19):
    _, A, B = rd(f'{F}/instance_helix_n{n}.txt')
    p = wr(n, B, A); c = int(run('rt2_dfs', p)); os.remove(p)
    # transposed (rank-table) misreading: row i, column j = rank -> pref list = argsort
    def inv(P): return [[r.index(q) + 1 for q in range(1, n+1)] for r in P]
    p = wr(n, inv(A), inv(B)); ct = int(run('rt2_dfs', p)); os.remove(p)
    print(f'n={n}: role-swapped count {c}; rank-table misreading count {ct}')
for n in (11, 13):
    p = f'{F}/instance_helix_n{n}.txt'
    mine = set(run('rt2_dfs', p, 'dump').strip().split('\n'))
    listed = set(l.strip() for l in open(f'{F}/instance_helix_n{n}_stable_matchings.txt') if l.strip())
    ok = mine == listed; fails += not ok
    print(f'n={n}: own enumeration ({len(mine)}) == discovery listing ({len(listed)}): {ok}')
# mutants: swap two adjacent entries in a random row; compare pruned DFS with Heap brute force (n=9) / record change
for n, trials, brute in ((9, 40, True), (11, 30, False), (13, 30, False)):
    _, A, B = rd(f'{F}/instance_helix_n{n}.txt'); base = int(run('rt2_dfs', f'{F}/instance_helix_n{n}.txt'))
    changed = agree = 0; hist = []
    for _ in range(trials):
        A2 = [r[:] for r in A]; B2 = [r[:] for r in B]; R = random.choice([A2, B2]); r = random.choice(R)
        i = random.randrange(n-1); r[i], r[i+1] = r[i+1], r[i]
        p = wr(n, A2, B2); c = int(run('rt2_dfs', p))
        if brute:
            cb = int(run('rt2_heap', p).split()[0]); agree += (cb == c); fails += (cb != c)
        os.remove(p); changed += (c != base); hist.append(c)
    print(f'n={n}: {trials} adjacent-swap mutants, count changed in {changed}, max mutant count {max(hist)} (base {base})'
          + (f', DFS==brute in {agree}/{trials}' if brute else ''))
# identity-like trivial controls: all men same list, all women same list -> exactly 1 stable matching
for n in (11, 19):
    A = [list(range(1, n+1))]*n; B = [list(range(1, n+1))]*n; p = wr(n, A, B); c = int(run('rt2_dfs', p)); os.remove(p)
    print(f'n={n}: identical lists control -> {c} (expect 1)'); fails += (c != 1)
# Latin-type control: man i list = i, i+1, ...; woman j list = j+1, j+2, ... (cyclic); known small counts compared to brute
n = 7; A = [[(i+q) % n + 1 for q in range(n)] for i in range(n)]; B = [[(j+1+q) % n + 1 for q in range(n)] for j in range(n)]
p = wr(n, A, B); c1 = int(run('rt2_dfs', p)); c2 = int(run('rt2_heap', p).split()[0]); os.remove(p)
print(f'n=7 cyclic control: DFS {c1}, brute {c2}'); fails += (c1 != c2)
print('FAILS', fails)
