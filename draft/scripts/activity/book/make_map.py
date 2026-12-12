import json,base64,networkx as nx
from pathlib import Path
root=Path(__file__).resolve().parent
data=json.loads((root/'links.json').read_bytes())
import sqlite3
from routes import enrich
enrich(data)
with sqlite3.connect((root.parent/'activity_counts.db').as_uri()+'?mode=ro',uri=True) as db:
 for v in data['members']:
  mode,n=db.execute('select mode,n from tally where a=?',(v['address'],)).fetchone()
  assert mode!='partial' and n>0
  v['nt']=n
  v['minimum']=mode=='over'
from map_layout import layout
layout(data)
doc=(root/'map_template.html').read_text('utf-8-sig')
doc=doc.replace('@@LOGO@@',base64.b64encode((root/'ton-logo.png').read_bytes()).decode())
doc=doc.replace('@@DATA@@',json.dumps(data,separators=(',',':'),ensure_ascii=True).replace('<',r'\u003c'))
out=root.parent/'results'/'TON-SBT-Network.html'
out.write_text(doc,encoding='utf-8')
print(out,out.stat().st_size)
