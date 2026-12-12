import networkx as nx

def layout(data):
    for m in data['groups']:
     es=[e for e in data['links'] if e['group']==m['id']]
     simple=m['n']==len(es)+1 and all(a['recipient']==b['sender'] for a,b in zip(es,es[1:]))
     if simple:
      m['order']=[es[0]['sender']]+[e['recipient'] for e in es]
     else:
      g=nx.Graph((e['sender'],e['recipient']) for e in es)
      pos=nx.kamada_kawai_layout(g)
      m['layout']={k:[round(float(y),6) for y in x] for k,x in pos.items()}
