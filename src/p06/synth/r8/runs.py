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


def heldout(spec, nheld, k, log=print, stats=False):
    Tt = T.Transducer(spec)
    out = []
    for n in nheld:
        t0 = time.time()
        rep = T.evaluate(Tt, n, k)
        if stats and rep["ok"]:
            rep["stats_not_preserved"] = stats_ok(Tt, n, k)
        rep["s"] = round(time.time() - t0, 1)
        if "first_fail" in rep:
            rep["first_fail"] = {kk: str(vv) for kk, vv in rep["first_fail"].items()}
        log("  held-out n=%d: %s" % (n, {kk: vv for kk, vv in rep.items() if kk != "first_fail"}))
        out.append(rep)
        if not rep["ok"]:
            break
    return out


def stats_ok(Tt, n, k):
    """number of objects whose Krattenthaler statistics are NOT preserved (None if the map fails)."""
    bad = 0
    for X in T.objects(Tt.src, n, k):
        Y, _ = Tt.run(X, n)
        if Y is None:
            return None
        if T.kr_stats(Tt.src, X, n, k) != T.kr_stats(Tt.tgt, Y, n, k):
            bad += 1
    return bad


def run_one(c, log=print):
    cfg = full_cfg(c)
    log("config: %s" % {kk: vv for kk, vv in c.items() if kk not in ("preds",)})
    rec = synth.run_config(cfg, log=log)
    rec["lib"] = c.get("lib") if not isinstance(c.get("lib"), list) else "explicit"
    log("  -> %s (%.1fs, iters %s)" % (rec["status"], rec.get("time", 0), rec.get("iters")))
    if rec["status"] != "SAT":
        return rec
    return post(rec, c, log)


def post(rec, c, log=print):
    """Validation / held-out evaluation, Bettinelli comparison, inverse synthesis for a frozen spec."""
    log("  key predicates: %s; exception cells %d; exceptions %s (min proved %s); train_ok %s" % (
        rec["key_preds"], rec["table_cells"], rec.get("exceptions"), rec.get("exc_min_proved"), rec.get("train_ok")))
    log(T.Transducer(rec["spec"]).describe())
    rec["spec_sha256"] = T.Transducer(rec["spec"]).sha256()
    if c.get("nval"):
        rec["validation"] = heldout(rec["spec"], c["nval"], c["k"], log, stats=c.get("stats", False))
        rec["validation_ok"] = all(h["ok"] for h in rec["validation"]) and len(rec["validation"]) == len(c["nval"])
    rec["heldout"] = heldout(rec["spec"], c.get("nheld", []), c["k"], log, stats=c.get("stats", False))
    rec["heldout_ok"] = all(h["ok"] for h in rec["heldout"]) and len(rec["heldout"]) == len(c.get("nheld", []))
    # compare with Bettinelli (k = 2)
    if c["k"] == 2:
        B = T.Transducer(bett_class.forward_spec() if c["src"] == "magog" else bett_class.inverse_spec())
        Tt = T.Transducer(rec["spec"])
        eq = {}
        for n in sorted(set(c["ntrain"]) | set(c.get("nval", [])) | set(c.get("nheld", []))):
            if n > 7:
                continue
            objs = T.objects(c["src"], n, 2)
            eq[n] = sum(1 for X in objs if Tt.run(X, n)[0] == B.run(X, n)[0]) / len(objs)
        rec["agreement_with_bettinelli"] = eq
        log("  agreement with Bettinelli (fraction of objects): %s" % eq)
    inv = c.get("inverse")
    if inv and rec["heldout_ok"] and rec.get("validation_ok", True):
        invs = inv if isinstance(inv, list) else [inv]
        tried = []
        for iv in invs:
            ri = run_inverse(rec["spec"], c, iv, log)
            tried.append({k: ri.get(k) for k in ("status", "heldout_ok", "time", "cfg")})
            rec["inverse"] = ri
            if ri.get("heldout_ok"):
                break
        rec["inverse_tried"] = tried
    return rec


def from_checkpoint(c, ckpt, log=print):
    """After a hard timeout: take the last (best) checkpointed solution and post-process it."""
    last = None
    if os.path.exists(ckpt):
        for line in open(ckpt):
            if line.strip():
                last = json.loads(line)
    if last is None:
        return {"status": "TIMEOUT"}
    spec = last["spec"]
    rec = {"status": "SAT", "exc_min_proved": False, "time": last["time"], "iters": last["iter"],
           "pairs_added": last.get("pairs_added"), "spec": spec, "exceptions": last["exceptions"],
           "table_cells": len(spec["table"]), "key_preds": [T.pred_str(spec["preds"][i]) for i in spec["keyidx"]],
           "note": "hard timeout; best checkpointed solution"}
    tr = [T.evaluate(T.Transducer(spec), n, c["k"]) for n in c["ntrain"]]
    rec["train_ok"] = all(x["ok"] for x in tr)
    return post(rec, c, log)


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
            "ntrain": c["ntrain"], "symbreak": True, "exc": inv.get("exc", False),
            "time_limit": inv.get("time_limit", 600), "call_limit": inv.get("call_limit", 300)}
    cfg = full_cfg(icfg)
    cfg["fixed"] = fixed
    log("  inverse synthesis: %s" % {kk: vv for kk, vv in icfg.items()})
    rec = synth.run_config(cfg, log=log)
    log("  -> inverse %s (%.1fs)" % (rec["status"], rec.get("time", 0)))
    if rec["status"] != "SAT":
        return rec
    log("  inverse key predicates: %s; exception cells %d; exceptions %s; train_ok %s" % (
        rec["key_preds"], rec["table_cells"], rec.get("exceptions"), rec["train_ok"]))
    log(T.Transducer(rec["spec"]).describe())
    G = T.Transducer(rec["spec"])
    ho = []
    for n in list(c.get("nval", [])) + list(c.get("nheld", [])):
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
    rec["heldout_ok"] = all(h["ok"] for h in ho) and len(ho) == len(c.get("nval", [])) + len(c.get("nheld", []))
    rec["spec_sha256"] = G.sha256()
    return rec


if __name__ == "__main__":
    if sys.argv[1] == "--from-checkpoint":
        c = json.load(open(sys.argv[2]))
        c = c[0] if isinstance(c, list) else c
        r = from_checkpoint(c, sys.argv[3])
        with open(sys.argv[4], "w") as f:
            json.dump([r], f, indent=1)
        sys.exit(0)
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
