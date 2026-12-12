"""Extract relevant records from the archive in complete monthly batches."""
from pathlib import Path
import json, duckdb
from collections import defaultdict
ROOT = Path(__file__).resolve().parent
def batches():
    groups=defaultdict(list)
    for key,size in json.loads((ROOT/'nft_items.json').read_text()).items():
        day=key.split('/')[3][5:]
        if '2022-01-01'<=day<='2026-12-11' and size:
            groups[day[:7]].append((ROOT/'cache/nft_items'/(day+'_'+key.split('/')[-1]+'.parquet'),size))
    return groups
if __name__=='__main__':
    db=duckdb.connect()
    db.execute('set threads=6')
    (ROOT/'extract').mkdir(exist_ok=True)
    for month,batch in sorted(batches().items()):
        dest=ROOT/'extract'/(month+'.parquet')
        if dest.exists() or not all(f.exists() and f.stat().st_size==size for f,size in batch): continue
        db.read_parquet([str(f) for f,_ in batch]).create_view('n')
        temp=dest.with_suffix('.partial')
        count=db.execute("""COPY (SELECT *,json_extract_string(try_cast(content_onchain AS JSON),'$.uri') AS uri
            FROM n WHERE contains(content_onchain,'society.ton.org') OR contains(content_onchain,'id.ton.org/')
              OR contains(content_onchain,'/openleague/') OR contains(content_onchain,'sbt-bot-minter')
              OR contains(content_onchain,'tonsociety') OR contains(content_onchain,'/csbts/'))
            TO ? (FORMAT PARQUET, COMPRESSION ZSTD)""",[str(temp)]).fetchone()
        temp.replace(dest)
        print(month,count[0],flush=True)
