#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""pulse-weekly.py — 本週重點的三個確定性步驟（零 LLM）。規格 references/weekly.md，判準 lib/weekly.py。

    prep    備料：近 7 天已發布、有摘要的事件 → _probe/weekly-worklist.json
    check   機檢 weekly-result.json，過的拆成一句一條 → _probe/weekly-check.json、_probe/weekly-claims.json
    apply   收核對結果 → _weekly/<D>.json。**每晚都要跑**，今天沒重點跟今天失敗只有它分得出來

用法：VAULT_DIR=/path python3 scripts/pulse-weekly.py prep [--date YYYY-MM-DD]
      VAULT_DIR=/path python3 scripts/pulse-weekly.py check --in weekly-result.json [--dry-run]
      VAULT_DIR=/path python3 scripts/pulse-weekly.py apply --in weekly-verdict.json
離開碼：0 沒事；1 有事要人看（退件、失敗）。
"""
import argparse
import json
import os
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml  # noqa: E402

from lib import clock  # noqa: E402  取日期的唯一入口，見 references/timezones.md
from lib import sources as sources_lib  # noqa: E402
from lib import voice_clean, weekly  # noqa: E402
from lib.atomicwrite import atomic_write_text  # noqa: E402
from lib.notes import parse_note  # noqa: E402
from lib.trends import is_web_url  # noqa: E402
from lib.quality import parse_dt  # noqa: E402

WORK, CHECK, CLAIMS = "weekly-worklist.json", "weekly-check.json", "weekly-claims.json"


def save(path, doc):
    path.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_text(path, json.dumps(doc, ensure_ascii=False, indent=1) + "\n")


def read(path):
    """讀一份 JSON。不在或壞掉回 (None, 理由)：這裡的上游是模型，壞掉是要記下來的結果，不是例外。"""
    if not path.exists():
        return None, f"{path.name} 不在"
    def once(pairs):
        if len({k for k, _ in pairs}) != len(pairs):
            raise ValueError("同一個鍵出現兩次")      # 後面的會蓋掉前面的：先判不支持、再判支持就混過去了
        return dict(pairs)
    try:
        return json.loads(path.read_text("utf-8"), object_pairs_hook=once), ""
    except ValueError as e:
        return None, f"{path.name} 不是合法 JSON：{e}"


def corpus_text(vault):
    """網址 → (標題, 摘要)。同一網址多天都有時，取最早有摘要的那一筆。"""
    out = {}
    for p in sorted((vault / "_corpus").glob("20*/*.jsonl")):
        for line in p.read_text("utf-8").splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            for u in (r.get("url"), r.get("url_canonical")):
                if u and not (out.get(u) or ("", ""))[1]:
                    out[u] = (r.get("title") or "", (r.get("summary") or "").strip())
    return out


def gather(vault, day):
    """→ (候選, 只有標題的事件 id)。窗口內已發布、沒撤下的事件，照日期新到舊。"""
    lo, hi = (str(x) for x in weekly.window(day))
    raw = yaml.safe_load((vault / "_config" / "sources.yaml").read_text("utf-8")) or {}
    srcs, text, gone = sources_lib.source_index(raw), corpus_text(vault), weekly.load_withdrawn(vault)
    items, bare = [], []
    for p in sorted((vault / "Events").glob("*.md")):
        fm, _ = parse_note(p.read_text("utf-8"))
        if fm.get("status") != "published" or fm.get("id") in gone:
            continue
        shown = clock.display_date_str(parse_dt(fm.get("happened_at"))) or str(fm.get("date") or "")
        if not lo <= shown <= hi:
            continue
        got = []
        for e in fm.get("evidence") or []:
            if not is_web_url(e.get("url")):
                continue
            cfg = srcs.get(e.get("source_id")) or {}
            title, summary = text.get(e.get("url")) or ("", "")
            summary = weekly.usable_summary(summary)
            if summary and "ai-input=no" not in str(cfg.get("license_note") or ""):
                got.append({"name": cfg.get("owner") or e.get("source_id"), "title": weekly.html.unescape(title or e.get("title") or ""),
                            "summary": summary, "url": e.get("url")})
        if got:
            items.append({"id": fm["id"], "date": shown, "company": fm.get("company") or "", "sources": got})
        else:
            bare.append((shown, fm["id"]))
    items.sort(key=lambda i: (i["date"], i["id"]), reverse=True)
    return items, [i for _, i in sorted(bare, reverse=True)]


def load_threads(vault):
    """三件正在推進的事，加上夜班已經接上的。只給 id、標題與已有的事件。"""
    raw = yaml.safe_load((vault / "_config" / "trend-threads.yaml").read_text("utf-8")) or {}
    more, _ = read(vault / weekly.DIR / "threads.json")
    return [{"id": t["id"], "title": t["title"],
             "events": [n["event"] for n in t["nodes"]] + [x["event"] for x in (more or {}).get(t["id"], [])]}
            for t in raw.get("threads") or []]


def do_prep(vault, day, limits):
    items, bare = gather(vault, day)
    lo, hi = weekly.window(day)
    save(vault / "_probe" / WORK, {"date": str(day), "window": [str(lo), str(hi)], "max_stories": limits["max_stories"],
                                   "limits": {f: limits[f] for f in weekly.FIELDS}, "items": items,
                                   "title_only": bare, "threads": load_threads(vault)})
    # 昨晚的機檢與句子清單還在版控裡。不清掉，今晚寫稿那一棒掛掉時，核對會拿到昨天的句子。
    save(vault / "_probe" / CHECK, {"date": str(day), "state": "waiting"})
    save(vault / "_probe" / CLAIMS, {"date": str(day), "items": [], "sources": {}})
    print(f"pulse-weekly prep  {day}  窗口 {lo}～{hi}  候選={len(items)}  只有標題={len(bare)}")
    return 0


def do_check(vault, infile, dry, limits):
    work = json.loads((vault / "_probe" / WORK).read_text("utf-8"))
    result, why = read(vault / infile)
    if result is not None:
        found = result.get("stories") if isinstance(result, dict) else None
        for s in found if isinstance(found, list) else []:
            for f in weekly.FIELDS:
                if isinstance(s, dict) and isinstance(s.get(f), str):
                    s[f] = voice_clean.clean(s[f])[0]      # 先洗再檢，判準看的是讀者看到的那一版
        try:
            kept, rejected, threads = weekly.check_result(result, work, limits)
        except ValueError as e:
            result, why = None, str(e)
    if result is None:
        print(f"  [退件] 整份：{why}")
        if not dry:
            save(vault / "_probe" / CHECK, {"date": work["date"], "state": "broken", "why": why})
        print("pulse-weekly check  結果不能用")
        return 1
    for r in rejected:
        for x in r["problems"]:
            print(f"  [退件] {r['title']}｜{x['rule']} {x['where']}：{x['why']}")
    cl = weekly.claims(kept, threads, work)
    if not dry:
        (vault / "weekly-verdict.json").unlink(missing_ok=True)      # 句子才剛定下來，這時候就有的核對結果不算
        save(vault / "_probe" / CHECK, {"date": work["date"], "state": "checked", "kept": kept, "rejected": rejected,
                                        "threads": threads})
        save(vault / "_probe" / CLAIMS, dict(cl, date=work["date"]))
    print(f"pulse-weekly check  過關={len(kept)}  退件={len(rejected)}  進展提議={len(threads)}  待核對={len(cl['items'])} 句")
    return 1 if rejected else 0


def outcome(work, chk, verdict, why, gone=frozenset()):
    """中間檔 → 今天的結果。純函式。缺一份該有的就是失敗，不是沒有重點。

    要核對哪幾句在這裡重算，不讀 weekly-claims.json：那份遺失或是舊的，就會變成沒有句子要核對、直接上站。
    `gone` 是寫回當下的撤下名單，備料之後才撤的也擋得到。
    """
    rec = {"date": work["date"], "window": work["window"], "status": weekly.NONE, "why": "", "stories": [],
           "others": [i["id"] for i in work["items"]], "title_only": work["title_only"], "rejected": [], "threads": []}

    def fail(msg):
        return dict(rec, status=weekly.FAILED, why=msg)
    if not work["items"]:
        return dict(rec, why="近 7 天沒有可以選的事件")
    if chk.get("date") != work["date"] or chk.get("state") == "waiting":
        return fail("寫稿那一棒沒有交出結果")
    if chk.get("state") != "checked":
        return fail(f"寫稿的結果不能用：{chk.get('why')}")
    kept, threads, rejected = chk["kept"], chk["threads"], list(chk["rejected"])
    claims = weekly.claims(kept, threads, work)
    if claims["items"]:
        why = why or weekly.verdict_problem(claims, verdict)
        if why:
            return fail(f"核對的結果不能用：{why}")
        kept, blocked, threads = weekly.settle(kept, threads, claims, verdict)
        rejected += blocked
    kept, threads = [s for s in kept if not gone & set(s["events"])], [p for p in threads if p["event"] not in gone]
    items = {i["id"]: i for i in work["items"]}
    stories = [{**{f: s[f] for f in weekly.FIELDS},
                "events": [{"id": e, "date": items[e]["date"],
                            "sources": [{k: x[k] for k in ("name", "title", "url")} for x in items[e]["sources"]]}
                           for e in s["events"]]} for s in kept]
    note = "" if stories else "寫稿端選了 0 則" if not rejected else f"{len(rejected)} 則都被擋下"
    return dict(rec, status=weekly.OK if stories else weekly.NONE, why=note, stories=stories, rejected=rejected,
                threads=[dict(p, date=items[p["event"]]["date"]) for p in threads])


def do_apply(vault, infile):
    work = json.loads((vault / "_probe" / WORK).read_text("utf-8"))
    out = vault / weekly.DIR / f"{work['date']}.json"
    old, _ = read(out)
    if old and old.get("status") != weekly.FAILED:
        print(f"pulse-weekly apply  {work['date']} 已經有結果（{old.get('status')}），不改")
        return 0
    verdict, why = read(vault / infile)
    chk = read(vault / "_probe" / CHECK)[0] or {}
    rec = outcome(work, chk, verdict, why, weekly.load_withdrawn(vault))
    if rec["threads"]:
        path = vault / weekly.DIR / "threads.json"
        more = read(path)[0] or {}
        for p in rec["threads"]:
            rows = more.setdefault(p["thread"], [])
            if p["event"] not in [x["event"] for x in rows]:
                rows.append({"event": p["event"], "added": rec["date"]})
        save(path, more)
    save(out, rec)      # 最後才寫：這份在就代表整段做完，前面斷掉的重跑會補
    for r in rec["rejected"]:
        for x in r["problems"]:
            print(f"  [擋下] {r['title']}｜{x['rule']} {x['where']}：{x['why']}")
    print(f"pulse-weekly apply  {rec['date']}  {rec['status']}  重點={len(rec['stories'])}  擋下={len(rec['rejected'])}"
          f"  候選={len(work['items'])}  進展={len(rec['threads'])}{'  ' + rec['why'] if rec['why'] else ''}")
    return 1 if rec["status"] == weekly.FAILED or rec["rejected"] else 0


def main():
    ap = argparse.ArgumentParser(description="本週重點（規格 references/weekly.md）")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prep")
    p.add_argument("--date", help="更新日（台北），預設今天")
    c = sub.add_parser("check")
    c.add_argument("--in", dest="infile", required=True)
    c.add_argument("--dry-run", action="store_true")
    a = sub.add_parser("apply")
    a.add_argument("--in", dest="infile", required=True)
    args = ap.parse_args()
    vault = Path(os.environ["VAULT_DIR"])
    if args.cmd == "apply":
        return do_apply(vault, args.infile)
    limits = (yaml.safe_load((vault / "_config" / "gate.yaml").read_text("utf-8")) or {})["weekly"]
    if args.cmd == "check":
        return do_check(vault, args.infile, args.dry_run, limits)
    return do_prep(vault, date.fromisoformat(args.date) if args.date else clock.display_date(clock.utc_now()), limits)


if __name__ == "__main__":
    sys.exit(main())
