"""Inspect deterministic mint samples. Amounts are forwarded TON, not wallet net cost."""
import duckdb, csv, requests, time
from collections_check import PILOT, ROOT

def get(url):
    time.sleep(1.35)
    resp=requests.get('https://tonapi.io/v2/'+url, timeout=20)
    resp.raise_for_status()
    return resp.json()

def paths(node, prev=()):
    tx=node['transaction']
    path=prev+(tx,)
    yield path
    for c in node.get('children',[]):
        yield from paths(c,path)

db=duckdb.connect()
db.execute("set timezone='UTC'")
db.read_parquet(str(ROOT/'extract/*.parquet')).create_view('src')
samples=db.sql(f"""with a as (
select address,collection_address, owner_address, lt, timestamp,
case when collection_address in {tuple(PILOT[:7])} then left(collection_address,12)
else strftime(to_timestamp(timestamp),'%Y-%m') end as cohort
from src where (collection_address in {tuple(PILOT[:7])} or split_part(uri,'/',3) in ('society.ton.org','id.ton.org'))
and owner_address is not null and timestamp < epoch('2026-08-01'::date)
qualify row_number() over(partition by address order by lt)=1)
select cohort,address,collection_address,owner_address,timestamp from a
qualify row_number() over(partition by cohort order by md5(address))<=2
order by cohort,address""").fetchall()
dest=ROOT/'mint_samples.csv'
existing=set()
if dest.exists():
    with dest.open() as src:
        existing={r['address'] for r in csv.DictReader(src)}
with dest.open('a',newline='') as file:
    out=csv.writer(file)
    if not existing:
        out.writerow(['cohort','address','collection','owner','timestamp','mint_tx','root_tx','sender','sender_is_owner','direct_to_collection','sent_nanoton','root_total_fees_nanoton','root_children'])
    for cohort,a,c,w,ts in samples:
        if a in existing: continue
        try:
            tx=get('blockchain/accounts/'+a+'/transactions?limit=1&sort_order=asc')['transactions'][0]
            assert tx['success'] and tx['utime']==ts
            trace=get('traces/'+tx['hash'])
            path=next(p for p in paths(trace) if p[-1]['hash']==tx['hash'])
            root=path[0]
            sender=root['account']['address'].upper()
            direct=len(path)==3 and path[1]['account']['address'].upper()==c
            val=path[1]['in_msg']['value'] if direct else None
            out.writerow([cohort,a,c,w,ts,tx['hash'],root['hash'],sender,sender==w,direct,val,root['total_fees'],len(trace.get('children',[]))])
            print(cohort,sender==w,direct,val,flush=True)
            file.flush()
        except Exception as e: print(cohort,'Skipped',a[:10],repr(e)[:80],flush=True)
