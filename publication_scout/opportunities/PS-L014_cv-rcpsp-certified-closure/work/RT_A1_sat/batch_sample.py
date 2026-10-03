import json,sys,csv
from rcpsp_sat import decide_limited as decide
lit={}
for row in csv.reader(open('../RT_data/cv_lit.csv')): lit[row[0]]=(int(row[1]),int(row[2]))
names=['cv29','cv6','cv348','cv148','cv513','cv297','cv541','cv111','cv400','cv532','cv307','cv53']
for nm in names:
    L,U=lit[nm+'.rcp']
    for T in (U,U-1):
        o=decide('../data/x/CV/CV/%s.rcp'%nm,T,float(sys.argv[1]))
        o['name']=nm; o['lit']=[L,U]
        if 'starts' in o: json.dump(o,open('sched_%s_T%d.json'%(nm,T),'w'))
        o.pop('starts',None); print(json.dumps(o),flush=True)
