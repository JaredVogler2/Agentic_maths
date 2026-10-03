"""Hand-built adversarial cases for black-box testing of verification/check_solution.py (red team, 2026-10-03).
Expected verdict per case is from the written definition (S1 Sec. 3)."""
import json, copy
base = {
 "patients": [
  {"id": "p1", "location": [3.0, 4.0], "time_window": [10.0, 50.0],
   "required_caregivers": [{"service": "s1", "duration": 5.0}, {"service": "s2", "duration": 5.0}],
   "synchronization": {"type": "sequential", "distance": [10, 20]}},
  {"id": "p2", "location": [6.0, 8.0], "time_window": [0.0, 30.0],
   "required_caregivers": [{"service": "s1"}]}],
 "services": [{"id": "s1", "default_duration": 7.0}, {"id": "s2", "default_duration": 9.0}],
 "caregivers": [{"id": "c1", "abilities": ["s1", "s2"]}, {"id": "c2", "abilities": ["s1", "s2"]}],
 "central_offices": [{"id": "d", "location": [0.0, 0.0]}],
 "distances": [[0.0, 5.0, 10.0], [5.0, 0.0, 5.0], [10.0, 5.0, 0.0]]}
def V(p, s, a, dur): return {"patient": p, "service": s, "arrival_time": a, "departure_time": a + dur}
good = {"routes": [
  {"caregiver_id": "c1", "locations": [V("p1", "s1", 10.0, 5.0), V("p2", "s1", 20.0, 7.0)]},
  {"caregiver_id": "c2", "locations": [V("p1", "s2", 25.0, 5.0)]}]}
# good: c1 travel 5+5+10=20; c2 travel 5+5=10; tardiness 0 -> cost 30/3 = 10
cases = {}
cases['G0_good'] = (good, True)
s = copy.deepcopy(good); s['routes'] = [{"caregiver_id": "c1", "locations": [V("p1","s1",10.0,5.0), V("p1","s2",25.0,5.0), V("p2","s1",35.0,7.0)]}]
cases['M1_same_caregiver_both_services'] = (s, False)
s = copy.deepcopy(good); s['routes'][1]['locations'] = [V("p1","s2",5.0,5.0)]  # before s1 and before e
cases['M2_second_before_first'] = (s, False)
s = copy.deepcopy(good); s['routes'][0]['locations'][0] = V("p1","s1",9.9999,5.0); s['routes'][0]['locations'][1]=V("p2","s1",20.0,7.0)
s['routes'][1]['locations'] = [V("p1","s2",24.9999,5.0)]
cases['M3_start_before_e_by_1e-4'] = (s, False)
s = copy.deepcopy(good); s['routes'][1]['locations'] = [V("p1","s2",30.0001,5.0)]
cases['M4_gap_exceeds_dmax_by_1e-4'] = (s, False)
s = {"routes": []}; cases['M5_empty_routes'] = (s, False)
s = copy.deepcopy(good); s['routes'][0]['locations'][1]['departure_time'] = 26.0
cases['M6_departure_ne_start_plus_default_duration'] = (s, False)
s = copy.deepcopy(good); s['routes'][1]['locations'].append(V("p2","s2",40.0,9.0))
cases['M7_extra_unrequired_service'] = (s, False)
s = copy.deepcopy(good); s['routes'][0]['locations'][1] = V("p2","s1",19.9999,7.0)
cases['M8_travel_violation_by_1e-4'] = (s, False)
s = copy.deepcopy(good); s['routes'] = [{"caregiver_id": "c1", "locations": [V("p1","s1",10.0,5.0)]},
     {"caregiver_id": "c1", "locations": [V("p2","s1",10.0,7.0)]}, {"caregiver_id": "c2", "locations": [V("p1","s2",25.0,5.0)]}]
cases['M9_duplicate_caregiver_route'] = (s, False)
s = copy.deepcopy(good); s['routes'].append({"caregiver_id": "c3", "locations": []})
cases['M10_unknown_caregiver_empty_route'] = (s, False)
s = copy.deepcopy(good); s['routes'][0]['locations'][1] = V("p2","s1",40.0,7.0)  # tardiness 10
cases['G1_late_allowed_cost_check'] = (s, True)  # cost (30 + 10 + 10)/3 = 50/3
inst2 = copy.deepcopy(base); inst2['caregivers'][1]['abilities'] = ['s1']
json.dump(base, open('inst_base.json', 'w'), indent=1); json.dump(inst2, open('inst_c2_no_s2.json', 'w'), indent=1)
cases['M11_skill_missing'] = (good, False)
meta = {}
for k, (sol, exp) in cases.items():
    json.dump(sol, open(k + '.json', 'w'), indent=1)
    meta[k] = dict(expected_feasible=exp, instance='inst_c2_no_s2.json' if k == 'M11_skill_missing' else 'inst_base.json')
json.dump(meta, open('cases.json', 'w'), indent=1)
print(len(cases), 'cases written')
# M12 (added after first run): wrong departure_time must not hide a travel-time violation
s = {"routes": [{"caregiver_id": "c1", "locations": [V("p2", "s1", 10.0, 7.0), V("p1", "s1", 20.0, 5.0)]},
                {"caregiver_id": "c2", "locations": [V("p1", "s2", 30.0, 5.0)]}]}
s['routes'][0]['locations'][0]['departure_time'] = 12.0
json.dump(s, open('M12_wrong_departure_hides_travel_violation.json', 'w'), indent=1)
meta['M12_wrong_departure_hides_travel_violation'] = dict(expected_feasible=False, instance='inst_base.json')
json.dump(meta, open('cases.json', 'w'), indent=1)
print('M12 added; total', len(meta))
