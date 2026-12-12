#!/usr/bin/env python3
"""Prove addresses already active from compact claim traces and verified cSBT ledger."""
import argparse, csv, gzip, json
from pathlib import Path

def run(frame,ledger,dest,lo,folders):
 c={}
 with open(frame,newline='') as f:
  for x in csv.DictReader(f):
   if x['day'][:4]!='2026':continue
   old=c.get(x['sender'])
   if not old or old['day']<x['day']:c[x['sender']]=x
 pick={v['tx']:v for v in c.values()}; ids={}
 with gzip.open(ledger,'rt',encoding='utf-8-sig',newline='') as f:
  for t in csv.DictReader(f):
   for h in t['target_claim_txs'].split():
    if h in pick:
     x=pick[h]; assert t['sender_address']==x['sender'];ids[t['sender_tx_hash']]=x
 assert len(ids)==len(c)
 seen={}
 for f in folders:
  for p in Path(f).glob('*.json'):
   for tid,inc,d in json.loads(p.read_bytes())['traces']:
    if inc:continue
    for h in d.keys() & ids.keys():
     row=d[h]; c0=ids[h];a,lt,_,_,_,ind,outs,abort,*_=row
     assert a==c0['sender'] and not abort and indis(ind) and any(m[1]==a and m[2] and not m[6] for m in outs) and lt>=lo,(h,row)
     seen[h]=[a,'verified_2026_csbt_claim',h,lt,c0['day'],c0['tx']]
 assert len(seen)==len(c)
 with open(dest,'w',encoding='utf-8',newline='') as f:
  w=csv.writer(f);w.writerow(['address','evidence','wallet_transaction_hash','wallet_lt','latest_possible_wallet_time_msk','collection_transaction_hash']);w.writerows(sorted(seen.values()))
 print('verified positive wallet addresses',len(c),'earliest wallet LT',min(x[3] for x in seen.values()),flush=True)
def indis(i):return i and not i[1]
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('frame');p.add_argument('ledger');p.add_argument('dest');p.add_argument('min_lt',type=int);p.add_argument('folders',nargs='+');x=p.parse_args();run(x.frame,x.ledger,x.dest,x.min_lt,x.folders)
