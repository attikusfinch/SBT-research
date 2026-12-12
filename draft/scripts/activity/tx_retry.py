from tx_bands import *
tc.MAX=tc.rate=.85
def retry(a,sort='asc',limit=220):
 ms=[];seen=set()
 for ix in range(200):
  r=tc.get('messages',source=a,sort=sort,end_utime=tc.END,limit=limit,offset=ix*limit)['messages']
  for m in r:
   assert m['source']==a and int(m['created_at'])<=tc.END and m['hash'] not in seen
   seen.add(m['hash']);ms.append([None,int(m['created_at']),m['destination'],None,m['opcode'],None,m['bounced'],m.get('out_msg_tx_hash')])
  row=summarize(a,ms,'complete' if len(r)<limit else 'over')
  if len(r)<limit or row[2]>1000:return row
 raise RuntimeError('overflow')
db=dest()
for a, in db.execute('select a from failure').fetchall():
 for side,n in [('desc',220),('asc',100)]:
  try:
   val=retry(a,side,n)
   db.execute('insert or replace into tally values(?,?,?,?,?,?,?,?)',val);db.execute('delete from failure where a=?',(a,));db.commit()
   print(a[:8],val[1:4],flush=True);break
  except Exception as e:print(a[:8],str(e)[:60],flush=True)
