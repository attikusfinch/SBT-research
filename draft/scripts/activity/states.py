from concurrent.futures import ThreadPoolExecutor,as_completed
import transport_tc as tc, duckdb, csv,time,orjson
from collections import Counter
from pathlib import Path
tc.init()
root=tc.ROOT
out=root/'state_batches'
out.mkdir(exist_ok=True)
wallets=[a for a, in duckdb.sql("select distinct wallet from '../items.parquet' where scope='society' and wallet is not null order by wallet").fetchall()]
assert len(wallets)==78277
def part(i):
    f=out/(str(i)+'.json')
    batch=wallets[i:i+80]
    if f.exists():return
    results=tc.get('walletStates',address=batch)['wallets']
    found={a['address'] for a in results}
    assert found<=set(batch)
    for a in set(batch)-found:
        single=tc.get('walletStates',address=a)['wallets']
        if single:results+=single
        else:results.append(dict(address=a,status='not_returned'))
    doc=[{k:a.get(k) for k in ('address','is_wallet','wallet_type','seqno','status','balance','last_transaction_lt')} for a in results]
    tmp=f.with_suffix('.tmp')
    tmp.write_bytes(orjson.dumps(doc));tmp.replace(f)
ts=time.time()
with ThreadPoolExecutor(max_workers=24) as pool:
    jobs=[pool.submit(part,i) for i in range(0,len(wallets),80)]
    for n,job in enumerate(as_completed(jobs),1):
        try:job.result()
        except Exception as e:print(type(e).__name__,str(e)[:40],flush=True)
        if n%200==0 or n==len(jobs):print(n,tc.retries,round(tc.rate,2),round(time.time()-ts,1),flush=True)
print(duckdb.sql("select is_wallet,wallet_type,count(*) from read_json_auto('state_batches/*.json') group by all order by 3 desc").fetchall())
