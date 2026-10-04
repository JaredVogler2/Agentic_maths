"""Pipeline P2 (PREREGISTRATION.md section 3 + Amendment 1.3): FAERS quarterly ASCII files, DuckDB, 2 threads.
Raw files live in /tmp/claude-0/faers/ascii (never committed). Bug fixed 2026-10-04 ~05:10: deleted-case lists can carry tab-suffixed CASEIDs (DELETE20Q1: 26
lines); all whitespace is now stripped (found by verification/verify_p2_full_indication.py). Writes p2_counts_<tag>.csv and p2_meta_<tag>.json.
Variants: P2 (pre-registered primary: case-level, FDA dedup, deleted cases removed, prod_ai == ingredient, role PS),
P2_anyrole (pre-registered sensitivity), and EXPLORATORY variants: P2_contains (prod_ai/drugname whole-word contains),
P2_rows (unit = report-PT row of deduplicated reports, as papers 40773444/40008128 appear to use), P2_nodedup
(unit = every PRIMARYID in the files, no dedup), P2_indication (exposure restricted by INDI pt list)."""
import duckdb, csv, json, sys, time
A = "/tmp/claude-0/faers/ascii"
def load(con, quarters):
    def files(t): return [f"{A}/{t}{q[2:4]}Q{q[-1]}.txt" for q in quarters]
    opt = "delim='$', header=true, all_varchar=true, quote='', escape='', ignore_errors=true, null_padding=true"
    con.execute(f"create or replace table demo as select primaryid, caseid, fda_dt from read_csv({files('DEMO')}, {opt}, union_by_name=true)")
    con.execute(f"create or replace table drug as select primaryid, drug_seq, role_cod, upper(trim(drugname)) drugname, upper(trim(prod_ai)) prod_ai from read_csv({files('DRUG')}, {opt}, union_by_name=true)")
    con.execute(f"create or replace table reac as select distinct primaryid, lower(trim(pt)) pt from read_csv({files('REAC')}, {opt}, union_by_name=true)")
    con.execute(f"create or replace table indi as select primaryid, indi_drug_seq, lower(trim(indi_pt)) indi_pt from read_csv({files('INDI')}, {opt}, union_by_name=true)")
    dels = [f"{A}/DELETE{q[2:4]}Q{q[-1]}.txt" for q in quarters]
    con.execute(f"create or replace table deleted as select distinct regexp_replace(column0, '\\s', '', 'g') caseid from read_csv({dels}, header=false, all_varchar=true, columns={{'column0':'VARCHAR'}}) where regexp_replace(column0, '\\s', '', 'g') <> ''")
    # FDA-recommended dedup: per caseid keep latest fda_dt, ties -> largest primaryid (numeric)
    con.execute("""create or replace table kept as
        select primaryid from (select primaryid, caseid, row_number() over (partition by caseid
            order by fda_dt desc, cast(primaryid as bigint) desc) rn from demo
            where caseid not in (select caseid from deleted)) where rn = 1""")
    con.execute("create or replace table allrep as select distinct primaryid from demo")
    meta = {q: None for q in quarters}
    meta = dict(demo_rows=con.execute("select count(*) from demo").fetchone()[0],
                distinct_primaryid=con.execute("select count(*) from allrep").fetchone()[0],
                distinct_caseid=con.execute("select count(distinct caseid) from demo").fetchone()[0],
                deleted_caseids=con.execute("select count(*) from deleted").fetchone()[0],
                kept_cases=con.execute("select count(*) from kept").fetchone()[0])
    return meta

def drug_match(ing, how):
    if how == "exact": return f"prod_ai = '{ing}'"
    return (f"(regexp_matches(prod_ai, '\\b{ing}\\b') or ((prod_ai is null or prod_ai = '') and regexp_matches(drugname, '\\b{ing}\\b')))")

def counts(con, ing, pts, roles, how, unit, base, indi=None):
    roles_sql = ",".join(f"'{r}'" for r in roles)
    ind = ""
    if indi:
        il = ",".join("'" + x.lower().replace("'", "''") + "'" for x in indi)
        ind = f" and exists (select 1 from indi i where i.primaryid = d.primaryid and i.indi_drug_seq = d.drug_seq and i.indi_pt in ({il}))"
    con.execute(f"create or replace temp table exp as select distinct d.primaryid from drug d join {base} k using(primaryid) where role_cod in ({roles_sql}) and {drug_match(ing, how)}{ind}")
    res = {}
    if unit == "case":
        N = con.execute(f"select count(*) from {base}").fetchone()[0]
        D = con.execute("select count(*) from exp").fetchone()[0]
        for pt in pts:
            E = con.execute(f"select count(distinct r.primaryid) from reac r join {base} k using(primaryid) where r.pt = ?", [pt.lower()]).fetchone()[0]
            a = con.execute("select count(distinct r.primaryid) from reac r join exp using(primaryid) where r.pt = ?", [pt.lower()]).fetchone()[0]
            res[pt] = dict(N=N, drug_total=D, event_total=E, a=a)
    else:  # report-PT rows
        N = con.execute(f"select count(*) from reac r join {base} k using(primaryid)").fetchone()[0]
        D = con.execute("select count(*) from reac r join exp using(primaryid)").fetchone()[0]
        for pt in pts:
            E = con.execute(f"select count(*) from reac r join {base} k using(primaryid) where r.pt = ?", [pt.lower()]).fetchone()[0]
            a = con.execute("select count(*) from reac r join exp using(primaryid) where r.pt = ?", [pt.lower()]).fetchone()[0]
            res[pt] = dict(N=N, drug_total=D, event_total=E, a=a)
    return res

VARIANTS = {  # name: (roles, match, unit, base)
    "P2": (["PS"], "exact", "case", "kept"),
    "P2_anyrole": (["PS", "SS", "C", "I"], "exact", "case", "kept"),
    "P2_contains": (["PS"], "contains", "case", "kept"),
    "P2_rows": (["PS"], "contains", "rows", "kept"),
    "P2_nodedup": (["PS"], "contains", "case", "allrep"),
    "P2_contains_suspect": (["PS", "SS"], "contains", "case", "kept"),  # exploratory, added after paper-3 PS=0
}
if __name__ == "__main__":
    tag, quarters, ing = sys.argv[1], sys.argv[2].split(","), sys.argv[3]
    sig_ids = sys.argv[4].split(",")
    indi = sys.argv[5].split("|") if len(sys.argv) > 5 else None
    sigs = {s["sig_id"]: s for s in csv.DictReader(open("../A1_pilot/extracted_signals.csv"))}
    pts = [sigs[i]["pt"] for i in sig_ids]
    con = duckdb.connect(); con.execute("set threads=2"); con.execute("set memory_limit='6GB'"); con.execute("set temp_directory='/tmp/claude-0/faers/duck_tmp'"); t0 = time.time()
    meta = load(con, quarters); meta.update(quarters=quarters, ingredient=ing, load_seconds=round(time.time() - t0, 1))
    meta["prod_ai_values_matching"] = con.execute(f"select prod_ai, count(*) from drug where regexp_matches(prod_ai, '\\b{ing}\\b') or regexp_matches(drugname, '\\b{ing}\\b') group by 1 order by 2 desc limit 10").fetchall()
    rows = []
    variants = dict(VARIANTS)
    if indi:
        variants["P2_indication"] = (["PS"], "contains", "case", "kept"); variants["P2_indication_rows"] = (["PS"], "contains", "rows", "kept")
        variants["P2_indication_suspect"] = (["PS", "SS"], "contains", "case", "kept")
    for v, (roles, how, unit, base) in variants.items():
        c = counts(con, ing, pts, roles, how, unit, base, indi if v.startswith("P2_indication") else None)
        for sid, pt in zip(sig_ids, pts):
            rows.append(dict(sig_id=sid, pipeline=v, **c[pt]))
    with open(f"p2_counts_{tag}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    meta["seconds_total"] = round(time.time() - t0, 1); json.dump(meta, open(f"p2_meta_{tag}.json", "w"), indent=1, default=str)
    print(json.dumps(meta, default=str)); [print(r) for r in rows]
    assert len(rows) == len(variants) * len(sig_ids) and meta["kept_cases"] > 0
    print("rows written:", len(rows))
