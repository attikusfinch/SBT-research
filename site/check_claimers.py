"""Validate the on-chain claimant summaries, independently of the cSBT registry."""
import gzip, json, re, sys
from collections import Counter
from pathlib import Path

graph_file, activity_file=map(Path,sys.argv[1:])
with gzip.open(graph_file,'rt',encoding='utf8') as f:
    data=json.load(f)
edges=set()
contacts=Counter()
messages=0
for edge in data['edges']:
    pair=frozenset((edge['wallet_a'],edge['wallet_b']))
    assert len(pair)==2 and pair not in edges
    edges.add(pair)
    contacts.update(pair)
    hashes=set()
    for tx in edge['transactions']:
        assert {tx['source'],tx['destination']}==pair
        hashes.add(tx['message_hash'])
    assert len(hashes)==len(edge['transactions'])
    messages+=len(hashes)
assert (len(contacts),len(edges),messages)==(18754,32624,175699)
assert data['metadata']['cohort_wallets']==78291
degree=Counter(contacts.values())
activity=re.sub(r'\s+',' ',re.sub('<[^>]+>',' ',activity_file.read_text(encoding='utf8')))
for text in ['15 523','27 097','66 384','64 621','41 203','58 461','51 624','44 525']:
    assert text in activity
assert degree[1]==9687
print(len(contacts),len(edges),messages,degree[1])
