from extra import *
import requests,csv
def collect():
 ss=defaultdict(list)
 for k in roots:
  t,p=prior(k)
  assert p[-1]['prev']=='0'*64
  for x in significant(p):ss[x['src']].append((k,x))
 return ss
def repeated(ss):
 return {a:ls for a,ls in ss.items() if len({k[0] for k,t in ls})>1}
def tonreq(method,url,**opts):
 for delay in (1.3,2,4,8,10):
  time.sleep(delay)
  try:
   r=requests.request(method,'https://tonapi.io/v2/'+url,timeout=25,**opts)
   if r.ok:return r.json()
   print('http',r.status_code,flush=True)
  except requests.RequestException:pass
 raise RuntimeError(url)
def check_names(ss):
 f=cache/'names.json'
 allnames=orjson.loads(f.read_bytes()) if f.exists() else {}
 pending=[a for a in ss if a not in allnames]
 for j in range(0,len(pending),90):
  b=pending[j:j+90];v=tonreq('POST','accounts/_bulk',json={'account_ids':b})
  for m in v['accounts']:allnames[m['address'].upper()]={k:m.get(k) for k in ['name','interfaces','is_wallet','is_scam']}
  f.write_bytes(orjson.dumps(allnames))
 return allnames
def outward(a,cap=20):
 f=cache/('to_'+a[2:]+'.z')
 if f.exists():return orjson.loads(zlib.decompress(f.read_bytes()))
 before=None;out=[];count=0
 for j in range(cap):
  pars=dict(limit=100,sort_order='desc')
  if before:pars.update(before_lt=before)
  data=tonreq('GET','blockchain/accounts/'+a+'/transactions',params=pars)['transactions']
  for t in data:
   count+=1
   if not t['success']:continue
   for m in t['out_msgs']:
    if not m.get('destination') or m['bounced'] or m['value']<85000000:continue
    out.append(dict(dst=m['destination']['address'].upper(),msg=m['hash'],v=m['value'],at=t['utime'],h=t['hash']))
  if len(data)<100:break
  before=data[-1]['lt']
  if j==2 and len(out)>180:break
 doc=dict(count=count,full=len(data)<100,tx=out)
 f.write_bytes(zlib.compress(orjson.dumps(doc)))
 return doc
if __name__=='__main__':
 ss=collect();ab=check_names(ss)
 for a,ls in repeated(ss).items():
  print(a[:11],ab.get(a),len(ls))
  if wallet(ls[0][1]) and not ab.get(a,{}).get('name'):
   dd=outward(a)
   print('sent',dd['count'],dd['full'],len(dd['tx']),len(set(x['dst'] for x in dd['tx'])),len(set(x['msg'] for x in dd['tx'])&set(t['msg'] for k,t in ls)))
