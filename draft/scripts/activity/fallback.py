"""Independent TonAPI account history for queries timing out at TON Center."""
from collect import *
import requests,base64
from collections import Counter
session=requests.Session()
def b64(h):return base64.b64encode(bytes.fromhex(h)).decode()
def history(a,side,lt=None):
    params={'limit':100,'sort_order':side}
    if lt is not None:params['before_lt' if side=='desc' else 'after_lt']=lt
    for delay in [1.4,3,5,10]:
        time.sleep(delay)
        r=session.get('https://tonapi.io/v2/blockchain/accounts/'+a+'/transactions',params=params,timeout=40)
        if r.ok:break
    r.raise_for_status()
    txs=r.json()['transactions']
    msgs=[]
    for t in txs:
        assert t['account']['address'].upper()==a
        if t['utime']>tc.END:continue
        for m in t['out_msgs']:
            if not m.get('destination'):continue
            assert m['source']['address'].upper()==a
            msgs.append([m['created_lt'],t['utime'],m['destination']['address'].upper(),str(m['value']),m.get('op_code'),m.get('decoded_op_name'),m.get('bounced'),b64(t['hash']),b64(m['hash'])])
    return msgs,len(txs),txs[-1]['lt'] if txs else None
def fallback(row):
    a,first,last,_,_,_=row
    seen=[]
    for side in ['asc','desc']:
        ptr=None
        for j in range(30):
            data,n,new=history(a,side,ptr)
            seen+=data
            if n<100:return pack(a,'full',seen)
            if any(other(a,m) and (m[1]<first if side=='asc' else m[1]>last) for m in data):break
            if ptr==new:raise RuntimeError('cursor')
            ptr=new
        else:raise RuntimeError('history needs review')
    return pack(a,'boundaries',seen)
if __name__=='__main__':
    conn=database()
    done=set(a for a, in conn.execute('select wallet from evidence'))
    todo=set(a for a, in conn.execute('select wallet from errors'))
    todo.update(a for a,_,_,n,_,_ in subjects if n>=50 and a not in done)
    for row in subjects:
        if row[0] not in todo:continue
        try:
            a,cv,n,b=fallback(row)
            conn.execute('insert or ignore into evidence values (?,?,?,?)',(a,cv,n,b))
            conn.execute('delete from errors where wallet=?',(a,))
            conn.commit()
            print(a[:10],cv,n,flush=True)
            with (root/'used_tonapi.txt').open('a') as log:log.write(a+'\n')
        except Exception as e:print(row[0][:9],repr(e)[:90],flush=True)
