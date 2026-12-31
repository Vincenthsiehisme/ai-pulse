#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""nightly-writer-check.py — 寫作端只准寫交棒檔（夜班外殼每一棒呼叫；只用標準庫、不呼叫 git）。

規格：references/nightly-driver.md〈外殼〉。不一致時以規格為準（紅線 9）。

用法（外殼在第一棒之前把這支複製到 repo 外，之後一律跑副本）：

    python3 -I <副本> snapshot <repo> <快照.json>     交給寫作端之前
    python3 -I <副本> check    <repo> <快照.json>     寫作端結束、交回 driver 之前

check：工作樹與 `.git/` 的設定變了、而且不是交棒檔（`ROOT_RESULT_FILES`），或寫作端寫的檔裡有
API key、GitHub token 的原文，exit 2，stderr 只列路徑、不印祕密。沒事 exit 0。

**為什麼是一支獨立、只用標準庫、跑副本、帶 `-I` 的腳本，而且不呼叫 git。** 寫作端寫得到整個 repo
工作樹與 `.git/`。比對一旦執行任何寫作端碰得到的東西，寫作端的碼就會在比對抓到它之前、帶著
`ANTHROPIC_API_KEY` 被執行（PR #117 的 Codex 審查兩輪各抓到一條）：

- repo 的 `.claude/settings.json` 的 hook（外殼用 `--setting-sources user` 不載入它）；
- 任何 git 指令：`.git/config` 的 `core.fsmonitor`、`core.hooksPath`、`filter.*`（配 `.gitattributes`），
  `git ls-files` 讀 index 時就會跑；
- repo 裡的 Python：直接跑 repo 裡的腳本會把那個資料夾放在 `sys.path` 最前面，寫作端在旁邊放一支
  跟標準庫同名的 `.py`（例如叫 hashlib），比對自己 import 時就執行了。

所以：只看檔案系統（`os.lstat`），不呼叫 git；只 import 標準庫；跑的是寫作端出手之前複製到 repo 外的
副本；`-I` 讓直譯器不把腳本目錄與目前目錄放進 `sys.path`、不讀 `PYTHON*` 環境變數。

**比的是 (大小, mtime_ns, mode)，不是內容雜湊。** snapshot 與 check 之間只有寫作端在動
（driver 不在這段時間跑），寫作端的 Write／Edit 一定更新 mtime，它沒有工具能把 mtime 改回去。
4000 個檔一輪 0.03 秒，每一棒都跑得起。

`.git/` 只看會被執行或決定執行什麼的那幾處（`WATCHED_GIT`）：config、hooks、info、HEAD。index、
objects、logs 這些 Claude Code 自己跑 `git status` 也會動，而且它們是資料、不會被執行。

**祕密掃描只抓原文。** 寫作端讀得到行程環境與 `.git/config`（actions/checkout 存的 token），沒有網路，
唯一的外流路徑是寫進會被 commit 進公開 repo 的檔。編碼過的抓不到：這一層使用者 2026-12-04 裁定接受，
止損靠那把 key 的每月花費上限。
"""
import base64
import binascii
import json
import os
import re
import sys

# 跟 pulse-nightly.py 的 ROOT_RESULT_FILES 同一份（selftest 釘相等）。這支不能 import driver：
# driver 在寫作端碰得到的地方。
ROOT_RESULT_FILES = ("enrich-result.json", "weekly-result.json", "weekly-verdict.json",
                     "narrative-result.json", "title-zh-result.json", "github-desc-result.json")
# .git/ 底下要比的：會被 git 執行、或決定 git 執行什麼的地方。
WATCHED_GIT = ("config", "HEAD", "hooks", "info", "commondir", "gitdir")
SECRET_MIN_LEN = 16


def snapshot(repo):
    """repo 工作樹全部的檔、加上 `.git/` 的 `WATCHED_GIT` → {相對路徑: [size, mtime_ns, mode]}。"""
    snap = {}
    for root, dirs, files in os.walk(repo):
        rel_root = os.path.relpath(root, repo).replace(os.sep, "/")
        if rel_root == ".git":
            dirs[:] = sorted(d for d in dirs if d in WATCHED_GIT)
            files = [f for f in files if f in WATCHED_GIT]
        else:
            dirs.sort()
        for name in sorted(files):
            p = os.path.join(root, name)
            try:
                st = os.lstat(p)
            except FileNotFoundError:
                continue
            snap[os.path.relpath(p, repo).replace(os.sep, "/")] = [st.st_size, st.st_mtime_ns, st.st_mode]
    return snap


_ABSENT = object()


def changed_paths(before, after):
    """兩張快照之間變了的路徑（新增、改過、刪掉），排序後回傳。純函式。"""
    return sorted(p for p in set(before) | set(after)
                  if before.get(p, _ABSENT) != after.get(p, _ABSENT))


def violations(changed, allowed=ROOT_RESULT_FILES):
    """變了而且不是交棒檔的路徑。純函式。"""
    return [p for p in changed if p not in allowed]


def secret_values(env, git_config_text):
    """寫作端不准寫進任何檔的祕密原文。純函式。

    `ANTHROPIC_API_KEY`，加上 actions/checkout 寫進 `.git/config` 的
    `extraheader = AUTHORIZATION: basic <base64>`：base64 本身與解開後 `x-access-token:` 後面那段。
    太短的值不收（會誤中一般內容）。
    """
    out = []
    key = env.get("ANTHROPIC_API_KEY") or ""
    if len(key) >= SECRET_MIN_LEN:
        out.append(key)
    for b64 in re.findall(r"extraheader\s*=\s*AUTHORIZATION:\s*basic\s+(\S+)", git_config_text or "", re.I):
        if len(b64) >= SECRET_MIN_LEN:
            out.append(b64)
        try:
            tok = base64.b64decode(b64, validate=True).decode("utf-8", "replace").split(":", 1)[-1]
        except (ValueError, binascii.Error):
            continue
        if len(tok) >= SECRET_MIN_LEN:
            out.append(tok)
    return out


def secret_leaks(repo, paths, secrets):
    """這幾個路徑裡，內容含任何一個祕密原文的。只回路徑。`.git/` 底下不看（config 本來就存著 token，
    它變了已經算違規）。"""
    hits = []
    for rel in paths:
        p = os.path.join(repo, rel)
        if rel.startswith(".git/") or not os.path.isfile(p) or os.path.islink(p):
            continue
        with open(p, "rb") as f:
            data = f.read()
        if any(s.encode("utf-8") in data for s in secrets):
            hits.append(rel)
    return hits


def check(repo, before, env):
    """回 (exit code, stderr 訊息)。"""
    changed = changed_paths(before, snapshot(repo))
    bad = violations(changed)
    if bad:
        return 2, ("寫作端改了交棒檔以外的檔，不交回 driver（references/nightly-driver.md〈外殼〉）：\n"
                   + "\n".join(f"  {p}" for p in bad[:20])
                   + (f"\n  …共 {len(bad)} 個" if len(bad) > 20 else ""))
    cfg = os.path.join(repo, ".git", "config")
    text = open(cfg, encoding="utf-8", errors="replace").read() if os.path.isfile(cfg) else ""
    leaks = secret_leaks(repo, changed, secret_values(env, text))
    if leaks:
        return 2, ("寫作端寫的檔裡有 API key 或 GitHub token 的原文，不交回 driver、不會被 commit"
                   "（references/nightly-driver.md〈外殼〉）：\n" + "\n".join(f"  {p}" for p in leaks))
    return 0, ""


def main(argv, env):
    if len(argv) != 3 or argv[0] not in ("snapshot", "check"):
        print("用法：nightly-writer-check.py snapshot|check <repo> <快照.json>", file=sys.stderr)
        return 2
    cmd, repo, path = argv
    if cmd == "snapshot":
        with open(path, "w", encoding="utf-8") as f:
            json.dump(snapshot(repo), f)
        return 0
    with open(path, encoding="utf-8") as f:
        before = json.load(f)
    rc, msg = check(repo, before, env)
    if msg:
        print(msg, file=sys.stderr)
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:], os.environ))
