# -*- coding: utf-8 -*-
"""trends.py — 領域趨勢頁的話題聲量：純規則，同輸入同輸出。

規格見 references/trends.md，參數在 _config/trends.yaml。改這裡之前先改規格（紅線 9）。

單位是「每千則標題裡有幾則提到」。分母用同一週抓到的全部標題，所以漏抓一天不會
被看成退燒；只數則數的話，抓取鏈壞兩天，每個話題都會一起往下掉。

日期用 `first_observed_at` 的 **UTC** 日：夜班在台北午夜跑，那一班的 UTC 日
正好是台北剛結束的那一天。
"""
from __future__ import annotations

import html
import json
import math
import re
from collections import Counter
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import urlsplit

import yaml

from . import clock, corpus
from .quality import parse_dt

UP, DOWN, SPIKE, FLAT = "up", "down", "spike", "flat"
STATE_LABEL = {UP: "變多", DOWN: "變少", SPIKE: "衝高後回落", FLAT: "沒有明顯變化"}
_KEYS = ("window_weeks", "baseline_weeks", "recent_weeks", "change_z", "settled_ratio",
         "low_week_ratio", "note_days", "sources", "ai_pattern", "topics")
_WORD = re.compile(r"[A-Za-z][A-Za-z0-9.\-]{3,}")
SETTLED_WEEKS = 2       # 「已經回落」看最近幾週


def _day(text):
    """YYYY-MM-DD → date，認不得就 None。"""
    try:
        return date.fromisoformat(str(text or ""))
    except ValueError:
        return None


def is_web_url(url) -> bool:
    """有主機名的 http(s) 才能變成頁面上的連結。網址來自外部 feed。"""
    try:
        u = urlsplit(str(url or ""))
    except ValueError:
        return False
    return u.scheme in ("http", "https") and bool(u.netloc)


def load_config(vault: Path) -> dict:
    """讀設定。缺鍵就丟錯：塞預設值會讓頁面照常產生、數字卻不是設定檔說的那一套。"""
    path = Path(vault) / "_config" / "trends.yaml"
    cfg = yaml.safe_load(path.read_text("utf-8")) or {}
    missing = [k for k in _KEYS if not cfg.get(k)]
    if missing:
        raise ValueError(f"{path} 缺 {missing}")
    if cfg["baseline_weeks"] + cfg["recent_weeks"] > cfg["window_weeks"]:
        raise ValueError(f"{path} 基準 {cfg['baseline_weeks']} 週加最近 {cfg['recent_weeks']} 週"
                         f"超過窗口 {cfg['window_weeks']} 週，兩段會重疊")
    for t in cfg["topics"]:
        n = t.get("note") or {}
        for d in ([n.get("written")] if n else []) + [m.get("date") for m in n.get("marks") or []]:
            if not isinstance(d, str) or _day(d) is None:
                raise ValueError(f"{path} 的 {t['name']}：註記日期 {d!r} 要寫成加引號的 'YYYY-MM-DD'")
    names = [t["name"] for t in cfg["topics"]]
    if len(set(names)) != len(names):
        raise ValueError(f"{path} 話題名稱重複")
    return cfg


def load_titles(vault: Path, sources) -> list[dict]:
    """→ 每個網址第一次出現的那一列 {day, title, url, source}，依日期、網址排序。

    `_corpus/<日>/` 是當天看到的清單，同一則會每天再出現，所以依網址去重。
    `backfill` 是新接來源時一次撈回來的舊貨，不代表那一週的討論，不算。
    """
    wanted, seen = set(sources), {}
    root = Path(vault) / "_corpus"
    for day in corpus.corpus_days(Path(vault)):
        for sid in sorted(wanted):
            fp = root / day / f"{sid}.jsonl"
            if not fp.exists():
                continue
            for ln in fp.read_text("utf-8").splitlines():
                if not ln.strip():
                    continue
                try:
                    r = json.loads(ln)
                except ValueError:
                    continue            # 半行寫入，跟 lib/corpus.observed 同一個處理
                key = r.get("url_canonical") or r.get("url")
                if key:
                    seen.setdefault(key, r)
    rows = []
    for key, r in seen.items():
        d = clock.utc_date(parse_dt(r.get("first_observed_at") or ""))
        if d is None or r.get("backfill"):
            continue
        url = r.get("url") or key
        if not is_web_url(url):
            continue
        rows.append({"day": d, "title": html.unescape(r.get("title") or ""), "url": url,
                     "source": r["source_id"]})
    return sorted(rows, key=lambda x: (x["day"], x["url"]))


def _rate(n, total):
    return 1000 * n / total if total else 0.0


def z_score(a, na, b, nb) -> float:
    """b/nb 比 a/na 高多少個標準誤。兩邊有一邊沒資料、或整體是 0 就回 0。"""
    if not na or not nb:
        return 0.0
    p = (a + b) / (na + nb)
    if p in (0, 1):
        return 0.0
    return (b / nb - a / na) / math.sqrt(p * (1 - p) * (1 / na + 1 / nb))


def classify(counts, totals, cfg) -> dict:
    """→ {state, z, base, recent}。base／recent 是每千則的則數。"""
    b, r = cfg["baseline_weeks"], cfg["recent_weeks"]
    bn, bt = sum(counts[:b]), sum(totals[:b])
    rn, rt = sum(counts[-r:]), sum(totals[-r:])
    base, recent, z = _rate(bn, bt), _rate(rn, rt), z_score(bn, bt, rn, rt)
    state = FLAT
    if z <= -cfg["change_z"]:
        state = DOWN
    elif z >= cfg["change_z"]:
        state = UP
        peak = max(_rate(c, t) for c, t in zip(counts, totals))
        last = _rate(sum(counts[-SETTLED_WEEKS:]), sum(totals[-SETTLED_WEEKS:]))
        if last - base < cfg["settled_ratio"] * (peak - base):
            state = SPIKE
    return {"state": state, "z": z, "base": base, "recent": recent}


def headlines(rows, limit=2) -> list[dict]:
    """那一週最能代表大家在講什麼的標題：跟同週其他標題共用的字越多越前面，每個來源最多一則。"""
    words = [{w.lower() for w in _WORD.findall(r["title"])} for r in rows]
    df = Counter(w for ws in words for w in ws)
    scored = sorted(((-sum(df[w] - 1 for w in ws) / max(1, len(ws)), r["day"], r["url"], r)
                     for ws, r in zip(words, rows)), key=lambda x: x[:3])
    out, used = [], set()
    for *_, r in scored:
        if r["source"] not in used:
            used.add(r["source"])
            out.append(r)
        if len(out) == limit:
            break
    return out


def _note(topic, days, today, cfg):
    """人寫的那句話只在寫下後 note_days 天內、而且標的日期都還在圖上時才用（`fresh`）。

    過期後只收掉那句話：高峰標註講的是已經發生的事，還在圖上的連同原文留著。

    `written` 是台北日、`today` 是語料最後一天的隔天（UTC），台北早上寫的當下可能還差一天，所以容許早一天。
    """
    n = topic.get("note")
    if not n:
        return None
    age = (today - date.fromisoformat(n["written"])).days
    marks = [dict(m, day=date.fromisoformat(m["date"])) for m in n.get("marks") or []]
    shown = [m for m in marks if days[0] <= m["day"] <= days[1]]
    fresh = -1 <= age <= cfg["note_days"] and shown == marks
    if age < -1 or not (fresh or shown):
        return None
    return dict(n, marks=shown, fresh=fresh)


def build(vault: Path) -> dict:
    """→ 整頁要畫的東西。**不看時鐘**：算到最後一個有語料的日子，同一份資料哪天重跑都一樣。

    兩種情況回 {"ready": False}，不硬判：
    - 語料不夠 window_weeks 週。拿短的窗口充數，基準變短，每個話題都會看起來在變。
    - 最近 recent_weeks 週裡有整週一則都沒抓到。那一週的聲量不是 0，是不知道。
    """
    cfg = load_config(vault)
    n, days = cfg["window_weeks"], corpus.corpus_days(Path(vault))
    rows = load_titles(vault, cfg["sources"])
    if not days or not rows:
        return {"ready": False, "weeks": n}
    today = date.fromisoformat(days[-1]) + timedelta(days=1)
    end = today - timedelta(days=today.weekday())           # 還沒過完的那一週的週一，不含
    start = end - timedelta(weeks=n)
    if rows[0]["day"] > start:
        return {"ready": False, "weeks": n}
    rows = [dict(r, week=(r["day"] - start).days // 7) for r in rows if start <= r["day"] < end]
    totals = [0] * n
    for r in rows:
        totals[r["week"]] += 1
    if not all(totals[-cfg["recent_weeks"]:]):
        return {"ready": False, "weeks": n, "gap": True}
    median = sorted(totals)[n // 2]
    ai = re.compile(cfg["ai_pattern"])
    topics = []
    for t in cfg["topics"]:
        pat = re.compile(t["pattern"], re.I)
        hits = [r for r in rows if pat.search(r["title"])
                and (not t.get("needs_ai") or ai.search(r["title"]))]
        counts = [0] * n
        for r in hits:
            counts[r["week"]] += 1
        rates = [_rate(c, w) for c, w in zip(counts, totals)]
        peak = max(range(n), key=lambda i: (rates[i], -i))
        topics.append({"name": t["name"], "counts": counts, "rates": rates, "peak": peak,
                       "line": [_rate(sum(counts[i - 3:i + 1]), sum(totals[i - 3:i + 1]))
                                for i in range(3, n)],
                       "headlines": headlines([r for r in hits if r["week"] == peak]),
                       "note": _note(t, (start, end - timedelta(days=1)), today, cfg),
                       **classify(counts, totals, cfg)})
    have = {r["day"] for r in rows}
    return {"ready": True, "start": start, "end": end - timedelta(days=1), "weeks": n,
            "baseline_end": start + timedelta(weeks=cfg["baseline_weeks"], days=-1),
            "totals": totals, "low": [w < cfg["low_week_ratio"] * median for w in totals],
            "titles": len(rows), "missing_days": n * 7 - len(have), "topics": topics}


_NUM = "零一二三四五六七八九"


def drop_text(share: float) -> str:
    """0.37 → 近四成；0.42 → 四成多；0.40 → 四成。"""
    tenth = share * 10
    near = min(9, max(1, round(tenth)))
    if tenth < near - 0.05:
        return f"近{_NUM[near]}成"
    return f"{_NUM[near]}成" + ("多" if tenth > near + 0.05 else "")


def change_text(t, first=True) -> str:
    """一個話題的變化寫成一句，第二句起省掉「的討論」。基準是 0 就沒有倍數可講。"""
    who = t["name"] + (" " if t["name"][-1].isascii() else "") + ("的討論" if first else "")
    if t["state"] == DOWN:
        return f"{who}少了{drop_text(1 - t['recent'] / t['base'])}"
    if not t["base"]:
        return f"{who}從沒有變成有"
    ratio = t["recent"] / t["base"]
    if ratio >= 3:
        return f"{who}是原本的 {int(ratio)} 倍"
    if ratio >= 2:
        return f"{who}多了一倍" + ("多" if ratio >= 2.1 else "")
    return f"{who}多了{drop_text(ratio - 1)}"


def headline(topics) -> str:
    """頁首那一句：變少與變多各取最明顯的一個。衝高後回落不進這一句。"""
    parts = []
    for state in (DOWN, UP):
        pool = sorted((t for t in topics if t["state"] == state), key=lambda t: (-abs(t["z"]), t["name"]))
        if pool:
            parts.append(change_text(pool[0], first=not parts))
    return "，".join(parts) if parts else "這幾個月沒有話題明顯變多或變少"


# ─────────────── 三件正在推進的事 ───────────────
CHARTS = ("lanes", "bars", "stages")
_THREAD_KEYS = ("id", "title", "chart", "caption", "written", "nodes", "why", "now", "unknown", "asking", "source")


def _usable(event) -> bool:
    """節點要有認得出的日期與能點的原文。壞一格就略過那一件，不丟例外：渲染一停，整晚的 commit 跟著停。"""
    ev = (event or {}).get("evidence") or [{}]
    return bool(event) and _day(event.get("date_display")) is not None and is_web_url(ev[0].get("url"))


def load_threads(vault: Path, events) -> tuple[list[dict], list[str]]:
    """→ (可以畫的, 不能畫的理由)。節點的日期與原文連結從已發布事件取；
    節點自己寫了 `date` 的用它（官網印的日期跟 RSS 不同）。

    有一個節點的事件不在已發布清單裡（被撤下、改了 id），那一件整件不畫、把理由
    回給呼叫端印出來。少一個點照畫的話，「間隔從 87 天縮到 46 天」這種標題會對不上圖。
    設定檔本身寫錯（缺欄位、認不得的圖）直接丟錯：那是人改壞的，要在 PR 就紅。
    """
    path = Path(vault) / "_config" / "trend-threads.yaml"
    by_id = {e["id"]: e for e in events}
    ok, skipped = [], []
    for t in (yaml.safe_load(path.read_text("utf-8")) or {}).get("threads") or []:
        missing = [k for k in _THREAD_KEYS if not t.get(k)]
        if missing or t["chart"] not in CHARTS:
            raise ValueError(f"{path} 的 {t.get('id')}：缺 {missing}、chart={t.get('chart')!r}")
        gone = [n["event"] for n in t["nodes"]
                if not _usable(by_id.get(n["event"]))]
        if gone:
            skipped.append(f"{t['id']}：{'、'.join(gone)} 不在已發布事件裡，或沒有日期、原文")
            continue
        nodes = []
        for n in t["nodes"]:
            e = by_id[n["event"]]
            nodes.append(dict(n, day=date.fromisoformat(n.get("date") or e["date_display"]), slug=e["slug"],
                              url=e["evidence"][0]["url"]))
        ok.append(dict(t, nodes=sorted(nodes, key=lambda n: n["day"])))
    return ok, skipped


def lane_gaps(thread, lane) -> list[int]:
    """同一道上相鄰兩個節點隔幾天。圖上的數字與標題都對這一份。"""
    days = [n["day"] for n in thread["nodes"] if n.get("lane") == lane]
    return [(b - a).days for a, b in zip(days, days[1:])]
