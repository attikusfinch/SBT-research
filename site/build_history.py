"""Rebuild the wallet explorer history from the released SQLite file and original TSV."""
import base64
import csv
import gzip
import hashlib
import io
import json
import sqlite3
import sys
import zipfile
from decimal import Decimal
from pathlib import Path

import numpy as np

if __package__:
    from .build_activity import BALANCES_SHA, FINAL, joined_rows
else:
    from build_activity import BALANCES_SHA, FINAL, joined_rows

N = 2_038_331
MISSING = [1361377, 1569580, 1570625, 1627828, 1862654, 2034472]
DB_SHA = "f1b1ca1d6f953bedd2c525b69e86d9e52404450da58849e360ed374c048c1088"
OUTPUT = FINAL / "SBT-history.gz"
# Little-endian columns in the order of active rows in SBT-balances.zip.
COLUMNS = ("<u8", "<u8", "<u4", "<u4", "<u4", "<u4", "<u2")


def active_addresses():
    with zipfile.ZipFile(FINAL / "SBT-balances.zip") as z:
        data = z.read("csbt-balances.csv")
    assert hashlib.sha256(data).hexdigest() == BALANCES_SHA
    for address, status, _ in csv.reader(io.TextIOWrapper(io.BytesIO(data), encoding="utf8")):
        if status == "active":
            yield address


def build(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == DB_SHA
    columns = [np.zeros(N, dtype) for dtype in COLUMNS]
    sent, received, tx, first, activated, last, days = columns
    for i, _, count, span, outflow, inflow in joined_rows():
        sent[i], received[i] = int(Decimal(outflow)*10**9), int(Decimal(inflow)*10**9)
        tx[i], days[i] = count, span

    with gzip.open(FINAL / "SBT-walletStates.gz") as f:
        states = f.read()
    lt = np.frombuffer(states, "<f8", N)
    hashes = memoryview(states)[14*N:46*N]
    db = sqlite3.connect(path.resolve().as_uri()+"?mode=ro", uri=True)
    rows = iter(db.execute("SELECT * FROM verified ORDER BY idx"))
    for i, address in enumerate(active_addresses()):
        if tx[i] or i in MISSING:
            continue
        j, a, count, span, outflow, inflow, start, act, end, head, digest = next(rows)
        assert (j, a) == (i, address)
        if lt[i]:
            assert head == lt[i] and base64.b64decode(digest) == hashes[i*32:i*32+32]
        assert 0 < span <= count < 2**32 and span < 65536
        assert 0 < start <= act <= end < 2**32
        sent[i], received[i] = int(outflow), int(inflow)
        tx[i], days[i] = count, span
        first[i], activated[i], last[i] = start, act, end
    assert i+1 == N and next(rows, None) is None
    db.close()
    # Cohort rows come from the claimer TSV and have no chain dates. When the
    # local first-transaction file is present, fill only their first_tx;
    # activation and latest stay unknown (0) for those rows.
    overlay = FINAL.parent.parent / "o_data" / "wallet_first_transactions.jsonl.gz"
    if overlay.exists():
        first_tx = {}
        with gzip.open(overlay, "rt", encoding="utf8") as stream:
            for line in stream:
                wallet = json.loads(line)
                wc, account = wallet["w"].split(":")
                key = bytes([int(wc) % 256]) + bytes.fromhex(account)
                first_tx[key] = int(wallet["first_tx"]["utime"])
        addresses = list(active_addresses())
        for index, *_ in joined_rows():
            key = base64.urlsafe_b64decode(addresses[index])[1:34]
            if key in first_tx:
                first[index] = first_tx[key]
    with OUTPUT.open("wb") as dest, gzip.GzipFile(fileobj=dest, mode="wb", mtime=0, compresslevel=6) as stream:
        for column in columns:
            stream.write(column)


def verify():
    with gzip.open(OUTPUT) as stream:
        columns = [np.frombuffer(stream.read(N*np.dtype(t).itemsize), t, N) for t in COLUMNS]
        assert not stream.read(1)
    sent, received, tx, first, activated, last, days = columns
    assert np.flatnonzero(tx == 0).tolist() == MISSING
    assert np.all((days > 0) == (tx > 0)) and np.all(days <= tx)
    assert np.all(first[activated > 0] <= activated[activated > 0])
    assert np.all(activated[activated > 0] <= last[activated > 0])
    assert np.all((activated > 0) == (last > 0))
    # First_tx is known for all but the six incomplete histories: 1,960,058
    # Toncenter rows plus 78,267 cohort rows (activation/latest unknown).
    assert np.count_nonzero(first) == 2038325
    assert np.count_nonzero(activated) == 1960058
    assert int(tx[activated > 0].sum()) == 221077368
    assert int(tx.sum()) == 279956919 and tx.max() == 3560389 and days.max() == 1710
    assert not any(c[MISSING].any() for c in columns)
    for i, _, count, span, outflow, inflow in joined_rows():
        assert not activated[i] and not last[i] and tx[i] == count and days[i] == span
        assert int(sent[i]) == int(Decimal(outflow)*10**9)
        assert int(received[i]) == int(Decimal(inflow)*10**9)
    print(OUTPUT.name, OUTPUT.stat().st_size, hashlib.sha256(OUTPUT.read_bytes()).hexdigest())
    print("NanoTON sent / received", sum(map(int, sent)), sum(map(int, received)))


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Verification requires assertions")
    if len(sys.argv) == 2:
        build(Path(sys.argv[1]))
    verify()
