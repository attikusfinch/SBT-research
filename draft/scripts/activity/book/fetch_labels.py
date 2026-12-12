"""Save public service labels used by the funding analysis."""
from pathlib import Path
import json
import requests

cache = Path(__file__).resolve().parent / 'origins'
cache.mkdir(exist_ok=True)
response = requests.get('https://raw.githubusercontent.com/tonkeeper/ton-assets/main/accounts.json', timeout=30)
response.raise_for_status()
labels = {r['address'].upper(): r['name'] for r in response.json()}
if not labels:
    raise RuntimeError('No labels returned')
(cache / 'assets.json').write_text(json.dumps(labels, ensure_ascii=False), encoding='utf8')
print('Public labels', len(labels))
