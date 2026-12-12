from network import *
import requests,time,base64
candidates=list(edges(3600,85000000,False,True))
def hx(x):return base64.b64decode(x).hex()
hs={moves[m][4]:moves[m][5] for x,y,m in candidates}
out={}
client=requests.Session()
for i in range(0,len(hs),30):
 batch=list(hs)[i:i+30]
 for delay in (1.35,3,6):
  time.sleep(delay)
  resp=client.get('https://toncenter.com/api/v3/traces',params=dict(tx_hash=batch,limit=len(batch)),timeout=25)
  if resp.ok:break
 resp.raise_for_status()
 for tr in resp.json()['traces']:
  for tx in tr['transactions'].values():
   msg=tx.get('in_msg')
   if not msg or hx(msg['hash']) not in hs.values():continue
   pre=int(tx['account_state_before']['balance'] or 0);post=int(tx['account_state_after']['balance'])
   fee=int(tx['total_fees'])
   out[hx(msg['hash'])]=dict(receipt=hx(tx['hash']),aborted=tx['description']['aborted'],bounced=msg['bounced'],bounce=msg['bounce'],fee=fee,outs=len(tx['out_msgs']),delta=post-pre,variance=post-pre+fee-int(msg['value']),orig=tx['orig_status'],end=tx['end_status'])
print(len(out),Counter((v['aborted'],v['outs'],v['bounced'],v['variance']==0) for v in out.values()))
(root/'credited.json').write_bytes(orjson.dumps(out))
