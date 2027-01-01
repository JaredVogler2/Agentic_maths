"""Frozen neural probe analysis. All decision data come from calibration rows."""
import csv
import hashlib
import io
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path

from .audit import complete, full_lp, tv_full
from .design import (solve_tv, empirical_tree, empirical_value, ideals,
                     product_tree, product_value, solve)

HERE = Path(__file__).resolve().parents[1]
TASKS = ("sort","total","json","dispatch")
BUDGETS = (4,6,8,10,12)
K,D = 2,6


def source(folder):
    return folder/("dory_ranks.csv" if folder.name=="dory" else "qwen_ranks.csv")


def read(path):
    raw = Path(path).read_text(encoding="utf-8")
    digest = "88068cd3060cb8535ed89193e03594a29997f936834dda56d451df36655eef8a"
    dory=Path(path).name=="dory_ranks.csv"
    if dory:
        digest = "e73f8fcc3f2bb2eb6422f0d97e0fa14f96abcf5b439da4e238c252866c83ba55"
    elif Path(path).parent.name=="larger":
        digest = "120b2dc50407d44e1383a8c53c3c0ae7c8853370c3606ca7486309b133de11f6"
    assert hashlib.sha256(raw.encode()).hexdigest()==digest
    data = defaultdict(list)
    with Path(path).open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            i = int(row["example"])
            task = row["task"]
            assert task in TASKS and i==len(data[task])
            end = int(row["end_position"])
            assert 0<=end<=D+1
            size=int(row["context_length"])
            if dory:
                assert size==(54 if task in TASKS[:2] else 44)
            else:
                assert size in (40,50)
            ranks = [int(row[f"rank_{t}"]) for t in range(1,D+1)]
            assert all(1<=r<=(131072 if dory else 248320) for r in ranks)
            # Rank 1 and rank 2 map to 0,1. The rest pool in the missing symbol.
            data[task].append(tuple(min(K,r-1) if t<=end else K
                                    for t,r in enumerate(ranks,1)))
    assert all(len(data[t])==128 for t in TASKS)
    return data


def marginals(samples):
    return tuple(tuple(sum(w[t]==j for w in samples) for j in range(K+1))
                 for t in range(D))


def shift(q,r):
    u,v = sum(q[0]),sum(r[0])
    running = F(0)
    bound = F(0)
    for a,b in zip(q,r):
        running += sum(abs(F(i,u)-F(j,v)) for i,j in zip(a,b))/2
        bound += min(1,running)
    return bound


def designs(data):
    for task in (*TASKS,"pooled"):
        subset = TASKS if task=="pooled" else (task,)
        first = [v for group in subset for v in data[group][:64]]
        last = [v for group in subset for v in data[group][64:]]
        yield task,"first",first,last
        yield task,"second",last,first
    for task in TASKS:
        others = [v for group in TASKS if group!=task for v in data[group]]
        yield task,"unseen",others,data[task]


def format_tree(tree):
    return " ".join("".join(str(j+1) for j in v) for v in tree)


def evaluate(folder=HERE/"evidence"):
    data = read(source(folder))
    report = io.StringIO()
    table = csv.writer(report,lineterminator="\n").writerow
    table(["task","training_half","budget","ideals","method","training_robust",
           "training_product","training_observed","test_robust","test_observed",
           "tv_robust","drift_bound","tree_rank_strings"])
    counts = io.StringIO()
    put = csv.writer(counts,lineterminator="\n").writerow
    put(["task","training_half","depth","first","second","tail",
         "test_first","test_second","test_tail"])
    cand = {b:ideals(K,D,b) for b in BUDGETS}
    checks = counter = scored = 0
    outcomes = {}
    for task,fold,train,test in designs(data):
        p = marginals(train)
        q = marginals(test)
        drift = shift(p,q)
        for i,(row,tgt) in enumerate(zip(p,q)):
            put([task,fold,i+1,*row,*tgt])
        for budget in BUDGETS:
            robust,optimum,size = solve(p,budget,cand[budget])
            stressed,tv_opt,_ = solve_tv(p,budget,len(train)//16,cand[budget])
            independent = product_tree(p,budget)
            fitted = empirical_tree(train,K,budget)
            z = {}
            for method,trie in (("robust",robust),("product",independent),("joint",fitted),("tv",stressed)):
                a = complete(trie,p)[0]
                b = complete(trie,q)[0]
                assert full_lp(trie,p)==a and full_lp(trie,q)==b
                worst_tv = tv_full(trie,p,len(train)//16)
                checks += 3
                assert abs(a-b)<=drift
                z[method] = (a,product_value(trie,p),empirical_value(trie,train),
                             b,empirical_value(trie,test),worst_tv)
                assert a<=min(z[method][1:3]) and b<=z[method][4] and worst_tv<=a
                table([task,fold,budget,size,method,*z[method],drift,format_tree(trie)])
            for i,key in enumerate(("robust","product","joint")):
                assert z[key][i]==max(r[i] for r in z.values())
            assert z["robust"][0]==optimum
            assert z["tv"][5]==tv_opt==max(r[5] for r in z.values())
            scored += 2*size
            counter += 1
            outcomes[(task,fold,budget)] = z
    lines = [f"Design comparisons {counter}, ordered candidates {scored}, full-path retests {checks}.",
             "Means by condition over two calibration directions and five budgets unless marked unseen.",
             "condition method train_worst train_independent train_observed test_worst test_observed tv_worst"]
    for name in (*TASKS,"pooled","unseen"):
        records = [z for (task,fold,budget),z in outcomes.items()
                   if (fold=="unseen" and name=="unseen") or
                   (fold!="unseen" and task==name)]
        for method in ("robust","product","joint","tv"):
            means = [sum(z[method][i] for z in records)/len(records) for i in range(6)]
            lines.append(f"{name} {method} "+" ".join(f"{float(u):.5f}" for u in means))
    for category in ("within","pooled","unseen"):
        comparisons = [z for (task,fold,budget),z in outcomes.items()
                       if ("unseen" if fold=="unseen" else
                           "pooled" if task=="pooled" else "within")==category]
        for i,key in ((0,"train_worst"),(3,"test_worst"),(4,"test_observed")):
            delta = [z["robust"][i]-z["product"][i] for z in comparisons]
            pos = sum(u>0 for u in delta)
            neg = sum(u<0 for u in delta)
            lines.append(f"{category} {key}: robust wins/ties/losses {pos}/{len(delta)-pos-neg}/{neg}, "
                         f"mean difference {float(sum(delta)/len(delta)):.5f}")
    return report.getvalue(),counts.getvalue(),"\n".join(lines)+"\n"
