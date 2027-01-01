"""Finite checks of the unrestricted read-once inspection argument in FULL.md.

Exhaustive input assignments for synthetic grouped formulas. Integer probability
masses, rational exponential upper/lower bounds, and independent direct checks
using natural logarithms. The final stress scans use floating point as noted.
"""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from math import exp, isclose, log, prod, sqrt
import json

D = 64
B = F(1, 64)


def bits(mask):
    while mask:
        x = mask & -mask
        yield x.bit_length() - 1
        mask -= x


def band(k):
    return 1 << (k.bit_length() - 1) if k else 0


def close(a, b):
    assert isclose(a, b, rel_tol=2e-10, abs_tol=1e-12), (a, b)


def bounded(a, b):
    assert a <= b * (1 + 2e-10) + 1e-12, (a, b)


class Tree:
    """Nodes are postordered. The private group, if any, has the node's ID."""
    def __init__(self, spec):
        self.tag, self.child, self.own, self.below = [], [], [], []
        self.n = 0
        self.parameter = 1 << 16
        self.root = self.add(spec)
        self.size = self.root + 1
        self.nodes = range(self.size)
        self.groups = tuple(i for i in self.nodes if self.own[i])
        self.parent = {i: v for v in self.nodes for i in self.child[v]}
        self.words = {}
        for v in reversed(self.nodes):
            self.words[v] = () if v == self.root else self.words[self.parent[v]] + (v,)
        self.evaluate = lru_cache(None)(self.evaluate)
        self.search = lru_cache(None)(self.search)
        self.proof = lru_cache(None)(self.proof)
        assert self.n <= 12

    def add(self, spec):
        tag, *sub = spec
        children = tuple(self.add(t) for t in sub)
        assert tag in "xrs@aobgh"
        if tag == 'a':
            assert len(children) == 2
        if tag == 'o':
            assert len(children) >= 2 and all(self.tag[i] != 'o' for i in children)
        count = 2 if tag in 'rsgh' else int(tag in 'xb')
        own = ((1 << count) - 1) << self.n
        self.n += count
        below = own + sum(self.below[i] for i in children)
        if tag == '@':
            below = self.parameter
        self.tag.append(tag)
        self.child.append(children)
        self.own.append(own)
        self.below.append(below)
        return len(self.tag) - 1

    def value(self, v, row, y):
        """Terminal x/r/s or connector b/g/h, with the continuing bit y."""
        tag, own = self.tag[v], self.own[v]
        if tag == '@':
            return bool(row & self.parameter)
        if tag in 'xr':
            return bool(row & own)
        if tag == 's':
            return (row & own) == own
        z = bool(row & (own & -own))
        t = bool(row & (own ^ (own & -own)))
        if tag == 'g':
            return z or (t and y)
        if tag == 'h':
            return t and (z or y)
        return z and y

    def evaluate(self, row):
        out = []
        for v in self.nodes:
            t, kids = self.tag[v], self.child[v]
            if t == 'o':
                y = any(out[i] for i in kids)
            elif t == 'a':
                y = all(out[i] for i in kids)
            else:
                y = self.value(v, row, out[kids[0]] if kids else False)
            out.append(y)
        return out

    def search(self, row, mode):
        """Only observed bits determine the next query and report."""
        seen, yes, order = 0, 0, []
        param = self.below[-1] & self.parameter
        while True:
            if self.evaluate(yes)[-1]:
                return order, yes, 0
            if (param and self.evaluate(yes | param)[-1] and
                    (mode == 0 or (yes.bit_count() + len(order)) % 3 == 1)):
                return order, yes, 1
            if len(order) == self.n or (mode == 2 and len(order) > self.n // 2):
                break
            pool = tuple(bits(((1 << self.n) - 1) ^ seen))
            offset = (0 if mode == 0 else
                      (len(order) + 3 * yes.bit_count() + self.n // 2) % len(pool))
            bit = 1 << pool[offset]
            seen |= bit
            yes |= bit & row
            order.append(bit)
        return order, yes, int(bool(param)) if self.evaluate(yes | param)[-1] else -1

    def proof(self, yes, y):
        # Drop redundant observed ones, allowing the parameter itself to drop.
        proof = yes | (self.parameter if y else 0)
        for j in bits(proof):
            if self.evaluate(proof ^ (1 << j))[-1]:
                proof ^= 1 << j
        assert self.evaluate(proof)[-1]
        return proof

    def expose(self, row, mask):
        """Direct one-group completions, compared to open-link propagation."""
        base = row & (mask | self.parameter)
        cert = self.evaluate(base)
        opp = [0] * self.size
        for w in self.groups:
            completed = self.evaluate(base | (row & self.own[w]))
            for v in self.nodes:
                if not cert[v] and completed[v]:
                    opp[v] |= 1 << w
        opened = [False] * self.size
        for v in self.nodes:
            tag, kids = self.tag[v], self.child[v]
            expected = 0
            for i in kids:
                if tag == 'o':
                    opened[i] = not any(cert[j] for j in kids if i != j)
                elif tag == 'a':
                    opened[i] = all(cert[j] for j in kids if i != j)
                else:
                    opened[i] = not self.value(v, base, False) and self.value(v, base, True)
                if opened[i]:
                    expected |= opp[i]
            if self.own[v] and not cert[v]:
                if self.value(v, row, cert[kids[0]] if kids else False):
                    expected |= 1 << v
            assert opp[v] == expected
        return base, cert, opp, opened

    def misses(self, proof, base):
        used, missed = 0, 0
        for w in self.groups:
            if self.own[w] & proof:
                used |= 1 << w
                kids = self.child[w]
                cont = bool(kids and (self.below[kids[0]] & proof))
                assert self.value(w, proof, cont)
                if not self.value(w, base, cont):
                    missed |= 1 << w
        return used, missed


def process(tree, mask, nums, par, mode, tally):
    nodes, children, parent = tree.nodes, tree.child, tree.parent
    root, edges = tree.root, range(tree.root)
    total = D ** tree.n
    tally["settings"] += 1
    rows = []
    hist = [Counter() for v in nodes]
    passages = Counter()
    paid = 0
    for raw in range(1 << tree.n):
        mass = prod(a if raw & (1 << j) else D-a for j, a in enumerate(nums))
        row = raw | (tree.parameter if par else 0)
        base, cert, opp, op = tree.expose(row, mask)
        counts = tuple(o.bit_count() for o in opp)
        for v in nodes:
            hist[v][(-1 if cert[v] else counts[v])] += mass
        for i in edges:
            passages[i] += op[i] * mass
        order, yes, report = tree.search(raw, mode)
        paid += mass * len(order)
        rows.append((mass, base, counts, opp, op, order, yes, report))
    tally["assignments"] += len(rows)
    tally["direct_group_completions"] += len(rows) * len(tree.groups)
    assert all(sum(h.values()) == total for h in hist)
    q = [F(total - h[-1], total) for h in hist]
    p = [F(passages[i], total) for i in edges]
    c = [1-r for r in q]
    ks = [1 << j for j in range(len(tree.groups).bit_length())]
    H = {(v, k): F(sum(z for j, z in hist[v].items() if j >= k), total)
         for v in nodes for k in ks}
    s = {(v, k): H[v, k]/q[v] if q[v] else F(0) for v in nodes for k in ks}
    lam = {v: sum(s[i, 1] for i in children[v]) for v in nodes if tree.tag[v] == 'o'}
    g, r, retained = {}, {}, {}
    u, d, length, score = [0.0]*root, [0.0]*root, [0.0]*root, {}
    for i in edges:
        v = parent[i]
        tag = tree.tag[v]
        for k in ks:
            g[i, k] = (1-p[i]) * (s[i, k] if tag == 'a' else H[i, k])
        score[i] = g[i, 1] + (lam[v]-s[v, 1] if tag == 'o' else 0)
        if tag == 'o':
            assert p[i] == prod(q[j] for j in children[v] if j != i)
        if tag == 'a':
            assert p[i] == prod(c[j] for j in children[v] if j != i)
        retained[i] = not (tag == 'o' and p[i] < F(1,16) and c[i]**2 < p[i])
        if p[i] * H[i, 1]:
            r[i] = p[i] * H[i, 1] / H[v, 1]
            d[i] = -log(p[i])
            if tag == 'o':
                r[i] *= s[v, 1] / lam[v]
                assert r[i] == s[i, 1] / lam[v]
                u[i] = log(lam[v] / s[v, 1])
            length[i] = -log(r[i])
    assert all(sum(r.get(i, 0) for i in children[v]) <= 1 for v in nodes)

    all_paths, chains = Counter(), Counter()
    first, closed, Q, Qp, QpK, heavy, used_weight = (Counter() for _ in range(7))
    bands = Counter()
    for mass, base, counts, opp, op, order, yes, report in rows:
        # Each path or chain ending at a fixed node has a deterministic charge.
        path_end = {}
        for v in nodes:
            for w in bits(opp[v]):
                all_paths[v, w, counts[v]] += mass
            k = band(counts[v])
            if not k:
                continue
            next_nodes = [i for i in children[v] if op[i] and counts[i] >= k]
            assert len(next_nodes) <= 1
            if next_nodes:
                i = next_nodes[0]
                assert band(counts[i]) == k
                path_end[v] = path_end[i]
            else:
                path_end[v] = v
                if k > 1:
                    tally["internal_band_starts_" + tree.tag[v]] += 1
            chains[v, path_end[v], k] += mass
            if tree.tag[v] in 'gh' and opp[v] & (1 << v) and counts[v] > 1:
                tally["connector_simultaneous_opportunities"] += 1

        seen_edge, late, failures = set(), 0, 0
        for v in nodes:
            kids = children[v]
            if not kids:
                continue
            entries = []
            for bit in order:
                if bit & tree.below[v]:
                    j = next((j for j in kids if tree.below[j] & bit), v)
                    if j not in entries:
                        entries.append(j)
            if not entries:
                continue
            late += len(entries)-1
            if not all(op[i] for i in tree.words[v]):
                continue
            j = entries[0]
            first[v, j] += mass
            if j != v and not op[j]:
                closed[v, j] += mass
                failures += 1
            for i in entries:
                if i == v:
                    continue
                Q[i, j] += mass
                if op[i]:
                    Qp[i, j] += mass
                    seen_edge.add((i, j))
                    for k in ks:
                        if counts[i] >= k:
                            QpK[i, j, k] += mass
                        if band(counts[i]) == k:
                            heavy[i, j, k, path_end[i]] += mass
        assert failures <= len(order) and late <= max(0, len(order)-1)
        tally["late_entries"] += late
        tally["charged_closed_links"] += failures
        if report != par:
            continue
        proof = tree.proof(yes, report)
        used, missed = tree.misses(proof, base)
        tally["reports"] += 1
        if not missed:
            assert tree.evaluate(base)[-1]
        if missed.bit_count() > 1:
            tally["multiple_misses"] += 1
        if missed.bit_count() == 1 and not tree.evaluate(base)[-1]:
            assert missed & opp[root]
            tally["singleton_misses"] += 1
        choices = tuple(bits(used & opp[root]))
        if not choices:
            continue
        # Adversarial selection among compatible opportunities.
        w = max(choices, key=lambda j: (sum(length[i] for i in tree.words[j]), j))
        path = tree.words[w]
        assert len(path) <= 5*len(order) and all(op[i] for i in path)
        tally["selected"] += 1
        D0, U = sum(d[i] for i in path), sum(u[i] for i in path)
        J = sum(float(score[i]) for i in path)
        close(sum(length[i] for i in path), U+D0+log(H[root,1]/H[w,1]))
        bounded(U*U, len(path)*J)
        bounded(U, J+1+D0-log(H[w,1]))
        kept = sum(d[i] for i in path if retained[i])
        tau = min([H[root,1]]+[H[i,1] for i in path])
        bounded(D0, 4*kept-3*log(tau))
        tally["excluded_links"] += sum(not retained[i] for i in path)

        by_k, tail, second = Counter(), Counter(), Counter()
        for i in reversed(path):
            k = band(counts[i])
            assert k and counts[i] <= counts[parent[i]]
            if p[i] == 1 or not retained[i]:
                continue
            j, = [j for m, j in seen_edge if m == i]
            if i != j:
                tally["selected_late_" + tree.tag[parent[i]]] += 1
                tally["rare_selected_late"] += int(p[i] < F(1,16))
            if band(counts[parent[i]]) != k:
                tally["selected_band_crossings"] += 1
            by_k[k] += d[i]
            tail[k] += g[i, k]
            last = path_end[i]
            suffix = tree.words[last][len(tree.words[i]):]
            assert tail[k] <= 1 + sum(g[l, k] for l in suffix)
            used_weight[i, j, k] += mass * exp(float(B*tail[k]))
            second[k] += d[i]**2 * exp(float(B*tail[k])) / float(g[i, k])
        close(sum(by_k.values()), kept)
        for k in by_k:
            bounded(by_k[k]**2, 64*second[k])
            bands[k] += mass * by_k[k]**2

    # Rational bounds on (3) and (4). Replace exp(z) by 1/(1-z) on
    # nonnegative short links, and exp(-z) by 1-z on the right.
    def envelope(v, w, k=None):
        val = F(1)
        for i in tree.words[w][len(tree.words[v]):]:
            arg = B * (score[i] if k is None else g[i, k])
            assert 0 <= arg < 1
            val /= 1-arg
        return val

    W, Wband = Counter(), Counter()
    for (v, w, j), z in all_paths.items():
        W[v] += F(z, 4**j) * envelope(v, w)
    for (v, w, k), z in chains.items():
        Wband[v, k] += F(z, 4) * envelope(v, w, k)
    for v in nodes:
        for k in ks:
            if not H[v, k]:
                continue
            rhs = total * H[v, k] * (1 - (F(1,8)+B*q[v]) * s[v, k])
            assert Wband[v, k] <= rhs
            tally["rational_band_bounds"] += 1
            if k == 1:
                assert W[v] <= rhs
                tally["rational_path_bounds"] += 1

    for (v, j), z in first.items():
        if j != v:
            assert closed[v, j] == (1-p[j])*z
    assert sum(closed.values()) <= paid
    for (i, j), z in Qp.items():
        assert z <= p[i] * first[parent[i], j]
        for k in ks:
            assert QpK[i,j,k] == z * H[i,k]
            tally["independent_entry_tests"] += 1
    # The selected suffix depends on the policy. Compare with all single chains.
    rhs7 = Counter()
    for (i, j, k, w), z in heavy.items():
        rhs7[i, j, k] += z * envelope(i, w, k)
    for (i, j, k), z in used_weight.items():
        bounded(z, exp(float(B))*float(rhs7[i, j, k]))
        assert rhs7[i, j, k] <= 4*H[i,k]*Qp[i,j]
        tally["selected_suffix_tests"] += 1
    for k, val in bands.items():
        # 1 fresh, 1 late AND, 1 late connector, 15 regular OR,
        # 25 rare OR, then the factors 64 and 4 exp(1/64).
        bounded(val, 43*64*4*exp(1/64)*paid)
        tally["band_second_moments"] += 1
    return max((F(z, Q[i,j])/p[i] for (i,j),z in Qp.items()), default=F(1))


def formulas():
    cases = [
        ('o','x','r'), ('o','x','x'), ('a','x','r'),
        ('g','x'), ('h','s'), ('g',('g','x')),
        ('o', 'r', ('g','x'), ('a','x','r')),
        ('o', 'x', 'x', 'x', 'x', 'x', 'x', 'x', 'x', 'x'),
        ('o', ('g','x'), ('g','x'), ('g','x')),
        ('a', ('o','r',('b','x')), ('o','r','x',('b','x'))),
        ('g', ('o', ('h','x'), ('g', ('o','x','x','x')))),
        ('a', ('g',('o','x','r')), ('h',('a', 'r', 'x'))),
        ('o', ('a','x',('o','x',('b','x'))), 'r', ('a','r','x')),
        ('a', ('g',('o','r','@')), ('h',('o','s','x'))),
        ('o', ('a','@','r'), ('g','x'), ('h',('b','x'))),
        ('g', ('h', ('g', ('o', ('b','@'), 'x','x')))),
        ('o', ('a','x','@'), ('b', ('a','r', ('b', 's'))))
    ]
    return cases


def finite():
    count = Counter()
    ratios = []
    ratios.append(process(Tree(('o','x','r')), 3, (63,31,2), 0, 0, count))
    ratios.append(process(Tree(('g','x')), 4, (32,32,32), 0, 1, count))
    for spec in formulas():
        t = Tree(spec)
        n = t.n
        masks = [0, 1, 2, 3, 5, 0x555, 0xaaa, (1 << n)-2, (1 << n)-1]
        for j, m in enumerate(masks):
            par_values = (0,1) if t.parameter & t.below[-1] else (0,)
            for par in par_values:
                nums = tuple((63, 31, 2, 59, 17, 55, 11)[i % 7] for i in range(n))
                if j % 3 == 0:
                    nums = (32,) * n
                ratios.append(process(t, m & ((1 << n)-1), nums, par,
                                      (0,0,0,1,1,2,1,0,2)[j], count))
    assert max(ratios) >= 64
    for key in ("multiple_misses", "selected_band_crossings",
                "connector_simultaneous_opportunities", "excluded_links",
                "internal_band_starts_g", "internal_band_starts_o",
                "selected_late_g", "selected_late_a", "selected_late_o",
                "rare_selected_late"):
        assert count[key] > 0, (key, count)
    return dict(shapes=len(formulas()), max_late_inflation=str(max(ratios)), **count)


def tiny_stationary(depth):
    """Direct verification of successful-path ranges in a binary inspection."""
    def walk(d, src):
        if d == 0:
            bit = next(src)
            return bit, 1, Counter(), (8 if bit else 1)
        reached, work, chosen, mass = 0, 0, Counter(), 1
        for _ in range(2):
            guard = next(src)
            hits, cost, visits, wt = walk(d-1, src)
            mass *= (3 if guard else 1)*wt
            if not reached:
                work += 1+guard*cost
                if guard and hits:
                    chosen = visits.copy()
                    chosen[band(hits)] += 1
            reached += guard*hits
        return reached, work, chosen, mass

    n = 3 * 2**depth - 2
    total, success, effort, second = 0, 0, 0, Counter()
    for row in range(1 << n):
        hit, cost, visits, weight = walk(depth, ((row >> i) & 1 for i in range(n)))
        total += weight
        success += weight * (hit > 0)
        effort += weight * cost
        assert sum(visits.values()) == depth * (hit > 0)
        for k, count in visits.items():
            second[k] += weight * count**2
    assert F(success, total) == F(8,9)
    assert F(effort, total) == 1+F(4*depth,3)
    return {k: F(z, success) for k,z in second.items()}


def stationary(depth=512, width=128):
    """DFS on a stationary binary tree. All guards displayed, all leaves hidden.

    Conditional on a successful parent, the selected child's K has the
    successful child law. Its unused sibling adds zero, or independently adds
    its own positive count when both succeed. Here these cases each have
    conditional probability 1/2. Counts never decrease towards the root.
    """
    p, survival = 3/4, 8/9
    levels = [band(j) for j in range(width)]
    mass, occ = [0.0]*width, [0.0]*width
    mass[1] = 1
    second, samples = Counter(), []
    for i in range(depth):
        # Increment the count of visits to the selected child's current range.
        # occ[j] is the first moment, weighted by K_i=j, for j's own range.
        for j in range(1, width):
            second[levels[j]] += 2*occ[j]+mass[j]
        if i < 2:
            reference = tiny_stationary(i+1)
            for k,z in second.items():
                close(z, float(reference.get(k, 0)))
        d = i+1
        if d in (2,8,32,128,depth):
            work = 1+d/p
            unit = survival * log(1/p)**2
            ratios = {str(k):round(unit*z/work,9) for k,z in sorted(second.items())}
            samples.append(dict(depth=d, full_D2_over_cost=round(unit*d*d/work,9),
                                band_D2_over_cost=ratios,
                                unweighted_path_factor=round(exp(d/96),8)))
        # Higher j cannot later contribute to these ranges. Truncation affects
        # no lower coefficient. Ordinary floats suffice for this stress test.
        new, new_occ = [0.0]*width, [0.0]*width
        for j in range(1,width):
            coeff = mass[j]/2
            seen = (occ[j]+mass[j])/2
            new[j] += coeff
            new_occ[j] += seen
            for h in range(1,width-j):
                new[j+h] += coeff * mass[h]
                if levels[j+h] == levels[j]:
                    new_occ[j+h] += seen * mass[h]
        assert min(new) >= 0 and sum(new) <= 1+1e-12
        mass, occ = new, new_occ
    assert samples[-1]["full_D2_over_cost"] > 25
    assert max(samples[-1]["band_D2_over_cost"].values()) < .01
    return dict(first_excluded_count=width, exact_assignments=1040, samples=samples)


def stress():
    """Floating-point checks of the estimates used in grid summation."""
    rare, integrals, pairs = 0, 0, 0
    for power in range(5, 360):
        p = 2.0**(-power)
        bounded(p*log(1/p)**2/(1-p), 10*p**.75)
        # Capped potential and tail-charge controls, including c=0.
        for i in (0,.25,.5,.99):
            c = sqrt(p)*i
            tau = p/2
            bounded(log(1/p), 3*log((1-p*(1-c))/max(c,tau)))
            rare += 1
        for M in (1/power, .8, 1., 4., power):
            bounded(10*M*exp((1-M)/4), 25*(1-exp(-M)))
            rare += 1
    for shift in range(13):
        grid = [2.0**(-i-shift/13) for i in range(150)]
        bounded(sum(x*(1+log(1/x))**2 for x in grid), 16)
        for x in grid:
            # A changing number of opportunities at a changing grid budget.
            ys = [exp(-x*2.0**k/20) for k in range(200)]
            bounded(sum(ys), 10*(1+log(1/x)))
            pairs += 1
        for r in range(-100,101):
            z = 2.0**(r/2)
            bounded(sum(x*exp(-z*x) for x in grid), 2/z)
            integrals += 1
    return dict(rare_link_checks=rare, band_sums=pairs, grid_integrals=integrals)


def merge_check():
    """Exact assembly with independent, optimized small-group laws.

    Use low test counts and five budgets. Skip the free deterministic lists and
    leave all groups eligible for recursion to keep these finite tests active.
    """
    cases = [
        ('a',('g','x'),'r'),
        ('o',('h','@'),('a','x','r')),
        ('g',('o','x','x','x')),
        ('a',('o','@','x'),('g','s')),
        ('o','s','x','r'), ('o',('a','x','x'),'x')
    ]
    count = Counter()
    outcomes = set()
    for case in cases:
        tree = Tree(case)
        gs = tree.groups
        rows, loss, effort = [], Counter(), Counter()
        count["assignments"] += 1 << tree.n
        for raw in range(1 << tree.n):
            order, yes, y = tree.search(raw, 1)
            for bit in order:
                w, = [w for w in gs if bit & tree.own[w]]
                effort[w] += 1
            if y < 0:
                continue
            outcomes.add(y)
            proof = tree.proof(yes, y)
            row = raw | (tree.parameter if y else 0)
            rows.append((row, proof))
            for w in gs:
                for j in bits(tree.own[w]):
                    loss[w,j] += bool(tree.misses(proof, row & (1 << j))[1] & (1 << w))
                loss[w,-1] += bool(proof & tree.own[w])
        assert sum(effort.values()) == sum(len(tree.search(r,1)[0])
                                          for r in range(1 << tree.n))
        multi, local = F(), F()
        for power in range(5):
            x = F(1,2**power)
            u, prob = F(4,5)*x, x/10
            count["grids_and_scales"] += 1
            dist, adds = {0:F(1)}, {0:F(1)}
            for w in gs:
                whole = tree.own[w]
                part = {0:1-u, whole:u}
                # Groups are one or two bits, so the only alternative extreme
                # point uses the better singleton and one of the endpoints.
                if whole.bit_count() == 2:
                    j = min(bits(whole), key=lambda a:loss[w,a])
                    if 2*loss[w,j] < loss[w,-1]:
                        if 2*u <= 1:
                            part = {0:1-2*u, 1<<j:2*u}
                        else:
                            part = {1<<j:2-2*u, whole:2*u-1}
                dist = {a|b:m*n for a,m in dist.items() for b,n in part.items()}
                adds = {a|b:m*n for a,m in adds.items() for b,n in
                        ((0,1-prob),(whole,prob))}
            assert sum(dist.values()) == sum(adds.values()) == 1
            cost = sum((a|b).bit_count()*m*n for a,m in dist.items()
                       for b,n in adds.items())
            assert cost <= x*tree.n
            count["independent_mask_pairs"] += len(dist)*len(adds)
            for row, proof in rows:
                for mask, mass in dist.items():
                    base, cert, opp, op = tree.expose(row,mask)
                    missed = tree.misses(proof,base)[1]
                    m = missed.bit_count()
                    multi += x * mass * (m >= 2)
                    local += u * mass * m
                    if not m:
                        assert cert[-1]
                    if m != 1 or cert[-1]:
                        continue
                    assert missed & opp[-1]
                    k = opp[-1].bit_count()
                    risk = sum(z for add,z in adds.items()
                               if not tree.evaluate(base | (row & add))[-1])
                    assert risk <= (1-prob)**k
                    count["single_miss_masks"] += 1
                    count["strict_risk_gains"] += risk < (1-prob)**k
        assert 2*F(4,5)*multi <= local
    assert outcomes == {0,1} and count["strict_risk_gains"]
    return dict(formulas=len(cases), **count)




def partition_check():
    """Reconstruct truth tables after cutting binary expressions into groups."""
    count = Counter()

    @lru_cache(None)
    def trees(lo, hi, n):
        if lo+1 == hi:
            table = sum(1 << row for row in range(1 << n) if row >> lo & 1)
            return ((0,1 << lo,table,()),)
        return tuple((op,l[1] | r[1], l[2] & r[2] if op == 1 else l[2] | r[2],(l,r))
                     for mid in range(lo+1,hi)
                     for l in trees(lo,mid,n) for r in trees(mid,hi,n)
                     for op in (1,2))

    def trial(root, free, n, cutoff):
        whole = (1 << (1 << n))-1
        masks = []

        def split(node):
            return ([u for u in node[3] if u[1] & free or u[1].bit_count() > cutoff],
                    [u for u in node[3] if not u[1] & free and u[1].bit_count() <= cutoff])

        def cut(node):
            op, labels, truth, _ = node
            if labels == free:
                return truth, 0
            large, small = split(node)
            if not large:
                assert labels & free == 0
                masks.append(labels)
                return truth, 0
            if len(large) == 2:
                (l,lt), (r,rt) = map(cut, large)
                if op == 2:
                    count["merged_OR"] += int(lt == 2) + int(rt == 2)
                return (l & r if op == 1 else l | r), op

            loc, seq = 0, []
            while len(large) == 1 and loc.bit_count() < cutoff:
                loc |= small[0][1]
                seq.append((node[0],small[0][2]))
                node = large[0]
                large, small = split(node)
            masks.append(loc)
            child, typ = cut(node)
            zero, one = 0, whole
            for gate, tab in reversed(seq):
                if gate == 1:
                    zero, one = zero & tab, one & tab
                else:
                    zero, one = zero | tab, one | tab
            assert zero & one == zero
            if all(g == 2 for g,t in seq):
                count["pure_OR"] += 1
                count["merged_OR"] += int(typ == 2)
                assert one == whole
                return zero | child, 2
            count["connectors"] += 1
            # On the all-zero private assignment no continuation can pass.
            assert (one & 1) == 0
            return zero | (one & child), 3

        assert cut(root)[0] == root[2]
        used = free
        for m in masks:
            assert not (used & m) and 0 < m.bit_count() <= 2*cutoff
            used |= m
        assert used == root[1]
        assert (len(masks)-1)*cutoff <= 4*(n-bool(free))
        count["partitions"] += 1
        count["truth_rows"] += 1 << n

    for n in range(2,7):
        for root in trees(0,n,n):
            count["ordered_binary_expressions"] += 1
            for free in sorted({0,1,1 << (n//2),1 << (n-1)}):
                for cutoff in range(1,min(4,n-bool(free))):
                    trial(root,free,n,cutoff)
    trees.cache_clear()
    assert count['ordered_binary_expressions'] == 1618
    return dict(count)


def run():
    return dict(finite=finite(), partition=partition_check(), merge=merge_check(),
                stationary=stationary(), analytic_checks=stress())


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to retain all assertions.")
    print(json.dumps(run(), sort_keys=True, indent=2))
