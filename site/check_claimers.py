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
# Check the chart against the four series in the original SVG tooltips.
monthly=[]
for month,total,series in re.findall(r'data-tip="(\d{4}-\d\d)\|([\d\s]+)\|([^|]+)\|',activity_file.read_text(encoding='utf8')):
    counts=[int(''.join(field.split('=')[1].split())) for field in series.split(';')]
    assert len(counts)==4 and sum(counts)==int(''.join(total.split()))
    monthly.append([month,*counts])
chart=Path(__file__).with_name('activity-data.js').read_text(encoding='utf8')
assert len(monthly)==63 and monthly==json.loads(chart.split('=',1)[1].strip().rstrip(';'))
assert max((sum(row[1:]),row[0]) for row in monthly)==(3857436,'2024-09')
assert degree[1]==9687
print(len(contacts),len(edges),messages,degree[1])
