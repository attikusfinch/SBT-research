"""Offline build for the December 2026 snapshot. Python 3.11+, NumPy.
Arguments: sbt_verified.sqlite, balances ZIP, network HTML.
Only balance aggregates and anonymous tree shapes are exported.
"""
import base64, binascii, csv, hashlib, io, json, re, sqlite3, sys, zipfile
from collections import Counter
from pathlib import Path
import numpy as np

root = Path(__file__).resolve().parent
database, balances, map_file = map(Path, sys.argv[1:])
db = sqlite3.connect(database.resolve().as_uri()+'?mode=ro', uri=True)
db.execute('pragma trusted_schema=off')
db.execute('pragma mmap_size=1073741824')
db.execute('pragma temp_store=memory')
with zipfile.ZipFile(balances) as z:
    raw = z.read('csbt-balances.csv')
assert hashlib.sha256(raw).hexdigest() == '0da6420123c1d30550f893237b807176814c782e4861aa6214e29b699fb428dc'
db.execute('create temp table balances(addr text primary key,status text,balance integer) without rowid')
lines = csv.reader(io.TextIOWrapper(io.BytesIO(raw),encoding='utf8'))
assert next(lines)==['address','status_v3','balance_nanograms']
def normalize(a):
    if a.startswith('EQ'): return a
    b=base64.urlsafe_b64decode(a)
    assert len(b)==36 and b[0] in (17,81) and binascii.crc_hqx(b[:34],0)==int.from_bytes(b[34:],'big')
    b=bytes([17])+b[1:34]
    return base64.urlsafe_b64encode(b+binascii.crc_hqx(b,0).to_bytes(2,'big')).decode()
db.executemany('insert into balances values (?,?,?)', ((normalize(a),s,int(b)) for a,s,b in lines))
del raw,lines
print(db.execute('select status,count(*) from balances group by status').fetchall(), flush=True)
n = 3575525
assert db.execute('select count(*),min(owner_id),max(owner_id) from owners').fetchone()==(n,1,n)
# Missing, zero, (0,0.1), [0.1,1), [1,10), 10+ GRAM.
sql = """select source_collections, status is 'active',case when balance is null then 0
when balance=0 then 1 when balance<100000000 then 2 when balance<1000000000 then 3
when balance<10000000000 then 4 else 5 end
from owners left join balances on address=addr order by owner_id"""
a = np.fromiter(db.execute(sql),dtype='i4,i1,i1',count=n)
counts,active,band = [a[k] for k in a.dtype.names]
assert (sum(map(int,np.bincount(band)[1:])),(band==1).sum(),(band>=3).sum(),active.sum())==(2150521,410927,562428,2038331)
def metrics(values,mask):
    return dict(wallets=int(mask.sum()),pairs=int(values[mask].sum()),active=int(active[mask].sum()),
                balances=np.bincount(band[mask],minlength=6).tolist(),funded=int((band[mask]>=3).sum()))
cols=[]
for cid,address,title,size in db.execute('select collection_id,address,title,source_owners from collections order by collection_id'):
    name = (title or '').strip()
    reason = ''
    if size<=10:
        if re.search(r'\b(?:(?:test)+\d*|demo|testing|тест\w*)\b',name,re.I):
            reason='test'
        elif re.fullmatch(r'(?:activity |my (?:csbt )?ticket )?title(?: \d+)?',name,re.I):
            reason='placeholder'
    cols.append([cid,address,name,size,reason])
assert len(cols)==3811 and sum(c[3] for c in cols)==counts.sum()==18365202
onchain={cid:(holders,tokens) for cid,holders,tokens in db.execute("""
    select collection_id, count(*), sum(society_tokens) from pairs
    where society_tokens > 0 group by collection_id
""")}
assert (len(onchain),sum(v[0] for v in onchain.values()),sum(v[1] for v in onchain.values()))==(1817,226050,226432)
catalog=[[c[0],c[1],c[2],c[3],*onchain.get(c[0],(None,None)),c[4]] for c in cols]
assert len(catalog)==3811 and sum(c[3] for c in catalog)==18365202
db.execute('create temp table small(id integer primary key)')
db.executemany('insert into small values (?)',[(c[0],) for c in cols if c[3]<=10])
links=list(db.execute('select owner_id-1, collection_id from pairs join small on id=collection_id where in_source=1'))
assert len(links)==sum(c[3] for c in cols if c[3]<=10)
views={}
for key,predicate in [('all',lambda c:False),('flag',lambda c:bool(c[4])),
                      ('one',lambda c:c[3]==1),('five',lambda c:c[3]<=5),('ten',lambda c:c[3]<=10)]:
    excluded={c[0] for c in cols if predicate(c)}
    v=counts.copy()
    for i,j in links:
        if j in excluded: v[i]-=1
    assert v.min()>=0 and v.sum()==sum(c[3] for c in cols if not predicate(c))
    out=metrics(v,v>0)
    out.update(collections=len(cols)-len(excluded),groups=[metrics(v,(v>=lo)&(v<hi)) for lo,hi in
        [(1,2),(2,10),(10,50),(50,100),(100,200),(200,30000)]],heavy=metrics(v,v>=50))
    assert sum(r['wallets'] for r in out['groups'])==out['wallets']
    print(key, out['collections'],out['wallets'],out['pairs'],out['heavy'],flush=True)
    views[key]=out
def friendly(address):
    wc,h=address.split(':')
    b=bytes([17,int(wc)%256])+bytes.fromhex(h)
    return base64.urlsafe_b64encode(b+binascii.crc_hqx(b,0).to_bytes(2,'big')).decode()
def overlap(addresses):
    ids=[r[0]-1 for w in addresses for r in db.execute('select owner_id from owners where address=?',(friendly(w),))]
    return dict(present=len(ids),heavy=int((counts[ids]>=50).sum()),funded=int((band[ids]>=3).sum()))
s=map_file.read_text(encoding='utf8')
trees=json.loads(s.split('id="netData">')[1].split('</script>')[0])['trees']
addresses=set()
shapes=[]
for _,_,nodes in trees:
    parents=[]
    for i,node in enumerate(nodes):
        assert node[0] not in addresses and ((i==0 and node[1]==-1) or (i>0 and 0<=node[1]<i))
        addresses.add(node[0])
        parents.append(node[1])
    shapes.append(parents)
assert len(shapes)==1884 and len(addresses)==4821 and '35 823' in s
net=overlap(addresses)
print('net',net,flush=True)
assert (net['present'],net['heavy'])==(4819,1076)
assert Counter(c[4] for c in cols)=={'test':37,'placeholder':16,'':3758}
print('tests',Counter(c[4] for c in cols),flush=True)
(root/'csbt-catalog-data.js').write_text('window.csbtCollections='+json.dumps(catalog,ensure_ascii=False,separators=(',',':'))+';',encoding='utf8')
out=dict(views=views)
(root/'activation-data.js').write_text('window.activationTrees='+json.dumps(shapes,separators=(',',':'))+';\n',encoding='utf8')
(root/'csbt-data.js').write_text('window.csbtData='+json.dumps(out,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf8')
