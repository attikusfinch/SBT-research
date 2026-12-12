def enrich(data):
 for group in data['groups']:
  edges=[e for e in data['links'] if e['group']==group['id']]
  def path(edge,seen,strict):
   options=[path(f,seen+[f['recipient']],strict) for f in edges
            if (not strict or f['strong']) and edge['destination_badge']==f['source_badge']
            and f['recipient'] not in seen and edge['recipient']==f['sender']]
   return [edge['msg']]+max(options,key=len,default=[])
  for strict in (False,True):
   best=max((path(e,[e['sender'],e['recipient']],strict) for e in edges if not strict or e['strong']),key=len,default=[])
   n=len(best)+int(bool(best))
   if not strict:assert n==group['maxrun']
   else:
    group['checked']=n
    group['steps']=[next(i for i,e in enumerate(edges) if e['msg']==m) for m in best]
 assert [(sum(g[k]>=3 for g in data['groups']),sum(g[k]>=10 for g in data['groups'])) for k in ('maxrun','checked')]==[(39,6),(27,3)]
 assert all(e['low']==(e['pre']<85000000<=e['post']) and e['strong']==(e['low'] and e['next']) for e in data['links'])
