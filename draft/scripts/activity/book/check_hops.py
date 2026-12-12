from network import *
import time,requests
registry={i:r['wallet'] for i,r in enumerate(csv.DictReader((root.parent/'results/all_wallets.csv').open(encoding='utf-8-sig')),1)}
base=root/'trace_checks';base.mkdir(exist_ok=True)
client=requests.Session()
def flatten(obj):
 yield obj['transaction']
 for ch in obj.get('children',[]):yield from flatten(ch)
def verify(h,m,s,d,v,tag,token=None):
 f=base/(m+'.json')
 if f.exists():return
 for a in range(6):
  time.sleep(1.27+a*2)
  try:
   r=client.get('https://tonapi.io/v2/traces/'+h,timeout=(6,22))
   if r.ok:break
  except:pass
 else:
  print('check missing',h[:10]);return
 trace=r.json();txs=list(flatten(trace))
 send=next((x for x in txs if x['hash']==h and x['account']['address'].upper()==s),None)
 recv=next((x for x in txs if (x.get('in_msg') or {}).get('hash')==m and x['account']['address'].upper()==d),None)
 if not send or not recv:print('not found',m[:9]);return
 msg=recv['in_msg']
 assert msg['source']['address'].upper()==s and int(msg['value'])==v and not msg.get('bounced')
 doc=dict(kind=tag,source=s,destination=d,amount=v,send_tx=h,receive_tx=recv['hash'],message=m,success=bool(send['success'] and recv['success'] and not trace.get('emulated')),received=recv['utime'],end_balance=recv.get('end_balance'),fees=recv['total_fees'],sent_children=len(recv['out_msgs']),previous=recv.get('prev_trans_hash'),deployed=any(t['success'] and t['account']['address'].upper()==token for t in txs) if token else None)
 f.write_bytes(orjson.dumps(doc))
 if not doc['success'] or doc['deployed']==False:print('invalid',tag,h[:8])
es=list(edges(3600,85000000,True,True));g=net(es);path=longest(g)
for x in path:
 a=badges[x][3];r=matches[a]
 verify(r[6],r[7],r[1],r[2],r[5],'mint',a)
priority={g[x][y]['index'] for x,y in zip(path,path[1:])}
for i,(x,y,m) in enumerate(sorted(es,key=lambda e:e[2] not in priority),1):
 a,b,t,v,h,hash_,cv=moves[m];verify(h,hash_,registry[a],registry[b],v,'payment')
 if i%50==0:print('verified',i)
print('done',len(list(base.glob('*.json'))))
