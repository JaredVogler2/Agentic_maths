# Reference checker for (H4). From the repository root:  python3 check_h4.py M
# where M = take2/T2-R05_irdcs-min-modulus-3/referee_2026-09-26/H4_manifest_lines.txt
import hashlib, json, sys
B, T = "results/P05/base/", "take2/T2-R05_irdcs-min-modulus-3/"
ROOT = {"N3": B + "N3", "M3": B + "M3", "P": B + "P", "cert_m4": T + "cert_m4"}
PRED = {"N3": lambda m: m % 3 != 0, "M3": lambda m: m % 3 == 0,
        "P": lambda m: m >= 4, "cert_m4": lambda m: m >= 4}
WANT = ([("N3", a) for a in range(41, 82)] + [("M3", n) for n in range(109, 327)]
        + [("D", n) for n in range(17, 217)])
def fail(msg): sys.exit("REJECT " + msg)   # an uncaught exception also rejects
text, seen = open(sys.argv[1], "rb").read(), []
for line in text.decode("ascii").splitlines():
    rel, digest = line.split(":")
    fam, name = rel.split("/")
    n, raw = int(name[1:5]), open(ROOT[fam] + "/" + name, "rb").read()
    if hashlib.sha256(raw).hexdigest() != digest: fail(rel + ": SHA-256 differs")
    cert = json.loads(raw)
    cl = [tuple(c) for c in cert["classes"]]
    if cert["n"] != n or len({m for a, m in cl}) != len(cl): fail(rel + ": n/moduli")
    count = [0] * (n + 1)
    for a, m in cl:
        if not (type(a) is int and type(m) is int and 1 <= a <= m and m >= 2
                and PRED[fam](m)): fail(rel + ": class (%r, %r)" % (a, m))
        points = range(a, n + 1, m)   # {x in [1,n] : x = a mod m}, as 1 <= a <= m
        if len(points) < 2: fail(rel + ": class with fewer than 2 points")
        for x in points: count[x] += 1
    if count[1:] != [1] * n: fail(rel + ": not an exact cover of [1, n]")
    seen.append(("D" if fam in ("P", "cert_m4") else fam, n))
if seen != WANT: fail("the manifest does not list exactly the lengths of (H4)")
print("ACCEPT", len(seen), "files; manifest", hashlib.sha256(text).hexdigest())
