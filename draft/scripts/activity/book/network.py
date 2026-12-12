from pathlib import Path
import orjson,zlib,collections,networkx as nx,bisect,csv
from collections import Counter,defaultdict
from datetime import datetime,timezone
from itertools import groupby
root=Path(__file__).resolve().parent
def load(n):return orjson.loads(zlib.decompress((root/n).read_bytes()))
def stamp(t):return datetime.fromtimestamp(t,timezone.utc).strftime('%Y-%m-%d %H:%M:%S')
moves=sorted(load('moves.z'),key=lambda r:(r[2],r[5]))
badges=load('badges.z')
matches={r[0]:r for r in load('mint_matches.json.z')}
d=defaultdict(list)
for k,(w,t,c,a) in enumerate(badges):d[w].append((t,k))
def edges(sec=86400,minimum=85000000,same=True,strict=False):
 for m,(a,b,t,v,*_) in enumerate(moves):
  if v<minimum:continue
  i=bisect.bisect_left(d[a],(t,))-1;j=bisect.bisect_right(d[b],(t,10**9))
  if i<0 or j==len(d[b]):continue
  left,x=d[a][i];right,y=d[b][j]
  if t-left>sec or right-t>sec:continue
  if same and badges[x][2]!=badges[y][2]:continue
  if strict:
   h=matches.get(badges[x][3]);k=matches.get(badges[y][3])
   if not h or not k or not t<k[3] or h[5]!=85000000 or k[5]!=85000000:continue
  yield x,y,m
def net(es):
 g=nx.DiGraph()
 for x,y,m in es:
  if not g.has_edge(x,y):g.add_edge(x,y,index=m)
 return g
def longest(g):
 paths={};best=[]
 for x in nx.topological_sort(g):
  path=[x]
  for last in g.predecessors(x):
   p=paths[last]
   ids=[badges[i][0] for i in p]
   q=p[ids.index(badges[x][0])+1:] if badges[x][0] in ids else p
   if len(q)+1>len(path):path=q+[x]
  paths[x]=path
  if len(path)>len(best):best=path
 return best
if __name__=='__main__':
 print('moves',len(moves),len([r for r in moves if r[3]>=85000000]))
 for opt in [(86400,85000000,False),(86400,85000000,True),(3600,85000000,True),(86400,85000000,True,True),(3600,85000000,True,True),(600,85000000,True,True)]:
  es=list(edges(*opt));g=net(es);path=longest(g)
  print(opt,'messages',len(es),'pairs',len({(badges[x][0],badges[y][0]) for x,y,_ in es}),'ads',len({badges[x][0] for x in g}),'both',sum(bool(g.in_degree(i) and g.out_degree(i)) for i in g),'longest',len(path),'fan',max([v for k,v in g.out_degree()]+[0]),'sizes',Counter(map(len,nx.weakly_connected_components(g))).most_common(8))
  print([(badges[x][0],stamp(badges[x][1]),moves[g[x][y]['index']][3]/1e9) for x,y in zip(path[:8],path[1:9])])
