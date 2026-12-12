"""Cache public outgoing message evidence for the 50+ cohort, dropping payloads."""
import csv, gzip, json, time, requests, sys, threading
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parent
END=1797033599
cache=ROOT/'cache'
cache.mkdir(exist_ok=True)
def table(path):
    with (ROOT.parent/path).open(encoding='utf8') as f:return list(csv.DictReader(f))
rows=table('active.csv')
addresses=[r['wallet'] for r in rows]
local=threading.local()
lock=threading.Lock()
last=0.
def get(endpoint,params):
    global last
    if not hasattr(local,'client'):local.client=requests.Session()
    for attempt in range(6):
        with lock:
            time.sleep(max(0,last+1.03-time.monotonic()))
            last=time.monotonic()
        try:
            res=local.client.get('https://toncenter.com/api/v3/'+endpoint,params=params,timeout=(10,40))
            if res.status_code==429:
                time.sleep(max(int(res.headers.get('Retry-After',2)),2**attempt));continue
            res.raise_for_status()
            return res.json()
        except (ValueError,requests.RequestException) as e:
            if attempt==5:raise
            time.sleep(1.5**attempt)
    raise RuntimeError('rate limited')
def page(a,order='asc',limit=1000,start_lt=0):
    target=cache/(a[2:]+'_'+order+'_'+str(start_lt)+'_'+str(limit)+'.json.gz')
    if target.exists():
        with gzip.open(target,'rt') as f:return json.load(f)
    params={'source':a,'sort':order,'end_utime':END,'limit':limit}
    if start_lt:params['start_lt']=start_lt
    msgs=get('messages',params)['messages']
    result=[]
    for m in msgs:
        assert m['source']==a and int(m['created_at'])<=END
        result.append([int(m['created_lt']),int(m['created_at']),m['destination'],m['value'],m.get('opcode'),m.get('decoded_opcode'),m['bounced'],m.get('out_msg_tx_hash'),m['hash']])
    assert result==sorted(result,key=lambda v:v[1],reverse=order=='desc')
    result.sort(key=lambda v:v[0],reverse=order=='desc')
    tmp=target.with_suffix('.tmp')
    with gzip.open(tmp,'wt') as f:json.dump(result,f,separators=(',',':'))
    tmp.replace(target)
    return result
def work(a):
    try:
        p=page(a)
        if len(p)==1000:
            p2=page(a,'desc')
            if p[-1][1]<=p2[-1][1]:
                return 'two_ends'
        return 'full'
    except Exception as exc:print(a[:9],str(exc)[:90],flush=True);return 'failed'
if __name__=='__main__':
    start=time.time()
    if not (ROOT/'states.json').exists():
        states=[]
        for i in range(0,len(addresses),80):
            states+=get('walletStates',dict(address=addresses[i:i+80]))['wallets']
        (ROOT/'states.json').write_text(json.dumps(states))
    with ThreadPoolExecutor(max_workers=5) as pool:
        c=Counter()
        for n,k in enumerate(pool.map(work,addresses),1):
            c[k]+=1
            if n%30==0 or n==len(addresses):print(n,dict(c),round(time.time()-start),flush=True)
