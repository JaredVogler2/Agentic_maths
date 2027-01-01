"""A no-training comparison with a single greedy rank-one path.

Exploratory. Read the raw rank and decision exports directly. No design,
LP or shared rank conversion imports. Budgets beyond six may be left unused.
"""
import csv
from collections import Counter
from fractions import Fraction as F
from pathlib import Path


def read(folder,name):
    with (folder/name).open() as f:return list(csv.DictReader(f))


def score(words,record):
    path=''
    for i in range(1,7):
        if record["rank_"+str(i)] not in ("1","2"):break
        word=path+record['rank_'+str(i)]
        if i>int(record['end_position']) or word not in words:break
        path=word
    return len(path)


def run(folder):
    systems={'2B':(folder/'larger','qwen_ranks.csv'),'0.8B':(folder,'qwen_ranks.csv'),
             'Dory':(folder/'dory','dory_ranks.csv')}
    labels=('sort','total','json','dispatch')
    keys=[(task,t,str(b)) for task in labels for t in ('first','second') for b in (4,6,8,10,12)]
    fits={}
    panel={}
    lines=['Nominal robust fit. Matched tokens on the test half. No bonus token.',
           'The same 512 prompts recur across budgets. Equal weight per setting.']
    for name,(path,raw) in systems.items():
        ranks=read(path,raw)
        assert len(ranks)==512
        panel[name]={}
        fits[name]={}
        for r in read(path,'designs.csv'):
            if r['method']!='robust':continue
            task,t,b=k=r['task'],r['training_half'],r['budget']
            if k not in keys:continue
            words=frozenset(r['tree_rank_strings'].split())
            assert len(words)<=int(b) and all(len(w)==1 or w[:-1] in words for w in words)
            assert set(''.join(words))<={'1','2'}
            target=[x for x in ranks if x['task']==task and (int(x['example'])>=64)==(t=='first')]
            assert len(target)==64 and sum(score(words,x) for x in target)==64*F(r['test_observed']),(name,k,len(target),r['test_observed'])
            panel[name][k]=target
            fits[name][k]=words
        assert len(fits[name])==40
    fits['chain']={k:frozenset('1'*i for i in range(1,1+min(int(k[-1]),6))) for k in keys}
    check={(r['from'],r['to'],r['task'],r['direction'],r['budget']):F(r['chosen_gap'])
           for r in read(folder,'all_ties.csv') if r['method']=='robust'
           and r['objective']=='primary' and r['limit']=='exact'}
    lines.append('source destination templates n mean_matches difference_from_local wins ties losses')
    for dest,test in panel.items():
        for src,learned in fits.items():
            total=[]
            for k in keys:
                a=sum(score(learned[k],r) for r in test[k])
                b=sum(score(fits[dest][k],r) for r in test[k])
                # Check every selected-tree comparison in the separate
                # tie result using only direct prefix matches above.
                if src!=dest and src!='chain':assert a-b==64*check[src,dest,*k]
                total.append((k[0],a,a-b))
            for group in ('all',*labels):
                x=[(a,d) for t,a,d in total if t==group or group=='all']
                n=len(x)
                a=sum(p[0] for p in x)
                d=sum(p[1] for p in x)
                c=Counter((z>0)-(z<0) for _,z in x)
                lines.append(' '.join(map(str,[src,dest,group,n,F(a,64*n),F(d,64*n),c[1],c[0],c[-1]])))
    return '\n'.join(lines)+'\n'


if __name__=='__main__':
    if not __debug__:raise SystemExit("Enable assertions.")
    print(run(Path(__file__).resolve().parents[1]/'evidence'),end='')
