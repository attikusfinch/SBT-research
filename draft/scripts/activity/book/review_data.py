from pathlib import Path
import csv, json, collections
P=Path(__file__).resolve().parent.parent/'results'
def read(name):
 with (P/(name+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
rows=read('all_wallets')
stats=json.loads((P/'summary.json').read_bytes())
codes=['both','before_only','after_only','between_only','sbt_mints_only','sbt_and_nft_mints','mint_unverified','unverified_address']
bands=['1','2–9','10–49','50–99','100–199','200+']
def band(n):return sum(n>=x for x in [2,10,50,100,200])
def cat(r):return min(5,codes.index(r['group'])-(r['group'] in codes[5:]))
counts=[[0]*6 for _ in bands]
for i,r in enumerate(rows):
 n=int(r['sbt']);r['id']=i+1;r['n']=n;r['b']=band(n);r['c']=cat(r)
 counts[r['b']][r['c']]+=1
 if r['wallet'].startswith('0:0044998721D5A94936'):example=r
assert example['id']==27146 and example['n']==1 and example['c']==0
total=list(map(sum,zip(*counts)))
assert total==[63021,13350,1505,11,383,7]
assert counts[0]==[39254,10667,914,0,345,5]
assert sum(total)==len(set(r['wallet'] for r in rows))==78277
assert sum(r['n'] for r in rows)==226432
for ss in ('1','10','50','100','200','single'):
 d=[r for r in rows if (r['n']==1 if ss=='single' else r['n']>=int(ss))]
 a=stats[ss]
 assert [len(d),sum(r['n'] for r in d),sum(r['before']=='1' for r in d),sum(r['after']=='1' for r in d),sum(r['c']==4 for r in d)]==[a[k] for k in ['total','tokens','before','after','only_collectibles']]
assert [sum(r['c']==4 and r['n']>1 for r in rows),sum(r['other_tx_band'] in ('1','2') for r in rows)]==[38,1488]
def pick(lang):
 return lambda en,ru:ru if lang=='RU' else en
