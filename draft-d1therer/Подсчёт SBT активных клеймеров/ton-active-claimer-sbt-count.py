#!/usr/bin/env python3
import argparse, csv, gzip, json, re
from collections import Counter
from decimal import Decimal
from pathlib import Path

def main():
 p=argparse.ArgumentParser(description='Join claimant activity and successful SBT claims by raw TON sender address')
 p.add_argument('activity_csv');p.add_argument('claims_csv_gz');p.add_argument('crosscheck_payment_frame_csv');p.add_argument('out');x=p.parse_args();out=Path(x.out);out.mkdir(parents=True,exist_ok=True)
 def address(s):
  a=s.strip().lower()
  if not re.fullmatch(r'-?\d+:[0-9a-f]{64}',a):raise ValueError(s)
  return a
 wallets={}
 with open(x.activity_csv,encoding='utf-8-sig',newline='') as f:
  for r in csv.DictReader(f):
   a=address(r['address']); flag=r['had_user_outgoing'];assert a not in wallets and flag in ('yes','no');wallets[a]=flag
 assert Counter(wallets.values())=={'yes':46084,'no':32207}
 groups=Counter();byaddr=Counter();hits={};selected=set();yearsets={}
 with gzip.open(x.claims_csv_gz,'rt',encoding='utf-8-sig',newline='') as f:
  for r in csv.DictReader(f):
   a=address(r['Отправитель клейма (raw)']); item=address(r['SBT (raw)']); year=int(r['Время МСК'][:4]); tx=r['Транзакция клейма в Tonviewer'].rsplit('/',1)[1]
   assert tx not in hits;hits[tx]=(a,item,year); flag=wallets[a];groups[flag,year]+=1;byaddr[a,year]+=1
   if flag=='yes':selected.add(item);yearsets.setdefault(year,set()).add(a)
 assert len(hits)==226594 and len(wallets)==78291 and set(a for a,y in byaddr)==set(wallets)
 check=set()
 with open(x.crosscheck_payment_frame_csv,encoding='utf-8-sig',newline='') as f:
  for r in csv.DictReader(f):
   tx=r['tx']; assert hits[tx]==(address(r['sender']),address(r['item']),int(r['day'][:4])) and tx not in check;check.add(tx)
 assert check==set(hits)
 years=sorted({y for flag,y in groups}); yes=sum(groups['yes',y] for y in years)
 summary={'cohort':len(wallets),'active_wallets_2026':46084,'all_audited_claims':len(hits),'claims_from_active_wallets':yes,'unique_sbts_from_active_wallets':len(selected),'share_percent':str(round(Decimal(yes)*100/Decimal(len(hits)),6)),'claims_from_other_wallets':len(hits)-yes,'active_claims_by_year_msk':{str(y):groups['yes',y] for y in years},'active_claimers_by_claim_year':{str(y):len(yearsets.get(y,set())) for y in years},'all_claims_by_year_msk':{str(y):sum(groups[fl,y] for fl in ('yes','no')) for y in years}}
 with (out/'active-wallet-claim-counts.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(['address','total_claims',*(str(y) for y in years)]);
  for a in sorted(k for k,v in wallets.items() if v=='yes'):
   v=[byaddr[a,y] for y in years];w.writerow([a,sum(v),*v])
 (out/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n');print(json.dumps(summary,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
