"""Rebuild PROOF.md, the offline comparison page, checksums and archive."""
from pathlib import Path
from html import escape
from hashlib import sha256
from urllib.parse import quote
import json
import re
import zipfile

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "archive"
SRC = ARCHIVE / "sources"
VIDEO = ARCHIVE / "video"
WEB = "https://attikusfinch.github.io/SBT-research/"
REPO = "https://github.com/attikusfinch/SBT-research/"
records = json.loads((SRC / "manifest.json").read_text(encoding="utf8"))["items"]


def write(path, text):
    path.write_bytes((text.rstrip() + "\n").encode("utf8"))


def checksum(path):
    return sha256(path.read_bytes()).hexdigest()


def sources(item):
    """Prefer publisher links even when the archived text came from a mirror."""
    other = item["other_sources"].copy()
    url = item["source"]
    if item["type"] == "blog":
        yield "TON Blog", other.pop("TON Blog")
        yield "Wayback" if "web.archive.org" in url else "GramNews", url
    else:
        channel = {"pdf": "Google", "profile": "X", "x": "X"}.get(item["type"])
        if item["type"] == "proposal":
            channel = "TON.Vote"
        yield channel or item["type"].title(), url
    yield from other.items()


def groups():
    for key, heading in [
        ("pdf", "PDF"), ("proposal", "TON.Vote"), ("video", "Видео и расшифровки / Video and transcripts"),
        ("x", "X / Twitter"), ("profile", "Профиль / Profile"),
        ("telegraph", "Telegraph"), ("blog", "TON Blog"), ("telegram", "Telegram")
    ]:
        rows = []
        if key == "video":
            for line in (VIDEO / "README.md").read_text(encoding="utf8").splitlines():
                if not line.startswith("| ["):
                    continue
                (title, video), *links = re.findall(r"\[([^\]]+)\]\(([^)]+)\)", line)
                rows.append((title, links, [("MP4", VIDEO / video)]))
                if video == "gateway.mp4":
                    for language in ("en", "ru"):
                        rows.append(("Gateway · " + language.upper(), links, [
                            ("VTT", VIDEO / f"gateway-{language}.vtt"),
                            ("TXT", ROOT / "final" / f"Gateway-{language.upper()}.txt"),
                        ]))
                    rows.append(("Gateway · Обложка / Poster", links, [("JPG", VIDEO / "gateway.jpg")]))
        else:
            for r in records:
                if r["type"] != key:
                    continue
                date = (r.get("published") or r["captured"])[:10]
                title = " ".join(r["title"].split())
                if key == "telegram":
                    title = r["source"].split("t.me/")[1] + " · " + title
                if key in ("x", "profile"):
                    title = r["author"] + " · " + title
                local = [("PDF" if key == "pdf" else "HTML", SRC / r["file"])]
                local.extend((f"IMG {i}", SRC / p) for i, p in enumerate(r["images"], 1))
                if key == "proposal":
                    local = [("TXT", SRC / r["file"]), ("JSON", SRC / r["state_file"])]
                    if checksum(local[1][1]) != r["state_sha256"]:
                        raise ValueError("Contract state does not match manifest")
                if key in ("pdf", "proposal") and checksum(local[0][1]) != r["sha256"]:
                    raise ValueError("Document does not match manifest")
                rows.append((date + " · " + title, list(sources(r)), local))
        yield key, heading, rows


def link(label, url, html):
    if html:
        return f'<a href="{escape(url)}" target="_blank" rel="noopener noreferrer">{escape(label)}</a>'
    return f"[{label}]({quote(url, safe=':/?=&%#+,')})"


def table():
    md = [
        "# PROOF · Сверка источников / Compare sources", "",
        f"[Сверить на сайте]({WEB}archive/sources/proof.html) · [Хронология]({WEB}timeline.html?lang=ru) · [Архив ZIP]({WEB}archive/sources.zip)",
        "", "Откройте оригинал у автора и копию с GitHub Pages. Ссылка на файл в репозитории находится рядом. "
        "Недоступные оригиналы сохранены в списке для проверки адресов. Для изображений указан пост или статья, где они опубликованы. "
        "Даты приведены по UTC. Для профиля указана дата снимка.",
        "", "PDF сохранены без изменений. В TON.Vote доступны английский текст предложения и состояние контракта. HTML содержит текст и доступные иллюстрации без скриптов платформ. "
        "Видео перекодированы. Субтитры и переводы подготовлены по записи выступления.",
        "", "Compare the publisher’s link with the archived copy. Images link back to their source publication. "
        "PDFs retain their original bytes. TON.Vote includes the English proposal and contract state. HTML is sanitized and video is transcoded. "
        "The profile date is the capture date. All dates use UTC.",
        "", "[Статьи и посты · SHA-256](archive/sources/SHA256SUMS) · [Видео · SHA-256](archive/video/SHA256SUMS) · [JSON](archive/sources/manifest.json)",
    ]
    sections = []
    nav = []
    included = set()
    for key, heading, rows in groups():
        md.extend(["", "## " + heading, "", "| Материал / Item | Источник / Original | Копия / Copy |", "|---|---|---|"])
        nav.append(f'<a href="#{key}">{heading.split(" / ")[0]} · {len(rows)}</a>')
        sections.append(f'<section id="{key}"><h2>{heading}</h2>')
        for title, refs, copies in rows:
            if not refs or not all(url.startswith(("https://", "http://")) for _, url in refs):
                raise ValueError(title)
            columns = []
            for html in (False, True):
                original = " · ".join(link(label, url, html) for label, url in refs)
                local = []
                for label, path in copies:
                    if not path.is_file():
                        raise FileNotFoundError(path)
                    included.add(path)
                    rel = path.relative_to(ROOT).as_posix()
                    href = path.relative_to(SRC).as_posix() if html and path.is_relative_to(SRC) else WEB + rel
                    local.append(link(label, href, html))
                local.append(link("GitHub", REPO + "blob/main/" + copies[0][1].relative_to(ROOT).as_posix(), html))
                columns.append((original, " · ".join(local)))
            safe = re.sub(r"([\\|\[\]*_\x60<>])", r"\\\1", title)
            md.append(f"| {safe} | {columns[0][0]} | {columns[0][1]} |")
            sections.append(f'<div class="item"><b>{escape(title)}</b><div><small>Оригинал / Original</small>{columns[1][0]}</div>'
                            f'<div><small>Копия / Copy</small>{columns[1][1]}</div></div>')
        sections.append('</section>')
    for folder in (SRC, VIDEO):
        for p in folder.rglob("*"):
            if p.is_file() and p.name not in {"README.md", "SHA256SUMS", "proof.html", "index.html", "manifest.json", "archive.css"} and p not in included:
                raise ValueError(f"Unlisted file: {p}")
    report = next(r for r in records if "archive_digest_sha1_base32" in r)
    md.extend(["", "## TON in 2024 · SHA-256", "", "\x60" + report["sha256"] + "\x60", "",
               "Контрольная сумма оригинала в Wayback Machine (SHA-1, Base32) — \x60" + report["archive_digest_sha1_base32"] + "\x60."])
    write(ROOT / "PROOF.md", "\n".join(md))
    write(SRC / "proof.html", f"""<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer"><meta name="robots" content="noindex">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'self' file:; base-uri 'none'">
<title>Сверить источники · SBT Research</title><link rel="stylesheet" href="archive.css"></head>
<body><header><a href="index.html">SBT Research</a><a href="{WEB}timeline.html?lang=ru">Хронология / Timeline</a>
<a href="{REPO}blob/main/PROOF.md">PROOF.md ↗</a></header>
<main><h1>Сверить источники<br><span lang="en">Compare sources</span></h1>
<p>Откройте оригинал и копию в соседних вкладках. Если оригинал удалён, выберите копию или снимок Wayback.
PDF сохранены без изменений. В TON.Vote доступны английский текст предложения и состояние контракта. В HTML убраны скрипты, видео перекодированы. IMG ведёт к иллюстрациям из публикации.</p>
<p lang="en">Open the original and the copy side by side. Use a mirror if the original is unavailable.
PDFs are unchanged. TON.Vote includes the English proposal and contract state. HTML is sanitized and video is transcoded. IMG opens images from each publication.</p>
<nav class="jump">{''.join(nav)}</nav>
{''.join(sections)}
</main><footer><a href="index.html">Архив / Archive</a><a href="manifest.json">JSON</a><a href="SHA256SUMS">SHA-256</a>
<a href="{WEB}archive/sources.zip">ZIP ↓</a></footer></body></html>""")
    print(f"Verified {len(included)} archived files")


def package():
    for folder in (SRC, VIDEO):
        files = [p for p in sorted(folder.rglob("*")) if p.is_file() and p.name not in {"SHA256SUMS", "README.md"}]
        write(folder / "SHA256SUMS", "\n".join(f"{checksum(p)}  {p.relative_to(folder).as_posix()}" for p in files))
    with zipfile.ZipFile(ARCHIVE / "sources.zip", "w") as out:
        for path in sorted(SRC.rglob("*")):
            if path.is_file():
                info = zipfile.ZipInfo(path.relative_to(SRC).as_posix())
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                out.writestr(info, path.read_bytes(), compress_type=zipfile.ZIP_DEFLATED)


if __name__ == "__main__":
    table()
    package()
