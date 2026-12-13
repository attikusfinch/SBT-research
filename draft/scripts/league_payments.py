"""Reproduce the four public TON ledgers and daily USD estimates. Python 3.10+, requests.

Run with --refresh to query TON Center and CoinMarketCap, or without arguments
to validate the committed CSVs and recompute the daily summary offline.
"""
import argparse
import csv
import time
from collections import defaultdict
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

import requests
from normie_payments import SENDERS, COMMENT, hex_hash

OUT = Path(__file__).resolve().parents[2] / "final"
PRICES = ("https://api.coinmarketcap.com/data-api/v3/cryptocurrency/historical"
          "?id=11419&convertId=2781&timeStart=1710892800&timeEnd=1736553600")
PILOT = (
    "0:1AA5783864F2599C59EC415D658C6D7F2B50504E0D3C733762E279701E980A27",
    "0:2BBF2F79B12DC70C8E539638B446E568E0EEA489BA483C5A601207EF33B6BC68",
    "0:B2444C06C2E8404A09721802D5E1D9DA600C694A7C6E1FF2CC8F296E4459C75A",
    "0:BD04FE6DB8A379CBD7ECDF485E807D8DAE748004BB7790F1BB0AE30976208F0A",
    "0:F3602F173DE6E7B1927E0B89E4D30A80AD0629841626B98A760FCC30AC9B18E2",
)
# The New Year batch has empty payloads. Its attribution is inferred from the
# shared distributor, date and 5,962 recipients (https://t.me/gram/1777).
CAMPAIGNS = {
    "Junior-Pilot": (PILOT, ["03-22", "03-28"], "Thank You Open League Believers.", 1742, 1737),
    "Degen": ([SENDERS[1]], ["11-11"], "Bravo, Degens! The Open League", 2378, 1962),
    "Normie": (SENDERS, ["11-19", "11-20"], COMMENT, 20094, 20094),
    "New-Year": ([SENDERS[1]], ["12-25"], None, 5962, 5962),
}
FIELDS = ["sent_utc", "ton", "recipient", "sender", "sending_tx", "receiving_tx", "message_hash"]
SUMMARY = OUT / "Payments-by-day.csv"


def messages(session, sender, days, comment):
    def midnight(day):
        return int(datetime.fromisoformat("2024-" + day).replace(tzinfo=timezone.utc).timestamp())

    offset = 0
    while True:
        params = dict(source=sender, start_utime=midnight(days[0]), end_utime=midnight(days[-1])+86399,
                      limit=1000, sort="asc", offset=offset)
        for attempt in range(5):
            time.sleep(1.2 * 2**attempt)
            response = session.get("https://toncenter.com/api/v3/messages", params=params, timeout=45)
            if response.status_code not in (429, 500, 502, 503, 504):
                break
        response.raise_for_status()
        batch = response.json()["messages"]
        for m in batch:
            content = (m.get("message_content") or {}).get("decoded") or {}
            if comment is None:
                if content.get("@type") != "empty_cell":
                    continue
            elif content.get("comment") != comment:
                continue
            assert not m["bounced"] and m["source"] == sender and int(m["value"]) > 0
            stamp = datetime.fromtimestamp(int(m["created_at"]), timezone.utc).isoformat()
            amount = Decimal(m["value"]) / 10**9
            assert amount == amount.quantize(Decimal(".01"))
            yield int(m["created_lt"]), [stamp, format(amount, ".2f"), m["destination"], sender,
                                        hex_hash(m["out_msg_tx_hash"]), hex_hash(m["in_msg_tx_hash"]),
                                        hex_hash(m["hash"])]
        if len(batch) < 1000:
            return
        offset += len(batch)


def write(path, header, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def main(refresh):
    session = requests.Session()
    if refresh:
        response = session.get(PRICES, timeout=40)
        response.raise_for_status()
        data = response.json(parse_float=Decimal)["data"]
        assert int(data["id"]) == 11419
        rates = {r["timeClose"][:10]: r["quote"]["close"] for r in data["quotes"]
                 if str(r["quote"]["name"]) == "2781"}
    else:
        with SUMMARY.open(encoding="utf8") as f:
            rates = {r["day_utc"]: Decimal(r["usd_close"]) for r in csv.DictReader(f)}

    totals = []
    unique = set()
    ledgers = {}
    for key, (senders, days, comment, count, wallets) in CAMPAIGNS.items():
        path = OUT / (key + "-payments.csv")
        if refresh:
            rows = [row for _, row in sorted(pair for a in senders for pair in messages(session, a, days, comment))]
        else:
            with path.open(encoding="utf8") as f:
                reader = csv.reader(f)
                assert next(reader) == FIELDS
                rows = list(reader)
        assert len(rows) == len({r[6] for r in rows}) == len({r[5] for r in rows}) == count
        assert len({r[2] for r in rows}) == wallets
        assert {r[3] for r in rows} == set(senders)
        assert {r[0][:10] for r in rows} == {"2024-" + d for d in days}
        if key == "New-Year":
            assert len({r[4] for r in rows}) == 24
        unique.update(r[2] for r in rows)
        ledgers[path] = rows
        by_day = defaultdict(list)
        for r in rows:
            by_day[r[0][:10]].append(r)
        for day, batch in sorted(by_day.items()):
            amount = sum(Decimal(r[1]) for r in batch)
            totals.append([key, day, len(batch), len({r[2] for r in batch}), amount,
                           rates[day], amount * rates[day]])
    assert len(unique) == 25062
    assert sum(r[4] for r in totals) == Decimal("488699.02")
    if refresh:
        for path, rows in ledgers.items():
            write(path, FIELDS, rows)
    write(SUMMARY, ["campaign", "day_utc", "transfers", "addresses", "ton", "usd_close", "estimated_usd"], totals)
    print("Distinct recipients:", len(unique), "USD:", sum(r[6] for r in totals))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--refresh", action="store_true")
    main(parser.parse_args().refresh)
