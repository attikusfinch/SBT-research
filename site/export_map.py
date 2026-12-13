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
register = root / 'final/Map-badges.csv'
with register.open(encoding='utf8', newline='') as f:
    rows = list(csv.DictReader(f))
assert len(rows) == len({r['token_address'] for r in rows}) == 807
for row in rows:
    if row['in_report'] == 'yes':
        holdings[row['wallet']].append(row['collection'])

# A mint can appear on both sides of consecutive transfers. Count its contract only once.
linked = set()

for net in data['nets']:
    chains = []
    mints = set()
    for gid in net['gs']:
        group = groups[gid]
        transfers = [t for t in data['links'] if t['group'] == gid]
        for t in transfers:
            mints.add((gid, t['sender'], t['source_badge']))
            mints.add((gid, t['recipient'], t['destination_badge']))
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
    reported = {(int(r['group']), int(r['wallet_id']), r['token_address']) for r in rows
                if r['network'] == net['id'] and r['in_report'] == 'yes'}
    assert mints <= reported and len(mints) == net['mint']
    linked.update(token for _, _, token in mints)
    networks.append(dict(id=net['id'], linked=len(mints), count=net['n'], sbt=net['sbt'], longest=net['size'],
                         collections=collections, chains=chains))

assert len(networks) == 34
assert len({w['id'] for n in networks for c in n['chains'] for w in c['wallets']}) == 260
assert sum(n['sbt'] for n in networks) == 737
assert sum(len(c['links']) for n in networks for c in n['chains']) == 237
assert sum(n['linked'] for n in networks if n['longest'] >= 5) == 173
assert sum(n['linked'] for n in networks) == len(linked) == 296
for row in rows:
    row['linked_mint'] = 'yes' if row['token_address'] in linked else 'no'
with register.open('w', encoding='utf8', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
payload = json.dumps(networks, ensure_ascii=False, separators=(',', ':'))
(root / 'site/networks.js').write_text('const networks = ' + payload + ';\n', encoding='utf8')
