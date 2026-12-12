from network import *
import json,statistics
registry={i:r for i,r in enumerate(csv.DictReader((root.parent/'results/all_wallets.csv').open(encoding='utf-8-sig')),1)}
names={r['address']:r['name'] for r in orjson.loads((root.parent.parent/'catalog.json').read_bytes())}
def read(h):return orjson.loads((root/'tc_traces'/(h+'.json')).read_bytes())
candidates=list(edges(3600,85000000,False,True));graph=net(candidates)
nodes={};drop=Counter()
for x in graph:
 w,t,c,a=badges[x];k=matches[a];d=read(k[6]);s=d[k[6]]
 rx=next((v for v in d.values() if v['msg']==k[7]),None)
 item=next((v for v in d.values() if v['acct']==a),None)
 if not (s['ok'] and rx and rx['ok'] and rx['acct']==c and item and item['ok'] and item['end']=='active' and item['start'] in ('uninit','nonexist')):
  drop['mint']+=1;continue
 assert s['acct']==k[1]==registry[w]['wallet'] and int(rx['value'])==85000000 and s['at']==k[3] and item['at']==t
 nodes[x]=dict(node=x,id=w,address=s['acct'],ts=t,requested=s['at'],contract=c,name=names[c],badge=a,mint=k[6],previous=s['prev'])
credits=orjson.loads((root/'credited.json').read_bytes())
events=[]
for x,y,m in candidates:
 if x not in nodes or y not in nodes:continue
 a,b,t,v,h,hm,cv=moves[m];d=read(h);s=d[h];rh,z=next((h0,val) for h0,val in d.items() if val['msg']==hm)
 assert s['acct']==registry[a]['wallet'] and z['acct']==registry[b]['wallet'] and int(z['value'])==v and s['at']==t
 delay=nodes[y]['requested']-z['at']
 rec=credits[hm]
 assert s['ok'] and rec['receipt']==rh and rec['outs']==0 and not rec['bounced'] and rec['variance']==0 and rec['delta']>0
 assert z['ok'] or (z['end']=='uninit' and z['start'] in ('nonexist','uninit'))
 if delay<=0:drop['time']+=1;continue
 pre=int(z['pre']) if z['pre'] is not None else (0 if z['start']=='nonexist' else None)
 post=int(z['post']) if z['post'] else None
 next_tx=nodes[y]['previous']==rh
 low=pre!=None and pre<85000000 and post!=None and post>=85000000
 events.append(dict(x=x,y=y,m=m,sender=a,recipient=b,at=t,value=v,tx=h,msg=hm,received=z['at'],rx=rh,pre=pre,post=post,delay=delay,next_tx=next_tx,low=low,strong=bool(low and next_tx)))
g=net([(e['x'],e['y'],e['m']) for e in events])
gs=net([(e['x'],e['y'],e['m']) for e in events if e['strong']])
def components(gr):
 return sorted((sorted(c,key=lambda i:(badges[i][1],i)) for c in nx.weakly_connected_components(gr)),key=lambda c:(-len(c),badges[c[0]][1],c[0]))
comps=components(g);strongs=components(gs)
def ids(gr):return {nodes[i]['id'] for i in gr}
for j,c in enumerate(comps,1):
 for k,x in enumerate(c,1):nodes[x].update(cluster=j,rank=k)
for e in events:e['cluster']=nodes[e['x']]['cluster']
events.sort(key=lambda e:(e['cluster'],e['at']))
if __name__=='__main__':
 print(len(candidates),len(nodes),drop)
 for gr,cc in ((g,comps),(gs,strongs)):
  print('obs',len(gr),len(ids(gr)),gr.number_of_edges(),len(cc),Counter(map(len,cc)),len(longest(gr)),Counter(nodes[x]['name'] for x in gr).most_common(4))
 print('events',len(events),Counter((e['low'],e['next_tx']) for e in events),len(set(e['recipient'] for e in events if e['strong'])))
 print('delays',min(e['delay'] for e in events if e['cluster']==1),max(e['delay'] for e in events if e['cluster']==1))
 print('first sizes',[(nodes[c[0]]['name'],len(c),len([e for e in events if e['cluster']==j and e['strong']])) for j,c in enumerate(comps[:11],1)])
 print('chain',[(nodes[x]['id'],registry[nodes[x]['id']]['sbt']) for x in comps[0]])
 print('freq',Counter(registry[a]['group'] for a in ids(gs)),Counter(registry[a]['sbt'] for a in ids(gs)).most_common(8))
