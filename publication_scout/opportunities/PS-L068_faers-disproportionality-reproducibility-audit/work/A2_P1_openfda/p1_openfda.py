"""Pipeline P1 (PREREGISTRATION.md section 3 + Amendment 1): openFDA drug/event report-level counts.
Writes raw query log (every URL and total) to p1_queries.jsonl and per-signal counts to p1_counts.csv."""
import csv, json, time, urllib.request, urllib.parse, urllib.error, sys, os
BASE = "https://api.fda.gov/drug/event.json"
LOG = open("p1_queries.jsonl", "a")
cache = {}
def total(search):
    if search in cache: return cache[search]
    url = BASE + "?" + urllib.parse.urlencode({"search": search, "limit": 1})
    for attempt in range(5):
        try:
            d = json.load(urllib.request.urlopen(url, timeout=60)); n = d["meta"]["results"]["total"]; break
        except urllib.error.HTTPError as e:
            if e.code == 404: n = 0; break  # openFDA returns 404 "No matches found"
            time.sleep(2 + 3 * attempt)
        except (urllib.error.URLError, ConnectionError, TimeoutError):  # transient network errors: retry
            time.sleep(2 + 3 * attempt)
    else:
        raise RuntimeError(url)
    LOG.write(json.dumps({"search": search, "total": n, "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}) + "\n"); LOG.flush()
    cache[search] = n; time.sleep(0.4); return n

def drug_clause(ing, mode):
    if mode == "generic": return f'patient.drug.openfda.generic_name.exact:"{ing}"'
    if mode == "activesubstance": return f'patient.drug.activesubstance.activesubstancename:"{ing}"'
    if mode == "wide":
        return (f'(patient.drug.openfda.generic_name.exact:"{ing}"+OR+patient.drug.medicinalproduct:"{ing}"'
                f'+OR+patient.drug.activesubstance.activesubstancename:"{ing}")')
    raise ValueError(mode)

def counts(ing, pt, w0, w1, mode):
    win = f"receivedate:[{w0}+TO+{w1}]"
    ev = f'patient.reaction.reactionmeddrapt.exact:"{pt}"'
    q = lambda *c: "+AND+".join(c)
    # urlencode would escape '+', so build the search with spaces instead
    win, dr, ev2 = win.replace("+", " "), drug_clause(ing, mode).replace("+", " "), ev
    N = total(win); D = total(f"{win} AND {dr}"); E = total(f"{win} AND {ev2}")
    a = total(f"{win} AND {dr} AND {ev2}")
    if a == 0:  # pre-registered upper-case retry for the PT
        ev3 = f'patient.reaction.reactionmeddrapt.exact:"{pt.upper()}"'
        a3 = total(f"{win} AND {dr} AND {ev3}")
        if a3 > 0: E = total(f"{win} AND {ev3}"); a = a3
    return dict(N=N, drug_total=D, event_total=E, a=a)

if __name__ == "__main__":
    sigs = list(csv.DictReader(open("../A1_pilot/extracted_signals.csv")))
    modes = sys.argv[1].split(",") if len(sys.argv) > 1 else ["primary"]
    out = open("p1_counts.csv", "w", newline=""); w = None
    for s in sigs:
        ing = s["openfda_ingredient"]
        for m in modes:
            mode = m
            if m == "primary":  # Amendment A1.2: non-US product -> activesubstance
                mode = "activesubstance" if ing == "BENSERAZIDE" else "generic"
            c = counts(ing, s["pt"], s["window_start"], s["window_end"], mode)
            row = dict(sig_id=s["sig_id"], pipeline="P1" if m == "primary" else "P1s_" + m, drug_mode=mode, **c)
            if w is None: w = csv.DictWriter(out, fieldnames=list(row)); w.writeheader()
            w.writerow(row); out.flush(); print(row, flush=True)
    print("signals processed:", len(sigs), "x modes", len(modes))
