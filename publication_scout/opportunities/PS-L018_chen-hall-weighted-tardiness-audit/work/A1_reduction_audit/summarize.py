import json,glob,sys
for f in sorted(glob.glob('results/table_*.jsonl')):
    R=[json.loads(l) for l in open(f)]
    keys=['structural_all_ok','canonical_eq29_all_x','match','scip_match','eq32_consistent','threshold_equiv_all_kappa']
    s={k:sum(1 for r in R if r.get(k) is True) for k in keys}
    nk=sum(r.get('n_kappa',0) for r in R)
    gaps=[r['lp_cert_gap'] for r in R]
    halfP=[r['P']//2 for r in R]
    print(f, 'instances',len(R), s, 'kappa-checks',nk,'LPgap range',min(gaps),max(gaps),'max gap/(P/2)=%.3f'%max(g/h for g,h in zip(gaps,halfP)), 'dp wall max',max(r.get('dp_wall',0) for r in R),'scip wall max',max(r['scip_wall'] for r in R))
