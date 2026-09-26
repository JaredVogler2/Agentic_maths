#!/usr/bin/env python3
"""P06 / R8 experiment driver: one configuration -> synthesis -> held-out evaluation (-> inverse).

Usage:  python3 runs.py CONFIG.json OUT.json      (CONFIG may be a list of configurations)
A configuration is the Synth config (see synth.py) plus:
  lib:      name of a library ('GEN2', 'BETT_F', 'BETT_I', 'k3A', ... see make_preds) or explicit preds
  nheld:    held-out n (never used for fitting)
  inverse:  optional dict {dir, q, w, lib, mode, m}: synthesise an inverse from the forward map's
            outputs on the training n, then test inverse o forward = id on the held-out n.
Nothing here is a bijection claim.
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tcore as T  # noqa: E402
import libs  # noqa: E402
import synth  # noqa: E402
import bett_class  # noqa: E402


def make_preds(lib, k, w):
    if isinstance(lib, list):
        return lib
    if lib == "GEN2":
        return libs.gen2()
    if lib == "BETT_F":
        return bett_class.forward_spec()["preds"]
    if lib == "BETT_I":
        return bett_class.inverse_spec()["preds"]
    if lib.startswith("k%d" % k) and len(lib) == 3:
        return libs.library(k, w, lib[2])
    raise ValueError(lib)


def full_cfg(c):
    c = dict(c)
    c["preds"] = make_preds(c.get("lib", "GEN2"), c["k"], c["w"])
    c["rules"] = T.all_rules(c["k"], c["w"], c.get("cmin", -2), c.get("cmax", 2), c.get("bound_rel", False))
    return c


def heldout(spec, nheld, k, log=print):
    Tt = T.Transducer(spec)
    out = []
    for n in nheld:
        t0 = time.time()
        rep = T.evaluate(Tt, n, k)
        rep["s"] = round(time.time() - t0, 1)
        if "first_fail" in rep:
            rep["first_fail"] = {kk: str(vv) for kk, vv in rep["first_fail"].items()}
        log("  held-out n=%d: %s" % (n, {kk: vv for kk, vv in rep.items() if kk != "first_fail"}))
        out.append(rep)
        if not rep["ok"]:
            break
    return out


def run_one(c, log=print):
    cfg = full_cfg(c)
    log("config: %s" % {kk: vv for kk, vv in c.items() if kk not in ("preds",)})
    rec = synth.run_config(cfg, log=log)
    rec["lib"] = c.get("lib") if not isinstance(c.get("lib"), list) else "explicit"
    log("  -> %s (%.1fs, iters %s)" % (rec["status"], rec.get("time", 0), rec.get("iters")))
    if rec["status"] != "SAT":
        return rec
    log("  key predicates: %s; cells %d; train_ok %s" % (rec["key_preds"], rec["table_cells"], rec["train_ok"]))
    rec["heldout"] = heldout(rec["spec"], c.get("nheld", []), c["k"], log)
    rec["heldout_ok"] = all(h["ok"] for h in rec["heldout"]) and len(rec["heldout"]) == len(c.get("nheld", []))
    # compare with Bettinelli (k = 2)
    if c["k"] == 2:
        B = T.Transducer(bett_class.forward_spec() if c["src"] == "magog" else bett_class.inverse_spec())
        Tt = T.Transducer(rec["spec"])
        eq = {}
        for n in sorted(set(c["ntrain"]) | set(c.get("nheld", []))):
            if n > 7:
                continue
            objs = T.objects(c["src"], n, 2)
            eq[n] = sum(1 for X in objs if Tt.run(X, n)[0] == B.run(X, n)[0]) / len(objs)
        rec["agreement_with_bettinelli"] = eq
        log("  agreement with Bettinelli (fraction of objects): %s" % eq)
    inv = c.get("inverse")
    if inv and rec["heldout_ok"]:
        rec["inverse"] = run_inverse(rec["spec"], c, inv, log)
    return rec


def run_inverse(fspec, c, inv, log=print):
    F = T.Transducer(fspec)
    k = c["k"]
    fixed = {}
    for n in c["ntrain"]:
        pairs = []
        for X in T.objects(c["src"], n, k):
            Y, _ = F.run(X, n)
            pairs.append((Y, X))
        fixed[n] = pairs
    icfg = {"k": k, "src": c["tgt"], "tgt": c["src"], "dir": inv["dir"], "w": inv["w"], "q": inv["q"],
            "lib": inv.get("lib", c.get("lib")), "mode": inv.get("mode", "full"), "m": inv.get("m", 0),
            "ntrain": c["ntrain"], "symbreak": True}
    cfg = full_cfg(icfg)
    cfg["fixed"] = fixed
    log("  inverse synthesis: %s" % {kk: vv for kk, vv in icfg.items()})
    rec = synth.run_config(cfg, log=log)
    log("  -> inverse %s (%.1fs)" % (rec["status"], rec.get("time", 0)))
    if rec["status"] != "SAT":
        return rec
    log("  inverse key predicates: %s; cells %d; train_ok %s" % (rec["key_preds"], rec["table_cells"], rec["train_ok"]))
    G = T.Transducer(rec["spec"])
    ho = []
    for n in c.get("nheld", []):
        t0 = time.time()
        bad = undefined = 0
        objs = T.objects(c["src"], n, k)
        for X in objs:
            Y, _ = F.run(X, n)
            Z, why = G.run(Y, n)
            if Z is None:
                undefined += 1
            elif Z != X:
                bad += 1
        # also: G alone is a bijection target -> source
        repG = T.evaluate(G, n, k)
        row = {"n": n, "count": len(objs), "roundtrip_fail": bad, "undefined": undefined,
               "inverse_bijective": repG["ok"], "ok": bad == 0 and undefined == 0 and repG["ok"],
               "s": round(time.time() - t0, 1)}
        log("  inverse held-out n=%d: %s" % (n, row))
        ho.append(row)
        if not row["ok"]:
            break
    rec["heldout"] = ho
    rec["heldout_ok"] = all(h["ok"] for h in ho) and len(ho) == len(c.get("nheld", []))
    return rec


if __name__ == "__main__":
    cfgs = json.load(open(sys.argv[1]))
    if isinstance(cfgs, dict):
        cfgs = [cfgs]
    outp = sys.argv[2]
    res = []
    for c in cfgs:
        t0 = time.time()
        r = run_one(c)
        r["wall_s"] = round(time.time() - t0, 1)
        res.append(r)
        with open(outp, "w") as f:
            json.dump(res, f, indent=1)
