"""Independent test via integer SQL aggregation of the four sales panels."""
from pathlib import Path
import csv,gzip,json,sqlite3
from fractions import Fraction as Q
ROOT=Path(__file__).resolve().parents[1]/'evidence'


def fixed(s):
    # Sales are published with at most five fractional places.
    if s is None or not s:return None
    a,b,c=s.lstrip('-').partition('.')
    assert a.isdigit() and len(c)<=5 and (not c or c.isdigit())
    return (-1 if s.startswith('-') else 1)*int(a+c.ljust(5,'0'))


def compare(rows,answers):
    db=sqlite3.connect(':memory:')
    db.execute("CREATE TABLE source(y INT,m INT,code TEXT,kind TEXT,whs_sales INT,rtl_sales INT,PRIMARY KEY (y,m,code))")
    db.executemany('INSERT INTO source VALUES (?,?,?,?,?,?)',
        ((s['calendar_year'],s['cal_month_num'],s['item_code'],s.get('item_type',''),
          fixed(s.get('whs_sales')),fixed(s.get('rtl_sales'))) for s in rows))
    assert db.execute('SELECT COUNT(*) FROM source').fetchone()==(118899,)
    for field in ('whs_sales','rtl_sales'):
        for y in (2019,2026):
            tab=answers[str(y)][field]
            groups=list(db.execute(f'''
                SELECT code, count(*), count({field}), min({field}), max({field}),
                    sum({field}), count(distinct kind)
                FROM source WHERE y=? AND m BETWEEN 6 AND 9 GROUP BY code
                ''',(y,)))
            assert tab['union']==len(groups)
            valid=[v for v in groups if v[1]==4 and v[2]==4 and v[3]>=0]
            assert len(valid)==tab['eligible']
            assert sum(g[1]==4 for g in groups)==tab['complete']
            assert sum(g[1]==4 and g[2]<4 for g in groups)==tab['invalid']
            assert sum(g[1]==4 and g[2]==4 and g[3]<0 for g in groups)==tab['negative']
            assert sum(g[-1]>1 for g in valid)==tab['type_change']
            assert sum(g[3]==g[4] for g in valid)==tab['constant']
            # With extremes a,z the other two values must be equal and
            # their sum must be (5a+z)/3. Check this without sorting.
            sql=f'''
            WITH history AS (
             SELECT *,min({field}) OVER (PARTITION BY code) AS a,
                      max({field}) OVER (PARTITION BY code) AS z
             FROM source WHERE y=? AND m BETWEEN 6 AND 9
            ), matching AS (
             SELECT code,a,z,sum({field}) AS volume,count(distinct kind) AS types
             FROM history GROUP BY code,a,z
             HAVING count({field})=4 AND a>=0 AND a<z
                    AND 3*sum({field})=8*a+4*z
                    AND sum(6*{field}=5*a+z)=2
            )
            SELECT t.code,t.a,t.z,t.types,u.{field} FROM matching t LEFT JOIN source u
            ON u.code=t.code AND u.y=? AND u.m=11 ORDER BY t.code
            '''
            exact=list(db.execute(sql,(y,y)))
            assert len(exact)==tab['matches']
            assert [r[0] for r in exact]==tab['matched_item_codes']
            assert sum(Q(z-a,600000) for _,a,z,_,_ in exact)==Q(tab['sum_d'])
            assert sum(k>1 for _,_,_,k,_ in exact)==tab['type_change_matched']
            assert sum(a==0 for _,a,_,_,_ in exact)==tab['start_zero']
            after=[(a,z,t) for _,a,z,_,t in exact if t is not None and t>=0]
            assert len(after)==tab['november']
            assert sum(t!=a and t!=z and 6*t!=5*a+z for a,z,t in after)==tab['outside']
    db.close()


def test(folder=ROOT):
    with gzip.open(folder/'sales.csv.gz','rt',encoding='utf-8') as f:
        compare(csv.DictReader(f),json.loads((folder/'sales.json').read_text())['profiles'])
    print('PASS fixed-point SQL, four eligibility and shape checks and November support')


if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions.')
    test()
