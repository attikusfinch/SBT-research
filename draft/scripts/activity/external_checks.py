"""Distinguish standalone wallet activation from other external calls with no transfers."""
import time,orjson,requests
from pathlib import Path
from audit import ROOT
folder=ROOT/'external'
folder.mkdir(exist_ok=True)
for path in sorted((ROOT/'checks').glob('*.json')):
    chk=orjson.loads(path.read_bytes())
    if not chk['extra_external_txs']:continue
    a=chk['address']
    f=folder/path.name
    if f.exists(): continue
    transactions={}
    q={'limit':100,'sort_order':'desc'}
    for _ in range(40):
        for t in [1.35,2.4,4.,8.]:
            time.sleep(t)
            req=requests.get('https://tonapi.io/v2/blockchain/accounts/'+a+'/transactions',params=q,timeout=25)
            if req.ok:break
        req.raise_for_status()
        part=req.json()['transactions']
        for tx in part:
            if tx['utime']>1797033599 or tx['in_msg']['msg_type']!='ext_in_msg' or any(m.get('destination') and not m['bounced'] for m in tx['out_msgs']):continue
            transactions[tx['hash']]=dict(utime=tx['utime'],orig=tx['orig_status'],end=tx['end_status'],success=tx['success'],deployment=tx['orig_status'] in ('uninit','nonexist') and tx['end_status']=='active' and tx['success'])
        if len(part)<100:break
        q['before_lt']=min(x['lt'] for x in part)
    assert len(transactions)==chk['extra_external_txs']
    f.write_bytes(orjson.dumps(transactions))
print('rechecked',len(list(folder.glob('*.json'))))
