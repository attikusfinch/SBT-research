import json,time,requests
from pathlib import Path
root=Path(__file__).parent.parent
out={}
for a,info in json.loads((root/'rechecked.json').read_bytes()).items():
 q={'limit':100,'sort_order':'desc'}
 for i in range(8):
  for delay in (1.5,3,6):
   time.sleep(delay)
   r=requests.get('https://tonapi.io/v2/blockchain/accounts/'+a+'/transactions',params=q,timeout=20)
   if r.ok:break
  r.raise_for_status();ts=r.json()['transactions']
  valid=[t for t in ts if t['success'] and (t.get('in_msg') or {}).get('decoded_op_name')=='wallet_signed_v4']
  if valid:
   x=valid[0];assert info['interfaces']==['wallet_v4r2'] and x['utime']<1797033600
   out[a]=dict(last=x['hash'],utime=x['utime'],seqno=int(x['in_msg']['decoded_body']['seqno'])+1)
   break
  if len(ts)<100:break
  q['before_lt']=min(t['lt'] for t in ts)
 print(a[:9],out.get(a,{}).get('seqno'),len(ts),flush=True)
(root/'book'/'recovered.json').write_text(json.dumps(out))
