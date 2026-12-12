#!/usr/bin/env python3
"""Summarize activity census. Outputs one auditable classification per public address."""
import argparse,collections,csv,datetime as dt,json
from decimal import Decimal
from pathlib import Path
MSK=dt.timezone(dt.timedelta(hours=3)); Y0=dt.datetime(2026,1,1,tzinfo=MSK); Y1=dt.datetime(2026,12,12,21,11,tzinfo=MSK)
POS={'external_in','wallet_v5_internal_signed','verified_2026_csbt_claim'}
def run(frame,seed,folders,output,partial):
 c={x['sender'] for x in csv.DictReader(open(frame,newline=''))}; assert len(c)==78291
 verified={}; p=Path(output);p.mkdir(parents=True,exist_ok=True)
 for r in csv.DictReader(open(seed,newline='')):
  assert r['address'] in c and r['address'] not in verified; a=r['address']; assert int(r['wallet_lt'])>=65283067000000
  t=dt.datetime.fromisoformat(r['latest_possible_wallet_time_msk']);assert Y0<=t<=Y1
  verified[a]=[a,r['evidence'],r['wallet_transaction_hash'],r['wallet_lt'],'',0,r['latest_possible_wallet_time_msk'],r['collection_transaction_hash']]
 seen=set(verified); pending={}; stats=collections.Counter(); errors=collections.Counter()
 for d in folders:
  for f in sorted(Path(d).glob('round*.json')):
   v=json.loads(f.read_text());stats.update(v['stats']);errors.update(e for _,e in v['failures']);
   for r in v['waypoints']:
    assert r[0] in c and r[0] not in verified; pending[r[0]]=r
   for a,reason,h,lt,ts,steps in v['result']:
    assert a in c and a not in verified
    wh=dt.datetime.fromtimestamp(ts,MSK) if ts else None
    if reason in POS:assert wh and Y0<=wh<=Y1 and h
    if reason in {'wallet_head_before_year','previous_lt_before_year'}:assert int(lt)<65283067000000 and h
    if reason=='history_before_year':assert wh and wh<Y0
    if reason=='no_history_at_cutoff':raise ValueError(f'Cohort wallet {a} not located in TON Center history')
    pending.pop(a,None); verified[a]=[a,reason,h,lt,wh.isoformat() if wh else '',steps,'','']
 rows=list(verified.values());n=len(c)-len(verified);reason=collections.Counter(r[1] for r in rows);yes=sum(reason[k] for k in POS);no=len(rows)-yes
 for a in c-set(verified):rows.append([a,'not_verified','',0,'',pending[a][3] if a in pending else 0,'',''])
 out={'period_msk':[Y0.isoformat(),Y1.isoformat()],'total_cohort':len(c),'active_with_outgoing':yes,'no_qualifying_outgoing':no,'unknown':n,'complete':not n,'active_percent_of_cohort':str(round(Decimal(yes)*100/Decimal(len(c)),6)),'counts_by_evidence':dict(reason),'indexed_history_opt_stats':dict(stats),'backend_errors_seen_during_checks':dict(errors),'max_history_length_read':max(r[5] for r in rows)}
 with open(p/'wallet-activity-2026.csv','w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(['address','had_user_outgoing','reason','wallet_tx_hash','wallet_tx_lt','wallet_tx_time_msk','history_transactions_checked','latest_possible_wallet_time_msk','collection_tx_hash','proof_link']);
  for a,reason,h,lt,tm,steps,max_tm,ch in sorted(rows):w.writerow([a,'yes' if reason in POS else 'unknown' if reason=='not_verified' else 'no',reason,h,lt,tm,steps,max_tm,ch,('https://tonviewer.com/transaction/'+h if h else '')])
 (p/'summary.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n');print(json.dumps(out,indent=2,ensure_ascii=False));
 if n and not partial:raise SystemExit(2)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('frame');p.add_argument('known_claim_proofs');p.add_argument('out');p.add_argument('scan_dirs',nargs='+');p.add_argument('--partial',action='store_true');x=p.parse_args();run(x.frame,x.known_claim_proofs,x.scan_dirs,x.out,x.partial)
