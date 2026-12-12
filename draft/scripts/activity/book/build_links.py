from verified_wide import *
from collections import Counter
import statistics
ag=nx.DiGraph((v['sender'],v['recipient']) for v in events)
sg=nx.DiGraph((v['sender'],v['recipient']) for v in events if v['strong'])
groups=sorted(nx.weakly_connected_components(ag),key=lambda c:(-len(c),min(c)))
links=[];members={};maps=[]
for i,group in enumerate(groups,1):
 eventset=sorted((e for e in events if e['sender'] in group),key=lambda e:e['at'])
 data=[]
 for e in eventset:
  x,y=nodes[e['x']],nodes[e['y']]
  assert x['ts']<e['at']<=e['received']<y['requested']<=y['ts']
  assert e['at']-x['ts']<=3600 and y['ts']-e['at']<=3600
  src=registry[x['id']];dest=registry[y['id']]
  doc=dict(group=i,sender=e['sender'],recipient=e['recipient'],amount=e['value'],at=e['at'],received=e['received'],pre=e['pre'],post=e['post'],delay=e['delay'],next=e['next_tx'],low=e['low'],strong=e['strong'],source_time=x['ts'],destination_time=y['ts'],request_time=y['requested'],source_name=x['name'],destination_name=y['name'],source_tx=x['mint'],destination_tx=y['mint'],tx=e['tx'],rx=e['rx'],msg=e['msg'],source_badge=x['badge'],destination_badge=y['badge'],uninit=credits[e['msg']]['aborted'],same=x['contract']==y['contract'])
  data.append(doc)
  for o in [x,y]:
   rec=registry[o['id']]
   members[o['id']]=dict(id=o['id'],address=o['address'],sbt=int(rec['sbt']),group=i,strong=o['id'] in sg)
 first=min(v['source_time'] for v in data);last=max(v['destination_time'] for v in data)
 names_=sorted(set([d['source_name'] for d in data]+[d['destination_name'] for d in data]))
 summary=dict(id=i,n=len(group),edges=len(data),start=first,end=last,strict=sum(d['strong'] for d in data),name=' / '.join(names_),addrs=sorted(group),maxrun=len(longest(g.subgraph([j for j in g if nodes[j]['id'] in group]))))
 maps.append(summary)
 links+=data
assert len(links)==445 and len(members)==602 and len(sg)==466 and sum(e['strong'] for e in links)==323
assert len(set(e['msg'] for e in links))==len(links)
assert [m['n'] for m in maps[:3]]==[26,24,22]
assert all(e['strong'] for e in links if e['group']==3)
assert all(m['sbt']==1 for m in members.values() if m['group'] in (1,3))
assert len([e for e in links if e['group']==1 and e['pre']==0])==25
assert all(v['sender']==u['recipient'] for i in (1,3) for l in [[e for e in links if e['group']==i]] for u,v in zip(l,l[1:]))
print('groups',len(groups),'strict',nx.number_weakly_connected_components(sg),'3+',sum(len(c)>=3 for c in nx.weakly_connected_components(sg)),sum(len(c) for c in nx.weakly_connected_components(sg) if len(c)>=3))
print([(m['id'],m['n'],m['edges'],m['maxrun'],m['strict'],m['name']) for m in maps[:10]])
print('groups strong',sum(m['strict']>0 for m in maps),'only 1',sum(v['sbt']==1 and v['strong'] for v in members.values()),'50+',sum(v['sbt']>=50 and v['strong'] for v in members.values()))
print('pre',max(e['pre'] for e in links if e['group']==3))
print('tonapi',Counter((r['kind'],r['success']) for r in (orjson.loads(f.read_bytes()) for f in (root/'trace_checks').glob('*.json'))))
(root/'links.json').write_bytes(orjson.dumps(dict(links=links,members=list(members.values()),groups=maps)))
