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
LINK_RE = re.compile(r"\[([^\[\]]+)\]\((https://(?:[^\s()]|\([^\s()]*\))+)\)")
SLUG_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
# 一般人的貼文不放連結、不放帳號（規格〈引用一般人的話〉）。
# 前面的邊界只看 ASCII：`\w` 認得中文，「見threads.com/…」「是@someone」會整個漏掉。
_HOST = (r"(?:[A-Za-z0-9-]+\.)*(?:threads\.(?:com|net)|instagram\.com|facebook\.com|fb\.com"
         r"|x\.com|twitter\.com)")
SOCIAL_RE = re.compile(rf"https?://{_HOST}\b|(?<![A-Za-z0-9.-]){_HOST}/\S", re.I)
HANDLE_RE = re.compile(r"(?<![A-Za-z0-9._%+-])[@＠](?![a-z0-9~-][a-z0-9._~-]*/[a-z0-9])\w")
# 內文只認段落與連結。開頭的記號逐行看；行內的記號要成對才算（規格〈一篇長這樣〉）。
LINE_MD_RE = re.compile(r"^\s*(?:#{1,6}\s|>|[-*+]\s|\d+[.)]\s|\||```|~~~|([-*_=])\1{2,}\s*$)", re.M)
INLINE_MD_RE = re.compile(
    r"`[^`]+`|~~[^~]+~~|\]\("
    r"|(?<![A-Za-z0-9*])(\*{1,3})(?=[^\s*])[^*]*(?<=[^\s*])\1(?![A-Za-z0-9*])"
    r"|(?<![A-Za-z0-9_])(_{1,3})(?=[^\s_])[^_]*(?<=[^\s_])\2(?![A-Za-z0-9_])")
BARE_URL_RE = re.compile(r"https?://|(?<![A-Za-z0-9.-])www\.[a-z0-9]", re.I)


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

    blocks = [b.strip() for b in re.split(r"\n\s*\n", body) if b.strip()]
    if not blocks:
        raise ValueError(f"{name}：內文是空的")
    c["paras"], c["links"] = [], []
    for n, block in enumerate(blocks, 1):
        if "![" in block:
            raise ValueError(f"{name}：第 {n} 段有圖片，內文只認段落與連結")
        rest = LINK_RE.sub(r"\1", block)    # 留下連結文字：裡面的粗體一樣會原樣印出來
        for rx, what in ((LINE_MD_RE, "段落與連結以外的寫法"), (INLINE_MD_RE, "段落與連結以外的寫法"),
                         (BARE_URL_RE, "沒寫成連結的網址")):
            hit = rx.search(rest)
            if hit:
                raise ValueError(f"{name}：第 {n} 段有{what}：{rest[hit.start():hit.start() + 30]!r}")
        block = " ".join(block.split("\n"))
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
