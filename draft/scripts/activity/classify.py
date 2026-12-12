"""Reconcile address-level cohorts; all timestamps are UTC. No remote requests."""
import csv,orjson,zlib,sqlite3,sys,base64,hashlib
from collections import Counter,defaultdict
from pathlib import Path
from datetime import datetime,timezone
from collect import root,database,db,subjects
partial='--partial' in sys.argv
folder=root/('preview' if partial else 'results')
folder.mkdir(exist_ok=True)
states={r['address']:r for f in (root/'state_batches').glob('*.json') for r in orjson.loads(f.read_bytes())}
rechecked=orjson.loads((root/'rechecked.json').read_bytes())
checks={v['address']:v for v in (orjson.loads(f.read_bytes()) for f in (root/'checks').glob('*.json'))}
external={'0:'+f.stem:sum(not t['deployment'] for t in orjson.loads(f.read_bytes()).values()) for f in (root/'external').glob('*.json')}
catalog={r['address'] for r in orjson.loads((root.parent/'catalog.json').read_bytes())}
verified=set(orjson.loads((root/'other_collections.json').read_bytes())) if (root/'other_collections.json').exists() else set()
items=defaultdict(set)
for a,c in db.sql("select distinct wallet,collection_address from items where wallet is not null").fetchall():
    items[a].add(c)
lookup={r[0]:r for r in subjects}
def iso(t):
    return datetime.fromtimestamp(t,timezone.utc).strftime('%Y-%m-%d %H:%M:%S') if t else ''
def tx(m):return base64.b64decode(m[7]).hex() if m and m[7] else ''
def kind(m):
    if m[4]!='0x013a3ca6':return 'other'
    if m[2] in catalog:return 'sbt_mint'
    if m[2] in verified:return 'other_nft_mint'
    return 'mint_unverified'
unknown=Counter()
def classify(a,coverage,messages):
    _,first,last,items_n,seq,wallet=lookup[a]
    repaired=next((it for it in rechecked.get(a,{}).get('interfaces',[]) if it.startswith('wallet_')),None)
    wallet=bool(wallet or repaired)
    assert len({m[8] for m in messages})==len(messages)
    assert all(m[1]<=1797033599 for m in messages)
    real=[m for m in messages if m[2] and not m[6] and m[7]]
    non=[m for m in real if kind(m)=='other' and m[2]!=a]
    own=[m for m in real if kind(m)=='sbt_mint' and m[2] in items[a]]
    earliest=non[0] if non and non[0][1]<first else None
    latest=non[-1] if non and non[-1][1]>last else None
    middle=next((m for m in non if first<=m[1]<=last),None) if not (earliest or latest) else None
    if not earliest and not latest and not middle:assert coverage=='full'
    if coverage!='full':assert non and messages
    ck=checks.get(a,{})
    verified_mints=bool(ck.get('full_matches') and ck.get('verified_external_mints'))
    if not wallet:group='unverified_address'
    elif earliest and latest:group='both'
    elif earliest:group='before_only'
    elif latest:group='after_only'
    elif middle:group='between_only'
    elif not real:group='no_outgoing'
    elif any(m[2]==a for m in real):group='self_transfer_review'
    elif not own:group='no_matching_mint'
    elif any(kind(m)=='mint_unverified' for m in real):
        group='mint_unverified'
        unknown.update(m[2] for m in real if kind(m)=='mint_unverified')
    elif any(kind(m)=='other_nft_mint' for m in real):group='sbt_and_nft_mints'
    else:group='sbt_mints_only'
    if group in ('sbt_mints_only','sbt_and_nft_mints') and not verified_mints:
        group='pending_check'
    collectors=group in ('sbt_mints_only','sbt_and_nft_mints')
    extra=external.get(a,None if ck.get('extra_external_txs') else 0)
    if collectors and not partial:assert extra is not None
    other_tx=len({m[7] for m in non})
    return dict(wallet=a,sbt=items_n,first_sbt_utc=iso(first),last_sbt_utc=iso(last),days_since_last=(1797033599-last)//86400,
        before=int(bool(earliest)) if wallet else '',after=int(bool(latest)) if wallet else '',group=group,
        only_collectibles=int(group in ('sbt_mints_only','sbt_and_nft_mints')),only_sbt=int(group=='sbt_mints_only'),
        example_before_utc=iso(earliest[1]) if earliest else '',before_tx=tx(earliest),
        example_after_utc=iso(latest[1]) if latest else '',after_tx=tx(latest),
        between_tx_if_only=tx(middle),coverage=coverage,observed_messages=len(messages),outgoing_if_full=len(real) if coverage=='full' else '',
        matching_mint_tx=tx(own[0]) if own else '',wallet_type=states[a]['wallet_type'] or repaired or states[a]['status'],last_sbt_year=iso(last)[:4],
        tonapi_crosscheck=int(verified_mints) if ck else '',additional_external_txs=ck.get('extra_external_txs',''),
        failed_external_txs=ck.get('failed_externals',''),
        other_tx_band=(str(other_tx) if other_tx<=2 and coverage=='full' else '3+' if other_tx>2 else 'check') if wallet else '',
        other_tx_full=other_tx if coverage=='full' and wallet else '',
        extra_calls_excl_activation=extra if ck else '',only_mints_and_activation=int(collectors and extra==0))
def summarize(rows):
    g=Counter(r['group'] for r in rows)
    return dict(total=len(rows),tokens=sum(r['sbt'] for r in rows),before=sum(r['before']==1 for r in rows),after=sum(r['after']==1 for r in rows),
       before_and_after=g['both'],before_only=g['before_only'],after_only=g['after_only'],between_only=g['between_only'],
       other_any=g['both']+g['before_only']+g['after_only']+g['between_only'],only_sbt=g['sbt_mints_only'],
       sbt_and_nft=g['sbt_and_nft_mints'],only_collectibles=sum(r['only_collectibles'] for r in rows),
       other_review=sum(n for k,n in g.items() if k not in ('both','before_only','after_only','between_only','sbt_mints_only','sbt_and_nft_mints')),
       wallets_coverage_full=sum(r['coverage']=='full' for r in rows),groups=dict(g),
       other_tx_counts=dict(Counter(r['other_tx_band'] for r in rows)),
       only_mints_and_activation=sum(r['only_mints_and_activation'] for r in rows))
def write(path,rows,head):
    with (folder/path).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=head)
        w.writeheader();w.writerows(rows)
if __name__=='__main__':
    conn=database()
    data=[]
    for a,cv,n,b in conn.execute('select wallet,coverage,n,payload from evidence'):
        msgs=orjson.loads(zlib.decompress(b))
        assert len(msgs)==n
        data.append(classify(a,cv,msgs))
    conn.close()
    if not partial:assert len(data)==len(lookup)
    data.sort(key=lambda r:(-r['sbt'],r['wallet']))
    report={}
    for n in [1,10,50,100,200]:
        cohort=[r for r in data if r['sbt']>=n]
        report[str(n)]=summarize(cohort)
        if n in (1,50):print(n,report[str(n)],flush=True)
    report['single']=summarize([r for r in data if r['sbt']==1])
    (folder/'summary.json').write_bytes(orjson.dumps(report,option=orjson.OPT_INDENT_2))
    (folder/'unverified_mints.json').write_bytes(orjson.dumps(dict(unknown)))
    hdr=list(data[0].keys())
    write('all_wallets.csv',data,hdr)
    write('01_before.csv',(r for r in data if r['before']==1),hdr)
    write('02_after.csv',(r for r in data if r['after']==1),hdr)
    write('03_collectibles_only.csv',(r for r in data if r['only_collectibles']==1),hdr)
    write('focus_50.csv',(r for r in data if r['sbt']>=50),hdr)
    write('review.csv',(r for r in data if not r['before'] and not r['after'] and not r['only_collectibles'] and r['group']!='between_only'),hdr)
