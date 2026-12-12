"""Reconcile public SBT states and the two Junior Pilot payments, without extrapolating XP."""
import csv, duckdb
from collections_check import ROOT, PILOT
from extract import batches
db=duckdb.connect()
db.execute("SET threads=6")
db.execute("SET timezone='UTC'")
def save(query,name):
    opts="FORMAT PARQUET, COMPRESSION ZSTD" if name.endswith('.parquet') else "FORMAT CSV, HEADER TRUE"+(", COMPRESSION GZIP" if name.endswith('.gz') else "")
    return db.execute(f"COPY ({query}) TO ? ({opts})",[str(ROOT/name)]).fetchone()[0]
def q(sql):
    return db.sql(sql).fetchall()
def count(sql):
    return q(sql)[0][0]
def view(name,sql):
    db.execute(f"create temp table {name} as {sql}")

missing=[month for month in batches() if not (ROOT/'extract'/(month+'.parquet')).exists()]
if missing and (len(missing)!=len(batches()) or not (ROOT/'items.parquet').exists()):
    raise RuntimeError('Incomplete archive: '+str(missing))
db.read_json(str(ROOT/'catalog.json')).create_view('cat')
db.read_csv(str(ROOT/'payouts.csv')).create_view('payments')
view('catalog',"""select address as collection_address,owner,uri as collection_uri,name,link,next_index,
 case split_part(uri,'/',3) when 'cdn.joincommunity.xyz' then 'pilot'
 when 'sbt-bot-minter.s3.amazonaws.com' then 'legacy' else 'society' end as scope
 from cat where split_part(uri,'/',3) in ('society.ton.org','id.ton.org','cdn.joincommunity.xyz','sbt-bot-minter.s3.amazonaws.com')""")
assert set(a for a, in q("select collection_address from catalog where scope='pilot'"))==set(PILOT[:7])
zero='0:'+'0'*64
if not missing:
    db.read_parquet(str(ROOT/'extract/*.parquet')).create_view('src')
    view('selected',"""select s.*,scope,collection_uri from src s join catalog using(collection_address) where is_init""")
    assert not count("""select count(*) from selected where scope='society' and
        (split_part(uri,'/',7)<>split_part(collection_uri,'/',7) or split_part(uri,'/',8)<>"index"
        or not regexp_matches(uri,'^https://(id|society)[.]ton[.]org/v1/csbts/i/'))""")
    assert not q("""select address from selected group by address having count(distinct owner_address)>1
                  or count(distinct collection_address)>1""")
    view('items',f"""select address,first(collection_address) collection_address,first(scope) as scope,
         first("index") item_index,first(uri order by lt desc) item_uri,
         first(owner_address order by lt) original_owner,
         nullif(first(owner_address order by lt desc),'{zero}') wallet,
         min(timestamp) first_seen,max(timestamp) last_seen,max(lt) last_lt,count(*) state_rows
         from selected group by address""")
    save('select * from items order by collection_address,first_seen,address','items.parquet')
else:
    db.read_parquet(str(ROOT/'items.parquet')).create_view('items')
assert not q("""select c.collection_address from catalog c left join items i using(collection_address)
    where c.scope in ('pilot','legacy') group by c.collection_address,c.next_index having count(i.address)<>cast(c.next_index as bigint)""")
view('paid',"""select wallet, sum(nanoton)//1000000000 paid_ton,count(*) transfers,
    countif(utc_time::date='2024-03-22') march22,countif(utc_time::date='2024-03-28') march28
    from payments group by 1""")
view('owners',f"""select wallet, count(*) as total_items,count(distinct collection_address) total_collections,
    countif(scope='society') as society_items,count(distinct collection_address) filter(scope='society') as society_collections,
    countif(scope='pilot') pilot_items, countif(scope='legacy') legacy_items,
    countif(collection_address='{PILOT[6]}') junior_pilot,
    count(distinct collection_address) filter(collection_address in {tuple(PILOT[i] for i in [0,1,2,4,5])}) l1_projects,
    min(first_seen) filter(collection_address='{PILOT[6]}') junior_ts,
    min(first_seen) first_badge_ts,max(first_seen) latest_badge_ts
    from items where wallet is not null group by 1""")
view('wallets',"""select o.*,coalesce(paid_ton,0) as pilot_sent_ton from owners o left join paid using(wallet)""")
save("select * from wallets order by society_items desc,total_items desc,wallet",'wallets.csv.gz')
save("select * from wallets where society_items>=50 order by society_items desc,total_items desc,wallet",'active.csv')
view('junior',"""select wallet, coalesce(junior_pilot,0) junior_pilot,to_timestamp(junior_ts) first_junior_utc,
    coalesce(l1_projects,0) l1_projects,coalesce(march22,0) march22_transfers,coalesce(march28,0) march28_transfers,
    coalesce(paid_ton,0) sent_ton from owners full join paid using(wallet) where junior_pilot>0 or transfers>0""")
save("select * from junior order by junior_pilot desc,sent_ton desc,wallet",'junior_pilot.csv')
save("""select c.scope,c.name,c.collection_address,c.owner,c.link,c.collection_uri,c.next_index,
    count(i.address) issued,count(i.wallet) with_owner,count(distinct i.wallet) wallets,
    min(to_timestamp(first_seen)) first_seen_utc,max(to_timestamp(first_seen)) last_issue_utc
    from catalog c left join items i using(collection_address)
    group by all order by issued desc,c.collection_address""",'collections.csv')
rows=[]
for group in ['society_items','society_collections','pilot_items','legacy_items','total_items','total_collections']:
    for lo,hi in [(1,None),(10,None),(50,None),(100,None),(200,None),(1,1),(2,9),(10,49),(50,99),(100,199)]:
        where=f"{group}>={lo}" if hi is None else f"{group} between {lo} and {hi}"
        row=q(f"""select count(*),coalesce(sum({group}),0),max({group}),countif(junior_pilot>0),sum(pilot_sent_ton),
                  countif(latest_badge_ts>=epoch('2026-01-01'::date)) from wallets where {where}""")[0]
        rows.append([group,lo,hi,*row])
with (ROOT/'cohorts.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['metric','from_inclusive','to_inclusive','wallets','units','max_units','junior_wallets','pilot_sent_ton','wallets_with_new_badge_since_2026'])
    w.writerows(rows)
assert count("select count(distinct message_hash) from payments")==count("select count(*) from payments")
assert count("select sum(paid_ton) from paid")==count("select sum(sent_ton) from junior")
assert count("select sum(total_items) from wallets")==count("select count(wallet) from items")
print('Input:', 'archived items.parquet' if missing else 'full extract')
print('Items, owned, wallets, collections',q("select scope,count(*),count(wallet),count(distinct wallet),count(distinct collection_address) from items group by 1"))
print('Junior',q("select count(*),countif(sent_ton>0),countif(junior_pilot>0),countif(junior_pilot>0 and sent_ton=0),countif(junior_pilot=0),countif(sent_ton=20),sum(sent_ton),sum(sent_ton) filter(junior_pilot>0) from junior"))
print([r for r in rows if r[2] is None and r[0] in ('society_items','total_items')])
