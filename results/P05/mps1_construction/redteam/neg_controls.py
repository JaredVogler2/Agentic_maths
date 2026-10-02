import indep_check as ic
src = open('indep_check.py').read()
def run_variant(name, old, new, ts=(5,7,11,13)):
    s = src.replace(old, new, 1)
    assert s != src, name
    g = {'__name__': 'v'}
    exec(s, g)
    res = []
    for t in ts:
        try: g['check'](t); res.append((t,'PASS'))
        except AssertionError as e: res.append((t,'FAIL'))
    print(name, res)
run_variant('wrong cuts t%6==1 swapped', 'a1, a3 = h, t+h+1', 'a1, a3 = h+1, t+h')
run_variant('pi=2j instead of 2j+1', 'P(Y, (2*j+1) % t)]); tags', 'P(Y, (2*j) % t)]); tags')
run_variant('absorber X=13', 'X = 14', 'X = 13')
run_variant('triple (22,12)->(22,11)', '(22,12)', '(22,11)')
run_variant('W as plain Z', 'classes.append(sorted([n+1-a, n+1-b]))', 'classes.append([P(X,j),P(Y,(2*j+1)%t)])')
