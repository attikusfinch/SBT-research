"""Validate non-Society mint destinations against TON Center and TonAPI."""
from pathlib import Path
import time,orjson,requests
import transport_tc as tc
root=tc.ROOT
verified=root/'other_collections.json'
all_rows=orjson.loads(verified.read_bytes()) if verified.exists() else {}
pending=orjson.loads((root/'preview/unverified_mints.json').read_bytes())
targets=sorted(set(pending)-set(all_rows))
for i in range(0,len(targets),50):
    batch=targets[i:i+50]
    for delay in (0,2,5):
        time.sleep(delay)
        r=requests.get('https://toncenter.com/api/v3/nft/collections',params={'collection_address':batch,'limit':len(batch)},timeout=20)
        if r.ok:break
    if not r.ok:continue
    res=r.json()
    for c in res['nft_collections']:
        a=c['address']
        assert a in batch
        meta=next((i for i in res.get('metadata',{}).get(a,{}).get('token_info',[]) if i.get('type')=='nft_collections'),{})
        all_rows[a]=dict(name=meta.get('name'),uri=(c.get('collection_content') or {}).get('uri'),source='TON Center')
    time.sleep(1.2)
for a in sorted(set(targets)-set(all_rows)):
    time.sleep(1.5)
    r=requests.get('https://tonapi.io/v2/nfts/collections/'+a,timeout=15)
    if not r.ok:continue
    c=r.json()
    assert c['address'].upper()==a
    all_rows[a]=dict(name=c.get('metadata',{}).get('name'),uri=c.get('metadata_status',{}).get('url'),source='TonAPI')
verified.write_bytes(orjson.dumps(all_rows,option=orjson.OPT_INDENT_2))
print('New',len(targets),'unresolved',len(set(targets)-set(all_rows)), 'collections',len(all_rows))
print([v['name'] for v in list(all_rows.values())[:10]])
