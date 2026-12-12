"""Recheck wallets without a wallet interface in the TON Center state batches."""
import json
from pathlib import Path
import time
import requests

root = Path(__file__).resolve().parent
rows = [row for f in (root / 'state_batches').glob('*.json') for row in json.loads(f.read_bytes())]
if len({r['address'] for r in rows}) != 78277:
    raise RuntimeError('Finish states.py before running this step')
results = {}
for row in rows:
    if row.get('is_wallet'):
        continue
    address = row['address']
    time.sleep(1.3)
    r = requests.get('https://tonapi.io/v2/accounts/' + address, timeout=25)
    r.raise_for_status()
    account = r.json()
    assert account['address'].upper() == address
    results[address] = {key: account.get(key) for key in ('is_wallet', 'status')}
    results[address]['interfaces'] = account.get('interfaces') or []
(root / 'rechecked.json').write_text(json.dumps(results, indent=2), encoding='utf8')
print('Rechecked', len(results))
