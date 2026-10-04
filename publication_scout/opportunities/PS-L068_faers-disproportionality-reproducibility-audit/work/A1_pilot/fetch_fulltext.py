"""Fetch Europe PMC full-text XML for a PMID into /tmp/claude-0/faers/fulltext (not committed); print a text dump of
methods-relevant sentences and all tables."""
import sys, json, urllib.request, re, os, xml.etree.ElementTree as ET
OUT = "/tmp/claude-0/faers/fulltext"; os.makedirs(OUT, exist_ok=True)
pmid = sys.argv[1]
r = json.load(urllib.request.urlopen(f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:{pmid}%20AND%20SRC:MED&format=json&resultType=core"))
res = r["resultList"]["result"][0]
pmcid = res.get("pmcid"); print("PMID", pmid, "PMCID", pmcid, "| doi", res.get("doi"), "| OA", res.get("isOpenAccess"), "| pubtype", res.get("pubTypeList"))
if not pmcid: sys.exit("no pmcid")
fn = f"{OUT}/{pmcid}.xml"
if not os.path.exists(fn):
    data = urllib.request.urlopen(f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML").read()
    open(fn, "wb").write(data)
root = ET.parse(fn).getroot()
txt = lambda e: re.sub(r"\s+", " ", "".join(e.itertext())).strip()
mode = sys.argv[2] if len(sys.argv) > 2 else "all"
if mode in ("all", "methods"):
    for p in root.iter("p"):
        t = txt(p)
        if re.search(r"(quarter|Q[1-4]|deduplic|duplicate|CASEID|primaryid|primary suspect|PS\b|ROR|PRR|role|generic|brand|MedDRA|2004|20[12][0-9])", t):
            print("P:", t[:1200]); print()
if mode in ("all", "tables"):
    for tw in root.iter("table-wrap"):
        lab = tw.find("label"); cap = tw.find("caption")
        print("=== TABLE", txt(lab) if lab is not None else "", "|", txt(cap)[:300] if cap is not None else "")
        for tr in tw.iter("tr"):
            print(" | ".join(txt(c) for c in tr if c.tag in ("td", "th")))
