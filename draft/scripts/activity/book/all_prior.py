from shared import *
cut={}
for e in d['links']:
 if groups[e['group']]['maxrun']<3:continue
 for i,m,t in [(e['sender'],e['source_tx'],e['source_time']),(e['recipient'],e['destination_tx'],e['destination_time'])]:
  if i not in cut or cut[i][0]>t:cut[i]=(t,m)
keys={k[1]:k for k in roots}
def name(i):return cache/('prev_'+str(i)+'.z')
def read_pre(i):
 if i in keys and keys[i][2]==cut[i][1]:return prior(keys[i])[1]
 return orjson.loads(zlib.decompress(name(i).read_bytes()))
def batch(ids):
 ids=[i for i in ids if not name(i).exists() and (i not in keys or keys[i][2]!=cut[i][1])]
 if not ids:return
 end=max(cut[i][0] for i in ids)
 byaddr={members[i]['address']:i for i in ids}
 buf=defaultdict(list)
 for j in range(30):
  resp=tc.get('transactions',account=list(byaddr),end_utime=end,sort='asc',limit=350,offset=j*350)
  for t in resp['transactions']:buf[byaddr[t['account']]].append(compact(t,resp['address_book']))
  if all(any(t['h']==cut[i][1] for t in buf[i]) for i in ids):break
  if len(resp['transactions'])<350:break
 for i in ids:
  hist=buf[i]
  pos=next((j for j,x in enumerate(hist) if x['h']==cut[i][1]),None)
  if pos==None or hist[0]['prev']!='0'*64 or not all(y['prev'] in (x['h'],'0'*64) for x,y in zip(hist,hist[1:pos+1])):
   print('check',i,len(hist),pos);continue
  name(i).write_bytes(zlib.compress(orjson.dumps(hist[:pos][::-1])))
if __name__=='__main__':
 for g,q in sorted(groups.items()):
  if q['maxrun']<3:continue
  for off in range(0,q['n'],12):
   try:batch(q['addrs'][off:off+12])
   except Exception as exc:print('ERR',repr(exc))
  print(g,len(list(cache.glob('prev*'))),tc.counter,flush=True)
 for i in cut:
  try:read_pre(i)
  except Exception:batch([i])
 print('wallets',len(cut),'transactions',sum(len(read_pre(i)) for i in cut))
