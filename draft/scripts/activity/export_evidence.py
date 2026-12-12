"""Export the detailed evidence tables used in earlier workbooks."""
from pathlib import Path
from datetime import datetime, timezone
from base64 import b64decode
import csv
import json
import sqlite3
import zlib

root = Path(__file__).resolve().parent
target = root / 'results'
with (target / 'all_wallets.csv').open(encoding='utf-8-sig') as stream:
    wallets = list(csv.DictReader(stream))

def save(name, rows, fields):
    with (target / name).open('w', newline='', encoding='utf-8-sig') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

save('low_activity.csv', (w for w in wallets if w['other_tx_band'] in ('1','2')), wallets[0].keys())
save('repeat_38.csv', (w for w in wallets if w['only_collectibles']=='1' and int(w['sbt'])>1), wallets[0].keys())
db = sqlite3.connect((root / 'observations.db').as_uri()+'?mode=ro', uri=True)
out = []
for w in wallets:
    if w['group'] not in ('sbt_mints_only', 'sbt_and_nft_mints', 'mint_unverified'):
        continue
    addr = w['wallet']
    check = json.loads((root / 'checks' / (addr[2:]+'.json')).read_bytes())
    payload, = db.execute('SELECT payload FROM evidence WHERE wallet=?', (addr,)).fetchone()
    for msg in json.loads(zlib.decompress(payload)):
        if not msg[2] or msg[6] or not msg[7]:
            continue
        out.append(dict(wallet=addr, group=w['group'],
                        time_utc=datetime.fromtimestamp(msg[1],timezone.utc).strftime('%Y-%m-%d %H:%M:%S'),
                        destination=msg[2], nanoton=msg[3], opcode=msg[4],
                        transaction=b64decode(msg[7]).hex(), message=b64decode(msg[8]).hex(),
                        tonapi_match=int(check['full_matches'])))
db.close()
save('mint_evidence.csv', out, out[0].keys())
print('Mint evidence', len(out))
