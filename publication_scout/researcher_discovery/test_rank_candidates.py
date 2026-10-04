#!/usr/bin/env python3
import pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import rank_candidates as r

base={
 "candidate_id":"R-1","name":"Expert","institution":"U","role":"Professor",
 "public_email":"expert@u.edu","contact_status":"verified_public",
 "contact_source":{"url":"https://u.edu/expert","type":"institutional_profile","checked_on":"2026-10-04"},
 "fit_evidence":[{"url":"https://doi.org/example","title":"Paper","reason":"direct topic"}],
 "scores":{"topical_fit":30,"direct_prior_work":20,"method_fit":10,"current_activity":8,"contact_confidence":10,"collaboration_fit":8},
 "score_total":86,"ledger_status":"clear"
}
p,t,e=r.validate(dict(base))
assert not p and t==86 and e
bad=dict(base); bad["contact_source"]={"url":"https://signalhire.example/x","type":"data_broker","checked_on":"2026-10-04"}
p,t,e=r.validate(bad); assert p and not e
stale=dict(base); stale["contact_status"]="needs_contact_reverification"; stale["public_email"]="old@example.com"
p,t,e=r.validate(stale); assert not p and not e
unchecked=dict(base); unchecked["ledger_status"]="unchecked"
p,t,e=r.validate(unchecked); assert not p and not e
print("PASS")
