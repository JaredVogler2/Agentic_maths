#!/usr/bin/env python3
"""PS-L041 F09: machine check of the hypotheses and lemmas of findings/F09_swap-schedule-search/PROOF_realisation.md.

Self-contained (imports no search code and no counter of this repo). For each F09 schedule file it checks
  H1  every rotation has >= 2 distinct men in range (file format: "a b c", c = -1 for a 2-rotation);
  H0  no couple is formed twice, with the direction convention "m_i takes the partner of m_{i+1}" (a<-b<-c<-a);
      the reverse convention is also evaluated and reported (red-team item 1);
  R   the list rule applied to the schedule reproduces the instance file exactly;
  P   precedence poset P: for every rotation u, the creators of its input couples are exactly the previous
      rotations of its men, and also exactly the previous rotations of its women (Lemma 2 of the proof);
      consecutive rotations of each person are comparable in P (true by construction; checked);
  L4  for every ideal I of P (all of them enumerated): exactly one alive slot per person, M_I a perfect matching,
      equal to applying the rotations of I in time order;
  L5  M_I stable (all n^2 pairs);
  L7  rotations exposed in M_I, computed from the definitions (s_M(m) on full lists, cycles of next_M)
      = { rho_u : u in Min(I) }, and M_I / rho_u = M_{I+u};
  L8  I -> M_I injective, and { M_I } equals the set in the *_stable_matchings.txt file (which lists all stable
      matchings, certified by check_f09.py and the red team's SAT/brute-force counters).
Then a random test of the general theorem (rotations of size 2..4, n = 3..7): #ideals(P) vs brute force over all
n! matchings, and set equality { M_I } = { stable matchings }.
Usage: python3 check_f09_realisation.py [n_random]   (prints counts; exit 1 on any failure)."""
import itertools, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))
F09 = os.path.join(HERE, "..", "findings", "F09_swap-schedule-search")
CASES = [("schedule_n9_420.txt", "instance_n9_420.txt", 420), ("schedule_n11_1855.txt", "instance_n11_1855.txt", 1855),
         ("schedule_n13_9936.txt", "instance_n13_9936.txt", 9936),
         ("schedule_n15_37622.txt", "instance_n15_37622.txt", 37622)]
FAIL = []


def check(cond, msg):
    if not cond:
        FAIL.append(msg)
        print("FAIL:", msg)
    return cond


def read_schedule(path):
    rows = [l.split("#")[0].split() for l in open(path)]
    rows = [r for r in rows if r]
    n, L = map(int, rows[0])
    rots = [tuple(int(x) for x in r if int(x) != -1) for r in rows[1:]]
    assert len(rots) == L
    return n, rots


def read_instance(path):
    toks = []
    for line in open(path):
        toks += [int(t) for t in line.split("#")[0].split()]
    n = toks[0]
    b = toks[1:]
    assert len(b) == 2 * n * n
    MP = [[x - 1 for x in b[i * n:(i + 1) * n]] for i in range(n)]
    WP = [[x - 1 for x in b[n * n + i * n:n * n + (i + 1) * n]] for i in range(n)]
    return n, MP, WP


def simulate(n, rots, reverse=False):
    """Slots: list of (man, woman, creator); creator -1 = initial. Returns slots, consumer[slot], inputs[u],
    outputs[u], or None if a couple repeats."""
    wife = list(range(n))
    cur = list(range(n))  # current slot of man m
    slots = [(i, i, -1) for i in range(n)]
    seen = {(i, i) for i in range(n)}
    consumer = [None] * n
    inputs, outputs = [], []
    for u, r in enumerate(rots):
        k = len(r)
        if reverse:
            r = tuple(reversed(r))
        new = [(r[i], wife[r[(i + 1) % k]]) for i in range(k)]
        inp = [cur[m] for m in r]
        out = []
        for (m, w) in new:
            if (m, w) in seen:
                return None
            seen.add((m, w))
            slots.append((m, w, u))
            consumer.append(None)
            out.append(len(slots) - 1)
        for s in inp:
            consumer[s] = u
        for (m, w), s in zip(new, out):
            wife[m] = w
            cur[m] = s
        inputs.append(inp)
        outputs.append(out)
    return slots, consumer, inputs, outputs


def lists_from(n, slots):
    mseq = [[] for _ in range(n)]
    wseq = [[] for _ in range(n)]
    for (m, w, c) in slots:  # slots are in formation order
        mseq[m].append(w)
        wseq[w].append(m)
    MP = [s + [w for w in range(n) if w not in s] for s in mseq]
    WP = [s[::-1] + [m for m in range(n) if m not in s] for s in wseq]
    return MP, WP


def person_chains(n, rots, slots, outputs):
    """Rotations moving each man / each woman, in time order (from the slot list)."""
    mc = [[] for _ in range(n)]
    wc = [[] for _ in range(n)]
    for (m, w, c) in slots:
        if c >= 0:
            mc[m].append(c)
            wc[w].append(c)
    return mc, wc


def stable(n, MP, WP, wife):
    rm = [[0] * n for _ in range(n)]
    rw = [[0] * n for _ in range(n)]
    for a in range(n):
        for k, b in enumerate(MP[a]):
            rm[a][b] = k
        for k, b in enumerate(WP[a]):
            rw[a][b] = k
    hus = [0] * n
    for m in range(n):
        hus[wife[m]] = m
    for m in range(n):
        for w in MP[m][:rm[m][wife[m]]]:
            if rw[w][m] < rw[w][hus[w]]:
                return False
    return True


def exposed(n, MP, WP, wife):
    """All rotations exposed in matching `wife` (assumed stable), from the definitions, as frozensets of
    (man, woman) pairs together with the elimination result."""
    rw = [[0] * n for _ in range(n)]
    rm = [[0] * n for _ in range(n)]
    for a in range(n):
        for k, b in enumerate(WP[a]):
            rw[a][b] = k
        for k, b in enumerate(MP[a]):
            rm[a][b] = k
    hus = [0] * n
    for m in range(n):
        hus[wife[m]] = m
    nxt = {}
    sw = {}
    for m in range(n):
        for w in MP[m][rm[m][wife[m]] + 1:]:
            if rw[w][m] < rw[w][hus[w]]:
                nxt[m] = hus[w]
                sw[m] = w
                break
    rots = []
    done = set()
    for m0 in nxt:
        path, m = [], m0
        pos = {}
        while m in nxt and m not in pos and m not in done:
            pos[m] = len(path)
            path.append(m)
            m = nxt[m]
        if m in pos:
            cyc = path[pos[m]:]
            if len(cyc) >= 2:
                rots.append((frozenset((x, wife[x]) for x in cyc), {x: sw[x] for x in cyc}))
        done.update(path)
    return rots


def enumerate_ideals(n, rots, mchain_pos):
    """All ideals of P = sets I with I ∩ chain(x) a prefix for every man x; DFS over time with stopped men."""
    L = len(rots)
    res = []
    I = []

    def rec(u, stopped):
        if u == L:
            res.append(frozenset(I))
            return
        mm = 0
        for m in rots[u]:
            mm |= 1 << m
        if not stopped & mm:
            I.append(u)
            rec(u + 1, stopped)
            I.pop()
        rec(u + 1, stopped | mm)
    rec(0, 0)
    return res


def analyse(n, rots, MP=None, WP=None, full=True, expect_set=None, tag=""):
    """Returns (#ideals, set of M_I) after checking L4/L5/L7/L8 (and P)."""
    sim = simulate(n, rots)
    if not check(sim is not None, f"{tag}: H0 repeated couple"):
        return None
    slots, consumer, inputs, outputs = sim
    MPr, WPr = lists_from(n, slots)
    if MP is not None:
        check(MPr == MP and WPr == WP, f"{tag}: R list rule does not reproduce instance file")
    MP, WP = MPr, WPr
    mc, wc = person_chains(n, rots, slots, outputs)
    L = len(rots)
    # P: predecessors via input creators, via men chains, via women chains
    pred_in = [set(slots[s][2] for s in inputs[u] if slots[s][2] >= 0) for u in range(L)]
    pred_m = [set() for _ in range(L)]
    pred_w = [set() for _ in range(L)]
    for ch, pr in ((mc, pred_m), (wc, pred_w)):
        for c in ch:
            for a, b in zip(c, c[1:]):
                pr[b].add(a)
    check(pred_in == pred_m == pred_w, f"{tag}: P input-creator relation != men chains != women chains")
    nrel = sum(len(p) for p in pred_in)
    # each person's consecutive rotations comparable (direct generating relation)
    ok = all(a in pred_in[b] for ch in (mc, wc) for c in ch for a, b in zip(c, c[1:]))
    check(ok, f"{tag}: consecutive rotations of a person not related")
    ideals = enumerate_ideals(n, rots, None)
    # verify each enumerated set is a down-set of P and the enumeration has no duplicates
    check(len(set(ideals)) == len(ideals), f"{tag}: duplicate ideals")
    seenM = set()
    nexp = 0
    for I in ideals:
        check(all(pred_in[u] <= I for u in I), f"{tag}: enumerated set not an ideal")
        alive = [s for s in range(len(slots)) if (slots[s][2] == -1 or slots[s][2] in I)
                 and (consumer[s] is None or consumer[s] not in I)]
        men = [slots[s][0] for s in alive]
        women = [slots[s][1] for s in alive]
        if not check(sorted(men) == list(range(n)) and sorted(women) == list(range(n)), f"{tag}: L4 not perfect"):
            continue
        wife = [None] * n
        for s in alive:
            wife[slots[s][0]] = slots[s][1]
        if full:  # sequential application of rotations of I in time order
            w2 = list(range(n))
            for u in sorted(I):
                r = rots[u]
                new = [w2[r[(i + 1) % len(r)]] for i in range(len(r))]
                for m, w in zip(r, new):
                    w2[m] = w
            check(w2 == wife, f"{tag}: L4 M_I != sequential application")
        t = tuple(wife)
        check(t not in seenM, f"{tag}: L8 not injective")
        seenM.add(t)
        check(stable(n, MP, WP, wife), f"{tag}: L5 M_I unstable")
        if full:
            Min = [u for u in range(L) if u not in I and pred_in[u] <= I]
            ex = exposed(n, MP, WP, wife)
            want = {}
            for u in Min:
                want[frozenset((slots[s][0], slots[s][1]) for s in inputs[u])] = u
            got = {e[0]: e[1] for e in ex}
            check(set(got) == set(want), f"{tag}: L7 exposed rotations != Min(I)")
            for key, u in want.items():
                if key in got:
                    nw = list(wife)
                    for m, w in got[key].items():
                        nw[m] = w
                    # M_I / rho_u == M_{I+u}
                    J = I | {u}
                    al = [s for s in range(len(slots)) if (slots[s][2] == -1 or slots[s][2] in J)
                          and (consumer[s] is None or consumer[s] not in J)]
                    wj = [None] * n
                    for s in al:
                        wj[slots[s][0]] = slots[s][1]
                    check(nw == wj, f"{tag}: L7 M_I/rho_u != M_(I+u)")
                    nexp += 1
    if expect_set is not None:
        check(seenM == expect_set, f"{tag}: L8 {{M_I}} != listed stable matchings")
    return len(ideals), seenM, nrel, nexp, slots


def brute(n, MP, WP):
    return {p for p in itertools.permutations(range(n)) if stable(n, MP, WP, list(p))}


def main():
    nrand = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    total_ideals = 0
    for sf, inf, claim in CASES:
        n, rots = read_schedule(os.path.join(F09, sf))
        ni, MP, WP = read_instance(os.path.join(F09, inf))
        check(ni == n, sf)
        check(all(len(r) >= 2 and len(set(r)) == len(r) and all(0 <= m < n for m in r) for r in rots), f"{sf}: H1")
        n3 = sum(1 for r in rots if len(r) == 3)
        rev = simulate(n, rots, reverse=True)
        if rev is None:
            revs = "reverse convention: repeated couple"
        else:
            revs = "reverse convention: no repeat; reproduces instance: %s" % (lists_from(n, rev[0]) == (MP, WP))
        smf = os.path.join(F09, inf.replace(".txt", "_stable_matchings.txt"))
        listed = {tuple(int(x) - 1 for x in l.split()) for l in open(smf) if l.strip()}
        out = analyse(n, rots, MP, WP, full=True, expect_set=listed, tag=sf)
        if out is None:
            continue
        cnt, Ms, nrel, nexp, slots = out
        total_ideals += cnt
        check(cnt == claim == len(listed), f"{sf}: count {cnt} vs claim {claim} vs listed {len(listed)}")
        print(f"{sf}: n={n} rotations={len(rots)} (3-rotations {n3}) couples formed={len(slots)} (no repeat: H0 ok); "
              f"{revs}; instance reproduced; P generating relations={nrel} (input creators = men chains = women "
              f"chains); ideals={cnt}; M_I perfect+stable+distinct for all {cnt}; exposed-rotation checks={nexp}; "
              f"{{M_I}} == listed {len(listed)} stable matchings")
    print(f"F09 schedules: 4, ideals checked in total: {total_ideals}")
    # random schedules, sizes 2..4
    rng = random.Random(20261003)
    done = 0
    sizes = {2: 0, 3: 0, 4: 0}
    tries = 0
    nst = 0
    maxL = 0
    neg_tot = neg_diff = 0
    while done < nrand:
        tries += 1
        n = rng.randint(3, 7)
        Lmax = rng.randint(1, n * (n - 1))
        rots = []
        fails = 0
        while len(rots) < Lmax and fails < 60:  # grow a schedule, rejecting rotations that repeat a couple
            k = rng.choice([2, 2, 3, 3, 4]) if n >= 4 else rng.choice([2, 3])
            r = tuple(rng.sample(range(n), k))
            if simulate(n, rots + [r]) is None:
                fails += 1
            else:
                rots.append(r)
        if not rots:
            continue
        for r in rots:
            sizes[len(r)] += 1
        out = analyse(n, rots, full=True, tag=f"random#{done} n={n}")
        if out is None:
            continue
        cnt, Ms, _, _, slots = out
        MP, WP = lists_from(n, slots)
        B = brute(n, MP, WP)
        nst += len(B)
        check(B == Ms, f"random#{done} n={n} L={len(rots)}: brute {len(B)} vs ideals {cnt}")
        maxL = max(maxL, len(rots))
        # negative control: reverse the women's partner order for one woman (rule violated) -> usually differs
        w0 = max(range(n), key=lambda w: sum(1 for sl in slots if sl[1] == w))
        k0 = sum(1 for sl in slots if sl[1] == w0)
        if k0 >= 2:
            WPb = [list(x) for x in WP]
            WPb[w0][:k0] = WPb[w0][:k0][::-1]
            neg_tot += 1
            neg_diff += (brute(n, MP, WPb) != Ms)
        done += 1
    print(f"random schedules: {done} (n=3..7), rotations by size {sizes}; stable matchings by brute force "
          f"(all n! matchings) total {nst}; longest schedule {maxL}; set equality {{M_I}} = brute-force stable set in all {done}")
    print(f"negative control (one woman's partner order reversed, rule broken): {neg_diff} of {neg_tot} instances "
          f"no longer have stable set {{M_I}}")
    print("RESULT:", "PASS" if not FAIL else f"FAIL ({len(FAIL)} failures)")
    sys.exit(1 if FAIL else 0)


if __name__ == "__main__":
    main()
