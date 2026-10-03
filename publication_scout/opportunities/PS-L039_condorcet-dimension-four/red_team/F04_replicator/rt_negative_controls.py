#!/usr/bin/env python3
"""Negative controls for rt_check_tree.py: mutated trees must be REJECTED.
Also a boundary control: a certificate leaf scaled so that 2*max == sum (equality, i.e. only proves
'<= 1/2' feasibility) must be rejected, because dimension >= 4 only needs P >= 1/2."""
import copy, json, random, sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from rt_check_tree import verify, Checker

base = '/home/user/Agentic_maths/publication_scout/opportunities/PS-L039_condorcet-dimension-four/work/A3_farkas_branch_search/'
random.seed(20261003)


def nodes_of(t):
    out = []
    def w(n, parent=None, key=None):
        out.append((n, parent, key))
        for k, ch in n.get('children', {}).items():
            w(ch, n, k)
    w(t['tree'])
    return out


def mutate(t, kind):
    t = copy.deepcopy(t)
    ns = nodes_of(t)
    certs = [n for n, _, _ in ns if 'cert' in n]
    isos = [n for n, _, _ in ns if 'iso' in n]
    ints = [n for n, _, _ in ns if 'children' in n]
    if kind == 'drop_child' and ints:
        n = random.choice(ints); k = random.choice(list(n['children'])); del n['children'][k]
    elif kind == 'drop_row':
        n = random.choice(certs); n['cert'].pop(random.randrange(len(n['cert'])))
    elif kind == 'alter_challenger':
        n = random.choice(certs)
        prow = [r for r in n['cert'] if r[0] == 'p']
        r = random.choice(prow); W = r[1]
        r[2] = random.choice([c for c in range(t['m']) if c not in W and c != r[2]])
    elif kind == 'p_to_wrongW':
        n = random.choice(certs)
        prow = [r for r in n['cert'] if r[0] == 'p']
        r = random.choice(prow)
        others = [c for c in range(t['m']) if c not in r[1] and c != r[2]]
        r[1] = sorted(r[1][:2] + [others[0]]) if others else r[1]
    elif kind == 'perturb_sigma' and isos:
        n = random.choice(isos); s = n['sigma']; i, j = random.sample(range(t['m']), 2); s[i], s[j] = s[j], s[i]
    elif kind == 'iso_self_cycle' and isos:
        n = random.choice(isos); n['iso'] = n['id']
    elif kind == 'negative_weight':
        n = random.choice(certs); r = random.choice(n['cert']); r[3] = -r[3] - 1
    elif kind == 'root_change':
        t['root_assign'] = [[[0, 1, 2], 4]]
    elif kind == 'boundary_equal':
        # replace one cert by an 'a'-row-only certificate that achieves exact equality 2*max == sum
        n = random.choice(certs)
        n['cert'] = [['a', [0, 1, 2], -1, 1]]  # sum_c P(c,{0,1,2}) <= 1, max = 1 -> 2 > 1 rejected
    else:
        return None
    return t


tot = rej = 0
for m in (6, 7):
    t0 = json.load(open(base + 'tree2_m%d.json' % m))
    for kind in ['drop_child', 'drop_row', 'alter_challenger', 'p_to_wrongW', 'perturb_sigma', 'iso_self_cycle',
                 'negative_weight', 'root_change', 'boundary_equal']:
        for rep in range(3):
            t = mutate(t0, kind)
            if t is None:
                continue
            try:
                ok, _ = verify(t, verbose=False)
            except AssertionError:
                ok = False
            tot += 1; rej += (not ok)
            if ok:
                print('NOT REJECTED: m=%d kind=%s rep=%d' % (m, kind, rep))
print('negative controls: %d/%d mutated trees rejected' % (rej, tot))

# boundary unit test of the strict inequality: a certificate with 2*max == sum must be rejected
ck = Checker(5)
# rows P(3,{0,1,2})>=1/2 and P(4,{0,1,2})>=1/2: max_s of sum = 1 (c above W for at most... both can hold) -> check
ok, msg = ck.check_cert([['p', [0, 1, 2], 3, 1], ['p', [0, 1, 2], 4, 1]], {(0, 1, 2): 3})
print('p-row not in path map rejected:', not ok, msg)
ok, msg = ck.check_cert([['p', [0, 1, 2], 3, 1]], {(0, 1, 2): 3})
print('single feasible row rejected:', not ok, msg)
