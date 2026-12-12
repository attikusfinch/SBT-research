from all_prior import *
raw={i:read_pre(i) for i in cut}
ss=defaultdict(lambda:defaultdict(list))
byaddr={m['address']:i for i,m in members.items()}
for i,p in raw.items():
 for t in significant(p):ss[t['src']][i].append(t)
ab=check_names([a for a,z in ss.items() if len(z)>=2])
def ordinary(a):
 entry=ab.get(a,{})
 return not (labels.get(a) or entry.get('name')) and any(x.startswith('wallet_v') for x in entry.get('interfaces') or [])
def label(a):return labels.get(a) or ab.get(a,{}).get('name') or ''
def gs(a):
 r=defaultdict(set)
 for i in ss[a]:r[members[i]['group']].add(i)
 return r
def bygroup(i):return members[i]['group']
def sbt(ids):return sum(members[i]['sbt'] for i in set(ids))
if __name__=='__main__':
 print(len(ss),len(ab),sum(len(t) for t in raw.values()))
 for a in ss:
  if len(ss[a])<2:continue
  if not ordinary(a):continue
  if len(gs(a))>1 or len(ss[a])>=5:print(a[:11],byaddr.get(a),{g:len(z) for g,z in gs(a).items()},Counter(t['op'] for ls in ss[a].values() for t in ls).most_common(2))
 print('group',[(g['id'],g['n'],sbt(g['addrs']),g['checked'],g['maxrun']) for g in groups.values() if g['maxrun']>=3])
