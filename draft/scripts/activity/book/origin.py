import json,sys,base64,zlib,time,os,orjson
from pathlib import Path
from collections import Counter,defaultdict
from routes import enrich
from datetime import datetime,timezone
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parent))
import transport_tc as tc
tc.rate=tc.MAX=.92
cache=base/'origins';cache.mkdir(exist_ok=True)
d=orjson.loads((base/'links.json').read_bytes());enrich(d)
members={v['id']:v for v in d['members']}
groups={g['id']:g for g in d['groups']}
roots={}
for g in groups.values():
 if g['maxrun']<3:continue
 es=[e for e in d['links'] if e['group']==g['id']]
 for e in es:
  if any(f['destination_badge']==e['source_badge'] for f in es):continue
  if not any(f['source_badge']==e['destination_badge'] and f['recipient']!=e['sender'] for f in es):continue
  k=(e['group'],e['sender'],e['source_tx'])
  roots.setdefault(k,[]).append(e)
assert len(set(k[0] for k in roots))==39
def stamp(t):return datetime.fromtimestamp(t,timezone.utc).strftime('%Y-%m-%d %H:%M:%S')
def hx(h):return base64.b64decode(h).hex() if h else ''
def compact(t,ab):
 m=t.get('in_msg') or {}
 inf=ab.get(m.get('source')) or {}
 return dict(h=hx(t['hash']),a=t['account'],prev=hx(t.get('prev_trans_hash')),lt=int(t['lt']),at=t['now'],pre=int(t['account_state_before']['balance'] or 0),post=int(t['account_state_after']['balance'] or 0),src=m.get('source'),v=int(m.get('value') or 0),msg=hx(m.get('hash')),op=m.get('opcode'),bounced=m.get('bounced'),fee=int(t['total_fees']),start=t['orig_status'],end=t['end_status'],ok=not t['description']['aborted'],ins=inf.get('interfaces') or [],domain=inf.get('domain'),outs=[(o['destination'],int(o['value'] or 0),hx(o['hash'])) for o in t['out_msgs']])
def history(a,end,tag,limit=100,pages=1,asc=False,lt=None):
 f=cache/(tag+'.z')
 if f.exists():return orjson.loads(zlib.decompress(f.read_bytes()))
 out=[]
 for page in range(pages):
  args=dict(account=a,end_utime=end,sort='asc' if asc else 'desc',limit=limit,offset=page*limit)
  if lt:args.update(end_lt=lt)
  resp=tc.get('transactions',**args)
  ts=[compact(t,resp['address_book']) for t in resp['transactions']]
  assert all(t['a']==a for t in ts)
  out+=ts
  if len(ts)<limit:break
 assert all((x['prev'] in (y['h'],'0'*64) if not asc else y['prev'] in (x['h'],'0'*64)) for x,y in zip(out,out[1:]))
 f.write_bytes(zlib.compress(orjson.dumps(out)))
 return out
def income(t):return bool(t['src'] and t['src']!=t['a'] and not t['bounced'] and t['v'] and t['post']>t['pre'])
def root_hist(k,pages=1):
 g,i,h=k;e=roots[k][0]
 return history(members[i]['address'],e['source_time'],'r'+str(i),128,pages)
def before(k):
 ts=root_hist(k)
 ix=next(j for j,t in enumerate(ts) if t['h']==k[2])
 return ts[ix],ts[ix+1:]
if __name__=='__main__':
 for k in roots:
  g,i,h=k
  try:
   t,pre=before(k);inc=[x for x in pre if income(x) and x['v']>=85000000]
   print(g,i,len(pre),len(inc),round(t['pre']/1e9,4),[(x['src'][:9],round(x['v']/1e9,4),t['at']-x['at'],round(x['pre']/1e9,4),x['ins']) for x in inc[:2]],flush=True)
  except Exception as e:print(g,i,'ERR',str(e)[:90],flush=True)
