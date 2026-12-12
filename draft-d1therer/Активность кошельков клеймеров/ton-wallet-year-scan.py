#!/usr/bin/env python3
"""Find one user-authorized outgoing transaction in the year, or exhaust the exact preceding account chain."""
import argparse,base64,collections,concurrent.futures as cf,csv,datetime as dt,importlib.util,json,random,time
from pathlib import Path
spec=importlib.util.spec_from_file_location('wallet',Path(__file__).with_name('ton-wallet-activity.py')); wall=importlib.util.module_from_spec(spec);spec.loader.exec_module(wall)
START,STOP=wall.START,wall.STOP

def compact(t):
 h=t['hash']; m=t.get('in_msg') or {}; a=wall.aus(t['account']);desc=t.get('description') or {}; out=t.get('out_msgs') or []
 outgoing=[x for x in out if x.get('destination') and wall.aus(x.get('source'))==a and not x.get('bounced')]; tr=desc.get('compute_ph') or {}
 external=bool(m.get('hash') and not m.get('source') and m.get('destination'));signed_5=bool(m.get('source') and m.get('opcode')=='0x73696e74');
 auth='external_in' if external else 'wallet_v5_internal_signed' if signed_5 else 'other'
 ok=not desc.get('aborted') and bool(tr.get('success',True)) and bool(outgoing)
 return [a,wall.hx(h),int(t['lt']),int(t['now']),wall.hx(t.get('prev_trans_hash')),int(t.get('prev_trans_lt') or 0),auth,ok,len(outgoing)]

def traces(hashes):
 hs=[base64.urlsafe_b64encode(bytes.fromhex(h)).decode().rstrip('=') for h in hashes]
 d=wall.req('transactions',[('hash',h) for h in hs]+[('limit',len(hs))]);
 known={}
 for t in d['transactions']:
  if t.get('emulated'):continue
  rr=compact(t);known[rr[1]]=rr
 hset=set(hashes)
 if not set(known)<=hset:raise ValueError(f'Unrequested hashes: {len(set(known)-hset)}')

 return known

def single(account, expected=None):
 if expected:
  d=wall.req('transactions',[('hash',expected),('limit',1)]).get('transactions') or []
 else:d=wall.req('transactions',[('account',account),('end_utime',STOP),('limit',1)]).get('transactions') or []
 return compact(d[0]) if d else None

def apply(data,requested,stats,cut):
 a,h,lt,steps=requested
 while h in data:
  r=data[h]
  if r[:3]!=[a,h,lt]:raise ValueError(('Account, hash or LT mismatch',requested,r))
  stats['checked']+=1;steps+=1
  if r[3]<START:return 'no',[a,'history_before_year',*r[1:4],steps]
  if r[3]<=STOP and r[7] and r[6] !='other':return 'yes',[a,r[6],*r[1:4],steps]
  if r[3]<=STOP and r[7]:stats['other_successful_out']=stats.get('other_successful_out',0)+1
  ph,pl=r[4:6];
  if not pl:return 'no',[a,'history_exhausted',*r[1:4],steps]
  if not ph or pl>=lt:raise ValueError(('Previous pointer bad',r))
  if cut and pl<cut:return 'no',[a,'previous_lt_before_year',ph,pl,0,steps]
  h,lt=ph,pl
 return 'todo',[a,h,lt,steps]

def main(inp,heads,out,chunk,workers,interval,cut,batch,stop_after,fast_tail=0):
 wall.interval=interval; path=Path(out);path.mkdir(parents=True,exist_ok=True)
 d=wall.cohort(inp); head={}; results={}; head_path=Path(heads); expected=sorted(a for a,r in d.items() if not r['day'].startswith('2026')); ranges=[expected[i:i+batch] for i in range(0,len(expected),batch)]
 headfiles=set()
 def read_heads():
  fresh={}
  for f in sorted(head_path.glob('*.json')):
   if f in headfiles:continue
   g=json.loads(f.read_text()); good=set(ranges[int(f.stem)]); assert set(g)<=good
   for a in good: fresh[a]=g.get(a)
   headfiles.add(f)
  head.update(fresh);return fresh
 read_heads()
 allfiles=sorted(path.glob('round*.json'))
 for f in allfiles:
  data=json.loads(f.read_bytes())
  for r in data['result']:results[r[0]]=r
  for r in data['waypoints']:results[r[0]]=r
 def work(rows,fast=False):
  prev=list(rows); direct=[r for r in rows if not r[1]]; st=collections.Counter(); data={}; empty=[]; failed=[]; active=[];inactive=[];todo=[]
  for a,h,lt,k in direct:
   try:
    x=single(a)
    if x:data[x[1]]=x;prev[prev.index([a,h,lt,k])]=[a,x[1],x[2],k]
    else:empty.append([a,'no_history_at_cutoff','',0,0,k])
   except (ValueError,RuntimeError) as e:failed.append(([a,h,lt,k],str(e)))
  if fast and all(r[1] for r in prev):
   # An account page can satisfy many previous pointers in a single request. A page is
   # never trusted to prove absence: apply() still follows the exact hash/LT sequence.
   try:
    page=wall.req('transactions',[('account',r[0]) for r in prev]+[('end_lt',max(r[2] for r in prev)),('limit',1000 if len(prev)<=2 else 600)])['transactions']
    for t in page:
     if not t.get('emulated'):
      x=compact(t);data[x[1]]=x
   except (RuntimeError, ValueError):pass
  hs=[x[1] for x in prev if x[1] and x[1] not in data]
  def batchfetch(hs):
   if not hs:return
   try:data.update(traces(hs))
   except (RuntimeError, ValueError, MemoryError) as e:
    if len(hs)<10:return
    i=len(hs)//2;batchfetch(hs[:i]);batchfetch(hs[i:]);
  batchfetch(hs)
  for r in prev:
   a,h,lt,k=r
   if not h:continue
   if h not in data:
    try:
     x=single(a,h)
     if x:data[x[1]]=x
     else:failed.append((r,'Missing hash from both endpoints'));todo.append(r); continue
    except (ValueError,RuntimeError) as e:failed.append((r,str(e)));todo.append(r);continue
   # Official TonCenter reports prev_trans_hash and prev_trans_lt of each returned transaction.
   status,x=apply(data,r,st,cut)
   {'yes':active,'no':inactive,'todo':todo}[status].append(x)
  for a,h,lt,k in [z[0] for z in failed if not z[0][1]]:todo.append([a,h,lt,k])
  return {'input_count':len(rows),'result':active+inactive+empty,'waypoints':todo,'failures':failed,'stats':dict(st)}
 next_id=max((int(f.stem[5:]) for f in allfiles),default=-1)+1; tick=time.monotonic();
 final={a:r for a,r in results.items() if len(r)==6}; waiting={a:r for a,r in results.items() if len(r)==4};
 def add_heads(todo, extra):
  nonlocal next_id
  earlier=[]
  for a,state in extra.items():
   if a in final or a in todo:continue
   h,lt,*_ =state or ['',0];
   if cut and lt and lt<cut:
    r=[a,'wallet_head_before_year',h,lt,0,0];final[a]=r;earlier.append(r)
   else:todo[a]=[a,h,lt,0]
  if earlier:
   wall.write(path/f'round{next_id:07}.json',{'result':earlier,'waypoints':[],'stats':{},'failures':[]});next_id+=1
  return len(earlier)
 earlier=add_heads(waiting, head)
 print('known',len(results),'before year',earlier,'needs history',len(waiting),'head groups',len(head),'untested head groups',len(expected)-len(head),flush=True)
 for i in range(stop_after or 1000):
  fresh=read_heads(); added=add_heads(waiting,fresh)
  if fresh:print('New head records',len(fresh),'prior-year',added,'total groups',len(head),flush=True)
  vals=sorted(waiting.values(),key=lambda x:(x[3],x[0]));
  if not vals:
   if len(head)==len(expected):break
   time.sleep(8);continue
  fast=bool(fast_tail and len(vals)<=fast_tail and min(r[3] for r in vals)>=8)
  if fast:vals.sort(key=lambda r:r[2])
  size=min(chunk, 2 if len(vals)<=18 else 8) if fast else chunk
  worksets=[vals[j:j+size] for j in range(0,len(vals),size)]; new={}; print('WAVE',i,len(vals),len(worksets),'account pages' if fast else 'hash lookups',flush=True)
  now=0
  with cf.ThreadPoolExecutor(workers) as e:
   fs={e.submit(work,x,fast):x for x in worksets}
   for f in cf.as_completed(fs):
    g=f.result();
    for r in g['result']:final[r[0]]=r
    new.update({r[0]:r for r in g['waypoints']});wall.write(path/f'round{next_id:07}.json',g);next_id+=1;now+=g['input_count'];
    c=collections.Counter(r[1] for r in final.values()); print('block',i,now,len(vals),len(g['result']),len(g['waypoints']),len(g['failures']),g['stats'].get('checked'),c['external_in']+c['wallet_v5_internal_signed'],len(final),round(time.monotonic()-tick,1),flush=True)
  if list(new.values())==list(waiting.values()):raise RuntimeError('No further progress')
  waiting=new
 print('Finished',len(final),'pending',len(waiting),'coverage',len(head),flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('input');p.add_argument('heads');p.add_argument('out');p.add_argument('--chunk',type=int,default=540);p.add_argument('--head-batch',type=int,default=540);p.add_argument('--interval',type=float,default=1.28);p.add_argument('--cut',type=int,default=0);p.add_argument('--workers',type=int,default=4);p.add_argument('--waves',type=int,default=0);p.add_argument('--fast-tail',type=int,default=0); a=p.parse_args();main(a.input,a.heads,a.out,a.chunk,a.workers,a.interval,a.cut,a.head_batch,a.waves,a.fast_tail)
