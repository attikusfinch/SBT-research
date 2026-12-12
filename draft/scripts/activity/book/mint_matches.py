import duckdb,sqlite3,orjson,zlib,collections,base64
from pathlib import Path
from collections import defaultdict,Counter
db=sqlite3.connect('file:observations.db?mode=ro',uri=True)
items=defaultdict(lambda:defaultdict(list))
for w,c,t,a in duckdb.sql("select wallet,collection_address,first_seen,address from '../items.parquet' where scope='society' and wallet is not null").fetchall():items[w][c].append((t,a))
assert sum(len(s) for r in items.values() for s in r.values())==226432
found=[];seen=set()
for w,b in db.execute('select wallet,payload from evidence'):
 candidates=defaultdict(list)
 for m in orjson.loads(zlib.decompress(b)):
  if m[4]=='0x013a3ca6' and m[2] in items[w] and m[7] and not m[6]:
   ts=[(t,a) for t,a in items[w][m[2]] if 0<=t-m[1]<=60]
   for t,a in ts:candidates[a].append((len(ts),m,t))
 for a,ls in candidates.items():
  if len(ls)!=1 or ls[0][0]!=1:continue
  _,m,t=ls[0]
  assert m[8] not in seen;seen.add(m[8])
  found.append((a,w,m[2],m[1],t,int(m[3]),base64.b64decode(m[7]).hex(),base64.b64decode(m[8]).hex()))
print(len(found),len({x[1] for x in found}),Counter(x[5] for x in found).most_common(20))
print('same second',Counter(x[5] for x in found if x[3]==x[4]).most_common(10))
print('max count badges',max(len(v) for r in items.values() for v in r.values()))
Path('book/mint_matches.json.z').write_bytes(zlib.compress(orjson.dumps(found),1))
