import json,glob,sys
pat=sys.argv[1]
fs=sorted(glob.glob('runs/'+pat+'.json'));v=[json.load(open(f)) for f in fs]
print(pat,len(v),[(x.get('primal_value'),x.get('lp_dual_bound_floor'),x.get('mip_status'),x['total_s']) for x in v])
if v: print('avg LP %.4f avg primal %.4f'%(sum(x['lp_value'] for x in v)/len(v), sum(x.get('primal_value',0) for x in v)/len(v)))
