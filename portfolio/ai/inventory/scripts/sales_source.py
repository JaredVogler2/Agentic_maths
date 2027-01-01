"""Load the project’s warehouse sales snapshot from the county open-data site.

Use from the study directory, passing a new external folder for raw downloads.
No item descriptions, supplier names, or user information are requested.
"""
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path
import sys
from urllib.parse import urlencode
from urllib.request import Request,urlopen

BASE='https://data.montgomerycountymd.gov/resource/v76h-r7br.json?'
MONTHS=(6,7,8,9,11)
YEARS=(2019,2026)
FIELDS='calendar_year,cal_month_num,item_code,item_type,whs_sales,rtl_sales'.split(',')
COUNT=BASE+('%24select=calendar_year%2Ccal_month_num%2Ccount(*)%20as%20records'
            '%2C%20count(distinct%20item_code)%20as%20products'
            '&%24group=calendar_year%2Ccal_month_num&%24order=calendar_year%2Ccal_month_num')


def address(y,m):
    return BASE+urlencode({'$select':','.join(FIELDS),
        '$where':f'calendar_year={y} AND cal_month_num={m}',
        '$order':'item_code','$limit':25000})


def read(folder,name,url,download):
    dest=folder/name
    if not dest.exists():
        if not download:raise FileNotFoundError(name)
        req=Request(url,headers={'User-Agent':'Mozilla/5.0 (compatible; research replication)'})
        with urlopen(req,timeout=80) as response:
            assert response.status==200
            data=response.read(10000001)
            assert 0<len(data)<10000001
            assert isinstance(json.loads(data),list)
        with dest.open('xb') as f:f.write(data)
    raw=dest.read_bytes()
    return json.loads(raw),dict(sha256=hashlib.sha256(raw).hexdigest(),url=url)


def load(folder,download=False):
    months,log=read(folder,'months.json',COUNT,download)
    records={(int(v['calendar_year']),int(v['cal_month_num'])):
             (int(v['records']),int(v['products'])) for v in months}
    assert len(records)==len(months)
    ledger={'months':log}
    stream=io.StringIO()
    put=csv.writer(stream,lineterminator='\n').writerow
    put(FIELDS)
    for y in YEARS:
        for m in MONTHS:
            name=str(y)+'-'+str(m)
            rows,ledger[name]=read(folder,name+'.json',address(y,m),download)
            n=len(rows)
            keys={x['item_code'] for x in rows}
            assert (n,len(keys))==records[y,m] and n==len(keys)<25000
            for x in sorted(rows,key=lambda v:v['item_code']):
                assert (int(x['calendar_year']),int(x['cal_month_num']))==(y,m)
                assert set(x)<=set(FIELDS) and x['item_code'].strip()
                put([x.get(f,'') for f in FIELDS])
    return stream.getvalue().encode(),months,ledger


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit('Use python -B scripts/sales_source.py DIRECTORY_FOR_DOWNLOADS')
    folder=Path(sys.argv[1])
    folder.mkdir(parents=True,exist_ok=True)
    root=Path(__file__).resolve().parents[1]/'evidence'
    payload,months,ledger=load(folder,True)
    archived=gzip.decompress((root/'sales.csv.gz').read_bytes())
    if payload!=archived:
        raise SystemExit('County records differ. Use the archived files to reproduce this vintage.')
    report=json.loads((root/'sales_source.json').read_text())
    assert report['data_sha256']==hashlib.sha256(payload).hexdigest()
    print('PASS selected fields in all ten product-month panels')
    print('Whole month table unchanged:',report['months']==months)
    print('Raw API bytes identical:',report['files']==ledger)
