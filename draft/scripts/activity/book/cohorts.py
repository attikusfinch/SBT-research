from fund_data import *
import itertools,sqlite3
from decimal import Decimal
from collections import Counter
from review_data import rows
from financial_data import pilot,paid
db=sqlite3.connect('file:'+(base.parent/'activity_counts.db').as_posix()+'?mode=ro',uri=True)
counts={a:(n,m,other,mint) for a,n,m,other,mint in db.execute("select a,n,mode,others,mints from tally")}
index={r['wallet']:r['id'] for r in rows}
assert len(index)==78277
db.close()
links=d['links']
pool={g for g,q in groups.items() if q['maxrun']>=3}
assert len(pool)==39 and set(cut)=={i for g in pool for i in groups[g]['addrs']}
# One unlabelled v3/v4/v5 wallet must credit at least two distinct recipients in EACH group before their respective badge requests.
bridges={}
components=[{g} for g in sorted(pool)]
for a in ss:
 if not ordinary(a):continue
 vs={g for g,ids in gs(a).items() if len(ids)>=2}
 if len(vs)<2:continue
 bridges[a]=sorted(vs)
 hit=[s for s in components if s&vs]
 components=[s for s in components if not s&vs]+[set.union(*hit)]
def net(components):
 ids=sorted({i for g in components for i in groups[g]['addrs']})
 badges={e[f] for e in links if e['group'] in components for f in ['source_badge','destination_badge']}
 size=max(groups[g]['maxrun'] for g in components)
 return dict(gs=sorted(components),ids=ids,n=len(ids),sbt=sbt(ids),mint=len(badges),size=size,tier=0 if size>=10 else 1 if size>=5 else 2,active=sum(counts[members[i]['address']][0]>1000 for i in ids),collection=sorted({e[f] for e in links if e['group'] in components for f in ['source_name','destination_name']}),bridges=[a for a,l in bridges.items() if set(l)&components])
nets=sorted(map(net,components),key=lambda x:(x['tier'],-x['n'],-x['size'],x['gs'][0]))
for j,c in enumerate(nets,1):c['id']='F%02d'%j
byid={i:c for c in nets for i in c['ids']}
bygrp={g:c for c in nets for g in c['gs']}
main={i for i,c in byid.items() if c['size']>=5}
allflag=set(byid)
assert len(nets)==34 and len(allflag)==260 and len(main)==173 and sbt(main)==181
assert sum(c['n'] for c in nets)==260 and sum(c['sbt'] for c in nets)==737
assert all(rows[i-1]['wallet']==members[i]['address'] and members[i]['sbt']==rows[i-1]['n'] for i in byid)
def totals(cs):
 return [len(cs)]+[sum(c[f] for c in cs) for f in ['n','sbt','mint','active']]
tiers=[totals([c for c in nets if c['tier']==k]) for k in range(3)]
over=[totals(nets),totals([c for c in nets if c['size']>=5])]
def units_for(skip):
 ok=[r for r in rows if r['id'] not in skip];big=[r for r in ok if r['n']>=50]
 return [len(ok),sum(r['n'] for r in ok),len(big),sum(r['n'] for r in big)]
units3=[units_for(skip) for skip in (set(),main,allflag)]
rates3=[Decimal('.085'),10,Decimal('.085'),10,100]
payouts=[[u[j]*rate for rate,j in zip(rates3,[1,0,3,2,2])] for u in units3]
def typ(t):
 a=t['src'];x=t['ins']
 if labels.get(a):return labels[a]
 if 'dedust_vault' in x:return 'DeDust'
 if any('jetton' in f for f in x):return 'Jetton'
 if any('nft' in f for f in x):return 'NFT'
 if label(a):return label(a)
 return '/'.join(x) or '—'
def txn(t):return {k:t[k] for k in ['h','src','v','at','pre','post','msg']}|{'type':typ(t),'id':index.get(t['src'])}
origin=[]
for k in roots:
 g,i,h=k;t,p=prior(k);vs=significant(p)
 first=vs[-1];last=vs[0];gap=t['at']-last['at']
 assert all(t1['lt']>t2['lt'] for t1,t2 in zip(p,p[1:]))
 doc=dict(group=g,net=bygrp[g]['id'],id=i,request=t['at'],tx=h,initial=txn(first),latest=txn(last),gap=gap,instant=t['prev']==last['h'] and last['pre']<85000000<=last['post'] and gap<=3600,extra=list(map(txn,significant(middle(k)))),up=None)
 if wallet(last):
  pay,ps=upstream(last);prev=significant(ps)
  if prev:doc['up']=txn(prev[0])
 origin.append(doc)
def bucket(n):return sum(n>u for u in (10,50,100,500,1000)) if n else 6
bins=[[0,0] for i in range(7)]
for r in rows:
 n,mode,oth,mt=counts[r['wallet']]
 assert mode!='partial'
 b=bins[bucket(n)];b[0]+=1;b[1]+=r['n']
assert bins[5]==[5931,79278] and bins[6]==[1,1]
sources=[dict(a=a,id=index.get(a),groups=gl,people=sorted(i for i in ss[a] if bygroup(i) in gl),net=bygrp[gl[0]]['id']) for a,gl in bridges.items()]
if __name__=='__main__':
 print(tiers,over,units3,payouts,bins,len(bridges))
 print([(c['id'],c['gs'],c['n'],c['sbt'],c['mint'],c['active']) for c in nets])
 print(len(origin),len(set(x['latest']['src'] for x in origin)),sum(x['instant'] for x in origin),len(set(x['initial']['src'] for x in origin)))
 print(len(ss),sum(len(ts) for q in ss.values() for ts in q.values()),len(cut))
 print([(a[:9],index.get(a),gs(a).keys()) for a in bridges])
 print(Counter(t['v'] for i in ss[members[28170]['address']] for t in ss[members[28170]['address']][i] if t['pre']==0))
