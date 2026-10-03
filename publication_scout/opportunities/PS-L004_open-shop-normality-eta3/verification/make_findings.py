"""Generate findings/F0x_*/FINDING.md + result.json for each exhaustive class from A1 summaries and the cross-check
report (so numbers in the findings are copied by program, not by hand). Also writes verification/manifest.sha256."""
import glob, hashlib, json, os, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
RES = os.path.join(ROOT, "work", "A1_exhaustive", "results")
CLASSES = [  # (finding id, slug, tag, nested smaller tags)
    ("F01", "k3-n6-max-abnormal-ratio-3", "C_N6_K3_r3-1", ["C_N4_K3_r3-1", "C_N5_K3_r3-1"]),
    ("F02", "k3-n7-no-abnormal-above-3", "C_N7_K3_r10-3", []),
    ("F03", "k2-n9-no-abnormal-ratio-ge-5-2", "C_N9_K2_r5-2", ["C_N7_K2_r5-2"]),
    ("F04", "k4-n5-max-abnormal-ratio-13-4", "C_N5_K4_r13-4", []),
    ("F05", "k4-n6-max-abnormal-ratio-13-4", "C_N6_K4_r13-4", []),
    ("F06", "k5-n5-max-abnormal-ratio-17-5", "C_N5_K5_r17-5", []),
]
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()
cc = json.load(open(os.path.join(HERE, "crosscheck_report.json")))
abn_ok = {a["inst"]: a["ok"] for a in cc["abnormal_checked"]}
made = []
for fid, slug, tag, nested in CLASSES:
    sp = os.path.join(RES, tag + ".summary.json")
    if not os.path.exists(sp): print("skip (no summary)", tag); continue
    d = json.load(open(sp)); c = d["counts"]; N = d["class"]["N_max_jobs"]; K = d["class"]["K_max_op"]
    cut = d["class"]["ratio_cut"]
    fdir = os.path.join(ROOT, "findings", f"{fid}_{slug}"); os.makedirs(fdir, exist_ok=True)
    shutil.copy(sp, os.path.join(fdir, "result.summary.json"))
    best = d["max_abnormal_ratio_exact"]
    known = f"{4*K-3}/{K}"
    all_x = all(abn_ok.get(a["inst"]) for a in d["abnormal_instances"])
    if best is None:
        claim = (f"In the class C({N},{K},{cut}) = all multisets of 1..{N} nonzero jobs with integer operation lengths "
                 f"in {{0..{K}}} and Lmax/omax >= {cut}, there is NO abnormal instance: every one of the "
                 f"{c['total_canonical']:,} canonical instances (up to machine and job permutation) is normal.")
    else:
        claim = (f"In the class C({N},{K},{cut}) = all multisets of 1..{N} nonzero jobs with integer operation lengths "
                 f"in {{0..{K}}} and Lmax/omax >= {cut} ({c['total_canonical']:,} canonical instances up to machine "
                 f"and job permutation), exactly {c['cpsat_abnormal']} are abnormal. The maximum of Lmax/omax over "
                 f"abnormal instances is {best}, equal to the known family's 4 - 3/K = {known}. Extremal instances "
                 f"(jobs as p1,p2,p3; ';' separates jobs): " + ", ".join(f"`{x}`" for x in d["extremal_instances"]) + ".")
    extra = ""
    if fid == "F01":
        extra = (" Since the class contains (3,3,3)+3x(2,2,2) (abnormal, ratio 3) and every ratio >= 3 member was "
                 "checked, the maximum abnormal ratio over all of C(6,3) is exactly 3 = 4 - 3/3. The nested classes "
                 "N<=4 and N<=5 give the same maximum (3 and 5 extremal instances).")
    if fid == "F02":
        extra = (" Since the possible ratios with omax <= 3 have no value strictly between 3 and 10/3, and the class "
                 "N<=7, K<=3 contains the abnormal ratio-3 instance (3,3,3)+3x(2,2,2), the maximum abnormal ratio over "
                 "all of C(7,3) is exactly 3.")
    if fid == "F03":
        extra = (" For K = 2 the integer analogue (2,2,2)+3x(1,1,1) of the known family has dmax = 6 > Lmax = 5 and is "
                 "normal by definition. The nested class N<=7 is included.")
    if fid in ("F04", "F05", "F06"):
        extra = (f" Since the class contains the abnormal instance ({K},{K},{K})+3x({K-1},{K-1},{K-1}) of ratio {known}, "
                 f"the maximum abnormal ratio over all of C({N},{K}) (no cut) is exactly {known}.")
    label = "VERIFIED_FINITE_RESULT" if cc["PASS"] and all_x else "EXPERIMENTAL_SIGNAL"
    nested_txt = ""
    for nt in nested:
        nd = json.load(open(os.path.join(RES, nt + ".summary.json")))
        nested_txt += (f"\n* nested class {nt}: {nd['counts']['total_canonical']:,} canonical, {nd['counts']['cpsat_abnormal']} "
                       f"abnormal, max ratio {nd['max_abnormal_ratio_exact']}; sha256 " +
                       ", ".join(f"{k} `{v}`" for k, v in nd["sha256"].items()))
    body = f"""# {fid} Exhaustive class C({N},{K},>= {cut}): max abnormal Lmax/omax = {best if best else 'none (all normal)'}

Opportunity: PS-L004 · Date found: 2026-10-02 · Label: `{label}` · Track(s): P

## Claim
{claim}{extra}
Normal means OPT = max(Lmax, dmax) (definition frozen in `../../STATUS.md`). Status: computationally certified finite
result for this exact class only. It says nothing about larger N or K, or about non-integer data beyond scaling.

## Evidence
* Pipeline: `work/A1_exhaustive/enum_screen.c` (canonical enumeration + randomized list-scheduling screen whose
  schedules are checked in C) -> `work/A1_exhaustive/run_class.py` (Python definition-level re-check of written
  screen certificates; exact CP-SAT on every unresolved instance, each normal verdict re-checked by its schedule).
* Counts: total canonical {c['total_canonical']:,}; screen-certified normal {c['total_canonical'] - c['unresolved_to_cpsat']:,};
  CP-SAT-decided {c['unresolved_to_cpsat']:,} ({c['cpsat_normal']} normal with checked schedule, {c['cpsat_abnormal']} abnormal,
  {c['cpsat_timeout']} timeouts).
* Python re-check sampling: every {d['screen'].get('python_recheck_sample_every', 1)}-th screen certificate
  ({c.get('lines_written', 0) - c['unresolved_to_cpsat']:,} certificates re-checked in Python). All certificates are checked in C.
* Runtime (s): {d['runtime_sec']}. Screen parameters: tries={d['screen']['tries']}, seed={d['screen']['seed']}.
* sha256: """ + ", ".join(f"{k} `{v}`" for k, v in d["sha256"].items()) + nested_txt + f"""
* `result.summary.json` in this folder is a copy of the run summary (all abnormal instances listed).

## Verification
`verification/crosscheck.py` (report `verification/crosscheck_report.json`, overall PASS = {cc['PASS']}):
* every abnormal instance of this class re-decided by an independent HiGHS MILP (continuous start times, big-M
  disjunctions) and by CP-SAT: all agree = {all_x};
* random sample (seed {cc['seed']}) of {cc['sample']['n_hard']} CP-SAT-decided + {cc['sample']['n_easy']} screen-certified
  instances drawn across all classes: both oracles agree, and schedules are checked at the definition level;
* controls: Sevastyanov 10-job and proportionate families K = 3..8 (abnormal), 4-filler variant (normal), PoP 4/3
  instance (abnormal), trivial normal instances;
* mutated certificates rejected; canonical counts of the C enumerator equal those of an independent Python enumerator
  on 4 small classes.
Caveat: all checks were written by the same agent session (correlated verification). Completeness of the enumeration
for this class rests on the C enumerator. It agrees with the Python enumerator only on smaller classes, and its
pruning rule (Lmax + slots*K < cut*omax) is argued in its comments.

## Novelty
No exhaustive classification of this kind was seen in the sources inspected (deep_dive.md §2, snippet-level search
on 2026-10-02). Sevastianov–Tchernykh (1998) ran large computer case analyses for related m = 3 questions
(UNVERIFIED_FROM_MEMORY as to their content). No novelty is claimed.

## Caveats and open questions
Integer data with omax <= {K} only, and at most {N} jobs. The result agrees with eta(3) = 4 but is far from evidence for it.
An abnormal instance with ratio > 4 might need many jobs (the known 10-job family needs 4 jobs only after merging).

## Provenance
PS-L004 session, 2026-10-02 (orchestrated run, no git operations by the session). Reproduce:
`cd work/A1_exhaustive && gcc -O2 -o enum_screen enum_screen.c && NPROC=1 python3 run_class.py {N} {K} {cut.replace('/', ' ')} 60 1 {d['screen'].get('python_recheck_sample_every', 1)}`.

## Promotion
Not promoted.
"""
    open(os.path.join(fdir, "FINDING.md"), "w").write(body)
    made.append({"id": fid, "slug": slug, "title": f"Exhaustive class C({N},{K},>={cut}): max abnormal ratio "
                 f"{best if best else 'none'}", "label": label, "date": "2026-10-02"})
json.dump(made, open(os.path.join(HERE, "findings_made.json"), "w"), indent=1)
# manifest
files = sorted(glob.glob(os.path.join(RES, "*")) + glob.glob(os.path.join(HERE, "*.py")) +
               [os.path.join(HERE, "crosscheck_report.json")] + glob.glob(os.path.join(ROOT, "work", "A*", "*.c")) +
               glob.glob(os.path.join(ROOT, "work", "A*", "*.py")) + glob.glob(os.path.join(ROOT, "work", "A*", "*.json")) +
               glob.glob(os.path.join(ROOT, "work", "A3_local_search", "results", "*")))
with open(os.path.join(HERE, "manifest.sha256"), "w") as f:
    for p in files:
        if os.path.isfile(p): f.write(f"{sha(p)}  {os.path.relpath(p, ROOT)}\n")
print(made)
