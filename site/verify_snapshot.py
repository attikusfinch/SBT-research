"""Check the publication against the two private research extracts. Python 3.10+."""
import base64
import binascii
import csv
import gzip
import io
import sqlite3
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

FINAL = Path(__file__).resolve().parents[1] / "final"
NEW_YEAR = "EQD-uS9BkGNzZrBKYN-LPKQkGCz2oyIsVQmId4xZhbo4dves"


def check_claims(path):
    with ZipFile(path) as archive:
        with gzip.open(archive.open("wallet-transaction-ledger.csv.gz"), "rt", encoding="utf-8-sig") as stream:
            counts = Counter()
            for row in csv.DictReader(stream):
                counts[row["sender_address"].upper()] += int(row["success_count"])
        with io.TextIOWrapper(archive.open("debits-by-sender.csv"), encoding="utf-8-sig") as stream:
            senders = {row["sender_address"].upper(): int(row["claims"]) for row in csv.DictReader(stream)}
    assert dict(counts) == senders
    assert (len(counts), sum(counts.values()), sum(v >= 2 for v in counts.values())) == (78291, 226594, 27097)

    # The published workbook uses inline strings for addresses and numeric claim counts.
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    with ZipFile(FINAL / "TON-SBT-Data.xlsx") as book:
        sheets = ET.fromstring(book.read("xl/workbook.xml")).find(ns + "sheets")
        assert sheets[10].get("name") == "Все адреса"
        with book.open("xl/worksheets/sheet11.xml") as data:
            for _, row in ET.iterparse(data):
                if row.tag != ns + "row":
                    continue
                if int(row.get("r")) > 3:
                    cells = {c.get("r").rstrip("0123456789"): "".join(c.itertext()) for c in row}
                    assert int(cells.get("D") or 0) == senders.pop(cells["A"].upper(), 0), row.get("r")
                row.clear()
    assert not senders
    print("Claims verified for", len(counts), "senders")


def friendly(address):
    chain, value = address.split(":")
    data = bytes([17, int(chain) % 256]) + bytes.fromhex(value)
    checksum = binascii.crc_hqx(data, 0).to_bytes(2, "big")
    return base64.urlsafe_b64encode(data + checksum).decode()


def collection_ids(blob):
    # The source stores sorted IDs as variable-length unsigned deltas.
    current = delta = shift = 0
    for byte in blob:
        delta |= (byte & 127) << shift
        if byte & 128:
            shift += 7
        else:
            assert delta > 0
            current += delta
            yield current
            delta = shift = 0
    assert shift == 0


def check_new_year(path):
    with (FINAL / "New-Year-payments.csv").open(encoding="utf-8-sig") as stream:
        recipients = {friendly(r["recipient"]) for r in csv.DictReader(stream)}
    assert len(recipients) == 5962
    db = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    db.execute("PRAGMA trusted_schema=OFF")
    (target,) = db.execute("SELECT collection_id FROM collections WHERE address=?", (NEW_YEAR,)).fetchone()
    db.execute("CREATE TEMP TABLE recipients(address TEXT PRIMARY KEY)")
    db.executemany("INSERT INTO recipients VALUES(?)", [(a,) for a in recipients])
    rows = db.execute("""SELECT address,collection_ids FROM owners JOIN recipients USING(address)
                         JOIN owner_collections USING(owner_id)""")
    matched = {a for a, blob in rows if target in collection_ids(blob)}
    db.close()
    assert matched == recipients
    print("New Year recipients found in the badge registry", len(matched))


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 3:
        sys.exit("Run python site/verify_snapshot.py CLAIMS.zip sbt_owner_collections.sqlite without -O")
    check_claims(Path(sys.argv[1]))
    check_new_year(Path(sys.argv[2]))
