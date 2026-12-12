"""Check what the TON ETL snapshot covers and probe the old enrollment API."""
from pathlib import Path
import argparse
import csv
import time

import duckdb
import requests

root = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--probe', action='store_true', help='Check availability of the two historical hosts')
args = parser.parse_args()
db = duckdb.connect()
db.read_parquet(str(root / 'items.parquet')).create_view('items')
print('Tokens, owned, distinct wallets, collections, cSBT URLs')
print(db.sql("""
    SELECT count(*), count(wallet), count(DISTINCT wallet),
           count(DISTINCT collection_address), countif(item_uri LIKE '%/csbts/i/%')
    FROM items WHERE scope='society'
""").fetchone())

with (root / 'collections.csv').open(encoding='utf-8-sig') as f:
    rows = [r for r in csv.DictReader(f) if r['scope'] == 'society']
print('Catalog entries', len(rows), 'with observed items', sum(int(r['issued']) > 0 for r in rows))
for r in rows:
    if r['name'] not in ('Normie Airdrop', 'Degen Airdrop'):
        continue
    print(r['name'], 'on-chain items', r['issued'], 'wallets', r['wallets'])
    if not args.probe:
        continue
    address = r['collection_address']
    time.sleep(1.3)
    response = requests.get(
        f'https://tonapi.io/v2/blockchain/accounts/{address}/methods/get_merkle_root', timeout=15)
    response.raise_for_status()
    result = response.json()
    if not result.get('success'):
        print('No Merkle root returned')
        continue
    merkle_root = format(int(result['stack'][0]['num'], 0), '064x')
    print('Merkle root', merkle_root)
    for host in ['society.ton.org', 'id.ton.org']:
        url = f'https://{host}/v1/csbts/{merkle_root}/items'
        try:
            reply = requests.get(url, params={'_start': 0, '_end': 1}, timeout=10, allow_redirects=False)
            print(host, 'HTTP', reply.status_code)
            if reply.status_code == 200:
                print('Reported total, unverified', reply.json()['data']['total'])
        except (requests.RequestException, KeyError, ValueError, TypeError) as exc:
            print(host, type(exc).__name__)
