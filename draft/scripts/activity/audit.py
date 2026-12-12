"""Independently verify mint-only wallets against TonAPI account transactions."""
import orjson,sqlite3,requests,zlib,time,base64
from pathlib import Path
ROOT=Path(__file__).resolve().parent
out=ROOT/'checks'
out.mkdir(exist_ok=True)
client=requests.Session()
def raw(hash):return base64.b64decode(hash).hex()
def check(a,msgs):
    txs=[];before=None
    for _ in range(80):
        q={'limit':100,'sort_order':'desc'}
        if before:q['before_lt']=before
        for retry in range(6):
            time.sleep(1.22+retry*2)
            try:
                r=client.get('https://tonapi.io/v2/blockchain/accounts/'+a+'/transactions',params=q,timeout=(8,20))
                r.raise_for_status()
                ts=r.json()['transactions']
                break
            except (requests.RequestException,ValueError):
                if retry==5:raise RuntimeError('TonAPI unavailable')
        txs.extend(ts)
        if len(ts)<100:break
        prev=before
        before=min(t['lt'] for t in ts)
        if prev and before>=prev:raise RuntimeError('cursor')
    else:raise RuntimeError('long history')
    history={t['hash']:t for t in txs if t['utime']<=1797033599}
    sent={m['hash']:t['hash'] for t in history.values() for m in t['out_msgs'] if not m['bounced'] and m.get('destination')}
    expected={raw(m[8]):raw(m[7]) for m in msgs}
    externals=[t for t in history.values() if (t.get('in_msg') or {}).get('msg_type')=='ext_in_msg']
    return dict(address=a,full_matches=sent==expected,transactions=len(history),sent_messages=len(sent),expected=len(expected),
        external_inputs=len(externals),failed_externals=sum(not t['success'] for t in externals),
        extra_external_txs=len({t['hash'] for t in externals}-set(sent.values())),
        verified_external_mints=all(t in history and history[t]['success'] and (history[t].get('in_msg') or {}).get('msg_type')=='ext_in_msg' for t in expected.values()),
        other_message_hashes=sorted(set(sent)-set(expected)),missing=sorted(set(expected)-set(sent)))
def main():
    conn=sqlite3.connect('file:'+str(ROOT/'observations.db')+'?mode=ro',uri=True,timeout=20)
    last=0;n=0
    while True:
        chunk=conn.execute("select rowid,wallet,payload from evidence where rowid>? and coverage='full' order by rowid limit 500",(last,)).fetchall()
        if not chunk:
            if conn.execute("select count(*) from evidence").fetchone()[0]>=78277 or (ROOT/'end_checks').exists():break
            time.sleep(25);continue
        for last,a,b in chunk:
            msgs=[m for m in orjson.loads(zlib.decompress(b)) if m[2] and not m[6] and m[7]]
            if not msgs or any(m[4]!='0x013a3ca6' for m in msgs):continue
            path=out/(a[2:]+'.json')
            if path.exists():continue
            try:
                row=check(a,msgs)
                tmp=path.with_suffix('.tmp')
                tmp.write_bytes(orjson.dumps(row));tmp.replace(path)
                n+=1
                if n%100==0 or not row['full_matches']:print(n,a[:9],row['full_matches'],flush=True)
            except Exception as e:print(a[:9],type(e).__name__,flush=True)
    print('Verified',n,flush=True)
if __name__=='__main__':main()
