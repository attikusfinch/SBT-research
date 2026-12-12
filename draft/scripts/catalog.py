"""Fetch the two issuer catalogs independently via TON Center's public index."""
import json,time,requests
from collections_check import ROOT,PILOT,friendly
data=json.loads((ROOT/'metadata.json').read_text('utf8'))
records={}
for key in [PILOT[6],PILOT[7]]:
    owner=data[key]['owner'].upper()
    offset=0
    while True:
        time.sleep(1.4)
        r=requests.get(f'https://toncenter.com/api/v3/nft/collections?owner_address={owner}&limit=1000&offset={offset}',timeout=35)
        r.raise_for_status()
        page=r.json()
        for c in page['nft_collections']:
            assert c['owner_address']==owner
            a=c['address']
            assert a not in records
            info=next((t for t in page.get('metadata',{}).get(a,{}).get('token_info',[]) if t.get('type')=='nft_collections'),{})
            records[a]=dict(address=a,owner=owner,uri=(c.get('collection_content') or {}).get('uri'),code_hash=c['code_hash'],next_index=c['next_item_index'],link='https://tonviewer.com/'+friendly(a),name=info.get('name'),description=info.get('description'),extra={k:v for k,v in (info.get('extra') or {}).items() if not k.startswith('_')})
        count=len(page['nft_collections'])
        offset+=count
        print(owner[:10],offset,flush=True)
        if count<1000: break
(ROOT/'catalog.json').write_text(json.dumps(list(records.values()),ensure_ascii=False,indent=2),'utf8')
