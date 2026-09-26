#!/usr/bin/env python3
"""T2-R05 (repository P05): recompute and pin the finite hypothesis (H4) of S11; optionally write certs_m4_v2/.

(H4) = N3 41..81 and M3 109..326 (both taken from the 351-file hypothesis (H) of research/P05_PROOF.md), plus, for
each 17 <= n <= 216, ONE direct certificate with every modulus >= 4:
    results/P05/base/P/nNNNN.json            if its minimum modulus is >= 4,
    take2/T2-R05_irdcs-min-modulus-3/cert_m4/nNNNN.json   otherwise (n = 20, 22, 37, 79, 98, 104, 133, 190).

Manifest convention (the one of research/P05_PROOF.md section 11.2 for (H), and of referee_2026-09-26/):
  * one line per file:  <label>/nNNNN.json:<SHA-256 of the file's raw bytes, 64 lowercase hex digits>
  * <label> is N3, M3 or P (sub-directories of results/P05/base/) or cert_m4 (sub-directory of the T2-R05 folder);
    nNNNN is the length, zero-padded to 4 digits;
  * every line ends with one LF ("\\n"), the last line included; no header, no blank lines; ASCII;
  * order: N3 41..81, then M3 109..326, then the direct certificate for n = 17, 18, ..., 216;
  * manifest hash = SHA-256 of the concatenation of all lines (459 lines for (H4)).
The same convention with the order N3 41..81, M3 109..326, P 17..108 gives the 351-file (H) manifest f0768e6c...

Every file is also checked from the definition (strict JSON; header n = file name, min_hits = 2, family field;
integer entries; m >= 2; 1 <= a <= m; pairwise distinct moduli; family predicate N3: 3 does not divide m, M3: 3 divides
m, direct certificates: m >= 4; every x in [1, n] in exactly one class; every class >= 2 points of [1, n]), by two
algorithms (stepping through each class; and arithmetic hit counts floor((n - a)/m) + 1 >= 2 summing to n combined with
the stepping disjointness).

Standard library only. Run from the repository root:
    python3 take2/T2-R05_irdcs-min-modulus-3/h4_manifest.py            # check + print manifests
    python3 take2/T2-R05_irdcs-min-modulus-3/h4_manifest.py --write-v2 # also (re)write certs_m4_v2/ (idempotent)
Output is also written to take2/T2-R05_irdcs-min-modulus-3/h4_manifest.log.
"""
import hashlib
import json
import os
import re
import sys
import time

BASE = "results/P05/base"
T2 = "take2/T2-R05_irdcs-min-modulus-3"
CERT_M4 = os.path.join(T2, "cert_m4")
V2 = os.path.join(T2, "certs_m4_v2")
EXPECT = {
    "H": "f0768e6c739066810df7dfeeb2f1e5414a2fc51288d3840a66ba86ebccee6f8b",
    "M3_269": "a4a2362c1460f59481a94cc3bf7988a0545cdc4f12e080a1cdeafd1524f9b664",
    "H4": "b714ca56249e5a09366edb92cfc5ebdd08528b5498a3c19665119ba1e1c596eb",
}
GAPS = [20, 22, 37, 79, 98, 104, 133, 190]
LOGLINES = []


def out(s=""):
    print(s)
    LOGLINES.append(s)


def strict_load(raw):
    def pairs(ps):
        keys = [k for k, _ in ps]
        if len(keys) != len(set(keys)):
            raise ValueError("duplicate JSON key")
        return dict(ps)

    def bad_const(c):
        raise ValueError("non-finite JSON constant " + c)

    def bad_float(f):
        raise ValueError("float in JSON: " + f)

    return json.loads(raw.decode("ascii"), object_pairs_hook=pairs, parse_constant=bad_const, parse_float=bad_float)


def isint(v):
    return type(v) is int  # rejects bool


def check_cover(n, classes, pred):
    """Return a list of problems (empty = valid) for the class list against [1, n] and the modulus predicate."""
    probs = []
    if not isinstance(classes, list) or not classes:
        return ["classes missing or empty"]
    cl = []
    for c in classes:
        if not (isinstance(c, list) and len(c) == 2 and isint(c[0]) and isint(c[1])):
            return ["malformed class %r" % (c,)]
        a, m = c
        if m < 2 or not (1 <= a <= m):
            probs.append("class (%d, %d) not normalised or m < 2" % (a, m))
        if not pred(m):
            probs.append("modulus %d violates the family predicate" % m)
        cl.append((a, m))
    mods = [m for _, m in cl]
    if len(set(mods)) != len(mods):
        probs.append("repeated modulus")
    if probs:
        return probs
    # algorithm 1: stepping, count array
    cnt = [0] * (n + 1)
    for a, m in cl:
        h = 0
        for x in range(a, n + 1, m):
            cnt[x] += 1
            h += 1
        if h < 2:
            probs.append("class (%d, %d) has %d point(s) in [1, %d]" % (a, m, h, n))
    if any(c != 1 for c in cnt[1:]):
        probs.append("not an exact cover of [1, %d] (stepping)" % n)
    # algorithm 2: arithmetic hit counts must be >= 2 and sum to n (with disjointness from algorithm 1)
    hits = [((n - a) // m + 1) if a <= n else 0 for a, m in cl]
    if min(hits) < 2 or sum(hits) != n:
        probs.append("arithmetic hit counts: min %d, sum %d != n = %d" % (min(hits), sum(hits), n))
    return probs


PRED = {"N3": lambda m: m % 3 != 0, "M3": lambda m: m % 3 == 0, "P": lambda m: m >= 3, "P4": lambda m: m >= 4}


def path_of(label, n):
    root = {"N3": BASE + "/N3", "M3": BASE + "/M3", "P": BASE + "/P", "cert_m4": CERT_M4, "certs_m4_v2": V2}[label]
    return os.path.join(root, "n%04d.json" % n)


def load_checked(label, n, pred_name):
    raw = open(path_of(label, n), "rb").read()
    d = strict_load(raw)
    fam_expect = {"N3": "N3", "M3": "M3", "P": "P", "cert_m4": "P", "certs_m4_v2": "P"}[label]
    probs = []
    if d.get("n") != n or not isint(d.get("n")):
        probs.append("header n != file name")
    if d.get("family") != fam_expect:
        probs.append("header family %r != %r" % (d.get("family"), fam_expect))
    if d.get("min_hits") != 2:
        probs.append("header min_hits != 2")
    probs += check_cover(n, d.get("classes"), PRED[pred_name])
    if probs:
        raise SystemExit("FAIL %s/n%04d.json: %s" % (label, n, "; ".join(probs)))
    return raw, d


def manifest(entries):
    """entries: list of (label, n, raw bytes) -> (text, sha256 hex)."""
    text = "".join("%s/n%04d.json:%s\n" % (lab, n, hashlib.sha256(raw).hexdigest()) for lab, n, raw in entries)
    return text, hashlib.sha256(text.encode("ascii")).hexdigest()


def minmod(d):
    return min(m for _, m in d["classes"])


def v2_document(n, raw_orig, d, rerun):
    """Header-fixed copy of cert_m4/nNNNN.json (REFEREE_2026-09-26.md finding F4). Classes are copied unchanged."""
    prov = {
        "found_by": "OR-Tools CP-SAT (Python API), feasibility model without objective",
        "model": "one Boolean per class (a, m) with 4 <= m <= n - 1, 1 <= a <= m, a + m <= n (so >= 2 points); "
                 "ExactlyOne over the classes containing x, for every x in [1, n]; AtMostOne per modulus",
        "parameters": {"num_workers": 1, "max_time_in_seconds": 20, "random_seed": "not set (CP-SAT default)"},
        "status": "OPTIMAL = CP-SAT's status for a solved model without objective; the minimum modulus "
                  "(%d here) is incidental, it was not optimised" % minmod(d),
        "script": "take2/T2-R05_irdcs-min-modulus-3/t2r05_min_modulus4_pilot.py, function cpsat_m4; command "
                  "'python3 take2/T2-R05_irdcs-min-modulus-3/t2r05_min_modulus4_pilot.py 3000 20' from the repository root",
        "first_run": "2026-09-26, about 06:50 UTC, take2 audit (AUDIT.md section 4, row R12); the OR-Tools version was "
                     "not written down in that run; the container had OR-Tools 9.15.6755 installed",
        "rerun": rerun,
        "original_file": "take2/T2-R05_irdcs-min-modulus-3/cert_m4/n%04d.json" % n,
        "original_sha256": hashlib.sha256(raw_orig).hexdigest(),
    }
    checks = ("same class list as the original file, which was accepted by verifiers/p05_verify.c, verifiers/p05_verify.py "
              "and verifiers/p05_verify_rs with --min-modulus 4 (AUDIT.md section 4, row R12), by "
              "independent_check/s11_check.py and by referee_2026-09-26/referee_check.py (REFEREE_2026-09-26.md C3, C11)")
    fields = [
        ("n", n),
        ("family", "P"),
        ("family_label", "P4"),
        ("family_label_meaning", "every modulus >= 4 (stronger than family P, whose predicate is every modulus >= 3); "
                                 "'family' stays 'P' because verifiers/p05_verify_rs accepts only P, N3, M3 there"),
        ("min_modulus", 4),
        ("min_hits", 2),
        ("classes", d["classes"]),
        ("provenance", prov),
        ("checks", checks),
        ("note", "certs_m4_v2 = header-fixed copy made 2026-09-26 (REFEREE_2026-09-26.md finding F4); the original in "
                 "cert_m4/ is unchanged and is the file pinned by the (H4) manifest b714ca56...96eb (MANIFEST_H4.md)"),
    ]
    body = ",\n".join(" %s: %s" % (json.dumps(k), json.dumps(v)) for k, v in fields)
    return ("{\n" + body + "\n}\n").encode("ascii")


def rerun_info():
    """Parse certs_m4_v2/cpsat_rerun_2026-09-26.log (written by the CP-SAT re-run of 2026-09-26)."""
    info = {}
    p = os.path.join(V2, "cpsat_rerun_2026-09-26.log")
    if not os.path.exists(p):
        return info
    head = open(p).readline().strip()
    stamp = re.search(r"(\d{4}-\d\d-\d\d \d\d:\d\d):\d\d UTC.*ortools ([0-9.]+)", head)
    for line in open(p):
        mm = re.match(r"n=(\d+) status=(\w+) wall=([0-9.]+)s literal_check=(\w+) .* identical_to_stored_cert_m4=(\w+)", line)
        if mm:
            info[int(mm.group(1))] = ("%s UTC, OR-Tools %s, same model and parameters: status %s, wall %s s, class "
                                      "list identical to the stored certificate: %s (certs_m4_v2/cpsat_rerun_2026-09-26.log)"
                                      % (stamp.group(1), stamp.group(2), mm.group(2), mm.group(3), mm.group(5)))
    return info


def main():
    t0 = time.time()
    write_v2 = "--write-v2" in sys.argv[1:]
    out("# h4_manifest.py run %s UTC (python %s)" % (time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()), sys.version.split()[0]))
    raw = {}
    docs = {}
    for a in range(41, 82):
        raw[("N3", a)], docs[("N3", a)] = load_checked("N3", a, "N3")
    for n in list(range(98, 108)) + list(range(109, 327)):
        raw[("M3", n)], docs[("M3", n)] = load_checked("M3", n, "M3")
    for n in range(17, 217):
        raw[("P", n)], docs[("P", n)] = load_checked("P", n, "P")
    for n in GAPS:
        raw[("cert_m4", n)], docs[("cert_m4", n)] = load_checked("cert_m4", n, "P4")
    out("checked from the definition: N3 41..81 (41), M3 98..107 + 109..326 (228), P 17..216 (200), cert_m4 (8): all valid")

    # (H), the 351-file hypothesis of research/P05_PROOF.md
    h = [("N3", a) for a in range(41, 82)] + [("M3", n) for n in range(109, 327)] + [("P", n) for n in range(17, 109)]
    _, hh = manifest([(l, n, raw[(l, n)]) for l, n in h])
    out("(H)  %d files, manifest %s  %s" % (len(h), hh, "MATCH" if hh == EXPECT["H"] else "MISMATCH"))

    # 269-file manifest of the divisible-by-3 statement (research/P05_M3_THEOREM.md); try the two natural orders
    for name, order in (("N3 41..81, M3 109..326, M3 98..107", [("N3", a) for a in range(41, 82)] + [("M3", n) for n in range(109, 327)] + [("M3", n) for n in range(98, 108)]),
                        ("N3 41..81, M3 98..107, M3 109..326", [("N3", a) for a in range(41, 82)] + [("M3", n) for n in range(98, 108)] + [("M3", n) for n in range(109, 327)])):
        _, hm = manifest([(l, n, raw[(l, n)]) for l, n in order])
        out("M3 statement, 269 files, order %s: %s  %s" % (name, hm, "MATCH" if hm == EXPECT["M3_269"] else "no match"))

    # (H4): selection rule for the direct certificates, recomputed from the files
    direct = {}
    for n in range(17, 217):
        direct[n] = ("P", n) if minmod(docs[("P", n)]) >= 4 else ("cert_m4", n)
    gaps = [n for n in range(17, 217) if direct[n][0] == "cert_m4"]
    out("n in 17..216 whose stored P certificate has minimum modulus < 4: %s  %s" % (gaps, "as expected" if gaps == GAPS else "UNEXPECTED"))
    for n in range(17, 217):
        if direct[n][0] == "P" and not all(m >= 4 for _, m in docs[("P", n)]["classes"]):
            raise SystemExit("internal error")
    h4 = [("N3", a) for a in range(41, 82)] + [("M3", n) for n in range(109, 327)] + [direct[n] for n in range(17, 217)]
    text4, h4hash = manifest([(l, n, raw[(l, n)]) for l, n in h4])
    ref_lines = open(os.path.join(T2, "referee_2026-09-26/H4_manifest_lines.txt"), "rb").read()
    out("(H4) %d files (N3 41, M3 218, P %d, cert_m4 %d; outside (H): %d), manifest %s  %s"
        % (len(h4), sum(l == "P" for l, _ in h4), sum(l == "cert_m4" for l, _ in h4),
           sum(1 for l, n in h4 if (l == "P" and n > 108) or l == "cert_m4"), h4hash,
           "MATCH" if h4hash == EXPECT["H4"] else "MISMATCH"))
    out("(H4) lines byte-identical to referee_2026-09-26/H4_manifest_lines.txt: %s" % (text4.encode("ascii") == ref_lines))
    out("(H4) minimum modulus of the direct certificates: min %d, max %d"
        % (min(minmod(docs[d]) for d in direct.values()), max(minmod(docs[d]) for d in direct.values())))

    # certs_m4_v2 (REFEREE_2026-09-26.md finding F4)
    if write_v2:
        info = rerun_info()
        os.makedirs(V2, exist_ok=True)
        for n in GAPS:
            doc = v2_document(n, raw[("cert_m4", n)], docs[("cert_m4", n)],
                              info.get(n, "not re-run"))
            p = path_of("certs_m4_v2", n)
            if os.path.exists(p) and open(p, "rb").read() == doc:
                continue
            with open(p, "wb") as fh:
                fh.write(doc)
        out("certs_m4_v2/: 8 files written (or already identical)")
    if all(os.path.exists(path_of("certs_m4_v2", n)) for n in GAPS):
        for n in GAPS:
            r2, d2 = load_checked("certs_m4_v2", n, "P4")
            if d2["classes"] != docs[("cert_m4", n)]["classes"] or d2.get("min_modulus") != 4 or d2.get("family_label") != "P4":
                raise SystemExit("FAIL certs_m4_v2/n%04d.json: classes or header differ" % n)
            raw[("certs_m4_v2", n)] = r2
        h4v2 = [(("certs_m4_v2", n) if l == "cert_m4" else (l, n)) for l, n in h4]
        _, h4v2hash = manifest([(l, n, raw[(l, n)]) for l, n in h4v2])
        out("certs_m4_v2: 8 files valid with every modulus >= 4, classes identical to cert_m4, headers min_modulus 4 / family_label P4")
        out("(H4-v2) = (H4) with the 8 cert_m4 lines replaced by certs_m4_v2 lines: manifest %s" % h4v2hash)
        for n in GAPS:
            out("  certs_m4_v2/n%04d.json:%s" % (n, hashlib.sha256(raw[("certs_m4_v2", n)]).hexdigest()))
    out("elapsed %.1f s" % (time.time() - t0))
    with open(os.path.join(T2, "h4_manifest.log"), "w") as fh:
        fh.write("\n".join(LOGLINES) + "\n")


if __name__ == "__main__":
    main()
