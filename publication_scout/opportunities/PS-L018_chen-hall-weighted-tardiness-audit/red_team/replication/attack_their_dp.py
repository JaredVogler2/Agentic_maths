"""Black-box attack on the discovery agent's dp_exact3 (claim C-C). Compiled copy path is argv[1].
Reference: brute force over all permutations' left-shifted schedules (Python, exact ints).
Adversarial families: ties in r/d/w, d < r, d < r+p, large weights (1e12), UB exactly OPT, OPT-1, and huge UB."""
import itertools, random, subprocess, sys

BIN = sys.argv[1]
def brute(p, J):
    best = None
    for perm in itertools.permutations(range(len(J))):
        C = 0; c = 0
        for j in perm:
            r, d, w = J[j]; C = max(C, r) + p; c += w * max(0, C - d)
        best = c if best is None or c < best else best
    return best

def run(p, J, UB):
    inp = f"{len(J)} {p} {UB}\n" + "".join(f"{r} {d} {w}\n" for r, d, w in J)
    out = subprocess.run([BIN], input=inp, capture_output=True, text=True).stdout.split()
    return None if out[0] == "NONE" else int(out[0])

rng = random.Random(20261004)
checked = bad = 0
for it in range(int(sys.argv[2])):
    N = rng.randint(1, 7); p = rng.choice([1, 2, 3, 5, 7, 10**6]); fam = it % 5
    J = []
    for _ in range(N):
        r = rng.randint(0, 3 * p) if fam != 1 else rng.choice([0, p, 2 * p])          # fam1: heavy release ties
        if fam == 2: d = rng.randint(0, r)                                             # d <= r (always late)
        elif fam == 3: d = r + p + rng.randint(-1, 1)                                  # boundary d = r+p +-1
        else: d = rng.randint(0, 5 * p)
        w = rng.randint(1, 4) if fam != 4 else rng.choice([1, 10**12, 10**12 + 1])     # fam4: huge weight ties
        J.append((r, d, w))
    opt = brute(p, J)
    res = [run(p, J, opt), run(p, J, opt - 1) if opt > 0 else None, run(p, J, 10**30)]
    checked += 1
    ok = res[0] == opt and res[1] is None and res[2] == opt
    if not ok:
        bad += 1; print("MISMATCH", p, J, opt, res)
print(f"attack_their_dp: {checked} instances x 3 UB settings, {bad} failures")
