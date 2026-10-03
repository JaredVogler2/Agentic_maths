import json,sys
from rcpsp_sat import decide_limited as decide
R='../data/x/'
inst=[('cv108',R+'CV/CV/cv108.rcp',46,47),('cv365',R+'CV/CV/cv365.rcp',60,62),('cv373',R+'CV/CV/cv373.rcp',62,66),('cv542',R+'CV/CV/cv542.rcp',69,71),
 ('RG30_S1_Pat42',R+'RG/RG30/Set 1/Pat42.rcp',72,73),('RG30_S1_Pat81',R+'RG/RG30/Set 1/Pat81.rcp',69,71),('RG30_S4_Pat22',R+'RG/RG30/Set 4/Pat22.rcp',63,64),('RG30_S4_Pat26',R+'RG/RG30/Set 4/Pat26.rcp',63,65)]
tl=float(sys.argv[1])
# sanity: T=UB must be SAT (schedule decoded and later checked) -- short limit
for nm,p,L,U in inst:
    for T in sorted({L,U-1}):
        why='raiseLB_if_UNSAT' if T==L else ''
        why+=('|' if why else '')+('improveUB_if_SAT' if T==U-1 else '')
        o=decide(p,T,tl); o['name']=nm; o['lit']=[L,U]; o['test']=why
        if 'starts' in o: json.dump(o,open('open_SAT_%s_T%d.json'%(nm,T),'w'))
        o.pop('starts',None); print(json.dumps(o),flush=True)
