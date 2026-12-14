"""Generate only on-chain holdings. Input: the read-only reconciled SQLite snapshot."""
import json
import re
import sqlite3
import sys
from pathlib import Path

db = sqlite3.connect(Path(sys.argv[1]).resolve().as_uri()+'?mode=ro', uri=True)
db.execute('pragma trusted_schema=off')
cols = []
# Keep the stable collection IDs, but count only holdings in the on-chain sample.
for cid, address, title, holders, tokens, repeated in db.execute("""
    select collection_id, address, title, count(*), sum(society_tokens), sum(society_tokens > 1)
    from pairs join collections using(collection_id)
    where society_tokens > 0 group by collection_id order by collection_id
"""):
    name = (title or '').strip()
    # Flag only small series with explicit test markers. User testing events are real events.
    term = holders <= 10 and re.search(r'^(test\b|тест\b)|\btest (?:title|collection)\b', name, re.I)
    cols.append([cid, address, name, holders, tokens, 'test' if term else '', repeated])
assert (len(cols),sum(r[3] for r in cols),sum(r[4] for r in cols)) == (1817, 226050, 226432)
print('Review:',[(r[0],r[2],r[3]) for r in cols if r[5]])
# An address can receive repeats in several collections. Count it only once here.
repeat_owners = db.execute("""
    select count(distinct owner_id) from pairs where society_tokens > 1
""").fetchone()[0]
Path(__file__).with_name('catalog-data.js').write_text(
    'window.onchainCollections='+json.dumps(cols,ensure_ascii=False,separators=(',',':'))+';\n'
    +f'window.onchainRepeatOwners={repeat_owners};\n',encoding='utf8')
