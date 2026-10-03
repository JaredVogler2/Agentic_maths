#!/usr/bin/env python3
"""Swap schedules. A schedule on n men starts from M0 = {(i,i)} and is a list of swaps (a, b): men a and b exchange
their current partners (a must prefer his old partner, i.e. he moves down his list; the woman moves up hers).
Abstract poset: each swap is an element; for each man, his swaps form a chain in time order (type-1 precedences).
Ideal count by DP over time with state = set of 'stopped' men (closed form of 'each man takes a prefix of his chain,
the two men of a swap agree on it').
Canonical realisation: man list = partners in order of formation then the other women by index; woman list =
partners in reverse order then the other men by index."""
import os, sys, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "verification"))
import smp
RP = os.path.join(HERE, "..", "A5_rotation_poset", "rp")

def trajectory(n, S):
    wife = list(range(n)); mseq = [[i] for i in range(n)]; wseq = [[i] for i in range(n)]
    seen = {(i, i) for i in range(n)}
    for rot in S:  # rotation (m_0, ..., m_{r-1}): m_i takes the wife of m_{i+1 mod r}
        if len(set(rot)) != len(rot): return None
        new = [(m, wife[rot[(i + 1) % len(rot)]]) for i, m in enumerate(rot)]
        for c in new:
            if c in seen: return None
            seen.add(c); mseq[c[0]].append(c[1]); wseq[c[1]].append(c[0])
        for m, w in new: wife[m] = w
    return mseq, wseq

def ideals(n, S):
    cur = {0: 1}
    for rot in S:
        nxt = {}
        mm = sum(1 << m for m in rot)
        for s, c in cur.items():
            if not s & mm:
                nxt[s] = nxt.get(s, 0) + c
            t = s | mm; nxt[t] = nxt.get(t, 0) + c
        cur = nxt
    return sum(cur.values())

def realise(n, S, order_others=None):
    tr = trajectory(n, S)
    assert tr is not None, "repeated couple"
    mseq, wseq = tr
    MP = [s + [w for w in range(n) if w not in s] for s in mseq]
    WP = [s[::-1] + [m for m in range(n) if m not in s] for s in wseq]
    smp.validate(MP, WP)
    return MP, WP

def rp_count(MP, WP):
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
        fn = f.name
    smp.write_instance(fn, MP, WP, "tmp")
    out = subprocess.run([RP, "count", fn], capture_output=True, text=True).stdout
    os.unlink(fn)
    d = dict(x.split("=") for x in out.split() if "=" in x)
    return int(d["rotations"]), int(d["poset"]), int(d["mdfs"])

def from_instance(path):
    """Schedule of an all-size-2 instance along rp's chain order, women relabelled so M0 = identity."""
    sys.path.insert(0, HERE)
    import parse_poset
    n, R, I, rots, pred = parse_poset.poset(path)
    assert all(len(r) == 2 for r in rots)
    return n, [(r[0][0], r[1][0]) for r in rots], I

if __name__ == "__main__":
    for p in sys.argv[1:]:
        n, S, I = from_instance(p)
        MP, WP = realise(n, S)
        print(p, "n", n, "R", len(S), "instance ideals", I, "abstract", ideals(n, S), "canonical realisation (R, poset, mdfs)", rp_count(MP, WP))
