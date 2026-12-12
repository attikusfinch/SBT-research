from origin import *
labels=orjson.loads((cache/'assets.json').read_bytes())
def wallet(t):return any(s.startswith('wallet_v') for s in t['ins']) and not labels.get(t['src'])
def prior(k):
 t,p=before(k)
 if len(root_hist(k))==128:
  p=p+history(t['a'],p[-1]['at'],'older'+str(k[1]),200,20,lt=p[-1]['lt']-1)
 return t,p
def middle(k):
 t,p=before(k)
 e=roots[k][0]
 seq=history(t['a'],e['at'],'longmid'+str(k[1]),250) if k[0]==59 else history(t['a'],e['at'],'mid'+str(k[1]),30)
 a=next(i for i,x in enumerate(seq) if x['h']==e['tx'])
 b=next(i for i,x in enumerate(seq) if x['h']==t['h'])
 assert seq[b]['h']==t['h'] and a<b
 return seq[a:b]
def significant(p):return [x for x in p if income(x) and x['v']>=85000000]
def upstream(v):
 t=history(v['src'],v['at'],'up'+v['msg'],96)
 ix=next(i for i,x in enumerate(t) if any(o[2]==v['msg'] for o in x['outs']))
 assert any(o[0]==v['a'] and o[1]==v['v'] and o[2]==v['msg'] for o in t[ix]['outs'])
 return t[ix],t[ix+1:]
if __name__=='__main__':
 for stage in range(3):
  for k in roots:
   try:
    t,p=before(k)
    if stage==0:
     if len(root_hist(k))==128:print('extended',k[:2],len(prior(k)[1]))
    if stage==1:
     vs=significant(p)
     if vs and wallet(vs[0]):
      pay,ps=upstream(vs[0]);ins=significant(ps)
      print('up',k[:2],vs[0]['src'][:10],labels.get(ins[0]['src'],ins[0]['src'][:10]) if ins else '-',len(ps))
    if stage==2:
     m=middle(k);print('mid',k[:2],len(m),[(x['src'][:10],x['v']) for x in significant(m)])
   except Exception as exc:print('ERR',stage,k[:2],repr(exc)[:130])
