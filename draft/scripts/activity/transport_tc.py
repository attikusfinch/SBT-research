"""Read-only TON Center transport. One shared limiter per process, no keys in URLs or logs."""
import time,os,threading,requests,orjson
from pathlib import Path
ROOT=Path(__file__).resolve().parent
END=1797033599
local=threading.local()
stat_lock=threading.Lock()
last=0.
wait_until=0.
counter=0
retries=0
size=0
MAX=float(os.environ.get('TC_RPS','19'))
rate=MAX
K=None
def init():
    global K, MAX, rate
    path = os.environ.pop('TC_FILE', None)
    if not path:
        MAX = rate = min(1., MAX)
        return
    K = Path(path).read_text(encoding='utf-8-sig').strip()
    if not K or not K.isascii() or not K.isprintable() or any(c.isspace() for c in K):
        raise ValueError('Invalid TON Center credential file')
def get(path,**params):
    global last, counter,rate,retries,wait_until,size
    if not hasattr(local,'s'):local.s=requests.Session()
    reason='retry'
    for retry in range(9):
        with stat_lock:
            now=time.monotonic()
            if now-wait_until>18 and rate<MAX:rate=min(MAX,rate+.01)
            at=max(last+1./rate,wait_until,now)
            last=at
            counter+=1
        time.sleep(max(0,at-time.monotonic()))
        try:
            r=local.s.get('https://toncenter.com/api/v3/'+path,params=params,headers={'X-API-Key':K},allow_redirects=False,timeout=(8,24))
            reason=str(r.status_code)
            if r.status_code==200:
                size+=len(r.content)
                return orjson.loads(r.content)
            if r.status_code in (401,403,400,414):raise RuntimeError('HTTP '+reason)
            if r.status_code==500 and retry>=2 and b'context deadline exceeded' in r.content:raise RuntimeError('provider timeout')
            if r.status_code==429:
                with stat_lock:
                    if time.monotonic()>wait_until:
                        rate=max(1,rate*.90)
                        wait_until=time.monotonic()+min(45,max(1,float(r.headers.get('Retry-After','1'))))
        except (requests.RequestException,ValueError) as exc:
            reason=type(exc).__name__
        retries+=1
        time.sleep(min(35,1.7**retry))
    raise RuntimeError(reason)
