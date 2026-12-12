from financial_data import *
import sqlite3,os,statistics,bisect
base=Path(__file__).resolve().parent
network=json.loads((base/'links.json').read_bytes())
from routes import enrich
enrich(network)
netlinks=network['links'];netmembers={v['id']:v for v in network['members']};netgroups=network['groups']
assert len(netmembers)==602 and len(netlinks)==445 and sum(v['strong'] for v in netlinks)==323
db=sqlite3.connect('file:'+(base.parent/'activity_counts.db').as_posix()+'?mode=ro',uri=True)
txdata={a:(mode,n,other,mint) for a,mode,n,other,mint in db.execute("select a,mode,n,others,mints from tally")}
db.close()
preview=os.getenv('PROOF')=='yes'
remain=sum(v[0]=='partial' for v in txdata.values())
if not preview:assert remain==0,remain
output=(base/'proofs') if preview else P
output.mkdir(exist_ok=True)
assert len(txdata)==len(rows)==78277
txlabels=['1–10','11–50','51–100','101–500','501–1,000','1,001+']
for r in rows:
 mode,nt,other,mt=txdata[r['wallet']]
 assert nt==other+mt
 if mode=='over':assert nt>1000 and nt>r['n']
 r.update(nt=nt,other=other,mt=mt,mode=mode,net=netmembers.get(r['id']),txbin=bisect.bisect_left([10,50,100,500,1000],nt) if nt and mode!='partial' else 6)
def summary(data):
 return [(len(v),sum(r['n'] for r in v),sum(r['net']!=None and r['net']['strong'] for r in v)) for i in range(7) for v in [[r for r in data if r['txbin']==i]]]
summarytx=summary(rows);summaryhi=summary(rows[:442]);byid={r['id']:r for r in rows}
def compare(rs):
 return [sum(r['nt']==r['n'] and r['mode']!='partial' for r in rs),sum(r['nt']>r['n'] and r['mode']!='partial' for r in rs),sum(0<r['nt']<r['n'] and r['mode']!='partial' for r in rs)]
equal,greater,lower=compare(rows)
eqmint=sum(r['nt']==r['n'] and r['only_collectibles']=='1' for r in rows)
strongids={k for k,v in netmembers.items() if v['strong']}
stronghi=len(strongids&set(range(1,443)))
strict_active=sum(r['id'] in strongids and r['txbin']==5 for r in rows)
assert len(strongids)==466 and stronghi==14
assert [r['nt'] for r in (byid[273],byid[272],byid[279])]==[73,821,1242]
assert all(r['n']==70 for r in (byid[273],byid[272],byid[279]))
assert summaryhi[6][0]==0 and greater>=442
assert sum(1 for r in rows if not r['nt'])==1
if not preview:
 assert summarytx[6]==(1,1,0)
 assert equal==347 and eqmint==346 and greater==77929 and lower==0
 assert sum(v[0] for v in summarytx)==78277 and sum(v[1] for v in summarytx)==226432
 assert all(r['nt']>r['n'] for r in rows[:442])
 assert sum(r['other'] in [1,2] for r in rows)==1488
print('remaining',remain,'BANDS',summarytx,summaryhi,'equal',equal,greater,lower,'strong active',strict_active,flush=True)
def foot_labels(t):
 return t(['All 78,277 addresses','Every address with at least one SBT','All except 383 that only requested SBTs or NFTs ***','442 addresses with at least 50 SBTs **','Only addresses holding at least 50 SBTs **','The same 442 addresses at a higher rate'],['Всем 78 277 адресам','Всем, у кого есть хотя бы один SBT','Всем, кроме 383 адресов, которые только собирали SBT или NFT ***','442 адресам с 50 и более SBT **','Только адресам с 50 и более SBT **','Тем же 442 адресам по повышенной ставке'])
def txbands(t):return txlabels[:4]+t(['501–1,000','1,001+','No history'],['501–1 000','1 001+','Нет истории'])
def legend(t):return t(['Mint requests only','1 or 2 other transactions','3 or more other transactions','Only unverified requests','No recorded history'],['Только запросы на выпуск','1–2 другие транзакции','3 и более других транзакций','Есть неясные запросы','Нет истории'])
def group_index(r):return (0 if r['c']==4 else (4 if not r['nt'] else 3) if r['c']==5 else 1 if r['other']<=2 else 2)
