#!/usr/bin/env python3
"""Apply the global CONTACT_LEDGER to researcher candidate dossiers."""
from __future__ import annotations
import argparse,csv,datetime as dt,json,pathlib

ROOT=pathlib.Path(__file__).resolve().parents[1]
LEDGER=ROOT/"CONTACT_LEDGER.csv"
UTC=dt.timezone.utc

def parse_iso(v):
    if not v: return None
    try: return dt.datetime.fromisoformat(v.replace("Z","+00:00"))
    except ValueError: return None

def load_rows():
    if not LEDGER.exists(): return []
    with LEDGER.open(newline="",encoding="utf-8") as f: return list(csv.DictReader(f))

def status_for(candidate,opp,rows,window_days,max_recent):
    email=(candidate.get("public_email") or "").lower()
    if not email: return "blocked_no_verified_email"
    same=[r for r in rows if (r.get("public_contact") or "").lower()==email]
    if any((r.get("do_not_contact") or "").lower() in {"1","true","yes"} for r in same):
        return "blocked_do_not_contact"
    if any(r.get("opportunity_id")==opp and r.get("first_contact_utc") for r in same):
        return "blocked_already_contacted_this_opportunity"
    cutoff=dt.datetime.now(UTC)-dt.timedelta(days=window_days)
    recent=sum(1 for r in same if (parse_iso(r.get("first_contact_utc","")) or dt.datetime.min.replace(tzinfo=UTC))>=cutoff)
    if recent>=max_recent: return "blocked_cross_project_cooldown"
    return "clear"

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("candidate_file",type=pathlib.Path)
    ap.add_argument("--window-days",type=int,default=90)
    ap.add_argument("--max-recent",type=int,default=2)
    ap.add_argument("--write",action="store_true")
    a=ap.parse_args()
    data=json.loads(a.candidate_file.read_text())
    opp=data.get("opportunity_id","")
    rows=load_rows()
    for c in data.get("candidates",[]):
        c["ledger_status"]=status_for(c,opp,rows,a.window_days,a.max_recent)
        # rank_candidates.py is authoritative for send_eligible; keep false here
        c["send_eligible"]=False
        print(f"{c.get('candidate_id')}\t{c['ledger_status']}\t{c.get('name')}")
    if a.write: a.candidate_file.write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n")
    return 0

if __name__=="__main__": raise SystemExit(main())
