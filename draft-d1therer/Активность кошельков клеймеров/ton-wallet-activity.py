#!/usr/bin/env python3
import argparse, base64,collections,concurrent.futures as cf,csv,datetime as dt,json,os,random,threading,time
from pathlib import Path
import requests
API='https://toncenter.com/api/v3/'; TOK=os.getenv('TONCENTER_API_KEY'); loc=threading.local(); lock=threading.Lock(); last=0; interval=1.1
MSK=dt.timezone(dt.timedelta(hours=3)); START=int(dt.datetime(2026,1,1,tzinfo=MSK).timestamp()); STOP=int(dt.datetime(2026,12,12,21,11,tzinfo=MSK).timestamp())
def req(path,pars):
 global last
 if not hasattr(loc,'s'):
  loc.s=requests.Session();
  if TOK:loc.s.headers['X-API-Key']=TOK
 failed_fast=0
 for i in range(20):
  try:
   with lock:
    time.sleep(max(0,last+interval-time.monotonic())); last=time.monotonic()
   r=loc.s.get(API+path,params=pars,timeout=(6,19));
   if r.ok:return r.json()
   if r.status_code not in (429, 500,502,503,504):raise ValueError((r.status_code,r.text[:200]))
   if r.status_code!=429:failed_fast+=1
  except (requests.Timeout,requests.ConnectionError):failed_fast+=1
  if path=='transactions' and len(pars)>1 and failed_fast>=3:break
  time.sleep(min(4,.3+i*.3))
 raise RuntimeError(f'{path} retries exhausted: {len(pars)} params')
def hx(x):return base64.b64decode(x+'===').hex() if x else ''
def aus(x):return (x or '').lower()
def walletstate(q):
 v=req('walletStates',[('address',a) for a in q]);
 return {aus(x['address']):[hx(x.get('last_transaction_hash')),int(x.get('last_transaction_lt') or 0),x.get('is_wallet'),x.get('wallet_type'),x.get('status'),x.get('seqno')] for x in v['wallets']}
def write(p,x):
 t=p.with_suffix('.tmp');t.write_text(json.dumps(x,separators=(',',':')));t.rename(p)
def do_parallel(addr,path,func,batch,workers):
 path.mkdir(parents=True,exist_ok=True)
 def one(pair):
  i,aa=pair;p=path/f'{i:05}.json'
  if p.exists():return None
  try:
   data=func(aa);write(p,data);return i,len(aa),len(data)
  except Exception as e:return (i,len(aa),0,str(e))
 with cf.ThreadPoolExecutor(workers) as e:
  fs=[e.submit(one,(j,addr[i:i+batch])) for j,i in enumerate(range(0,len(addr),batch))]; tick=time.monotonic()
  for f in cf.as_completed(fs):
   x=f.result()
   if x:print(*x,'elapsed',round(time.monotonic()-tick,1),flush=True)
def cohort(f):
 d={}
 for r in csv.DictReader(open(f,newline='')):
  a=r['sender']; old=d.get(a)
  if old is None or old['day']<r['day']:d[a]=r
 assert len(d)==78291
 return d
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('frame');p.add_argument('out');p.add_argument('--batch',type=int,default=540);p.add_argument('--workers',type=int,default=4);p.add_argument('--interval',type=float,default=1.12);a=p.parse_args();interval=a.interval
 d=cohort(a.frame);aa=sorted(a for a,r in d.items() if not r['day'].startswith('2026'));print('Cohort',len(d),'known 2026 kleymer',len(d)-len(aa),'states to read',len(aa),flush=True);do_parallel(aa,Path(a.out),walletstate,a.batch,a.workers)
