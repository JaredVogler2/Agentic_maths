# Independent implementation of Theorem M, written only from the markdown document.
import sys
K = 45
def build(t):
    assert t >= 5 and t % 2 == 1 and t % 3 != 0
    h = (t - 1) // 2
    n = K * t
    P = lambda b, o: b * t + 1 + o
    classes = []  # list of point-lists
    tags = []
    # Z-type
    Z = [(0,31),(1,29),(2,32),(3,25),(5,28),(6,26),(12,41),(13,30),(16,42),(17,44),(18,43),(19,40)]
    for X, Y in Z:
        for j in range(t):
            classes.append([P(X, j), P(Y, (2*j+1) % t)]); tags.append(('Z', X, Y))
    # W-type: mirror of Z on (K-1-Y, K-1-X)
    for X, Y in [(9,27)]:
        Xp, Yp = K-1-Y, K-1-X
        for j in range(t):
            a, b = P(Xp, j), P(Yp, (2*j+1) % t)
            classes.append(sorted([n+1-a, n+1-b])); tags.append(('W', X, Y))
    # triples
    windows = []
    for S, D in [(20,16),(21,14),(22,12),(23,15),(24,13)]:
        for j in range(t):
            d = D*t - h + j
            s = P(S, (2*j) % t)
            classes.append([s-d, s, s+d]); tags.append(('T', S, D))
        windows.append(S+D)
    s_, e_ = min(windows), max(windows)
    assert sorted(windows) == list(range(s_, e_+1))
    # thirds pattern (computed from the definition, then closed forms checked)
    o = [ (2*j % t) + j - h for j in range(t)]
    lo = {x + t for x in o if x < 0}
    hi = {x - t for x in o if x >= t}
    k = (t - 1)//6 if t % 6 == 1 else (t - 5)//6
    if t % 6 == 1:
        assert lo == {h+1+3*i for i in range(k)} and hi == {1+3*i for i in range(k)}
        a1, a3 = h, t+h+1
    else:
        assert lo == {h+1+3*i for i in range(k+1)} and hi == {3*i for i in range(k+1)}
        a1, a3 = h+1, t+h
    B = (set(range(t)) - lo) | {x + t for x in hi}
    Tp = lo | {x + t for x in (set(range(t)) - hi)}
    assert B | Tp == set(range(2*t)) and not (B & Tp)
    sigma = {}
    for a, b in [(0,a1),(a1,t),(t,a3),(a3,2*t)]:
        for y in range(a, b):
            sigma[y] = a + b - 1 - y
    X = 14
    for x in range(2*t):
        y = sigma[x]
        if y in B:
            classes.append([P(X,0)+x, P(s_-1,0)+y]); tags.append(('A', 'B'))
        else:
            classes.append([P(X,0)+x, P(e_,0)+y]); tags.append(('A', 'T'))
    return n, h, classes, tags

def check(t):
    n, h, classes, tags = build(t)
    cover = [0]*(n+1)
    moduli = []
    for pts in classes:
        pts = sorted(pts)
        m = pts[1] - pts[0]
        assert m >= 2
        assert all(pts[i+1]-pts[i] == m for i in range(len(pts)-1)), pts
        a = pts[0] % m
        full = [x for x in range((a if a else m), n+1, m)]
        assert full == pts, (t, pts, full[:5])
        assert len(full) >= 2
        assert len(full) in (2, 3)
        for x in full: cover[x] += 1
        moduli.append(m)
    assert all(c == 1 for c in cover[1:]), t
    assert len(set(moduli)) == len(moduli), t
    assert sorted(moduli) == list(range(12*t-h, 31*t+h+1)), t
    assert len(classes) == 20*t
    return min(moduli), max(moduli)

if __name__ == '__main__':
    T = int(sys.argv[1]) if len(sys.argv) > 1 else 500
    cnt = 0
    for t in range(5, T+1):
        if t % 2 and t % 3:
            mn, mx = check(t)
            assert mn == (23*t+1)//2
            cnt += 1
    print("OK", cnt, "admissible t in [5,%d]" % T)
    # negative control: break one class and make sure the checker catches it
    import copy
