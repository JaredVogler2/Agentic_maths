#!/usr/bin/env python3
"""Select a first outreach wave from already validated, ledger-cleared candidates."""
from __future__ import annotations
import argparse,json,pathlib

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("candidate_file",type=pathlib.Path)
    ap.add_argument("--count",type=int,default=5)
    ap.add_argument("--output",type=pathlib.Path)
    a=ap.parse_args()
    data=json.loads(a.candidate_file.read_text())
    eligible=[c for c in data.get("candidates",[]) if c.get("send_eligible") is True]
    eligible.sort(key=lambda c:(-int(c.get("score_total",0)),c.get("name","")))
    # Simple diversity guard: no more than two from the same nonblank institution in a wave.
    selected=[]; per_inst={}
    for c in eligible:
        inst=(c.get("institution") or "").strip().lower()
        if inst and per_inst.get(inst,0)>=2: continue
        selected.append(c)
        if inst: per_inst[inst]=per_inst.get(inst,0)+1
        if len(selected)>=a.count: break
    out={
      "schema_version":1,
      "opportunity_id":data.get("opportunity_id"),
      "selected_count":len(selected),
      "requested_count":a.count,
      "selected":[
        {
          "candidate_id":c.get("candidate_id"),
          "name":c.get("name"),
          "institution":c.get("institution"),
          "public_email":c.get("public_email"),
          "score_total":c.get("score_total"),
          "contact_source_url":(c.get("contact_source") or {}).get("url"),
          "status":"selected_for_personalized_outreach"
        } for c in selected
      ]
    }
    text=json.dumps(out,indent=2,ensure_ascii=False)+"\n"
    if a.output: a.output.write_text(text)
    else: print(text,end="")
    return 0

if __name__=="__main__": raise SystemExit(main())
