"""Read back deliverables, compare all populations against the independent raw address list."""
from pathlib import Path
from collections import Counter
from zipfile import ZipFile,ZIP_DEFLATED
import json,csv,sqlite3,hashlib,duckdb,sys
import xml.etree.ElementTree as ET
from datetime import datetime
root=Path(__file__).resolve().parent
folder=root/'results'
def read(name):
    with (folder/name).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
data=read('all_wallets.csv')
summary=json.loads((folder/'summary.json').read_bytes())
s=summary['1'];one=summary['single'];high=summary['50']
con=duckdb.connect()
con.read_parquet(str(root.parent/'items.parquet')).create_view('src')
raw={a:(n,lo,hi) for a,n,lo,hi in con.sql("select wallet,count(*),min(first_seen),max(first_seen) from src where wallet is not null and scope='society' group by 1").fetchall()}
assert len(data)==len(raw)==len(set(r['wallet'] for r in data))==78277
assert sum(int(r['sbt']) for r in data)==226432
from calendar import timegm
def ts(d):return timegm(datetime.fromisoformat(d).timetuple())
for r in data:
    n,lo,hi=raw[r['wallet']]
    assert int(r['sbt'])==n and ts(r['first_sbt_utc'])==lo and ts(r['last_sbt_utc'])==hi
    if r['before']=='1':assert ts(r['example_before_utc'])<lo and len(r['before_tx'])==64
    if r['after']=='1':assert hi<ts(r['example_after_utc'])<1797033600 and len(r['after_tx'])==64
    if r['only_collectibles']=='1':
        assert r['before']==r['after']=='0' and r['tonapi_crosscheck']=='1' and r['coverage']=='full' and r['other_tx_full']=='0'
        assert r['matching_mint_tx']
    if r['other_tx_band'] in ('1','2'):assert r['coverage']=='full'
    assert r['other_tx_band']!='check'
    assert r['group']!='pending_check'
for fn,field in [('01_before','before'),('02_after','after'),('03_collectibles_only','only_collectibles')]:
    assert [r['wallet'] for r in data if r[field]=='1']==[r['wallet'] for r in read(fn+'.csv')]
assert s['before']+s['after']-s['before_and_after']+s['between_only']+s['only_collectibles']+s['other_review']==78277
assert high['total']==442 and high['only_collectibles']==0 and high['other_any']==442
assert len(read('focus_50.csv'))==442
assert len(read('review.csv'))==s['other_review']
print('Confirmed cohorts',s)
print('50+',high,'Single',one)
if '--data' in sys.argv:sys.exit(0)
ns='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
xlsx=folder/'TON-SBT-wallets.xlsx'
with ZipFile(xlsx) as z:
    assert z.testzip() is None
    sht=ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
    cells={el.get('r'):el for el in sht.iter(ns+'c')}
    metrics=['total','before','after','only_collectibles','before_and_after','before_only','after_only','between_only','only_sbt','sbt_and_nft','other_review','low']
    for j,k in zip([6,7,8,9,12,13,14,15,16,17,18,20],metrics):
        for col,st in [('B',s),('D',high),('E',one)]:
            val=st[k] if k!='low' else sum(st['other_tx_counts'].get(str(n),0) for n in (1,2))
            c=cells[col+str(j)]
            assert c.find(ns+'f') is not None and float(c.find(ns+'v').text)==val,(c.get('r'),val,c.find(ns+'v').text)
    ss=[''.join(si.itertext()) for si in ET.fromstring(z.read('xl/sharedStrings.xml')).iter(ns+'si')]
    for j,field in enumerate(['before','after','only_collectibles',None],2):
        expected=[r for r in data if field is None or r[field]=='1']
        with z.open(f'xl/worksheets/sheet{j}.xml') as f:
            idx=0;pane=False
            for _,el in ET.iterparse(f,events=['end']):
                if el.tag==ns+'pane':pane=el.get('state')=='frozen'
                if el.tag!=ns+'row':continue
                if el.get('r')!='1':
                    first=el.find(ns+'c')
                    addr=ss[int(first.find(ns+'v').text)] if first.get('t')=='s' else first.find(ns+'v').text
                    assert addr==expected[idx]['wallet']
                    idx+=1
                el.clear()
        assert idx==len(expected) and pane
        tb=ET.fromstring(z.read(f'xl/tables/table{j-1}.xml'))
        assert tb.find(ns+'autoFilter').get('ref')==tb.get('ref')
        print('Sheet',j,field,idx,tb.get('ref'),flush=True)
print('XLSX validation OK')
