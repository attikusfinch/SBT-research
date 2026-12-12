from review_data import *
from datetime import datetime
from decimal import Decimal
from collections import Counter
pilot=read('../../junior_pilot')
paid=sorted(read('../../payouts'),key=lambda r:r['utc_time'])
samples=read('../../mint_samples')
own=[r for r in samples if not r['cohort'].startswith('0:')]
jp={r['wallet']:r for r in pilot if int(r['junior_pilot'])}
registry={r['wallet']:r for r in rows}
freq=Counter(r['wallet'] for r in paid)
assert len(paid)==len({r['message_hash'] for r in paid})==1742 and len(freq)==1737
assert all(int(r['nanoton'])==10**10 for r in paid)
assert [sum(1 for r in paid if r['utc_time'][:10]==d) for d in ['2024-03-22','2024-03-28']]==[1619,123]
assert len(set(r['distributor'] for r in paid))==5
assert len(jp)==1732 and sum(int(r['junior_pilot']) for r in jp.values())==1746
assert Counter(freq[w] for w in jp)=={1:1729,2:3}
assert sum(freq[w] for w in jp)==1735 and len(jp.keys() & registry.keys())==895
assert sum(registry[w]['n']>=50 for w in jp if w in registry)==90
assert len(pilot)==1737 and all(int(r['sent_ton'])==freq[r['wallet']]*10 for r in pilot)
def prior(r):
 j=jp.get(r['wallet'])
 return bool(j and datetime.fromisoformat(j['first_junior_utc'].replace('+00','+00:00'))>datetime.fromisoformat(r['utc_time']))
assert sum(map(prior,paid))==160
assert len(own)==54 and all(r['sender']==r['owner'] and r['direct_to_collection']=='True' and int(r['sent_nanoton'])==85000000 for r in own)
assert len(samples)==68 and sum(r['sender']!=r['owner'] for r in samples)==14
assert len(set(r['cohort'] for r in own))==27
units=[sum(r['n'] for r in rows),len(rows),len(rows)-total[4],sum(r['n'] for r in rows if r['n']>=50),sum(r['n']>=50 for r in rows),sum(r['n']>=50 for r in rows)]
rates=['0.085','10','10','0.085','10','100']
amount=[n*Decimal(r) for n,r in zip(units,rates)]
assert amount==list(map(Decimal,['19246.720','782770','778940','4276.605','4420','44200']))
pilotURL='https://gramnews.org/ton-blog/the-open-league-pilot-season-is-now-live'
budgetURL='https://gramnews.org/ton-blog/april-1st-the-open-league-season-1-115-million-in-toncoin-community-rewards'
postURL='https://t.me/gram/1199'
funderURL='https://tonviewer.com/0:e468b2af13caa08cbbe6948ca75084bcde34a8ae381bb774b83647952aa02baa'
jpURL='https://tonviewer.com/EQCp6YF2tTY9C0qeuACuncDrSzUPVCFTKWhTWam-sVwtW_Vi'
def scenarios(t):
 return t(['All observed badges','All addresses','Excluding mint-only addresses','Badges held by the 50+ group','Addresses with 50+ SBTs','Addresses with 50+ SBTs'],['Все учтённые бейджи','Все адреса','Без группы «Только выпуск»','Бейджи на адресах с 50+ SBT','Адреса с 50+ SBT','Адреса с 50+ SBT'])
