"""Mutation tests of the project's independent verifier verify/verify_cw.gp (PARI/GP).

Each mutant is a copy of one certificate record with a single deliberate defect.  The GP verifier is run on each
mutant separately (in a scratch directory; project files are only read).  A sound certificate checker must reject
every mutant marked MUST_REJECT.  Output: a table of mutant -> verifier verdict.
Run: python3 rt_verifier_mutations.py > rt_verifier_mutations.log
"""
import os
import subprocess
import tempfile

GP = "/home/user/Agentic_maths/publication_scout/ACTIVE_PROJECTS/PS-A02_chen_whitt/verify/verify_cw.gp"
FIN = "/home/user/Agentic_maths/publication_scout/ACTIVE_PROJECTS/PS-A02_chen_whitt/certificates/finite.gpdata"
STE = "/home/user/Agentic_maths/publication_scout/ACTIVE_PROJECTS/PS-A02_chen_whitt/certificates/steady.gpdata"

fin = open(FIN).read().splitlines()
ste = open(STE).read().splitlines()
UF = fin[0]                      # ["UF",2,2,1,F,Gu,F0,Gu]  (c_a^2=1, M_a=3, rho=1/2, c_s^2=2, M_s=4)
BU = [r for r in fin if r.startswith('["b-upper"')][0]
LG = [r for r in fin if r.startswith('["LG",2,2')][0]
assert UF.startswith('["UF",2,2,1,[0,32/65;5/3,1/5;13/6,4/13]')

MUTANTS = [
    # (name, finite records, steady records, must_reject, what it tests)
    ("M0 unmodified UF n=2 record (control)", [UF], [], False, "control"),
    ("M1 probabilities do not sum to 1", [UF.replace("4/13]", "5/13]", 1)], [], True, "normalisation check"),
    ("M2 violating and extremal law swapped", [UF.replace('[0,32/65;5/3,1/5;13/6,4/13],[1/6,9/11;2,2/11],[0,1/2;2,1/2]',
                                                           '[0,1/2;2,1/2],[1/6,9/11;2,2/11],[0,32/65;5/3,1/5;13/6,4/13]')],
     [], True, "strict inequality check"),
    ("M3 F_ext replaced by F_u = {1/2: 4/5, 3: 1/5} (not F_0; same moments)",
     [UF.replace('[1/6,9/11;2,2/11],[0,1/2;2,1/2],', '[1/6,9/11;2,2/11],[1/2,4/5;3,1/5],')], [], True,
     "identity of the extremal law"),
    ("M4 b-upper: G replaced by G_u with M_s = 8 (atom 16/3 > rho*M_s = 25/6)",
     [BU.replace('[0,171/245;5/3,34/145;49/12,96/1421]', '[8/21,49/52;16/3,3/52]')], [], True,
     "support bound of the violating law"),
    ("M5 UF: every service law scaled by 3/2 (mean 3/4, but the manuscript states rho = 1/2)",
     [UF.replace('[1/6,9/11;2,2/11]', '[1/4,9/11;3,2/11]')], [], True, "the stated rho (parameters are not in the record)"),
    ("M5b UF: every service law scaled by 2 (rho = 1, unstable)",
     [UF.replace('[1/6,9/11;2,2/11]', '[1/3,9/11;4,2/11]')], [], True, "rho < 1 (rejected only if no violation)"),
    ("M6 LG: sense flipped (+1 instead of -1)", [LG.replace('["LG",2,2,-1,', '["LG",2,2,1,')], [], True,
     "direction of the inequality"),
    ("M7 steady: first steady record with its extremal F replaced by a 3-point law with the same moments",
     [], [ste[0].replace(ste[0][ste[0].rfind("],[") + 3:], "0,0,0]")] if False else [], True, "(skipped)"),
]


def run(fin_rows, ste_rows):
    d = tempfile.mkdtemp(dir="/tmp/claude-0/-home-user-Agentic-maths/e2bd8002-24b7-53bc-8178-2650d3959671/scratchpad")
    os.makedirs(d + "/certificates")
    open(d + "/certificates/finite.gpdata", "w").write("\n".join(fin_rows) + ("\n" if fin_rows else ""))
    open(d + "/certificates/steady.gpdata", "w").write("\n".join(ste_rows) + ("\n" if ste_rows else ""))
    p = subprocess.run(["gp", "-q", "-f", GP], cwd=d, stdin=subprocess.DEVNULL, capture_output=True, text=True,
                       timeout=600)
    out = (p.stdout + p.stderr).strip().splitlines()
    out = [l for l in out if "Warning" not in l]
    rejected = any("***" in l or "error" in l.lower() for l in out) or not any("ALL" in l and "FINITE" in l for l in out)
    return rejected, out


print("%-95s %-12s %-10s %s" % ("mutant", "must reject", "verdict", "result"))
bad = 0
for name, f, s, must, what in MUTANTS:
    if what == "(skipped)":
        continue
    rej, out = run(f, s)
    verdict = "REJECTED" if rej else "ACCEPTED"
    flag = "ok" if rej == must else "VERIFIER GAP (%s not checked)" % what
    bad += rej != must
    print("%-95s %-12s %-10s %s" % (name, must, verdict, flag))
    for l in out[:3]:
        print("      | " + l[:150])
print("verifier gaps found: %d" % bad)
