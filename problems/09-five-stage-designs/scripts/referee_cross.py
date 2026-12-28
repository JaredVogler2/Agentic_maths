"""Independently replay each tilted bound using the earlier exact search."""
from mixture import SUPPORT, calendars, check_decisions, forward, parameters
from referee import SWAP

if not __debug__:
    raise SystemExit('Enable Python assertions')

for (h, M), sup in SUPPORT.items():
    w, v, A, B=parameters(h, sup)
    k, t, c, _=SWAP[M]
    alt=list(sup)
    alt[k-1]=(t, c)
    w1, v1, A1, B1=parameters(h, alt)
    delta=v1-v
    e, a, b=zip(*(forward(h, *d) for d in sup))
    for i in range(3):
        det=a[i-1]*b[i-2]-a[i-2]*b[i-1]
        u=A+delta*(b[i-2]-b[i-1])/det
        V=B+delta*(a[i-1]-a[i-2])/det
        assert min(u, V)>0
        if i == k-1:
            assert (A1, B1) == (u, V)
        found=set()
        for n in range(M, 4,-1):
            result=calendars(h, n, u, V, v1)
            if result is None:
                break
            found.update(result)
        for j, d in enumerate(sup):
            check_decisions(h, *d, u, V, v1-(delta/w[i] if j==i else 0))
        expected=set(d[0] for d in sup)
        if i==k-1:
            expected.add(t)
            check_decisions(h, t, c, u, V, v1)
        assert found==expected
        print(M, i+1, len(found), "PASS", flush=True)
