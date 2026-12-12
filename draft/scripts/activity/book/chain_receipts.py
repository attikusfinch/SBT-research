from network import *
import base64,requests,time
from pathlib import Path
def hx(x):return base64.b64decode(x).hex() if x else None
es=list(edges(3600,85000000,False,True));g=net(es);path=longest(g)
target=root/'tc_traces';target.mkdir(exist_ok=True)
hs=list(dict.fromkeys([matches[badges[x][3]][6] for x in path]+[moves[g[x][y]['index']][4] for x,y in zip(path,path[1:])]+[matches[badges[x][3]][6] for x in g]+[moves[m][4] for _,_,m in es]))
session=requests.Session()
def collect(n):
 pending=[h for h in hs if not (target/(h+'.json')).exists()]
 print('pending',len(pending))
 for off in range(0,len(pending),n):
  batch=pending[off:off+n]
  for delay in (1.35,3.,6.):
   time.sleep(delay)
   try:
    r=session.get('https://toncenter.com/api/v3/traces',params=dict(tx_hash=batch,limit=len(batch)),timeout=25)
    if r.ok:break
   except:pass
  else:continue
  for tr in r.json()['traces']:
   txs={}
   for v in tr['transactions'].values():
    incoming=v.get('in_msg') or {}
    txs[hx(v['hash'])]=dict(acct=v['account'],at=v['now'],prev=hx(v['prev_trans_hash']),ok=not v.get('emulated') and not v['description'].get('aborted'),pre=v['account_state_before'].get('balance'),post=v['account_state_after'].get('balance'),start=v['orig_status'],end=v['end_status'],value=incoming.get('value'),msg=hx(incoming.get('hash')),op=incoming.get('opcode'))
   for h in set(txs)&set(batch):(target/(h+'.json')).write_bytes(orjson.dumps(txs))
  if off%(10*n)==0:print('fetched',len(list(target.glob('*.json'))))
for n in [32,8,1]:
 collect(n)
print('target',len(hs),'ok',len(list(target.glob('*.json'))))
