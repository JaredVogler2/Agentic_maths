#!/usr/bin/env python3
"""Validate and rank researcher candidate dossiers.

No network access. No email inference. The web-capable research agent must populate evidence first.
"""
from __future__ import annotations
import argparse, json, pathlib, re, sys

WEIGHTS={
    "topical_fit":30,
    "direct_prior_work":25,
    "method_fit":15,
    "current_activity":10,
    "contact_confidence":10,
    "collaboration_fit":10,
}
ALLOWED_CONTACT_TYPES={
    "institutional_profile",
    "author_maintained_site",
    "orcid_public",
    "current_publication",
}
EMAIL_RE=re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

def validate(c):
    problems=[]
    for k in ("candidate_id","name","contact_status","contact_source","fit_evidence","scores"):
        if k not in c: problems.append(f"missing {k}")
    scores=c.get("scores",{})
    total=0
    for k,cap in WEIGHTS.items():
        v=scores.get(k)
        if not isinstance(v,int) or isinstance(v,bool) or not 0<=v<=cap:
            problems.append(f"scores.{k} must be integer 0..{cap}")
        else:
            total+=v
    src=c.get("contact_source") or {}
    email=(c.get("public_email") or "").strip()
    if c.get("contact_status")=="verified_public":
        if not EMAIL_RE.match(email): problems.append("verified_public requires valid public_email")
        if not str(src.get("url","")).startswith(("http://","https://")):
            problems.append("verified_public requires contact_source.url")
        if src.get("type") not in ALLOWED_CONTACT_TYPES:
            problems.append("verified_public requires approved contact_source.type")
        if not src.get("checked_on"):
            problems.append("verified_public requires contact_source.checked_on")
    if not c.get("fit_evidence"):
        problems.append("at least one fit_evidence item required")
    else:
        for i,e in enumerate(c["fit_evidence"]):
            if not str(e.get("url","")).startswith(("http://","https://")):
                problems.append(f"fit_evidence[{i}] requires URL")
            if not e.get("reason"):
                problems.append(f"fit_evidence[{i}] requires reason")
    computed=total
    if c.get("score_total") not in (None,computed):
        problems.append(f"score_total {c.get('score_total')} != computed {computed}")
    eligible=(
        not problems and
        c.get("contact_status")=="verified_public" and
        computed>=65 and
        c.get("ledger_status") in {"clear","unchecked"}
    )
    return problems,computed,eligible

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("path",type=pathlib.Path)
    ap.add_argument("--write",action="store_true")
    args=ap.parse_args()
    data=json.loads(args.path.read_text())
    candidates=data["candidates"] if isinstance(data,dict) else data
    all_problems=[]
    for c in candidates:
        problems,total,eligible=validate(c)
        c["score_total"]=total
        c["send_eligible"]=eligible
        if problems:
            all_problems.append((c.get("candidate_id","?"),problems))
    candidates.sort(key=lambda x:(not x.get("send_eligible",False),-x.get("score_total",0),x.get("name","")))
    if args.write:
        if isinstance(data,dict):
            data["candidates"]=candidates
            args.path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n")
        else:
            args.path.write_text(json.dumps(candidates,indent=2,ensure_ascii=False)+"\n")
    for c in candidates:
        print(f"{c.get('candidate_id')}\t{c.get('score_total')}\t{c.get('send_eligible')}\t{c.get('name')}")
    if all_problems:
        for cid,ps in all_problems:
            for p in ps: print(f"{cid}: {p}",file=sys.stderr)
        return 1
    return 0

if __name__=="__main__":
    raise SystemExit(main())
