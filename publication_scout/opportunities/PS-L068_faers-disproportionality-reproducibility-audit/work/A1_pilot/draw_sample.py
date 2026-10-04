"""Apply the pre-registered sampling rule (work/PREREGISTRATION.md section 1)."""
import json, random, urllib.request, urllib.parse, sys
Q = ('(FAERS[tiab] OR "FDA Adverse Event Reporting System"[tiab] OR "Food and Drug Administration Adverse Event Reporting System"[tiab]) '
     'AND disproportionality[tiab] AND "pubmed pmc"[sb] AND 2025/01/01:2025/12/31[dp]')
url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?" + urllib.parse.urlencode(
    {"db": "pubmed", "term": Q, "retmax": 10000, "retmode": "json"})
d = json.load(urllib.request.urlopen(url))["esearchresult"]
pmids = sorted(d["idlist"], key=int)
assert len(pmids) == int(d["count"]), (len(pmids), d["count"])
print("query:", Q); print("count:", d["count"], "retrieved:", len(pmids))
random.Random(20261004).shuffle(pmids)
json.dump({"query": Q, "count": int(d["count"]), "seed": 20261004, "shuffled_pmids": pmids}, open("sample_order.json", "w"), indent=0)
print("first 20 in shuffled order:", pmids[:20])
