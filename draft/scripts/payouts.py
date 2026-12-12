"""Trace the public 22 and 28 March 2024 Open League batches and retain payment evidence."""
import csv
import json
import time
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FUNDER = '0:e468b2af13caa08cbbe6948ca75084bcde34a8ae381bb774b83647952aa02baa'
COMMENT = 'Thank You Open League Believers.'
DAY = 1711065600

def transactions(account, query):
    time.sleep(1.2)
    url = f'https://tonapi.io/v2/blockchain/accounts/{account}/transactions?{query}'
    with urllib.request.urlopen(url, timeout=25) as response:
        return json.load(response)['transactions']

def main():
    funding = transactions(FUNDER, 'limit=100&before_lt=45620000000000')
    assert min(t['utime'] for t in funding) < DAY and max(t['utime'] for t in funding) >= DAY+7*86400
    batches = {m['destination']['address']:t['hash'] for t in funding
               if DAY <= t['utime'] < DAY + 7*86400 for m in t['out_msgs']}
    rows = []
    for account, funding_hash in batches.items():
        txs = transactions(account, 'limit=100&sort_order=asc')
        assert len(txs)<100 or max(t['utime'] for t in txs) > DAY + 7*86400
        for tx in txs:
            if not DAY <= tx['utime'] < DAY + 7*86400 or not tx['success']:
                continue
            for m in tx['out_msgs']:
                if (m.get('decoded_body') or {}).get('text') != COMMENT or m.get('bounced'):
                    continue
                rows.append([m['destination']['address'].upper(),m['value'],m['bounce'],
                             datetime.fromtimestamp(tx['utime'],timezone.utc).isoformat(),
                             account.upper(),funding_hash,tx['hash'],m['hash']])
    assert rows and len({r[-1] for r in rows}) == len(rows)
    with (ROOT/'payouts.csv').open('w',encoding='utf8',newline='') as out:
        writer = csv.writer(out)
        writer.writerow(['wallet','nanoton','bounce','utc_time','distributor','funding_tx','sending_tx','message_hash'])
        writer.writerows(rows)
    print('Transfers, wallets, amount TON',len(rows),len(set(r[0] for r in rows)),sum(r[1] for r in rows)/1e9)
    print(Counter((r[1],r[2]) for r in rows))

if __name__ == '__main__':
    main()
