#!/usr/bin/env python3
"""Mutation tests (Prompt2 section 11) for take2/T2-R05_irdcs-min-modulus-3/paper/check_h4.py; run as
    TMPDIR=<scratch dir> python3 take2/T2-R05_irdcs-min-modulus-3/paper/check_h4_mutations.py, run on a mirrored copy of the file tree in
a temporary directory (the repository is only read). Each mutation must make the checker exit non-zero; the unmutated
mirror must be accepted. For content mutations the manifest line is re-hashed, so the hash check cannot catch them."""
import hashlib, json, os, shutil, subprocess, sys, tempfile
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../.."))
SCR = None  # temporary directories go to tempfile's default (set TMPDIR to choose)
CHK = REPO + "/take2/T2-R05_irdcs-min-modulus-3/paper/check_h4.py"
MAN = "take2/T2-R05_irdcs-min-modulus-3/referee_2026-09-26/H4_manifest_lines.txt"
LAB = {"N3": "results/P05/base/N3", "M3": "results/P05/base/M3", "P": "results/P05/base/P",
       "cert_m4": "take2/T2-R05_irdcs-min-modulus-3/cert_m4"}
base = tempfile.mkdtemp(dir=SCR, prefix="mirror_")
for lab, d in LAB.items():
    shutil.copytree(os.path.join(REPO, d), os.path.join(base, d))
os.makedirs(os.path.join(base, os.path.dirname(MAN)))
shutil.copy(os.path.join(REPO, MAN), os.path.join(base, MAN))

def run(root):
    p = subprocess.run([sys.executable, CHK, MAN], cwd=root, capture_output=True, text=True, timeout=120)
    return p.returncode, (p.stdout + p.stderr).strip().splitlines()[-1][:110]

def with_mutation(fn):
    root = tempfile.mkdtemp(dir=SCR, prefix="mut_")
    shutil.rmtree(root); shutil.copytree(base, root)
    fn(root)
    r = run(root); shutil.rmtree(root); return r

def cert_path(root, rel):
    lab, name = rel.split("/"); return os.path.join(root, LAB[lab], name)

def edit_cert(rel, change, rehash=True):
    def fn(root):
        p = cert_path(root, rel); d = json.load(open(p)); change(d)
        raw = (json.dumps(d) + "\n").encode(); open(p, "wb").write(raw)
        if rehash:
            mp = os.path.join(root, MAN); lines = open(mp).read().splitlines()
            lines = [(rel + ":" + hashlib.sha256(raw).hexdigest()) if l.startswith(rel + ":") else l for l in lines]
            open(mp, "w").write("\n".join(lines) + "\n")
    return fn

def edit_manifest(change):
    def fn(root):
        mp = os.path.join(root, MAN); lines = open(mp).read().splitlines(); lines = change(lines)
        open(mp, "w").write("\n".join(lines) + "\n")
    return fn

def replace_file(rel, src_rel_repo):
    def fn(root):
        raw = open(os.path.join(REPO, src_rel_repo), "rb").read(); open(cert_path(root, rel), "wb").write(raw)
        mp = os.path.join(root, MAN); lines = open(mp).read().splitlines()
        lines = [(rel + ":" + hashlib.sha256(raw).hexdigest()) if l.startswith(rel + ":") else l for l in lines]
        open(mp, "w").write("\n".join(lines) + "\n")
    return fn

def shift(d):   d["classes"][0][0] = d["classes"][0][0] % d["classes"][0][1] + 1
def drop(d):    d["classes"].pop()
def dupmod(d):  d["classes"][1][1] = d["classes"][0][1]
def hdr(d):     d["n"] += 1
def unnorm(d):  d["classes"][0][0] += d["classes"][0][1]
def flt(d):     d["classes"][0][0] = float(d["classes"][0][0])
def boo(d):     # a residue 1 written as JSON true (Python bool, a subclass of int): must be rejected by the type check
    i = next(i for i, (a, m) in enumerate(d["classes"]) if a == 1); d["classes"][i][0] = True
def mod1(d):    d["classes"].append([1, 1])
def onept(d):   # split a 2-point class (a, m) into two 1-point classes with fresh large moduli: still an exact cover
    n = d["n"]; used = {m for _, m in d["classes"]}
    for i, (a, m) in enumerate(d["classes"]):
        if a + 2 * m > n:   # exactly two points a, a + m
            big = [M for M in range(n + 1, 3 * n) if M not in used][:2]
            d["classes"][i:i + 1] = [[a, big[0]], [a + m, big[1]]]; return
    raise RuntimeError("no 2-point class")

tests = [
    ("control: unmodified mirror (must ACCEPT)", lambda root: None, 0),
    ("file changed, manifest not updated", edit_cert("N3/n0041.json", hdr, rehash=False), 1),
    ("N3/n0041: residue shifted", edit_cert("N3/n0041.json", shift), 1),
    ("M3/n0200: last class dropped", edit_cert("M3/n0200.json", drop), 1),
    ("P/n0050: repeated modulus", edit_cert("P/n0050.json", dupmod), 1),
    ("P/n0100: header n off by one", edit_cert("P/n0100.json", hdr), 1),
    ("M3/n0150: residue not normalised (a + m)", edit_cert("M3/n0150.json", unnorm), 1),
    ("N3/n0060: float residue", edit_cert("N3/n0060.json", flt), 1),
    ("N3/n0061: boolean entry", edit_cert("N3/n0061.json", boo), 1),
    ("P/n0030: extra class with modulus 1", edit_cert("P/n0030.json", mod1), 1),
    ("P/n0017: 2-point class split into two 1-point classes (still exact)", edit_cert("P/n0017.json", onept), 1),
    ("cert_m4/n0020 replaced by P/n0020 (minimum modulus 3, valid IRDCS)", replace_file("cert_m4/n0020.json", "results/P05/base/P/n0020.json"), 1),
    ("N3/n0045 replaced by P/n0045 (valid IRDCS, has a multiple of 3)", replace_file("N3/n0045.json", "results/P05/base/P/n0045.json"), 1),
    ("M3/n0110 replaced by P/n0110 (valid IRDCS, not all multiples of 3)", replace_file("M3/n0110.json", "results/P05/base/P/n0110.json"), 1),
    ("manifest: last line removed", edit_manifest(lambda L: L[:-1]), 1),
    ("manifest: two lines swapped", edit_manifest(lambda L: [L[1], L[0]] + L[2:]), 1),
    ("manifest: a line duplicated in place of another", edit_manifest(lambda L: L[:5] + [L[4]] + L[6:]), 1),
]
bad = 0
for name, fn, want in tests:
    code, last = with_mutation(fn)
    ok = (code == 0) if want == 0 else (code != 0)
    bad += not ok
    print("%-4s exit=%d  %-70s | %s" % ("ok" if ok else "FAIL", code, name, last))
shutil.rmtree(base)
print("mutation tests: %d/%d behaved as required" % (len(tests) - bad, len(tests)))
