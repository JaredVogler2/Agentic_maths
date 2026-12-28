"""Exhaust every ordered strip allowed in RUNS.md for k=2,3."""

from itertools import product

if not __debug__:
    raise RuntimeError("Enable assertions")


def row(k, side, change, other):
    # Case-sensitive m,d are local majority and minority colors.
    b = '.' if change == 'B' else 'm'
    c = '.' if change == 'C' else 'm'
    if k == 2:
        data = {'AB': 'd'+b, 'BC': b+c, 'CA': c+'d'}
    else:
        data = {'AB': '.md', 'BC': 'dm'+c, 'CA': c+'d.'}
    result = data[side]
    return result.translate(str.maketrans('md','dm')) if other else result


def test(k, i, j):
    states = '-BC' if k == 2 else '-C'
    cases = 0
    for p,q in product(states, repeat=2):
        if i == j == 'AB' and p == q == 'B':
            continue
        if i != j and p == q == 'C':
            continue
        if i == j == ('BC' if k == 2 else 'CA') and 'C' in (p,q):
            continue
        a,b = dict(AB='mm', BC='md', CA='dm')[i]
        left = row(k,i,p,False)
        right = row(k,j,q,i == j != 'AB')[::-1]
        s = a+''.join(r+t for r,t in zip(left,right))+b
        assert len(s) == 2*k+2
        for t in range(2*k):
            assert {'m','d'} <= set(s[t:t+3]), (k,i,j,p,q,s,t)
        cases += 1
    return cases


pairs = ['AB/AB', 'BC/CA', 'CA/BC', 'BC/BC', 'CA/CA']
print('k', *pairs, 'cases', 'triples')
for k in (2,3):
    counts = [test(k, *pair.split('/')) for pair in pairs]
    print(k, *counts, sum(counts), 2*k*sum(counts))
