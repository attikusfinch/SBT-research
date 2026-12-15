"""Offline consistency checks for the merged registry, explorer and payment exports."""

import csv
import gzip
import hashlib
import json
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

import numpy as np

if __package__:
    from .build_history import verify as verify_history
    from .build_activity import joined_rows
    from .build_wallet_states import verify as verify_states
else:
    from build_history import verify as verify_history
    from build_activity import joined_rows
    from build_wallet_states import verify as verify_states

root = Path(__file__).resolve().parent
final = root.parent / "final"


def rows(name):
    with (final / name).open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def check_wallets():
    worker = (root / "wallet-worker.js").read_text(encoding="utf8")
    for name in ("SBT-balances.zip", "SBT-metrics.gz", "SBT-history.gz", "SBT-walletStates.gz"):
        assert hashlib.sha256((final / name).read_bytes()).hexdigest() in worker
    n = 2_038_331
    payload = gzip.decompress((final / "SBT-metrics.gz").read_bytes())
    registry = np.frombuffer(payload, "<u2", n)
    flags = np.frombuffer(payload, "<u2", n, n * 2)
    synthetic = flags >= 32768
    chain = (flags & 32767) > 0
    assert registry.min() > 0
    assert (synthetic | chain).all()
    assert (synthetic.sum(), chain.sum(), (chain & synthetic).sum()) == (
        2002567,
        78269,
        42505,
    )
    history = json.loads(payload[n * 4 :])
    assert len(history) == len({r[0] for r in history}) == 60845
    assert all(
        0 <= i < n and 0 <= days <= min(365, ops) and peers >= 0 and 0 <= amount < 2**53
        for i, amount, ops, days, peers in history
    )
    assert sum(r[1] > 100 * 10**9 for r in history) == 4017
    activity = json.loads(gzip.decompress((final / "SBT-activity.gz").read_bytes()))
    assert activity == joined_rows()
    assert len({r[0] for r in activity}) == 78267
    assert sum(r[2] for r in activity) == 58879551
    assert sum(Decimal(r[1]) for r in activity) == Decimal("453497603.942361196")
    verify_states()
    verify_history()
    print("Wallet data, yearly histories and multi-year activity OK")


def check_exports():
    with (final / "SBT-collections.csv").open(encoding="utf-8-sig") as f:
        catalog = list(csv.reader(f))[1:]
    assert len(catalog) == len({r[1] for r in catalog}) == 3811
    assert all(int(r[11]) - int(r[10]) == int(r[15]) for r in catalog)
    assert [sum(int(row[i]) for row in catalog) for i in (2, 4, 6, 7, 8, 15)] == [
        18365202,
        225794,
        256,
        18365458,
        226432,
        18166809,
    ]
    batches = list(rows("TON-batches.csv"))
    assert len(batches) == len({r["sending_tx"] for r in batches}) == 124
    by_tx = defaultdict(list)
    for campaign in {r["campaign"] for r in batches}:
        for r in rows(campaign + "-payments.csv"):
            by_tx[r["sending_tx"]].append(r)
    for batch in batches:
        group = by_tx[batch["sending_tx"]]
        assert len(group) == int(batch["transfers"])
        assert sum(Decimal(r["ton"]) for r in group) == Decimal(batch["ton"])
        assert batch["sample_message_hash"] in {r["message_hash"] for r in group}
    assert sum(map(len, by_tx.values())) == 30176
    assert sum(Decimal(r["ton"]) for r in batches) == Decimal("488699.02")
    candidates = list(rows("Late-Night-DeFi-candidates.csv"))
    assert len({r["message_hash"] for r in candidates}) == len(candidates) == 7147
    assert len({r["sender"] for r in candidates}) == 1
    assert not by_tx.keys() & {r["batch_tx"] for r in candidates}
    for symbol, recipients, amounts in [
        ("USDT", 1571, {"12": 1334, "100": 210, "500": 25, "1000": 3}),
        ("TON", 3450, {"1.37": 5317, "3.3": 146, "13.74": 109, "219.78": 3}),
    ]:
        group = [r for r in candidates if r["asset"] == symbol]
        assert len({r["recipient"] for r in group}) == recipients
        assert Counter(r["amount"] for r in group) == amounts
    print("Collections, campaign totals and candidate transfers OK")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    check_wallets()
    check_exports()
