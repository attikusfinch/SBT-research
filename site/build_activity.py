"""Join the multi-year SBT claimer export to active rows in the balance ZIP."""

import base64
import csv
import gzip
import hashlib
import io
import json
import struct
import zipfile
from collections import Counter
from decimal import Decimal
from pathlib import Path

FINAL = Path(__file__).resolve().parents[1] / "final"
TSV = FINAL / "cohort_wallets_volume_activity.tsv"
OUTPUT = FINAL / "SBT-activity.gz"
BALANCES_SHA = "0da6420123c1d30550f893237b807176814c782e4861aa6214e29b699fb428dc"


def read_activity():
    by_address = {}
    with TSV.open(encoding="utf-8-sig", newline="") as f:
        rows = csv.reader(f, delimiter="\t")
        assert next(rows) == [
            "Адрес",
            "Объём (TON)",
            "Транзакции",
            "Активные дни",
            "Исходящие (TON)",
            "Входящие (TON)",
        ]
        for address, total, txs, days, sent, received in rows:
            wc, account = address.split(":")
            key = bytes([int(wc) % 256]) + bytes.fromhex(account)
            assert len(key) == 33 and key not in by_address
            assert Decimal(sent) + Decimal(received) == Decimal(total)
            assert 0 < int(days) <= int(txs)
            # Retain decimal strings. Some volumes exceed JS safe integers in nanoTON.
            for amount in [total, sent, received]:
                nanos = Decimal(amount) * 10**9
                assert nanos == int(nanos) and nanos >= 0
            by_address[key] = [total, int(txs), int(days), sent, received]
    assert len(by_address) == 78291
    assert sum(row[1] for row in by_address.values()) == 58884869
    return by_address


def joined_rows():
    activity = read_activity()
    with zipfile.ZipFile(FINAL / "SBT-balances.zip") as z:
        data = z.read("csbt-balances.csv")
    assert hashlib.sha256(data).hexdigest() == BALANCES_SHA
    with gzip.open(FINAL / "SBT-metrics.gz") as f:
        chain = f.read(2038331 * 4)[2038331 * 2 :]
    rows = []
    index = onchain = 0
    statuses = Counter()
    for row in csv.DictReader(io.TextIOWrapper(io.BytesIO(data), encoding="utf8")):
        key = base64.urlsafe_b64decode(row["address"])[1:34]
        status = row["status_v3"]
        values = activity.pop(key, None)
        if values:
            statuses[status] += 1
            if status == "active":
                rows.append([index, *values])
                onchain += bool(struct.unpack_from("<H", chain, index * 2)[0] & 32767)
        if status == "active":
            index += 1
    assert statuses == {"active": 78267, "nonexist": 1, "uninit": 1}
    assert index == 2038331 and onchain == 78250 and len(activity) == 22
    return rows


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    payload = json.dumps(joined_rows(), separators=(",", ":")).encode()
    data = gzip.compress(payload, compresslevel=6, mtime=0)
    OUTPUT.write_bytes(data)
    print(OUTPUT.name, len(data), hashlib.sha256(data).hexdigest())
