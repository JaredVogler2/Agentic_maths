import json,sys
for l in open(sys.argv[1]):
    try: r=json.loads(l)
    except: print(l[:200]); continue
    print(r['case'],r['crit'],'v1',r['v1'],'v2',r['v2'],'t',r['seconds'])
    for k,v in r['robustness'].items():
        print('   ',k,{kk:['%.4f'%x for x in vv] for kk,vv in v.items() if kk in ('exact_L20','exact_L30','float_L160_block','float_L80_srt')})
