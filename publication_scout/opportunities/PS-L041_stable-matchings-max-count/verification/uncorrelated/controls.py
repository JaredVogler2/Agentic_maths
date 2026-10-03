"""Format-interpretation checks and negative controls."""
import random, time
import count_clingo, count_pysat, count_brute
from sm_parse import parse, write
from run_recount import TARGETS, log

def both(n, mp, wp):
    a = count_clingo.count(n, mp, wp)[0]; b = count_pysat.count(n, mp, wp)[0]
    assert a == b, ("clingo/pysat disagree", a, b)
    return a

def inv(pref):  # interpret row as rank vector instead of preference list
    n = len(pref); out = []
    for row in pref:  # row[j] = rank (0-based) given to partner j  -> preference list
        out.append(sorted(range(n), key=lambda j: row[j]))
    return out

def main():
    # 1. Hand-sized n=3 instances with hand-derived counts
    # (a) identical preferences: men all 1>2>3, women all 1>2>3 -> unique stable matching (1-1, 2-2, 3-3):
    #     man 1 and woman 1 mutually top -> must be matched; recursively the rest. Count 1.
    I = [[0, 1, 2]] * 3
    log("HAND", "n3_identical", 3, 1, both(3, I, I), count_brute.count(3, I, I)[0])
    # (b) cyclic Latin: man i lists w_i, w_{i+1}, w_{i+2}; woman j lists m_{j+1}, m_{j+2}, m_j (indices mod 3).
    #     By hand: the three "diagonal" matchings m_i-w_{i+s} (s=0,1,2) give every man his (s+1)-th choice and
    #     every woman her (3-s)-th choice; in each, a man prefers w only if w ranks him strictly below her
    #     partner, so none has a blocking pair. Hand-derived count 3 (= M(3)); that the 3 non-diagonal
    #     matchings are unstable is confirmed here by brute force.
    mp = [[(i + k) % 3 for k in range(3)] for i in range(3)]
    wp = [[(j + 1) % 3, (j + 2) % 3, j] for j in range(3)]
    log("HAND", "n3_cyclic_latin", 3, 3, both(3, mp, wp), count_brute.count(3, mp, wp)[0])
    # (c) n=2 textbook: m1: w1>w2, m2: w2>w1, w1: m2>m1, w2: m1>m2 -> 2 stable matchings
    log("HAND", "n2_textbook", 2, 2, both(2, [[0,1],[1,0]], [[1,0],[0,1]]), "-")

    # 2. Format interpretation: preference-list (used) vs rank-vector reading; swapped blocks
    for name in ("helix_n3", "helix_n5", "helix_n7", "F03_n7_85", "ong2025_n7"):
        path, claimed = [(p, c) for nm, p, c, _ in TARGETS if nm == name][0]
        n, mp, wp = parse(path)
        pl = both(n, mp, wp)
        rk = both(n, inv(mp), inv(wp))
        sw = both(n, wp, mp)   # first block read as women
        rkm = both(n, inv(mp), wp); rkw = both(n, mp, inv(wp))
        log("FORMAT", name, n, claimed, f"pref_lists={pl}", f"rank_vectors={rk}", f"rank_men_only={rkm}",
            f"rank_women_only={rkw}", f"blocks_swapped={sw}")

    # 3. Negative controls: swap two entries in one list of each instance
    rng = random.Random(20261003)
    for name, path, claimed, _ in TARGETS:
        n, mp, wp = parse(path)
        if n > 15: continue
        changed = 0; trials = 6; res = []
        for t in range(trials):
            mp2 = [list(r) for r in mp]; wp2 = [list(r) for r in wp]
            side = rng.choice("MW"); who = rng.randrange(n); a, b = rng.sample(range(n), 2)
            L = (mp2 if side == "M" else wp2)[who]
            L[a], L[b] = L[b], L[a]
            c = both(n, mp2, wp2)
            res.append(f"{side}{who+1}:swap({a+1},{b+1})->{c}")
            changed += (c != claimed)
        log("NEGCTRL", name, n, claimed, f"changed {changed}/{trials}", ";".join(res))
    # adjacent top-two swap in man 1's list (a deterministic perturbation)
    for name, path, claimed, _ in TARGETS:
        n, mp, wp = parse(path)
        if n > 15: continue
        mp2 = [list(r) for r in mp]; mp2[0][0], mp2[0][1] = mp2[0][1], mp2[0][0]
        c = both(n, mp2, wp)
        log("NEGCTRL_TOP2_M1", name, n, claimed, c, "changed" if c != claimed else "UNCHANGED")
    # 4. Random instances: clingo vs pysat vs brute agreement
    k = 0
    for t in range(60):
        n = rng.choice([3, 4, 5, 6, 7])
        mp = [rng.sample(range(n), n) for _ in range(n)]; wp = [rng.sample(range(n), n) for _ in range(n)]
        a = count_clingo.count(n, mp, wp)[0]; b = count_pysat.count(n, mp, wp)[0]; c = count_brute.count(n, mp, wp)[0]
        assert a == b == c, (mp, wp, a, b, c)
        k += 1
    log("RANDOM_AGREE", f"{k} random instances n in 3..7: clingo == pysat == brute on all")

if __name__ == '__main__':
    main()
