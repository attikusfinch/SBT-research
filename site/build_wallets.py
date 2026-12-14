from pathlib import Path
import sqlite3
import zlib
import json
import csv
import zipfile
import io
import hashlib
import base64
import binascii
import sys
import gzip
from datetime import datetime, timezone
import numpy as np

try:
    import orjson as fast
except ImportError:
    import json as fast
# Rebuild with the audited SBT database, outgoing histories and Getgems archive.
# python site/build_wallets.py sbt_verified.sqlite observations.db getgems-research
if len(sys.argv) != 4 or not __debug__:
    sys.exit(
        __doc__
        or "Expected sbt_verified.sqlite observations.db getgems-research (without -O)"
    )
registry, observations, gg = map(Path, sys.argv[1:])
out = Path(__file__).resolve().parent.parent / "final"


def opendb(f):
    return sqlite3.connect(f.resolve().as_uri() + "?mode=ro", uri=True)


def friendly(a):
    b = bytes([17, int(a.split(":")[0]) % 256]) + bytes.fromhex(a.split(":")[1])
    return base64.urlsafe_b64encode(
        b + binascii.crc_hqx(b, 0).to_bytes(2, "big")
    ).decode()


db = opendb(observations)
history = {}
start = 1797033600 - 365 * 86400
for a, blob in db.execute("select wallet,payload from evidence where coverage='full'"):
    rows = [
        m
        for m in fast.loads(zlib.decompress(blob))
        if start <= m[1] < 1797033600
        and m[2]
        and m[2] != a
        and not m[6]
        and m[7]
        and int(m[3] or 0) > 0
    ]
    history[friendly(a)] = (
        sum(int(m[3]) for m in rows),
        len({m[7] for m in rows}),
        len({datetime.fromtimestamp(m[1], timezone.utc).date() for m in rows}),
        len({m[2] for m in rows}),
    )
print("history", len(history))
reg = opendb(registry)
counts = {
    a: (n, c, n > common)
    for a, n, c, common in reg.execute(
        "select address,source_collections,society_collections,common_collections from owners"
    )
}
print("registry", len(counts))
balance = np.empty(2038331, "<u8")
collections = np.empty(2038331, "<u2")
chain = np.empty(2038331, "<u2")
historyrows = []
# Only addresses where every registry pair occurs on-chain need a second signal.
uncertain = {a for a, (_, _, est) in counts.items() if not est}


def canonical(a):
    if ":" in a:
        return friendly(a)
    b = base64.urlsafe_b64decode(a)
    return friendly(
        str(int.from_bytes(b[1:2], "big", signed=True)) + ":" + b[2:34].hex()
    )


contracts = {a for (a,) in reg.execute("select address from collections")}
additional = set()
checked = 0
for i, addr, n in opendb(gg / "pages.sqlite").execute("select i,a,n from done"):
    if canonical(addr) not in contracts:
        continue
    checked += 1
    with gzip.open(
        gg / "items" / f"{i:04d}_{addr}.csv.gz", "rt", encoding="utf8", newline=""
    ) as f:
        for r in csv.DictReader(f):
            if (
                r["kind"] == "SyntheticSbt"
                and r["ownerAddress"]
                and r["isBurned"] != "True"
            ):
                wallet = canonical(r["ownerAddress"])
                if wallet in uncertain:
                    additional.add(wallet)
assert checked == 591
print("extra synthetic", len(additional))
with zipfile.ZipFile(out / "SBT-balances.zip") as z:
    f = z.read("csbt-balances.csv")
    assert (
        hashlib.sha256(f).hexdigest()
        == "0da6420123c1d30550f893237b807176814c782e4861aa6214e29b699fb428dc"
    )
    i = 0
    for a, status, b in csv.reader(io.TextIOWrapper(io.BytesIO(f), encoding="utf8")):
        if status != "active":
            continue
        e = a if a.startswith("EQ") else canonical(a)
        collections[i], chain[i], est = counts.pop(e)
        if est or e in additional:
            chain[i] |= 32768
        balance[i] = int(b)
        if e in history:
            historyrows.append([i, *history[e]])
        i += 1
    assert i == 2038331
print(
    "active",
    i,
    "history",
    len(historyrows),
    "positive",
    sum(r[1] > 0 for r in historyrows),
    "max",
    balance.max(),
    collections.max(),
    (chain & 32767).max(),
    "above0.1",
    (balance >= 1e8).sum(),
    "max vol",
    max(r[1] for r in historyrows),
)
print(
    "csbt, chain, intersection",
    int((chain >= 32768).sum()),
    int(((chain & 32767) > 0).sum()),
    int((chain > 32768).sum()),
)
payload = (
    collections.tobytes()
    + chain.tobytes()
    + json.dumps(historyrows, separators=(",", ":")).encode()
)
data = gzip.compress(payload, compresslevel=6, mtime=0)
(out / "SBT-metrics.gz").write_bytes(data)
print(
    "Set size and digest in wallet-worker.js",
    len(data),
    hashlib.sha256(data).hexdigest(),
)
