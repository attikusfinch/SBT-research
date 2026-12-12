#!/usr/bin/env python3
import argparse,csv,json,zipfile,io
from collections import Counter
from pathlib import Path

def load(zpath,name):
 with zipfile.ZipFile(zpath) as z, io.TextIOWrapper(z.open(name),encoding='utf-8-sig',newline='') as f:
  rows=list(csv.DictReader(f)); reg={r['address']:r for r in rows};assert len(reg)==len(rows);return reg

def main():
 p=argparse.ArgumentParser();p.add_argument('balances_zip');p.add_argument('claims_zip');p.add_argument('out');x=p.parse_args();d=Path(x.out);d.mkdir(exist_ok=True,parents=True)
 b=load(x.balances_zip,'active-claimer-balances.csv'); s=load(x.claims_zip,'active-wallet-claim-counts.csv');assert b.keys()==s.keys() and len(b)==46084
 wallets=Counter(); totals=Counter(); years=Counter(); unique_by_year=Counter(); sel=[];threshold=100_000_000
 for a,r in s.items():
  bal=int(b[a]['balance_nanogram']);tag='above' if bal>threshold else 'equal' if bal==threshold else 'below';assert tag==b[a]['relation_to_0_1']; years_a={y:int(v) for y,v in r.items() if y.isdigit()};n=int(r['total_claims']);assert sum(years_a.values())==n and n>0
  wallets[tag]+=1;totals[tag]+=n
  if tag=='above':sel.append([a,b[a]['balance_gram'],n,*[years_a[str(y)] for y in (2024,2025,2026)]]);years.update(years_a);unique_by_year.update(y for y,v in years_a.items() if v)
 assert wallets=={'above':26077,'below':20007} and sum(totals.values())==165177
 summary={'active_wallets':len(b),'wallets_over_0_1_gram':wallets['above'],'wallets_equal_0_1_gram':wallets['equal'],'all_claims_active_wallets':sum(totals.values()),'claims_wallets_over_0_1_gram':totals['above'],'claims_wallets_below_0_1_gram':totals['below'],'claims_over_0_1_by_year_msk':dict(sorted(years.items())),'wallets_over_0_1_with_claim_by_year':dict(sorted(unique_by_year.items()))}
 (d/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n');print(json.dumps(summary,ensure_ascii=False,indent=2))
 with (d/'funded-wallet-claim-counts.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(['address','balance_gram','total_claims','2024','2025','2026']);w.writerows(sorted(sel))
if __name__=='__main__':main()
