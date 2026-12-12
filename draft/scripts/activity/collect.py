"""Collect boundary witnesses or complete outgoing message histories, resumably."""
import transport_tc as tc
import duckdb, sqlite3, time, os, sys, zlib, csv, orjson, gzip, random, hashlib
from concurrent.futures import ThreadPoolExecutor,as_completed
from collections import Counter
from pathlib import Path
root=tc.ROOT
db=duckdb.connect()
db.execute("set threads=4")
db.read_json(str(root/'state_batches/*.json')).create_view('states')
db.read_parquet(str(root.parent/'items.parquet')).create_view('items')
subjects=db.sql("""select wallet,min(first_seen),max(first_seen),count(*),max(seqno),bool_or(is_wallet)
 from items join states s on s.address=items.wallet where scope='society' group by wallet order by md5(wallet)""").fetchall()
assert len(subjects)==78277==len(set(r[0] for r in subjects))
known={r['address'] for r in orjson.loads((root.parent/'catalog.json').read_bytes())}
known.update(a for a, in db.sql("select address from items").fetchall())
def is_sbt(m):
    return m[2] in known or m[4]=='0x013a3ca6'
def other(a,m):
    return bool(m[2] and m[2]!=a and not m[6] and m[7] and not is_sbt(m))
def database():
    conn=sqlite3.connect(root/'observations.db',timeout=60)
    conn.execute('pragma journal_mode=wal')
    conn.execute('pragma synchronous=normal')
    conn.execute('create table if not exists evidence (wallet text primary key, coverage text, n integer, payload blob)')
    conn.execute('create table if not exists errors(wallet text primary key, reason text)')
    return conn
def page(a,order,limit,from_time=None):
    arg=dict(source=a,sort=order,end_utime=tc.END,limit=limit)
    if from_time is not None:arg['start_utime']=from_time
    messages=tc.get('messages',**arg)['messages']
    data=[]
    for m in messages:
        assert m['source']==a and int(m['created_at'])<=tc.END
        data.append([int(m['created_lt']),int(m['created_at']),m['destination'],m['value'],m.get('opcode'),m.get('decoded_opcode'),m['bounced'],m.get('out_msg_tx_hash'),m['hash']])
    if not all((u[1]<=v[1] if order=='asc' else u[1]>=v[1]) for u,v in zip(data,data[1:])):raise ValueError('time ordering')
    return data
def pack(a,coverage,msgs):
    arr=sorted({m[8]:m for m in msgs}.values(),key=lambda r:(r[1],r[0]))
    return a,coverage,len(arr),zlib.compress(orjson.dumps(arr),1)
def gather(row):
    a,first,last,count,seq,is_wallet=row
    try:
        ac=root/'cache'/(a[2:]+'_asc_0_1000.json.gz')
        dc=root/'cache'/(a[2:]+'_desc_0_1000.json.gz')
        if ac.exists():
            with gzip.open(ac) as f:start=orjson.loads(f.read())
            n=1000
        else:
            n= min(440, max(18,int((seq or 0)*1.25)+15)) if seq and seq<=340 else 38
            start=page(a,'asc',n)
        if len(start)<n:return pack(a,'full',start)
        if any(other(a,m) and m[1]>last for m in start) and start[-1][1]>first and len({m[7] for m in start if other(a,m) and m[4]!='0x013a3ca6'})>=3:
            return pack(a,'boundaries',start)
        if dc.exists():
            with gzip.open(dc) as f:end=orjson.loads(f.read())
            n2=1000
        else:
            n2=max(36,min(150,count+12))
            end=page(a,'desc',n2)
        union=start+end
        if len(end)<n2 or end[-1][1]<start[-1][1]:return pack(a,'full',union)
        before_complete=start[-1][1]>=first or any(other(a,m) and m[1]<first for m in start)
        after_complete=end[-1][1]<=last or any(other(a,m) and m[1]>last for m in end)
        if before_complete and after_complete and len({m[7] for m in union if other(a,m)})>=3:
            return pack(a,'boundaries',union)
        t=start[-1][1]
        for _ in range(150):
            extra=page(a,'asc',1000,t)
            union+=extra
            if len(extra)<1000 or extra[-1][1]>end[-1][1]:return pack(a,'full',union)
            if extra[-1][1]<=t:raise RuntimeError('pagination stalled')
            t=extra[-1][1]
            if (before_complete or t>=first or any(other(a,m) and m[1]<first for m in extra)) and (after_complete or t>=end[-1][1] or any(other(a,m) and m[1]>last for m in extra)) and len({m[7] for m in union if other(a,m)})>=3:
                return pack(a,'boundaries',union)
        raise RuntimeError('safety limit')
    except Exception as e:
        return a,'error',0,type(e).__name__+' '+str(e)[:60]
def main():
    tc.init()
    conn=database()
    done={r[0] for r in conn.execute('select wallet from evidence')}
    pending=[r for r in subjects if r[0] not in done]
    pending.sort(key=lambda r:0 if r[3]>=50 and (root/'cache'/(r[0][2:]+'_asc_0_1000.json.gz')).exists() else (1 if r[5]!=True else 2 if r[3]<50 else 3))
    cnt=Counter()
    ts=time.monotonic()
    print('Start',len(done),'pending',len(pending),flush=True)
    with ThreadPoolExecutor(max_workers=32) as pool:
        for start in range(0,len(pending),600):
            tasks=[pool.submit(gather,r) for r in pending[start:start+600]]
            for fut in as_completed(tasks):
                a,cv,n,val=fut.result()
                cnt[cv]+=1
                if cv=='error':
                    conn.execute('insert or replace into errors values (?,?)',(a,val))
                    if cnt[cv]<8:print('Error',a[:8],val,flush=True)
                else:
                    conn.execute('insert or replace into evidence values (?,?,?,?)',(a,cv,n,val))
                    conn.execute('delete from errors where wallet=?',(a,))
                num=sum(cnt.values())
                if num%50==0:conn.commit()
                if num%500==0 or num==len(pending):
                    line=dict(done=len(done)+num,elapsed=round(time.monotonic()-ts),requests=tc.counter,retries=tc.retries,limit=round(tc.rate,1),mb=round(tc.size/1e6),**cnt)
                    (root/'progress.json').write_bytes(orjson.dumps(line))
                    if num%5000==0 or num in (500,1000,len(pending)):print(line,flush=True)
                    if num%500==0:
                        with (root/'speed.log').open('ab') as f:f.write(orjson.dumps(line)+b'\n')
            conn.commit()
            if cnt['error']>max(30,sum(cnt.values())*.03):break
    conn.close()
if __name__=='__main__':main()
