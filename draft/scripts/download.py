"""Cache the public TON ETL daily snapshots, verifying the advertised lengths."""
import json
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent
URL = 'https://aws-public-blockchain.s3.us-east-2.amazonaws.com/'
local = threading.local()

def download(task):
    key, size = task
    target = ROOT / 'cache' / key.split('/')[2] / (key.split('/')[3][5:] + '_' + key.split('/')[-1] + '.parquet')
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists() and target.stat().st_size == size:
        return 0
    if not hasattr(local, 'session'):
        local.session = requests.Session()
    for attempt in range(5):
        try:
            with local.session.get(URL + key, stream=True, timeout=(12, 75)) as response:
                response.raise_for_status()
                temp = target.with_suffix('.partial')
                with temp.open('wb') as f:
                    for block in response.iter_content(256 * 1024):
                        f.write(block)
                if temp.stat().st_size != size:
                    raise ValueError('incomplete file')
                temp.replace(target)
            return size
        except (OSError, ValueError, requests.RequestException) as exc:
            if attempt == 4:
                print('FAILED', key, str(exc)[:90],flush=True)
                return 0
            time.sleep(2 ** attempt)

if __name__ == '__main__':
    name, start, end, workers = sys.argv[1:]
    files = json.loads((ROOT / (name+'.json')).read_text())
    tasks = [(k,v) for k,v in files.items() if start <= k.split('/')[3][5:] <= end and v]
    tasks.sort(key=lambda t: (t[0].split('/')[3][5:] not in ['2024-02-22','2024-03-21','2024-05-01','2024-09-19','2025-01-01','2025-07-01','2026-04-01','2026-12-10'],t[0]))
    total = 0
    start_time = time.time()
    with ThreadPoolExecutor(max_workers=int(workers)) as pool:
        for i, size in enumerate(pool.map(download,tasks),1):
            total += size
            if i%120 == 0 or i==len(tasks):
                print(i,len(tasks),round(total/1e6),'MB',round(total/1e6/(time.time()-start_time),2),'MB/s',flush=True)
