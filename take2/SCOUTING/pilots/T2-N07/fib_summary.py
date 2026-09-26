#!/usr/bin/env python3
import re,sys
for fn in sys.argv[1:]:
    print('==',fn)
    tot={}
    for l in open(fn).read().strip().split('\n'):
        eq=l.split()[0]
        m=re.search(r'=\[(-?\d+), (-?\d+), (-?\d+), (\d+), (\d+), (\d+), \[(.*)\]\] ms=(\d+)',l)
        t=tot.setdefault(eq,dict(curves=0,other=0,ms=0,maxcoord=0,intpts=0,undet=0,poslo=0,withgens=0,maxms=0,sols=[]))
        if not m: t['other']+=1; continue
        c,rlo,rhi,rk,npts,mx,sols,ms=m.groups()
        t['curves']+=1; t['ms']+=int(ms); t['maxms']=max(t['maxms'],int(ms)); t['maxcoord']=max(t['maxcoord'],int(mx)); t['intpts']+=int(npts)
        t['undet']+=(int(rlo)!=int(rhi)); t['poslo']+=(int(rlo)>0); t['withgens']+=(int(rk)>0)
        if sols.strip(): t['sols'].append((c,sols))
    for eq,t in tot.items(): print(eq,t)
