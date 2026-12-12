from cohorts import *
import gzip,base64,networkx as nx
from map_layout import layout
layout(d)
for m in d['members']:
 n,mode,_,_=counts[m['address']]
 m.update(nt=n,minimum=mode=='over')
for g in d['groups']:g['net']=bygrp[g['id']]['id'] if g['id'] in bygrp else None
d.update(nets=nets,roots=origin,sources=sources)
for v in sources:
 v['tx']=[[i,x['at'],x['v'],x['h'],x['pre']] for i in v['people'] for x in ss[v['a']][i]]
catalog={c['address']:c['name'] for c in orjson.loads((base.parent.parent/'catalog.json').read_bytes())}
collections={};tokens=defaultdict(list)
for i,ts,a,b in orjson.loads(zlib.decompress((base/'badges.z').read_bytes())):
 c=collections.setdefault(a,len(collections))
 tokens[i].append([ts,c,b])
moves=orjson.loads(zlib.decompress((base/'moves.z').read_bytes()))
assert len(moves)==57901 and len(tokens)==78277
assert all(r['n']==len(tokens[r['id']]) for r in rows)
reg=[None]+[[r['wallet'],counts[r['wallet']][0],int(counts[r['wallet']][1]=='over'),tokens[r['id']]] for r in rows]
full=dict(reg=reg,catalog=[[catalog.get(a) or a,a] for a in collections],moves=[m[:5] for m in sorted(moves,key=lambda m:-m[2])])
def pack(x):return base64.b64encode(gzip.compress(orjson.dumps(x),compresslevel=2,mtime=0)).decode()
def enc(path):return base64.b64encode(path.read_bytes()).decode()
temp=(base/'atlas_template.html').read_text('utf8')
temp=temp.replace('@@LOGO@@',enc(base/'ton-logo.png')).replace('@@DATA@@',json.dumps(d,ensure_ascii=True,separators=(',',':')).replace('<',r'\u003c'))
for n in ['400','600']:temp=temp.replace('@@F'+n+'@@',enc(base/('GoogleSans'+n+'.ttf')))
out=base.parent/'results'/'TON-SBT-Atlas.html'
out.write_text(temp.replace('@@DB@@',pack(full)),encoding='utf8')
print(out.stat().st_size,len(catalog),len(collections),len(tokens),len(moves))
