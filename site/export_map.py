"""Export the 34 networks from the original atlas for the lightweight map."""
from pathlib import Path
import json
import csv
from collections import defaultdict

root = Path(__file__).resolve().parents[1]
text = (root / 'draft/TON-SBT-Atlas.html').read_text(encoding='utf8')
data = json.loads(text.split('id="d">', 1)[1].split('</script>', 1)[0])
members = {m['id']: m for m in data['members']}
groups = {g['id']: g for g in data['groups']}
networks = []
holdings = defaultdict(list)
with (root / 'final/Map-badges.csv').open(encoding='utf8') as f:
    for row in csv.DictReader(f):
        if row['in_report'] == 'yes':
            holdings[row['wallet']].append(row['collection'])

for net in data['nets']:
    chains = []
    for gid in net['gs']:
        group = groups[gid]
        transfers = [t for t in data['links'] if t['group'] == gid]
        assert len(transfers) == group['edges']
        # Keep first appearance order so consecutive transfers are neighbours.
        ids = list(dict.fromkeys(w for t in transfers for w in (t['sender'], t['recipient'])))
        assert sorted(ids) == sorted(group['addrs'])
        wallets = [dict(id=w, address=members[w]['address'], sbt=members[w]['sbt']) for w in ids]
        links = [{k: t[k] for k in ('sender','recipient','amount','at','tx')} for t in transfers]
        chains.append(dict(id=gid, wallets=wallets, links=links))
    ids = [w['id'] for c in chains for w in c['wallets']]
    assert sorted(ids) == sorted(net['ids'])
    assert sum(members[w]['sbt'] for w in ids) == net['sbt']
    assert all(len(holdings[members[w]['address']]) == members[w]['sbt'] for w in ids)
    collections = sorted({c for w in ids for c in holdings[members[w]['address']]})
    networks.append(dict(id=net['id'], count=net['n'], sbt=net['sbt'], longest=net['size'],
                         collections=collections, chains=chains))

assert len(networks) == 34
assert len({w['id'] for n in networks for c in n['chains'] for w in c['wallets']}) == 260
assert sum(n['sbt'] for n in networks) == 737
assert sum(len(c['links']) for n in networks for c in n['chains']) == 237
payload = json.dumps(networks, ensure_ascii=False, separators=(',', ':'))
(root / 'site/networks.js').write_text('const networks = ' + payload + ';\n', encoding='utf8')
