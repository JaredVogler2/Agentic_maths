"""Red-team driver. Reads ONLY the certificate data file (spirals + covers + rotation systems)."""
import json, sys, time
import networkx as nx
from networkx.algorithms.isomorphism import GraphMatcher
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from rt_fullerene import *

CERT = "/home/user/Agentic_maths/publication_scout/opportunities/PS-L077_fullerene-clar-lower-bound/work/results/counterexample_certificates.json"


def analyse(name, v, spiral, claimed_C, cert=None, do_canon=True, kekule=False):
    t0 = time.time()
    print(f"=== {name}  v={v}  spiral={spiral}  claimed C={claimed_C}")
    G, faces, adj, S = build(spiral, v)
    check_fullerene(G, faces, v)
    hexes = [f for s, f in faces if s == 6]
    pents = [set(f) for s, f in faces if s == 5]
    print(f"  fullerene OK: cubic, 3-connected, planar, faces 12 pentagons + {len(hexes)} hexagons (= v/2-10 = {v//2-10}); "
          f"embedding faces == spiral faces")
    padj = sum(1 for a, b in itertools.combinations(pents, 2) if len(a & b) == 2)
    aut = sum(1 for _ in GraphMatcher(G, G).isomorphisms_iter())
    print(f"  pentagon adjacencies={padj}  |Aut|={aut}")
    if do_canon:
        sp = unwind_all(adj, S)
        canon = min(sp)
        print(f"  #spirals found={len(sp)} (of {6*v} starts); canonical spiral={list(canon)}; "
              f"matches input: {list(canon)==list(spiral)}")
        G2, f2, _, _ = build(list(canon), v)
        assert nx.is_isomorphic(G, G2)
    # exact Clar number, method 1: enumeration + Edmonds
    best, counts, wit = clar_enum(G, hexes, claimed_C + 1)
    print(f"  ENUM: resonant sets per size {dict(sorted(counts.items()))}; max size (cap C+1={claimed_C+1}) = {best}")
    # method 2: SAT
    satC, model = clar_sat(G, hexes, claimed_C)
    satC1, _ = clar_sat(G, hexes, claimed_C + 1)
    if satC:
        okm, msg = verify_cover(G, [hexes[i] for i in model[0]], model[1])
    print(f"  SAT: cover with >= {claimed_C}: {satC} (model check {okm if satC else None}); with >= {claimed_C+1}: {satC1}")
    verdict = (best == claimed_C) and satC and okm and (not satC1)
    # certificate from discovery file
    if cert is not None:
        T = nx.Graph()
        for a, nb in enumerate(cert["rotation_system"]):
            for b in nb:
                T.add_edge(a, b)
        gm = GraphMatcher(T, G)
        iso = gm.is_isomorphic()
        phi = gm.mapping if iso else None
        print(f"  discovery rotation-system graph isomorphic to my spiral graph: {iso}")
        if iso:
            hx = [frozenset(phi[x] for x in h) for h in cert["clar_cover_hexagons"]]
            hexset = set(frozenset(h) for h in hexes)
            allfaces = all(h in hexset for h in hx)
            mm = [(phi[a], phi[b]) for a, b in cert["clar_cover_matching"]]
            ok, msg = verify_cover(G, hx, mm)
            print(f"  discovery cover: {len(hx)} hexagons, all hexagonal faces of my graph: {allfaces}; cover check: {ok} ({msg})")
            verdict = verdict and allfaces and ok and len(hx) == claimed_C
            # mutated cover negative controls
            muts = []
            # (a) drop one matching edge
            muts.append(("drop matching edge", hx, mm[1:]))
            # (b) replace a hexagon by a different hexagonal face
            other = [h for h in hexset if h not in hx][0]
            muts.append(("swap a hexagon", [other] + hx[1:], mm))
            # (c) rewire a matching edge to a non-edge
            a, b = mm[0]; c, d = mm[1]
            if not G.has_edge(a, c):
                muts.append(("rewire matching to non-edge", hx, [(a, c), (b, d)] + mm[2:]))
            else:
                muts.append(("rewire matching", hx, [(a, d), (b, c)] + mm[2:]))
            for nm, h2, m2 in muts:
                ok2, msg2 = verify_cover(G, h2, m2)
                ok2 = ok2 and all(h in hexset for h in h2)
                print(f"    NEG control [{nm}]: accepted={ok2} ({msg2})")
                verdict = verdict and not ok2
    if kekule:
        print(f"  Kekule count = {count_pm(G)}")
    bound = (v - 20) / 10
    print(f"  C={best}  (v-20)/10={bound}  violates: {best < bound}   VERDICT={'CONFIRMED' if verdict else 'PROBLEM'}  [{time.time()-t0:.1f}s]")
    sys.stdout.flush()
    return best


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    if which in ("controls", "all"):
        analyse("C60 Ih control (published C=8)", 60, [1, 7, 9, 11, 13, 15, 18, 20, 22, 24, 26, 32], 8, kekule=True)
        analyse("C70 D5h control (published C=9)", 70, [1, 7, 9, 11, 13, 15, 27, 29, 31, 33, 35, 37], 9)
        # wrong-claim negative control: claim C60 has C=7 -> enumeration should find 8 (cap 8)
        G, faces, adj, S = build([1, 7, 9, 11, 13, 15, 18, 20, 22, 24, 26, 32], 60)
        hexes = [f for s, f in faces if s == 6]
        b, _, _ = clar_enum(G, hexes, 8)
        print(f"NEG control: claimed C(C60)=7 -> found resonant set of size {b} -> claim rejected: {b > 7}")
        print(f"NEG control: windup of non-fullerene spiral raises: ", end="")
        try:
            build([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12], 60); print("NO (bad)")
        except (SpiralError, AssertionError) as e:
            print("yes:", type(e).__name__, e)
    if which in ("cases", "all"):
        certs = json.load(open(CERT))
        for c in certs:
            analyse(c["label"], c["v"], c["spiral"], c["clar_number"], cert=c, kekule=(c["v"] == 44))
