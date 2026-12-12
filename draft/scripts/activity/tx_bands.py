import sqlite3,zlib,orjson,time,sys,threading,os
from collections import Counter
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
import transport_tc as tc
root=tc.ROOT
def dest():
 db=sqlite3.connect(root/'activity_counts.db',timeout=45)
 db.execute('pragma journal_mode=wal')
 db.execute("create table if not exists tally (a text primary key,mode text,n int,others int,mints int,first_s int,last_s int,observed int)")
 db.execute("create table if not exists failure (a text primary key,reason text)")
 return db
def summarize(a,ms,mode):
 real=[m for m in ms if m[2] and m[2]!=a and not m[6] and m[7]]
 tx={m[7] for m in real}
 other={m[7] for m in real if m[4]!='0x013a3ca6'}
 times=[m[1] for m in real]
 return (a,mode,len(tx),len(other),len(tx-other),min(times,default=0),max(times,default=0),len(ms))
def initialize(db):
 source=sqlite3.connect('file:observations.db?mode=ro',uri=True)
 for a,cv,b in source.execute('select wallet,coverage,payload from evidence'):
  data=orjson.loads(zlib.decompress(b));raw=summarize(a,data,'full' if cv=='full' else 'partial')
  if cv!='full' and raw[2]>1000:raw=(a,'over',*raw[2:])
  db.execute('insert or ignore into tally values(?,?,?,?,?,?,?,?)',raw)
 db.commit();print(db.execute("select mode,count(*),sum(n) from tally group by mode").fetchall(),flush=True)
def fetch(a):
 ms=[];seen=set()
 try:
  for page in range(70):
   r=tc.get('messages',source=a,sort='asc',end_utime=tc.END,limit=1000,offset=page*1000)['messages']
   for m in r:
    assert m['source']==a and int(m['created_at'])<=tc.END and m['hash'] not in seen
    seen.add(m['hash'])
    ms.append([None,int(m['created_at']),m['destination'],None,m['opcode'],None,m['bounced'],m.get('out_msg_tx_hash')])
   row=summarize(a,ms,'complete' if len(r)<1000 else 'over')
   if len(r)<1000 or row[2]>1000:return row
  raise RuntimeError('deep')
 except Exception as e:return (a,type(e).__name__+': '+str(e)[:70])
def main():
 db=dest()
 if '--init' in sys.argv:initialize(db);return
 todo=[a for a, in db.execute("select a from tally where mode='partial' order by observed desc,a")]
 print('pending',len(todo),flush=True)
 if not todo:return
 if 'TC_FILE' in os.environ:tc.init()
 else:tc.MAX=tc.rate=1.
 start=time.monotonic()
 with ThreadPoolExecutor(max_workers=24 if tc.K else 2) as pool:
  for off in range(0,len(todo),250):
   tasks=[pool.submit(fetch,a) for a in todo[off:off+250]]
   for i,f in enumerate(as_completed(tasks),off+1):
    val=f.result()
    if len(val)==2:
     db.execute('insert or replace into failure values(?,?)',val)
     if db.execute('select count(*) from failure').fetchone()[0]<=5:print('error',val[0][:8],val[1],flush=True)
    else:
     db.execute('insert or replace into tally values(?,?,?,?,?,?,?,?)',val);db.execute('delete from failure where a=?',(val[0],))
    if i%25==0:db.commit()
    if i%100==0 or i==len(todo):
     status=dict(done=i,wanted=len(todo),sec=round(time.monotonic()-start),calls=tc.counter,retries=tc.retries,rate=round(tc.rate,2),mb=round(tc.size/1e6),errors=db.execute('select count(*) from failure').fetchone()[0])
     (root/'tx_progress.json').write_bytes(orjson.dumps(status))
     if i%1000==0 or i in (100,len(todo)):print(status,flush=True)
   db.commit()
   if db.execute('select count(*) from failure').fetchone()[0]>50:break
if __name__=='__main__':main()
