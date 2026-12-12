from tx_bands import *
db=dest()
tc.rate=tc.MAX=.8
def solve(a):
 ms=[];seen=set()
 def segment(lo,hi):
  if not lo<hi:return
  try:out=tc.get('messages',source=a,sort='asc',start_lt=lo,end_lt=hi,limit=600)['messages']
  except RuntimeError:
   if hi-lo<100000000:raise
   mid=(lo+hi)//2
   segment(lo,mid)
   if summarize(a,ms,'over')[2]<=1000:segment(mid,hi)
   return
  for m in out:
   assert m['source']==a
   if int(m['created_at'])>tc.END or m['hash'] in seen:continue
   seen.add(m['hash'])
   ms.append([int(m['created_lt']),int(m['created_at']),m['destination'],None,m['opcode'],None,m['bounced'],m.get('out_msg_tx_hash')])
  print('segment',lo,hi,len(out),summarize(a,ms,'over')[2],flush=True)
  if len(out)==600 and summarize(a,ms,'over')[2]<=1000:segment(int(out[-1]['created_lt'])+1,hi)
 for start in range(37500000000000,125000000000000,2500000000000):
  segment(start,start+2500000000000)
  row=summarize(a,ms,'over')
  if row[2]>1000:
   db.execute('update tally set mode=?,n=?,others=?,mints=?,first_s=?,last_s=?,observed=? where a=?',(*row[1:],a))
   db.execute('delete from failure where a=?',(a,));db.commit();return
 print('not enough')
for a, in db.execute("select a from failure where a like '0:953CA1%'").fetchall():solve(a)
