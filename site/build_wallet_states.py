"""Build or verify the cSBT walletStates supplement in the active ZIP row order."""
import base64
import csv
import gzip
import hashlib
import io
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

FINAL = Path(__file__).resolve().parents[1] / "final"
OUT = FINAL / "SBT-walletStates.gz"
N = 2038331
START = datetime(2026, 12, 14, 18, 3, 35, tzinfo=timezone.utc)
TYPES = ["", "wallet v3 r1", "wallet v3 r2", "wallet v4 r1", "wallet v4 r2",
         "wallet v5 beta", "wallet v5 r1"]
CSV_SHA = "401fc7bf2f8ad1ae222b64a917cf6307bb2c15b223f8c6d12dc09c9cd73d92b1"


def active_rows():
    with gzip.open(FINAL / "SBT-metrics.gz") as f:
        flags = np.frombuffer(f.read(N * 4), "<u2")[N:]
    with zipfile.ZipFile(FINAL / "SBT-balances.zip") as z:
        data = z.read("csbt-balances.csv")
    assert hashlib.sha256(data).hexdigest() == "0da6420123c1d30550f893237b807176814c782e4861aa6214e29b699fb428dc"
    i = 0
    for a, status, nano in csv.reader(io.TextIOWrapper(io.BytesIO(data), encoding="utf8")):
        if status == "active":
            if int(flags[i]) & 32768:
                yield i, a, int(nano)
            i += 1
    assert i == N


def build(source):
    with source.open("rb") as f:
        digest = hashlib.sha256()
        for block in iter(lambda: f.read(2**20), b""):
            digest.update(block)
    assert digest.hexdigest() == CSV_SHA
    lt = np.zeros(N, "<f8")
    seq = np.zeros(N, "<u4")
    kinds = np.zeros(N, "u1")
    times = np.zeros(N, "u1")
    hashes = bytearray(N * 32)
    changes = []
    with source.open(encoding="utf-8-sig", newline="") as f:
        for (i, address, old), row in zip(active_rows(), csv.DictReader(f), strict=True):
            assert address == row["address"] and row["status"] == "active"
            assert bool(row["seqno"]) == bool(row["wallet_type"]) == (row["is_wallet"] == "True")
            kinds[i] = TYPES.index(row["wallet_type"])
            if row["seqno"]:
                seq[i] = int(row["seqno"]) + 1
            value = int(row["last_transaction_lt"])
            assert 0 < value < 2**53
            lt[i] = value
            h = base64.b64decode(row["last_transaction_hash"], validate=True)
            assert len(h) == 32
            hashes[32*i:32*i+32] = h
            stamp = datetime.fromisoformat(row["observed_at_utc"])
            times[i] = 1 + int((stamp - START).total_seconds())
            nano = int(row["balance_nanoton"])
            if old != nano:
                assert 0 <= nano < 2**64
                changes.append((i, nano))
    # Zero means unavailable for timestamps and seqno. Only changed balances are stored.
    with OUT.open("wb") as out, gzip.GzipFile(fileobj=out, mode="wb", mtime=0, compresslevel=4) as f:
        for part in (lt, seq, kinds, times, hashes, np.array(changes, "<u8")):
            f.write(part)


def verify():
    with gzip.open(OUT) as f:
        data = f.read()
    lt = np.frombuffer(data, "<f8", N)
    seq = np.frombuffer(data, "<u4", N, N*8)
    kinds = np.frombuffer(data, "u1", N, N*12)
    times = np.frombuffer(data, "u1", N, N*13)
    updates = np.frombuffer(data, "<u8", offset=N*46).reshape(-1, 2)
    assert np.all(np.diff(updates[:, 0]) > 0)
    changed = {int(i): int(nano) for i, nano in updates}
    funded = 0
    for i, _, old in active_rows():
        assert times[i] and lt[i] > 0
        funded += changed.pop(i, old) >= 100000000
    assert not changed and funded == 527966
    assert np.count_nonzero(lt) == np.count_nonzero(times) == 2002567
    assert np.count_nonzero(seq) == 2002321 and np.count_nonzero(seq == 1) == 436
    assert np.array_equal(kinds > 0, seq > 0) and kinds.max() < len(TYPES)
    assert np.count_nonzero((seq > 0) & (times == 0)) == 0
    print("balance changes", len(updates), "bytes", OUT.stat().st_size,
          "sha256", hashlib.sha256(OUT.read_bytes()).hexdigest())


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Verification requires assertions")
    if len(sys.argv) == 2:
        build(Path(sys.argv[1]))
    verify()
