"""Rebuild the Open League S6 Normie payment ledger from public TON Center data.

Run with Python 3.10+ from any directory. Requires requests.
Announcement: https://t.me/gram/1695
The senders were identified from holder receipts and their shared funding trail.
Amounts are gross, before fees and any subsequent reverse transfers.
"""
import base64
import csv
import time
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

import requests

SENDERS = (
    "0:2952682B087560448ED6529AD8AC44C8B0789973297A16A34347DD05446C08F1",
    "0:4F1DA8BE13C99A50902E3C46DBDFAE18A62961755F914D0B19C5A060A9FEFBB0",
    "0:A7462B6B2E7B3FAE7E16D5FA7BA9D5BBA679E192EC64226A682D12FCDEB3554E",
)
COMMENT = "Great job, Normies! See you in Season 7"
OUTPUT = Path(__file__).resolve().parents[2] / "final" / "Normie-payments.csv"


def messages(session, source):
    offset = 0
    while True:
        # 18–24 November 2024 UTC, including a margin around the distribution.
        params = dict(source=source, start_utime=1731888000, end_utime=1732492799,
                      limit=1000, sort="asc", offset=offset)
        for attempt in range(5):
            time.sleep(1.2 * 2 ** attempt)
            try:
                response = session.get("https://toncenter.com/api/v3/messages", params=params, timeout=45)
                response.raise_for_status()
                page = response.json()["messages"]
                break
            except requests.RequestException as exc:
                if attempt == 4 or (exc.response is not None and exc.response.status_code in (400, 401, 403)):
                    raise
        for message in page:
            decoded = (message.get("message_content") or {}).get("decoded") or {}
            if decoded.get("comment") == COMMENT:
                assert message["source"] == source and not message["bounced"]
                assert message["in_msg_tx_hash"] and message["out_msg_tx_hash"]
                yield message
        if len(page) < 1000:
            return
        offset += len(page)


def hex_hash(value):
    return base64.b64decode(value).hex()


def main():
    with requests.Session() as session:
        paid = sorted((m for a in SENDERS for m in messages(session, a)),
                      key=lambda m: int(m["created_lt"]))
    assert len(paid) == len({m["hash"] for m in paid}) == len({m["destination"] for m in paid}) == 20094
    assert len({m["in_msg_tx_hash"] for m in paid}) == 20094
    assert sum(int(m["value"]) for m in paid) == 177933300000000
    with OUTPUT.open("w", encoding="utf-8", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["sent_utc", "ton", "recipient", "sender", "sending_tx", "receiving_tx", "message_hash"])
        for m in paid:
            timestamp = datetime.fromtimestamp(int(m["created_at"]), timezone.utc).isoformat()
            out.writerow([timestamp, format(Decimal(m["value"]) / 10**9, ".2f"), m["destination"],
                          m["source"], hex_hash(m["out_msg_tx_hash"]), hex_hash(m["in_msg_tx_hash"]),
                          hex_hash(m["hash"])])
    print(f"{len(paid)} payments written to {OUTPUT}")


if __name__ == "__main__":
    main()
