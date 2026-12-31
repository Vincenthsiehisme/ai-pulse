# -*- coding: utf-8 -*-
"""weekly.py — 本週重點的判準（純函式，確定性，不呼叫模型）。規格 references/weekly.md。

挑哪幾則由模型決定，**擋不擋由這裡決定**。每一條退件規則都有名字，被擋下的理由跟著
結果一起存，不靜靜丟掉。
"""
from __future__ import annotations

import hashlib
import html
import json
import re
from datetime import date, timedelta
from pathlib import Path

import yaml

DIR = "_weekly"
FIELDS = ("title", "happened", "why", "unknown")
OK, NONE, FAILED = "ok", "none", "failed"

# 有字但等於沒有摘要的（Hugging Face 部落格的預設描述）。
EMPTY_SUMMARY = re.compile(r"A Blog post by .{1,60} on Hugging Face\.?")
_URL = re.compile(r"https?://\S+")
SUMMARY_MIN = 25          # 拿掉網址後剩不到這麼多字的，寫不出「發生什麼」


def usable_summary(text) -> str:
    """語料的摘要拿掉 HTML 實體與網址。等於沒有內容的回空字串，那則就只有標題。"""
    s = re.sub(r"\s+", " ", _URL.sub(" ", html.unescape(str(text or "")))).strip(" ,;|")
    return "" if len(s) < SUMMARY_MIN or EMPTY_SUMMARY.fullmatch(s) else s


# 沒看到不等於沒有：寫稿端只看得到摘要，這些話它沒有資格講。
SILENCE = ("沒寫", "沒有寫", "未寫", "沒給", "沒有給", "未給", "沒公布", "沒有公布", "未公布", "沒公開", "沒有公開",
           "未公開", "沒提供", "沒有提供", "未提供", "沒說明", "沒有說明", "未說明", "沒有提到", "未提及", "沒交代",
           "沒有交代", "未交代", "沒揭露", "沒有揭露", "未揭露", "沒有數字", "沒有資料")
# 全稱與第一：來源要有對應的字才准寫。
ABSOLUTE = (
    (re.compile("第一(?:家|個|次|款|間|位)|首(?:家|個|次|度|款)|率先"), re.compile(r"\bfirst\b|首|第一", re.I)),
    (re.compile("唯一|獨家"), re.compile(r"\b(?:only|sole|unique|exclusive(?:ly)?)\b|唯一|獨家", re.I)),
    (re.compile("只有|僅有|只開放|僅限"), re.compile(r"\b(?:only|just|limited|exclusive(?:ly)?|select)\b|只|僅", re.I)),
    (re.compile("所有|全部|全面|每一|每個|任何|一律"), re.compile(r"\b(?:all|every(?:one|body)?|any(?:one)?|each|entire|full(?:y)?)\b|所有|全部|每|任何", re.I)),
    (re.compile("史上|前所未有"), re.compile(r"\b(?:ever|unprecedented|history|record)\b|史上|前所未有", re.I)),
)
_NUM = re.compile(r"(\d+(?:\.\d+)?)\s*(萬億|兆|億|萬|千|trillion|billion|million|thousand|[kKMBT](?![A-Za-z]))?")
_SCALE = {"千": 1e3, "萬": 1e4, "億": 1e8, "兆": 1e12, "萬億": 1e12, "thousand": 1e3, "million": 1e6, "billion": 1e9,
          "trillion": 1e12, "k": 1e3, "K": 1e3, "M": 1e6, "B": 1e9, "T": 1e12}
_WORDS = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve".split())}
_WORDS.update(twice=2, double=2, doubled=2, triple=3, tripled=3, dozen=12)


def window(day: date) -> tuple[date, date]:
    """更新日往前 7 個台北日，當天不算。"""
    return day - timedelta(days=7), day - timedelta(days=1)


def _plain(s) -> str:
    """連字號與數字裡的逗號統一，兩邊才比得起來（GPT‑6.2 用的是 U+2011）。"""
    s = re.sub("[\u2010-\u2015\u2212]", "-", str(s or "").replace("\u00a0", " "))
    return re.sub(r"(?<=\d),(?=\d{3})", "", s)


def source_text(item) -> str:
    return "\n".join(f"{x['title']}\n{x['summary']}" for x in item["sources"])


_WORD_NUM = re.compile(r"\b(" + "|".join(_WORDS) + r")(?=\s+(?:thousand|million|billion|trillion)\b)", re.I)


def _values(s) -> set:
    out = set()
    for n, unit in _NUM.findall(_WORD_NUM.sub(lambda m: str(_WORDS[m.group(1).lower()]), _plain(s))):
        out.add(round(float(n) * _SCALE.get(unit, 1), 6))
    return out


def missing_numbers(text, items) -> list[str]:
    """text 裡哪些數字在引用的標題與摘要找不到。引用事件自己的日期寫成 12/21、12 月 21 日不算。"""
    src = "\n".join(source_text(i) for i in items)
    have = _values(src) | {float(n) for n, _ in _NUM.findall(_plain(src))}
    have |= {float(_WORDS[w]) for w in re.findall(r"[a-z]+", src.lower()) if w in _WORDS}
    t = _plain(text)
    for i in items:
        d = date.fromisoformat(i["date"])
        t = re.sub(rf"(?:{d.year}\s*年\s*)?{d.month}\s*月\s*{d.day}\s*日|{d.month}/{d.day}(?!\d)", " ", t)
    return [f"{n}{unit}" for n, unit in _NUM.findall(t)
            if round(float(n) * _SCALE.get(unit, 1), 6) not in have]


def check_story(story, items, limits) -> list[dict]:
    """一則重點的退件理由。空的＝過。`items` 是 event id → 候選。"""
    out = []

    def no(rule, where, why):
        out.append({"rule": rule, "where": where, "why": why})
    if not isinstance(story, dict):
        return [{"rule": "bad_shape", "where": "-", "why": "不是一個物件"}]
    ids = story.get("events")
    ids = [str(x) for x in ids] if isinstance(ids, list) else []
    if not ids:
        no("missing_field", "events", "沒有引用任何事件")
    for f in FIELDS:
        if not isinstance(story.get(f), str) or not story[f].strip():
            no("missing_field", f, "空白或不是文字")
    for x in ids:
        if x not in items:
            no("unknown_event", x, "不在今天的候選裡")
    if out:
        return out
    cited = [items[x] for x in ids]
    src = "\n".join(source_text(i) for i in cited)
    for f in FIELDS:
        text = story[f]
        if len(text) > limits[f]:
            no("too_long", f, f"{len(text)} 字，上限 {limits[f]}")
        bad = missing_numbers(text, cited)
        if bad:
            no("number_not_in_source", f, "來源找不到：" + "、".join(bad))
        for w in SILENCE:
            if w in text:
                no("silence_as_fact", f, f"「{w}」：只看過摘要，不能說原文沒有")
                break
        for pat, need in ABSOLUTE:
            m = pat.search(text)
            if m and not need.search(src):
                no("absolute_not_in_source", f, f"「{m.group(0)}」在來源沒有對應的說法")
    return out


def check_result(result, work, limits) -> tuple[list, list, list]:
    """→ (過關的重點, 退件, 過關的進展提議)。result 形狀不對丟 ValueError：那是失敗，不是沒有重點。"""
    if not isinstance(result, dict) or not isinstance(result.get("stories"), list):
        raise ValueError("結果沒有 stories 清單")
    items = {i["id"]: i for i in work["items"]}
    kept, rejected, used = [], [], set()
    for n, s in enumerate(result["stories"], 1):
        why = check_story(s, items, limits)
        ids = [str(x) for x in s["events"]] if not why else []
        if len(kept) >= work["max_stories"]:
            why = [{"rule": "too_many", "where": "-", "why": f"超過 {work['max_stories']} 則"}]
        elif used & set(ids):
            why = [{"rule": "event_reused", "where": "、".join(sorted(used & set(ids))), "why": "另一則重點已經用過"}]
        if why:
            rejected.append({"title": str((s or {}).get("title") if isinstance(s, dict) else s)[:80], "n": n, "problems": why})
            continue
        used |= set(ids)
        kept.append({"n": n, "events": ids, **{f: s[f].strip() for f in FIELDS}})
    threads, known = [], {t["id"]: t for t in work["threads"]}
    extra = result.get("threads")
    for p in extra if isinstance(extra, list) else []:
        if not isinstance(p, dict) or not isinstance(p.get("thread"), str):
            continue
        t, e = known.get(p.get("thread")), str(p.get("event"))
        if t and e in items and e not in t["events"] and {"thread": t["id"], "event": e} not in threads:
            threads.append({"thread": t["id"], "event": e})
    return kept, rejected, threads


def sentences(text) -> list[str]:
    return [x.strip() for x in re.findall(r"[^。！？]+[。！？]?", text) if x.strip()]


def claims(kept, threads, work) -> dict:
    """一句一條，加上引用的來源（誰發的、哪天、網址、標題、摘要）。核對端看不到其他東西。

    來源抽出來用事件 id 對，不跟著每一句重複：一則重點有五六句，重複會讓那一棒貴好幾倍。
    """
    items = {i["id"]: i for i in work["items"]}
    titles = {t["id"]: t["title"] for t in work["threads"]}
    out = []
    for s in kept:
        for f in FIELDS:
            for k, sent in enumerate([s[f]] if f == "title" else sentences(s[f]), 1):
                out.append({"id": f"s{s['n']}.{f}.{k}", "kind": f, "text": sent, "sources": s["events"]})
    for p in threads:
        out.append({"id": f"t.{p['thread']}.{p['event']}", "kind": "thread",
                    "text": f"這則消息是「{titles[p['thread']]}」這件事的新進展。", "sources": [p["event"]]})
    used = sorted({e for c in out for e in c["sources"]})
    return {"items": out, "sources": {e: [dict(x, date=items[e]["date"]) for x in items[e]["sources"]] for e in used}}


def _squash(s) -> str:
    return re.sub(r"\W+", "", _plain(s)).lower()


def judge(claim, sources, verdict) -> str:
    """一句過不過。過回空字串，不過回理由。**少答、形狀不對、附的原句不在來源，都當不支持。**"""
    v = verdict.get(claim["id"]) if isinstance(verdict, dict) else None
    if not isinstance(v, dict) or not isinstance(v.get("ok"), bool):
        return "核對端沒有回答這一句"
    if not v["ok"]:
        return str(v.get("why") or "核對端判不支持，沒寫理由")[:200]
    if claim["kind"] == "unknown":      # 問題沒有原句可以附，只看來源有沒有已經回答
        return ""
    src = "\n".join(_squash(t) for e in claim["sources"] for x in sources[e]
                    for t in (f"{x['name']} {x['title']}", f"{x['title']} {x['summary']}", x["url"]))
    parts = [_squash(q) for q in re.split(r"…|\.\.\.", str(v.get("quote") or ""))]     # 中間省略的，兩段都要在
    if len("".join(parts)) < 8 or not all(q in src for q in parts):
        return "核對端附的原句不在來源裡"
    return ""


def verdict_problem(doc, verdict) -> str:
    """整份核對結果能不能用。能用回空字串。**不能用是失敗，不是沒有重點。**"""
    if not isinstance(verdict, dict) or not verdict:
        return "不是一個非空的物件"
    ids = {c["id"] for c in doc["items"]}
    if set(verdict) - ids:
        return "有清單以外的句子：" + "、".join(sorted(set(verdict) - ids)[:3])
    if not any(isinstance(v, dict) and isinstance(v.get("ok"), bool) for v in verdict.values()):
        return "沒有一句的 ok 是 true 或 false"
    return ""


def settle(kept, threads, doc, verdict) -> tuple[list, list, list]:
    """核對結果 → (上站的重點, 被核對擋下的, 接上的進展)。一句不過整則不上。"""
    bad = {}
    for c in doc["items"]:
        why = judge(c, doc["sources"], verdict)
        if why:
            bad.setdefault(c["id"].rsplit(".", 2)[0] if c["kind"] != "thread" else c["id"], []).append(
                {"rule": "unsupported", "where": c["text"], "why": why})
    good = [s for s in kept if f"s{s['n']}" not in bad]
    out = [{"title": s["title"], "n": s["n"], "problems": bad[f"s{s['n']}"]} for s in kept if f"s{s['n']}" in bad]
    return good, out, [p for p in threads if f"t.{p['thread']}.{p['event']}" not in bad]


# ── 存檔與讀回 ──────────────────────────────────────────────

def load_records(vault: Path) -> list[dict]:
    """全部的每日結果，新到舊。壞掉的檔丟錯：畫面少一天要有人知道，不靜靜跳過。"""
    out = []
    for p in sorted((Path(vault) / DIR).glob("20*.json"), reverse=True):
        r = json.loads(p.read_text("utf-8"))
        if r.get("date") != p.stem or r.get("status") not in (OK, NONE, FAILED):
            raise ValueError(f"{p}：date 或 status 不對")
        out.append(r)
    return out


def load_withdrawn(vault: Path) -> set:
    """撤下名單（人改）。檔案不在就丟錯：不在代表名單失效，撤下的會全部回來。"""
    return set((yaml.safe_load((Path(vault) / "_config" / "weekly-withdrawn.yaml").read_text("utf-8")) or {}).get("events") or [])


def visible(stories, published, withdrawn) -> list[dict]:
    """畫面上再濾一次：引用的事件只要有一則撤下或不再發布，那則重點就不出現。"""
    return [s for s in stories if all(e["id"] in published and e["id"] not in withdrawn for e in s["events"])]


def pick(records) -> tuple[dict | None, dict | None]:
    """→ (要畫的那份, 比它新的失敗紀錄)。failed 不准畫成沒有重點。"""
    good = next((r for r in records if r["status"] != FAILED), None)
    failed = next((r for r in records if r["status"] == FAILED and (not good or r["date"] > good["date"])), None)
    return good, failed


def previous(records, current) -> dict | None:
    """前 7 天的重點取自哪一份：比現在這份早 7 到 13 天、最近的一份有重點的。"""
    d = date.fromisoformat(current["date"])
    lo, hi = str(d - timedelta(days=13)), str(d - timedelta(days=7))
    return next((r for r in records if r["status"] == OK and lo <= r["date"] <= hi), None)


def attach_later(vault: Path, threads, events, withdrawn) -> None:
    """夜班接上的進展掛到畫得出來的那幾件底下（`later`），日期新到舊。不動圖、標題與文字。"""
    p = Path(vault) / DIR / "threads.json"
    more = json.loads(p.read_text("utf-8")) if p.exists() else {}      # 還沒接過任何一則是正常的
    by_id = {e["id"]: e for e in events if e["id"] not in withdrawn}
    for t in threads:
        rows = [by_id[x["event"]] for x in more.get(t["id"], []) if x["event"] in by_id]
        t["later"] = [{"day": date.fromisoformat(e["date_display"]), "label": e.get("title_zh") or e["title"],
                       "url": e["evidence"][0]["url"]}
                      for e in sorted(rows, key=lambda e: e["date_display"], reverse=True) if e["evidence"]]


def rules_hash(vault: Path) -> str:
    """核對規則那一節的指紋。固定測試的結果綁著它：改了規則沒重跑，selftest 會紅。"""
    doc = (Path(vault) / "references" / "weekly.md").read_text("utf-8")
    return hashlib.sha1(doc.split("### 逐句核對", 1)[1].split("\n### ", 1)[0].encode("utf-8")).hexdigest()[:12]
