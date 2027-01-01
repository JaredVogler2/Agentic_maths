"""Independent B=16 comparison of current-token and preceding-token charges.

Inputs are the length pairs and the archived baseline peaks. No production
allocator behavior is assumed. All arithmetic is integer.
"""
import csv
from collections import Counter, defaultdict
from pathlib import Path

FILES = Path(__file__).resolve().parents[1] / "evidence"


def rows(file):
    with file.open(encoding="utf-8") as stream:
        yield from csv.DictReader(stream)


def groups():
    source = defaultdict(list)
    for row in rows(FILES/"azure_lengths.csv"):
        source[row["trace"]].append((int(row["prompt"]), int(row["generated"])))
    for file in sorted((FILES/"freeinference").glob("*.csv")):
        source[file.stem] = [(int(v["prompt"]),int(v["generated"])) for v in rows(file)]
    for name, values in source.items():
        for i in range(0,len(values)-31,32):
            yield name, i, values[i:i+32]


def measure(group, shift, rule):
    # shift = 0 counts the current generated token. -1 counts preceding tokens.
    jobs = [(p,d,d+1 if rule=="+1" else 2*d) for p,d in group]
    ticks = {x for _,d,u in jobs for x in (d,u)}
    n,z1,z4,t1,t4 = 0,0,0,0,0
    for t in ticks:
        live = [(p+t+shift+15)//16 for p,d,u in jobs if d>=t]
        new = sorted((p+t+shift+15)//16 for p,d,u in jobs if d<t<=u)
        base = sum(live)
        n = max(n,base)
        z1 = max(z1,base+sum(new[-1:]))
        z4 = max(z4,base+sum(new[-4:]))
        whole = sorted(live+new)
        t1 = max(t1,whole[-1])
        t4 = max(t4,sum(whole[-4:]))
    return n,{1:(z1,t1),4:(z4,t4)}


def run():
    stored = {}
    for name in ("trace_cases","current_cases"):
        for row in rows(FILES/(name+".csv")):
            if int(row.get("B",16))==16:
                key = (row.get("label",row.get("trace")),int(row["first_zero_based"]),
                       int(row["Gamma"]),row["cap_rule"])
                assert key not in stored
                stored[key] = tuple(int(row[f]) for f in ("nominal_pages","robust_pages","tail_pages"))
    summary = defaultdict(Counter)
    min_prompt = min_pages = 10**30
    total = 0
    for name,idx,group in groups():
        label = name if name in ("code","conv") else "FreeInference"
        if label=="FreeInference":
            min_prompt = min(min_prompt,min(p for p,d in group))
            min_pages = min(min_pages,sum((p+16)//16 for p,d in group))
        for rule in ("+1","2d"):
            n, base = measure(group,0,rule)
            u, shifted = measure(group,-1,rule)
            if label=="FreeInference" and rule=="+1":
                omit = max(range(len(group)),key=lambda i:group[i][1])
                survivors = group[:omit]+group[omit+1:]
                for shift,cap in [(0,n),(-1,u)]:
                    assert min((p+16+shift)//16 for p,d in group)>=31
                    _, check = measure(survivors,shift,rule)
                    assert check[4][0]<=cap
            for gamma in (1,4):
                old, tail = base[gamma]
                new, tail_new = shifted[gamma]
                assert stored.pop((name,idx,gamma,rule))==(n,old,tail)
                if rule=="+1":
                    assert 100*old<=101*n and 100*new<=101*u
                s = summary[label,gamma,rule]
                s["groups"] += 1
                s["current"] += int(old>n)
                s["previous"] += int(new>u)
                s["new_only"] += int(new>u and old<=n)
                s["old_only"] += int(old>n and new<=u)
                s["changed"] += int((old>n)!=(new>u))
                s["over1pct"] += int(100*old>101*n)
                s["shift_over1pct"] += int(100*new>101*u)
                s["shift_tail_fail"] += int(tail_new>u)
                total += 1
    assert not stored and total==27304
    report = [f"Minimum grouped 2026 prompt {min_prompt}, minimum initial cohort pages {min_pages}.",
              f"Compared {total} group-budget-cap cases under both token conventions at B=16."]
    cols = ("groups","current","previous","old_only","new_only","changed",
            "over1pct","shift_over1pct","shift_tail_fail")
    report.append("source Gamma rule "+" ".join(cols))
    for key,s in sorted(summary.items()):
        assert s["changed"] == s["old_only"] + s["new_only"]
        assert s["previous"] == s["current"] + s["new_only"] - s["old_only"]
        report.append(" ".join(map(str,(*key,*(s[col] for col in cols)))))
    report.append("At +1 all cases stay within 1% extra pages under either convention.")
    report.append("At +1 deleting a latest nominal job suffices in all 5946 modern groups under both conventions.")
    return "\n".join(report)+"\n"
