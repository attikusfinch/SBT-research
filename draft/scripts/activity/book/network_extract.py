from pathlib import Path
import csv,sqlite3,duckdb,orjson,zlib,base64,collections
from collections import Counter,defaultdict
p=Path('book')
con=sqlite3.connect('file:observations.db?mode=ro',uri=True)
rows={r['wallet']:i for i,r in enumerate(csv.DictReader(open('results/all_wallets.csv',encoding='utf-8-sig')),1)}
assert len(rows)==78277
items=defaultdict(list)
for a,w,t,c in duckdb.sql("select address,wallet,first_seen,collection_address from '../items.parquet' where scope='society' and wallet is not null order by first_seen,address").fetchall():
 items[w].append((t,c,a))
events=[];allmoves=[];kind=Counter();out=[];n=0
for a,cv,b in con.execute("select wallet,coverage,payload from evidence"):
 ms=orjson.loads(zlib.decompress(b));w=rows[a]
 for m in ms:
  dt=m[2]
  if not dt or dt==a or dt not in rows or m[6] or not m[7]:continue
  kind[m[4],m[5]]+=1
  if m[4] not in (None,'0x00000000') or int(m[3] or 0)<=0:continue
  allmoves.append([w,rows[dt],m[1],int(m[3]),base64.b64decode(m[7]).hex(),base64.b64decode(m[8]).hex(),cv])
out=[(rows[w],t,c,a) for w in items for t,c,a in items[w]]
print(len(out),len(allmoves),kind.most_common(8),len(set(x[0] for x in allmoves)),len(set(x[1] for x in allmoves)))
p.joinpath('moves.z').write_bytes(zlib.compress(orjson.dumps(allmoves),1))
p.joinpath('badges.z').write_bytes(zlib.compress(orjson.dumps(out),1))
