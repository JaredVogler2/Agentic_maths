# Red-team independent parse of the OR&S BKS workbook (zip+XML, no openpyxl, no use of the deep-dive CSVs)
import zipfile, re, sys, xml.etree.ElementTree as ET
ns={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main','r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
z=zipfile.ZipFile('bks.xlsx')
ss=[ ''.join(t.text or '' for t in si.iter('{%s}t'%ns['m'])) for si in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('m:si',ns)]
wb=ET.fromstring(z.read('xl/workbook.xml'))
rels=ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))
rid={r.get('Id'):r.get('Target') for r in rels}
sheets={s.get('name'):rid[s.get('{%s}id'%ns['r'])] for s in wb.find('m:sheets',ns)}
print('sheets:',list(sheets))
def col(ref):
    c=re.match(r'[A-Z]+',ref).group(); v=0
    for ch in c: v=v*26+ord(ch)-64
    return v-1
def rows(name):
    t=sheets[name]; t=t if t.startswith('xl/') else 'xl/'+t.lstrip('/')
    root=ET.fromstring(z.read(t))
    for r in root.iter('{%s}row'%ns['m']):
        out={}
        for c in r.findall('m:c',ns):
            v=c.find('m:v',ns); 
            if v is None: continue
            val=v.text
            if c.get('t')=='s': val=ss[int(val)]
            out[col(c.get('r'))]=val
        yield out
tot_open=0; tot=0
for name in sheets:
    rs=list(rows(name))
    hdr=None
    for i,r in enumerate(rs):
        vals=[str(x) for x in r.values()]
        if 'LB-lit' in vals and 'UB-lit' in vals: hdr=i; break
    if hdr is None: print(name,'no LB-lit/UB-lit header'); continue
    h={v:k for k,v in rs[hdr].items()}
    lb,ub=h['LB-lit'],h['UB-lit']; fn=h.get('FileName')
    n=0; op=[]
    for r in rs[hdr+1:]:
        if lb in r and ub in r:
            try: L=float(r[lb]); U=float(r[ub])
            except: continue
            n+=1
            if L<U: op.append((r.get(fn), r.get(h.get('SubSet')), L, U))
    tot+=n; tot_open+=len(op)
    print(f'{name}: {n} rows, {len(op)} open', op if len(op)<=8 else '')
print('TOTAL rows',tot,'open',tot_open)
