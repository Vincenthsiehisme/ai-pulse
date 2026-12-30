# -*- coding: utf-8 -*-
"""columns.py — 專欄文章的讀取與判準。規格 references/column.md。

寫法不合一律丟錯，不跳過：跳過的那一篇會從站上消失，而沒有任何東西會紅。
"""
from __future__ import annotations

import datetime
import re

from lib.notes import parse_note

REQUIRED = ("title", "deck", "slug", "date", "author", "disclosure", "checked_by", "basis", "status")
STATUSES = ("draft", "published")
LINK_RE = re.compile(r"\[([^\[\]]+)\]\((https://[^\s()]+)\)")
SLUG_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
# 一般人的貼文不放連結、不放帳號（規格〈引用一般人的話〉）。
SOCIAL_RE = re.compile(
    r"https?://(?:[\w-]+\.)*(?:threads\.(?:com|net)|instagram\.com|facebook\.com|fb\.com|x\.com|twitter\.com)\b", re.I)
HANDLE_RE = re.compile(r"(?<![\w.])@[A-Za-z0-9_]")
# 內文只認段落與連結，這裡列的是「看起來像其他 Markdown」的開頭與記號。
OTHER_MD_RE = re.compile(r"^(?:#|>|[-*+] |\d+\. |\||```|!\[)|\*\*|`|\]\(")


def parse_column(text, name):
    """一份檔 → dict。`paras` 是段落，每段是 [(文字, 網址或 None), …]。"""
    fm, body = parse_note(text)
    missing = [k for k in REQUIRED if not str(fm.get(k) or "").strip()]
    if missing:
        raise ValueError(f"{name}：frontmatter 缺 {'、'.join(missing)}（references/column.md）")
    c = {k: str(fm[k]).strip() for k in REQUIRED}
    if c["status"] not in STATUSES:
        raise ValueError(f"{name}：status 是 {c['status']!r}，只認 {'／'.join(STATUSES)}")
    try:
        datetime.date.fromisoformat(c["date"])
    except ValueError:
        raise ValueError(f"{name}：date 是 {c['date']!r}，要寫 YYYY-MM-DD") from None
    if not SLUG_RE.fullmatch(c["slug"]):
        raise ValueError(f"{name}：slug 是 {c['slug']!r}，只能有小寫英數與連字號")
    if name != f"{c['date']}-{c['slug']}.md":
        raise ValueError(f"{name}：檔名要是 {c['date']}-{c['slug']}.md")

    whole = "\n".join([*c.values(), body])
    if SOCIAL_RE.search(whole) or HANDLE_RE.search(whole):
        raise ValueError(f"{name}：有社群網站的連結或帳號，一般人的貼文只准改寫")

    blocks = [" ".join(b.split("\n")).strip() for b in re.split(r"\n\s*\n", body) if b.strip()]
    if not blocks:
        raise ValueError(f"{name}：內文是空的")
    c["paras"], c["links"] = [], []
    for n, block in enumerate(blocks, 1):
        if OTHER_MD_RE.search(LINK_RE.sub("", block)):
            raise ValueError(f"{name}：第 {n} 段有段落與連結以外的寫法：{block[:30]}")
        parts, at = [], 0
        for m in LINK_RE.finditer(block):
            parts += [(block[at:m.start()], None), (m.group(1), m.group(2))]
            at = m.end()
            if (m.group(1), m.group(2)) not in c["links"]:
                c["links"].append((m.group(1), m.group(2)))
        parts.append((block[at:], None))
        c["paras"].append([p for p in parts if p[0]])
    return c


def load_columns(vault):
    """`Columns/` 底下已刊出的，新的在前。沒有那個資料夾等於還沒有專欄。"""
    out, seen = [], {}
    for p in sorted((vault / "Columns").glob("*.md")):
        c = parse_column(p.read_text("utf-8"), p.name)
        if c["slug"] in seen:
            raise ValueError(f"{p.name}：slug 跟 {seen[c['slug']]} 重複，網址會互相蓋掉")
        seen[c["slug"]] = p.name
        if c["status"] == "published":
            out.append(c)
    return sorted(out, key=lambda c: (c["date"], c["slug"]), reverse=True)
