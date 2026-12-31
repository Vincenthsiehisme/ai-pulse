#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""weekly-eval.py — 拿固定的好壞句子考核對用的模型。規格 references/weekly.md〈固定測試〉。

壞的要全部擋下，好的最多錯殺 1 句，才寫 scripts/weekly-eval-result.json。selftest 對那一份：
模型跟 data-refresh.yml 的 NIGHTLY_CHECK_MODEL 不同、或核對規則改過，就紅。

用法：python3 scripts/weekly-eval.py --model <核對用的模型>    （會呼叫 claude，花錢，人手動跑，不進 CI）
離開碼：0 過、1 沒過、2 沒跑成。
"""
import argparse
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROUNDS = 5          # 模型每次答的不一樣，考一次過不算數
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import yaml  # noqa: E402

from lib import clock, weekly  # noqa: E402


def build(cases):
    """→ (交給核對端的清單, {句子 id: 該不該過})。好壞交錯、id 不透露答案。"""
    items, sources, want = [], {}, {}
    rows = [(c, k) for k in ("bad", "good") for c in cases if c.get(k)]
    rows = rows[::2] + rows[1::2]
    for n, (c, kind) in enumerate(rows, 1):
        key = f"evt-{cases.index(c) + 1}"
        sources[key] = [c["source"]]
        items.append({"id": f"s{n}.happened.1", "kind": "happened", "text": c[kind], "sources": [key]})
        want[f"s{n}.happened.1"] = (kind == "good", c["name"])
    return {"date": "eval", "items": items, "sources": sources}, want


def once(model, brief, handoff, doc):
    """考一次，回核對結果。沒跑成丟 RuntimeError。"""
    with tempfile.TemporaryDirectory() as tmp:
        for sub in ("_probe", "references"):
            os.mkdir(os.path.join(tmp, sub))
        Path(tmp, "references", "weekly.md").write_text((HERE.parent / "references" / "weekly.md").read_text("utf-8"), "utf-8")
        Path(tmp, "_probe", "weekly-claims.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1), "utf-8")
        r = subprocess.run(["claude", "-p", brief.replace("$out", handoff), "--setting-sources", "project",
                            "--allowedTools", "Read Write Edit Glob Grep", "--model", model, "--output-format", "json"],
                           cwd=tmp, capture_output=True, text=True, timeout=600, stdin=subprocess.DEVNULL)
        got = Path(tmp, "weekly-verdict.json")
        if r.returncode or not got.exists():
            raise RuntimeError(f"rc={r.returncode} {r.stdout[-300:]} {r.stderr[-300:]}")
        return json.loads(got.read_text("utf-8"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    args = ap.parse_args()
    spec = importlib.util.spec_from_file_location("pulse_nightly", HERE / "pulse-nightly.py")
    nightly = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(nightly)
    stage = next(x for x in nightly.stages("eval") if x["id"] == "weekly-verify")
    # 交棒訊息與派工文字都用夜班真的那一份，不另寫：考的要是夜班會跑的東西。
    brief = re.search(r'claude -p "(.*?)" --setting-sources', (HERE / "nightly-shell.sh").read_text("utf-8"), re.S).group(1)
    doc, want = build(yaml.safe_load((HERE / "weekly-eval-cases.yaml").read_text("utf-8"))["cases"])
    handoff = nightly.narrative_handoff(stage, len(doc["items"]))
    try:
        with ThreadPoolExecutor(ROUNDS) as ex:
            runs = list(ex.map(lambda _: once(args.model, brief, handoff, doc), range(ROUNDS)))
    except (RuntimeError, ValueError, subprocess.TimeoutExpired) as e:
        print(f"沒跑成：{e}", file=sys.stderr)
        return 2
    total = sum(g for g, _ in want.values())
    leaks, worst = 0, total
    for n, verdict in enumerate(runs, 1):
        passed = 0
        for c in doc["items"]:
            good, name = want[c["id"]]
            why = weekly.judge(c, doc["sources"], verdict)
            passed += good and not why
            leaks += not good and not why
            if good == bool(why):
                print(f"第 {n} 次｜{'好的錯殺' if good else '壞的漏掉'}｜{name}｜{why}")
        worst = min(worst, passed)
    print(f"考 {ROUNDS} 次：壞的共漏 {leaks} 句，好的最少過 {worst}／{total}")
    if leaks or worst < total - 1:
        return 1
    (HERE / "weekly-eval-result.json").write_text(json.dumps(
        {"model": args.model, "rules": weekly.rules_hash(HERE.parent), "date": clock.utc_today().isoformat(), "rounds": ROUNDS,
         "bad_blocked": len(want) - total, "good_passed": worst, "good_total": total},
        ensure_ascii=False, indent=1) + "\n", "utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
