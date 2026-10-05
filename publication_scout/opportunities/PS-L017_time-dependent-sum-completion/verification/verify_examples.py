"""Definition-level re-check of S1 (Gawiejnowicz & Kurc 2020) Examples 1-5, in exact integers, using only pdef.py.
Published data are transcribed from S1 Sec. 6 (literature/gk2020_fulltext_pdftotext.txt). Example 2's "a◦ = (15, 13,
..., 2)" is read as (15, 14, ..., 2) (|P(a◦)| = 14! printed). Values printed to 7 significant digits (Ex. 4, 5) are
compared at that precision; the others exactly.
Negative controls: every transposition of every published optimal sequence must be strictly worse; the published value
+1 must be rejected; a mutated V_II test (strict inequalities / shifted index) must change at least one count.
"""
from itertools import combinations
from pdef import total_completion, brute_force, v_shapes, in_V_II, cond17_18, is_v_shaped

EX = [
    dict(name='Example 1', a=[10, 9, 8, 7, 6, 5, 4, 3, 2], VI=128, VII=20, val=473945, sig=None,
         opt=[[10, 9, 6, 5, 2, 3, 4, 7, 8], [10, 8, 7, 4, 3, 2, 5, 6, 9]]),
    dict(name='Example 2', a=list(range(16, 1, -1)), VI=8192, VII=1066, val=1511666077882, sig=None,
         opt=[[16, 15, 12, 11, 8, 7, 4, 3, 2, 5, 6, 9, 10, 13, 14], [16, 14, 13, 10, 9, 6, 5, 2, 3, 4, 7, 8, 11, 12, 15]]),
    dict(name='Example 3', a=list(range(17, 1, -1)), VI=16384, VII=2060, val=23947081624255, sig=None,
         opt=[[17, 16, 13, 12, 9, 8, 5, 4, 2, 3, 6, 7, 10, 11, 14, 15], [17, 15, 14, 11, 10, 7, 6, 3, 2, 4, 5, 8, 9, 12, 13, 16]]),
    dict(name='Example 4', a=[97, 92, 87, 82, 65, 45, 37, 32, 28, 27, 26, 22, 19, 14, 3], VI=8192, VII=1214,
         val='8.022563e20', sig=7,
         opt=[[97, 92, 65, 45, 28, 27, 19, 14, 3, 22, 26, 32, 37, 82, 87], [97, 87, 82, 37, 32, 26, 22, 3, 14, 19, 27, 28, 45, 65, 92]]),
    dict(name='Example 5', a=[95, 90, 82, 77, 75, 72, 70, 68, 62, 60, 56, 41, 29, 26, 20, 12], VI=16384, VII=3380,
         val='2.311223e25', sig=7,
         opt=[[95, 90, 75, 70, 62, 60, 29, 26, 12, 20, 41, 56, 68, 72, 77, 82], [95, 82, 77, 72, 68, 56, 41, 20, 12, 26, 29, 60, 62, 70, 75, 90]]),
]


def matches(v, pub, sig):
    if sig is None:
        return v == pub
    return f"{v:.{sig - 1}e}".replace('e+', 'e') == pub


def in_V_II_mutated(a):  # negative control: index-shifted (17): second sum from i = m+1 with products from k = m+1
    if not is_v_shaped(a):
        return False
    m, D17, N18 = cond17_18(a)
    n = len(a); A = lambda k: a[k - 1]
    P = lambda lo, hi: __import__('math').prod(A(k) for k in range(lo, hi + 1))
    D17s = sum(P(j, m - 1) for j in range(1, m)) - sum(P(m + 1, i) for i in range(m + 1, n + 1))
    return 1 < m < n and D17s >= 0 and N18 <= 0


nobj = nmut = 0
all_ok = True
vii_mut_differs = False
for e in EX:
    a = e['a']; mx = max(a); rest = [x for x in a if x != mx]
    best, opts, nV, nVII, nVIIm = None, [], 0, 0, 0
    for s in v_shapes(rest):
        nV += 1; nobj += 1
        v = total_completion([mx] + s)
        if best is None or v < best: best, opts = v, [s]
        elif v == best: opts.append(s)
        nVII += in_V_II(s); nVIIm += in_V_II_mutated(s)
    ok = (nV == e['VI'] and nVII == e['VII'] and matches(best, e['val'], e['sig']) and len(opts) == 2
          and sorted([mx] + s for s in opts) == sorted(e['opt'])
          and all(total_completion(q) == best for q in e['opt']))
    vii_mut_differs |= (nVIIm != nVII)
    # negative controls
    ok &= not matches(best + 1, e['val'], None) if e['sig'] is None else True
    for q in e['opt']:
        for i, j in combinations(range(len(q)), 2):
            r = list(q); r[i], r[j] = r[j], r[i]
            nmut += 1
            if total_completion(r) <= best:
                ok = False
                print('  mutant not rejected', e['name'], i, j)
    all_ok &= ok
    print(f"{e['name']}: N={len(a)} |V_I|={nV} |V_II|={nVII} (published {e['VII']}) opt={best} (published {e['val']}) "
          f"#optimal V-shapes={len(opts)} published sequences optimal={all(total_completion(q) == best for q in e['opt'])} "
          f"-> {'OK' if ok else 'MISMATCH'}")
bv, barg, cnt = brute_force(EX[0]['a'])
print(f"Example 1 brute force over all {cnt} orders: opt={bv}, #optimal orders={len(barg)}, equal to published pair: "
      f"{sorted(map(list, barg)) == sorted(EX[0]['opt'])}")
all_ok &= bv == EX[0]['val'] and sorted(map(list, barg)) == sorted(EX[0]['opt'])
print(f"objects_evaluated={nobj + cnt} transposition_mutants_rejected={nmut} mutated_VII_test_changes_a_count={vii_mut_differs}")
print('ALL_EXAMPLES_REPRODUCED' if all_ok and nobj > 0 and nmut > 0 and vii_mut_differs else 'FAILURE')
