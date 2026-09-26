#!/usr/bin/env python3
"""P06 fibre experiments: can an (n,3) Gog-Magog bijection be built diagonal by diagonal
on top of an (n,2) bijection?  Writes results/P06/fibres/*.json.

  nice -n 5 python3 src/p06/explore/fibres_run.py [--enum-nmax 8] [--dp-nmax 13]
          [--bett-nmax 9] [--schutz-nmax 7] [--out results/P06/fibres]

Everything is exact and exhaustive for the stated ranges.  Sections:
  E  enumeration checks (k = 1,2,3, n <= enum-nmax): counts, validity of restriction images,
     surjectivity, enumerated fibre sizes == DP fibre sizes;
  J  'middle-line' joint data: over Gog column 2 y: (#x(y), #w(y)) = (# first columns,
     # third columns) compatible with y; over Magog row 2 b: (#a(b), #c(b)).  From it:
       A  last restriction  (n,3)->(n,2): multiset sum_y #x(y) [#w(y)]  vs  sum_b #a(b) [#c(b)]
       B  first restriction (n,3)->(n-1,2): multiset sum_y #w(y) [#x(y)] vs sum_b #c(b) [#a(b)]
       Mid middle restriction (n,3)->middle line: {#x#w} vs {#a#c}
     plus the same for k = 2 over k = 1 (A2: (n,2)->(n,1), B2: (n,2)->(n-1,1));
  C  size restriction (n,3)->(n-1,3) (drop last SW-NE diagonal / last column), enumeration;
  D  Schuetzenberger-conjugated Magog restrictions (right GOGAm trapezoids), enumeration;
  S  all column-subset vs row-subset restrictions with equal target sizes (n <= enum-nmax);
  BT Bettinelli's Phi_n against the fibre structure (k=3 over k=2 and k=2 over k=1);
  L  lemma checks (fibre-value gaps) over wider ranges.
"""
import argparse, json, os, sys, time, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gm import *
from gm import _weak_seqs

T0 = time.time()
def log(*a):
    print(f'[{time.time()-T0:7.1f}s]', *a, flush=True)


def ms(counter):
    """Counter -> sorted list of [value, multiplicity]."""
    return [[int(v), int(m)] for v, m in sorted(counter.items())]


def compare(cg, cm):
    """Compare two multisets of fibre sizes (Counters value->multiplicity)."""
    vals = sorted(set(cg) | set(cm))
    nbase = sum(cg.values())
    assert nbase == sum(cm.values())
    total = sum(v * m for v, m in cg.items())
    assert total == sum(v * m for v, m in cm.items())
    matchable = sum(min(cg.get(v, 0), cm.get(v, 0)) for v in vals)
    matchable_w = sum(v * min(cg.get(v, 0), cm.get(v, 0)) for v in vals)
    # min L1 over all bijections of the bases = sorted pairing
    a = sorted(cg.elements()) if nbase <= 5_000_000 else None
    l1 = None
    if a is not None:
        b = sorted(cm.elements())
        l1 = sum(abs(x - y) for x, y in zip(a, b))
    only_g = sorted(v for v in cg if v not in cm)
    only_m = sorted(v for v in cm if v not in cg)
    first_diff = next((v for v in vals if cg.get(v, 0) != cm.get(v, 0)), None)
    return dict(equal=(cg == cm), n_base=nbase, n_total=total,
                max_fibre_preserving_partial_matching=matchable,
                matchable_fraction_base=round(matchable / nbase, 6),
                matchable_fraction_total=round(matchable_w / total, 6),
                min_L1_over_bijections=l1,
                values_only_gog=only_g[:40], values_only_magog=only_m[:40],
                smallest_value_with_different_multiplicity=first_diff,
                gog_mult_at_first_diff=cg.get(first_diff, 0) if first_diff is not None else None,
                magog_mult_at_first_diff=cm.get(first_diff, 0) if first_diff is not None else None)


# ---------------------------------------------------------------------------
# J: middle-line data by DP (no enumeration of trapezoids)
# ---------------------------------------------------------------------------

def gog_col_seqs(n, j):
    """All possible column j (j >= 1) of an (n,k>=j) Gog trapezoid: length n+1-j,
    entries t_i in [j, i+j-1], weakly increasing, t_1 = j."""
    m = n + 1 - j
    return _weak_seqs([j] * m, [i + j - 1 for i in range(1, m + 1)], strict=False)


def nx_of_y(y, n):
    """# column-1 sequences x (length n) compatible with column 2 y (length n-1)."""
    hi = []
    for i in range(1, n + 1):
        u = 10 ** 9
        if i <= n - 1:
            u = min(u, y[i - 1] - 1)
        if i >= 2:
            u = min(u, y[i - 2])
        hi.append(u)
    hi[0] = min(hi[0], 1)
    return count_weak([1] * n, hi)


def nw_of_y(y, n):
    """# column-3 sequences w (length n-2) compatible with column 2 y (length n-1)."""
    m = n - 2
    lo = [max(y[i - 1] + 1, y[i]) for i in range(1, m + 1)]
    hi = [i + 2 for i in range(1, m + 1)]
    return count_weak(lo, hi)


def na_of_b(b, n):
    """# Magog row-1 sequences a (length n) above row 2 b (length n-1)."""
    return count_weak(list(b) + [1], list(range(1, n + 1)))


def nc_of_b(b, n):
    """# Magog row-3 sequences c (length n-2) below row 2 b."""
    return count_weak([1] * (n - 2), list(b[:n - 2]))


def middle_data(n):
    JG = Counter((nx_of_y(y, n), nw_of_y(y, n)) for y in gog_col_seqs(n, 2))
    JM = Counter((na_of_b(b, n), nc_of_b(b, n)) for b in magog_first_rows(n - 1))
    return JG, JM


def k2_data(n):
    """k=2 over k=1: Gog(n,2) = (x,y); Magog(n,2) = (a,b).
    A2: (n,2)->(n,1): sum_x [#y(x)]  vs  sum_a [#b(a)]      (each base object weight 1)
    B2: (n,2)->(n-1,1): sum_y [#x(y)] vs sum_b [#a(b)]"""
    A2g = Counter()
    for x in gog_col_seqs(n, 1):
        # # column 2 y (length n-1): max(x_i+1, x_{i+1}) <= y_i <= i+1
        lo = [max(x[i - 1] + 1, x[i]) for i in range(1, n)]
        A2g[count_weak(lo, [i + 1 for i in range(1, n)])] += 1
    A2m = Counter(count_weak([1] * (n - 1), list(a[:n - 1])) for a in magog_first_rows(n))
    B2g = Counter(nx_of_y(y, n) for y in gog_col_seqs(n, 2))
    B2m = Counter(na_of_b(b, n) for b in magog_first_rows(n - 1))
    return A2g, A2m, B2g, B2m


def section_J(dp_nmax):
    out = {}
    for n in range(3, dp_nmax + 1):
        t = time.time()
        JG, JM = middle_data(n)
        A_g = Counter(); A_m = Counter(); B_g = Counter(); B_m = Counter(); Mid_g = Counter(); Mid_m = Counter()
        for (nx, nw), mult in JG.items():
            A_g[nw] += nx * mult
            B_g[nx] += nw * mult
            Mid_g[nx * nw] += mult
        for (na, nc), mult in JM.items():
            A_m[nc] += na * mult
            B_m[na] += nc * mult
            Mid_m[na * nc] += mult
        A2g, A2m, B2g, B2m = k2_data(n)
        rec = dict(
            n=n,
            count_n2=sum(A_g.values()), count_n3=sum(k * m for k, m in A_g.items()),
            A_k3_last=dict(compare(A_g, A_m), gog=ms(A_g), magog=ms(A_m)),
            B_k3_first=dict(compare(B_g, B_m), gog=ms(B_g), magog=ms(B_m)),
            Mid_k3_middle=dict(compare(Mid_g, Mid_m), gog=ms(Mid_g), magog=ms(Mid_m)),
            joint_middle_equal=(JG == JM),
            joint_middle_equal_crossed=(JG == Counter({(c, a): m for (a, c), m in JM.items()})),
            A2_k2_last=dict(compare(A2g, A2m), gog=ms(A2g), magog=ms(A2m)),
            B2_k2_first=dict(compare(B2g, B2m), gog=ms(B2g), magog=ms(B2m)),
        )
        out[n] = rec
        log(f'J n={n}: #(n,2)={rec["count_n2"]} #(n,3)={rec["count_n3"]} '
            f'A:{rec["A_k3_last"]["equal"]} B:{rec["B_k3_first"]["equal"]} Mid:{rec["Mid_k3_middle"]["equal"]} '
            f'A2:{rec["A2_k2_last"]["equal"]} B2:{rec["B2_k2_first"]["equal"]} '
            f'matchable(A)={rec["A_k3_last"]["matchable_fraction_base"]} ({time.time()-t:.1f}s)')
    return out


# ---------------------------------------------------------------------------
# E: enumeration checks
# ---------------------------------------------------------------------------

def section_E(enum_nmax, J):
    out = {}
    for n in range(3, enum_nmax + 1):
        t = time.time()
        rec = {}
        G = {k: list(gen_gog(n, k)) for k in (1, 2, 3)}
        M = {k: list(gen_magog(n, k)) for k in (1, 2, 3)}
        rec['counts'] = {k: [len(G[k]), len(M[k])] for k in (1, 2, 3)}
        rec['valid'] = {k: all(is_gog(g, n, k) for g in G[k]) and all(is_magog(m, n, k) for m in M[k])
                        and len(set(G[k])) == len(G[k]) and len(set(M[k])) == len(M[k]) for k in (1, 2, 3)}
        for k in (2, 3):
            G2 = set(G[k - 1]); M2 = set(M[k - 1])
            cg = Counter(piG_last(d, k) for d in G[k]); cm = Counter(piM_last(c, k) for c in M[k])
            rec[f'last_k{k}'] = dict(
                images_valid=set(cg) <= G2 and set(cm) <= M2,
                surjective=len(cg) == len(G2) and len(cm) == len(M2),
                dp_equals_enum=all(cg[g] == fG_last(g, n, k) for g in G2) and all(cm[m] == fM_last(m, n, k) for m in M2),
                gog=ms(Counter(cg.values())), magog=ms(Counter(cm.values())))
            Gs = set(gen_gog(n - 1, k - 1)); Ms = set(gen_magog(n - 1, k - 1))
            cg = Counter(piG_first(d) for d in G[k]); cm = Counter(piM_first(c) for c in M[k])
            rec[f'first_k{k}'] = dict(
                images_valid=all(is_gog(g, n - 1, k - 1) for g in cg) and all(is_magog(m, n - 1, k - 1) for m in cm),
                surjective=set(cg) == Gs and set(cm) == Ms,
                dp_equals_enum=all(cg[g] == fG_first(g, n, k) for g in Gs) and all(cm[m] == fM_first(m, n, k) for m in Ms),
                gog=ms(Counter(cg.values())), magog=ms(Counter(cm.values())))
        # agreement with the J (middle-line DP) multisets
        if n in J:
            rec['J_consistent'] = (rec['last_k3']['gog'] == J[n]['A_k3_last']['gog'] and
                                   rec['last_k3']['magog'] == J[n]['A_k3_last']['magog'] and
                                   rec['first_k3']['gog'] == J[n]['B_k3_first']['gog'] and
                                   rec['first_k3']['magog'] == J[n]['B_k3_first']['magog'] and
                                   rec['last_k2']['gog'] == J[n]['A2_k2_last']['gog'] and
                                   rec['last_k2']['magog'] == J[n]['A2_k2_last']['magog'] and
                                   rec['first_k2']['gog'] == J[n]['B2_k2_first']['gog'] and
                                   rec['first_k2']['magog'] == J[n]['B2_k2_first']['magog'])
        # C: size restriction (n,3) -> (n-1,3)
        G3m = set(gen_gog(n - 1, 3)) if n - 1 >= 3 else set(gen_gog(n - 1, n - 1))
        cg = Counter(piG_size(d, n) for d in G[3]); cm = Counter(piM_size(c, n) for c in M[3])
        kk = min(3, n - 1)
        rec['size_k3'] = dict(
            images_valid=all(is_gog(g, n - 1, kk) for g in cg) and all(is_magog(m, n - 1, kk) for m in cm),
            surjective=len(cg) == len(G3m) == len(cm),
            **compare(Counter(cg.values()), Counter(cm.values())),
            gog=ms(Counter(cg.values())), magog=ms(Counter(cm.values())))
        # S: column subsets vs row subsets
        subs = [s for r in (1, 2) for s in itertools.combinations((1, 2, 3), r)]
        gcols = lambda d, S: tuple(tuple(r[j - 1] for r in d if len(r) >= j) for j in S)
        CG = {S: Counter(gcols(d, S) for d in G[3]) for S in subs}
        CM = {S: Counter(tuple(c[j - 1] for j in S) for c in M[3]) for S in subs}
        pairs = []
        for S in subs:
            for T in subs:
                if len(CG[S]) == len(CM[T]):
                    pairs.append(dict(gog_columns=S, magog_rows=T, target_size=len(CG[S]),
                                      equal=sorted(CG[S].values()) == sorted(CM[T].values())))
        rec['subset_pairs'] = pairs
        out[n] = rec
        log(f'E n={n}: counts {rec["counts"]} valid {rec["valid"]} '
            f'last3 {rec["last_k3"]["images_valid"]},{rec["last_k3"]["surjective"]},{rec["last_k3"]["dp_equals_enum"]} '
            f'first3 {rec["first_k3"]["images_valid"]},{rec["first_k3"]["surjective"]},{rec["first_k3"]["dp_equals_enum"]} '
            f'J {rec.get("J_consistent")} size-equal {rec["size_k3"]["equal"]} '
            f'subset-equal {[ (p["gog_columns"],p["magog_rows"]) for p in pairs if p["equal"]]} ({time.time()-t:.1f}s)')
    return out


# ---------------------------------------------------------------------------
# D: Schuetzenberger-conjugated Magog restrictions (GOGAm trapezoids)
# ---------------------------------------------------------------------------

def section_D(schutz_nmax):
    out = {}
    for n in range(3, schutz_nmax + 1):
        t = time.time()
        rec = {}
        for k in (2, 3):
            M = list(gen_magog(n, k))
            img = [piM_S(c, n, k) for c in M]
            M1 = set(gen_magog(n, k - 1))
            valid = all(x is not None and x in M1 for x in img)
            cm = Counter(img)
            cg = Counter(fG_last(g, n, k) for g in gen_gog(n, k - 1))
            rec[f'last_k{k}'] = dict(images_valid=valid, surjective=(set(cm) == M1),
                                     **compare(cg, Counter(cm.values())),
                                     gog=ms(cg), gogam=ms(Counter(cm.values())))
            img2 = [piM_S_first(c, n, k) for c in M]
            M2 = set(gen_magog(n - 1, k - 1))
            valid2 = all(x is not None and x in M2 for x in img2)
            rec2 = dict(images_valid=valid2)
            if valid2:
                cm2 = Counter(img2)
                cg2 = Counter(fG_first(g, n, k) for g in gen_gog(n - 1, k - 1))
                rec2.update(surjective=(set(cm2) == M2), **compare(cg2, Counter(cm2.values())),
                            gog=ms(cg2), gogam=ms(Counter(cm2.values())))
            rec[f'first_k{k}'] = rec2
        out[n] = rec
        log(f'D n={n}: last3 valid={rec["last_k3"]["images_valid"]} equal={rec["last_k3"]["equal"]}; '
            f'first3 valid={rec["first_k3"]["images_valid"]} equal={rec["first_k3"].get("equal")}; '
            f'last2 equal={rec["last_k2"]["equal"]} ({time.time()-t:.1f}s)')
    return out


# ---------------------------------------------------------------------------
# BT: Bettinelli's map against the fibre structure
# ---------------------------------------------------------------------------

def dependency(pairs):
    """pairs: list of (u, v).  Is v a function of u?  Returns (#distinct u, #distinct (u,v),
    #u-classes on which v is constant, fraction of objects lying in such classes)."""
    cls = {}
    cnt = Counter()
    for u, v in pairs:
        cls.setdefault(u, set()).add(v)
        cnt[u] += 1
    const = [u for u, s in cls.items() if len(s) == 1]
    return dict(n_u=len(cls), n_uv=sum(len(s) for s in cls.values()),
                u_classes_constant=len(const),
                objects_in_constant_classes=sum(cnt[u] for u in const), n_objects=len(pairs),
                is_function=len(const) == len(cls))


def section_BT(bett_nmax):
    out = {}
    for n in range(3, bett_nmax + 1):
        t = time.time()
        M = list(gen_magog(n, 2))
        imgs = [bett_phi(c, n, with_case=True) for c in M]
        rec = {}
        # (i) k=3 over k=2: f_M(m) vs f_G(Phi(m))  (last restriction A)
        agree = Counter(); tot = Counter(); l1 = 0
        fM = [fM_last(c, n, 3) for c in M] if n >= 3 else None
        fG = [fG_last(g, n, 3) for g, _ in imgs]
        for (g, case), a, b in zip(imgs, fM, fG):
            tot[case] += 1
            if a == b:
                agree[case] += 1
            l1 += abs(a - b)
        cg = Counter(fG); cm = Counter(fM)
        cmp_ = compare(cg, cm)
        rho = {v: cg[v] * cm.get(v, 0) for v in cg}
        rand = sum(rho.values()) / len(M)
        rec['A_k3_over_bettinelli'] = dict(
            n_objects=len(M), agreements=sum(agree.values()),
            agreements_by_case={c: [agree[c], tot[c]] for c in sorted(tot)},
            expected_agreements_uniform_random_bijection=round(rand, 3),
            max_possible_agreements=cmp_['max_fibre_preserving_partial_matching'],
            L1_bettinelli=l1, min_L1_over_bijections=cmp_['min_L1_over_bijections'])
        # (ii) k=2 over k=1: is the Gog line a function of the Magog line (and conversely)?
        a_ = [c[0] for c in M]; b_ = [c[1] for c in M]
        x_ = [tuple(r[0] for r in g) for g, _ in imgs]
        y_ = [tuple(r[1] for r in g[:-1]) for g, _ in imgs]
        deps = {}
        for un, uu in (('magog_row1', a_), ('magog_row2', b_)):
            for vn, vv in (('gog_col1', x_), ('gog_col2', y_)):
                deps[f'{vn}|{un}'] = dependency(list(zip(uu, vv)))
                deps[f'{un}|{vn}'] = dependency(list(zip(vv, uu)))
        rec['k2_over_k1_line_dependencies'] = deps
        # crossed identity on bug-free objects: x[:n-1] == b and y[:n-2] == a[:n-2]+1
        cross = sum(1 for (g, case), c in zip(imgs, M)
                    if tuple(r[0] for r in g)[:n - 1] == c[1] and
                    tuple(r[1] - 1 for r in g[:-1])[:n - 2] == c[0][:n - 2])
        rec['crossed_identity_objects'] = cross
        # (iii) fibre compatibility with the (n,1) identification: last restriction k=2 -> k=1
        # Phi maps pi_M-fibre over a into pi_G-fibres over {x}: # of distinct targets per a
        rec['k2_fibre_compatible_last'] = deps['gog_col1|magog_row1']['is_function']
        # the k=2 -> k=1 fibre-size agreement under Phi (for completeness)
        out[n] = rec
        log(f'BT n={n}: A-agree {rec["A_k3_over_bettinelli"]["agreements"]}/{len(M)} '
            f'(max {cmp_["max_fibre_preserving_partial_matching"]}, random {rand:.1f}); '
            f'L1 {l1} vs min {cmp_["min_L1_over_bijections"]}; crossed-identity {cross}; '
            f'x|a function: {deps["gog_col1|magog_row1"]["is_function"]} ({time.time()-t:.1f}s)')
    return out


# ---------------------------------------------------------------------------
# L: lemma checks over wider ranges (DP over the line sets only)
# ---------------------------------------------------------------------------

def section_L(nmax):
    out = {}
    # L1: Gog last-restriction fibres (n,k)->(n,k-1) never equal 3 (any k >= 2);
    #     Magog last-restriction fibres take the value 3 for n >= k+2.
    for k in (2, 3, 4, 5):
        for n in range(k, nmax + 1):
            # Gog fibre depends only on column k-1
            vals_g = set()
            for y in gog_col_seqs(n, k - 1):
                m = n + 1 - k
                lo = [max(y[i - 1] + 1, y[i]) for i in range(1, m + 1)]
                vals_g.add(count_weak(lo, [i + k - 1 for i in range(1, m + 1)]))
            vals_m = set(count_weak([1] * (n + 1 - k), list(b[:n + 1 - k])) for b in magog_first_rows(n + 2 - k))
            out[f'last k={k} n={n}'] = dict(gog_has_3=3 in vals_g, magog_has_3=3 in vals_m,
                                            gog_values_le_12=sorted(v for v in vals_g if v <= 12),
                                            magog_values_le_12=sorted(v for v in vals_m if v <= 12))
    # L2: Gog first-restriction fibres never in {3,4}; Magog first fibres take the value 4 (n >= 4)
    for n in range(3, nmax + 1):
        vals_g = set(nx_of_y(y, n) for y in gog_col_seqs(n, 2))
        vals_m = set(na_of_b(b, n) for b in magog_first_rows(n - 1))
        out[f'first n={n}'] = dict(gog_has_3_or_4=bool({3, 4} & vals_g), magog_has_4=4 in vals_m,
                                   gog_values_le_12=sorted(v for v in vals_g if v <= 12),
                                   magog_values_le_12=sorted(v for v in vals_m if v <= 12))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--enum-nmax', type=int, default=8)
    ap.add_argument('--dp-nmax', type=int, default=13)
    ap.add_argument('--bett-nmax', type=int, default=9)
    ap.add_argument('--schutz-nmax', type=int, default=7)
    ap.add_argument('--lemma-nmax', type=int, default=12)
    ap.add_argument('--out', default='results/P06/fibres')
    ap.add_argument('--only', default='JELDB')
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    meta = dict(argv=sys.argv, python=sys.version.split()[0])

    def dump(name, obj):
        with open(os.path.join(args.out, name), 'w') as f:
            json.dump(dict(meta=meta, data=obj), f, indent=1, default=str)
        log('wrote', os.path.join(args.out, name))

    J = {}
    if 'J' in args.only:
        J = section_J(args.dp_nmax); dump('middle_line_multisets.json', J)
    if 'E' in args.only:
        E = section_E(args.enum_nmax, J); dump('enumeration_checks.json', E)
    if 'L' in args.only:
        L = section_L(args.lemma_nmax); dump('lemma_checks.json', L)
    if 'D' in args.only:
        D = section_D(args.schutz_nmax); dump('schutzenberger_restrictions.json', D)
    if 'B' in args.only:
        BT = section_BT(args.bett_nmax); dump('bettinelli_fibres.json', BT)
    log('done')


if __name__ == '__main__':
    main()
