# 改這個 repo 的規矩

一句話：**發現問題，自己開 PR，不要只回報、也不要直接推 main。**

這條同時適用於人跟自動化代理（Cowork 排程任務、Claude session）。代理發現問題
時的正確反應不是「在摘要裡寫一段『建議修』」，而是開一條分支、把修好的碼推上來、
留一個可以被審的 PR。回報不修，等於把問題留在原地還多佔一行摘要。

---

## 兩條路，別走錯

這個 repo 裡跑的東西分兩種，走的路不一樣。分不清楚會出事：走錯第一條，夜裡的鏈
會卡住；走錯第二條，沒人審過的規則會直接決定什麼上線。

### 一、資料 commit —— 直推 `main`，**不要**改成走 PR

`.github/workflows/data-refresh.yml` **一天跑一班**（cron `0 16 * * *` ＝ 台北隔日
00:00），抓取→評分→聚類→門禁→渲染，然後 `chore: nightly refresh` 直接推 `main`。
它動到的是：

```
_corpus/**  _probe/**  Events/**  Sources/**  _dashboards/**  dist/**
Tracks/**   Actors/**    ← 2026-07-27 新增，pulse-entity-notes.py 的維度節點頁
Digests/**               ← 舊的每日精選，2026-12-31 起不再寫
_weekly/**               ← 本週重點每天的結果，pulse-weekly.py 寫回（規格 references/weekly.md）
_github/**               ← GitHub 榜的 star／名次快照、算好的榜（board.json，只在快照有更新時寫）
                           與中文描述，pulse-github.py 與 pulse-github-desc-apply.py 寫回
                           （每班隨 chore: nightly refresh 直推；資料流見 references/github-board.md）
_config/sources.yaml     ← 只有兩個機器欄位，見下一段
_config/narratives.yaml  ← 每夜 enrich 的主線敘事（now / next），見下一段
```

`_config/narratives.yaml` 跟 `sources.yaml` 一樣是「人跟機器都會寫」的檔：主線的
`thesis` / `lenses`（編輯層）歸人、走 PR；每夜 enrich 只重寫 `now` / `next` 兩段，
由 `pulse-narrative-apply.py` 就地寫回、隨資料 commit 直推 `main`（實例：`a52e6c4`
「nightly: enrich + narrative 2026-07-24」，bot 直推，未經 PR）。改成走 PR 一樣會
卡死每夜鏈。所以規矩同樣按欄位分：`now` / `next` 歸鏈直推，`thesis` / `lenses` 歸人開 PR。

這些是鏈自己的產物。把它們改成開 PR 會有兩個後果：每天多一個沒人會看的 PR 持續
累積；而且下一班的 rebase 基準永遠停在沒合併的狀態，鏈直接卡死。**後面那個才是致
命的**——就算一天只有一班，只要有一班沒被合併，下一班就接不上去。所以這條路刻意
留著直推，**不是漏掉，是設計**。

> **班次上限由 `selftest.py` 守，不要手動調高。** `data-refresh.yml` 的 cron 一天超過一班、
> 兩處 `--stale-days` 不同值或任一處小於 7，selftest 就紅（認不出的 cron 寫法列在
> `references/crawl-politeness.md`〈這一版明確不管什麼〉）。它只報紅，**不會自己改回來**。
> 只改 workflow 檔的 PR 不會觸發跑 selftest 的 CI，併進 `main` 之後的下一班才紅，所以送 PR 前
> 自己跑一次。要改上限，先改 `references/crawl-politeness.md` 與 `scripts/lib/politeness.py`。

同理，人也不要手改這些檔案再送 PR ——下一班就被覆蓋掉了。要改資料，改的是產生
資料的規則（那就落到第二條）。

#### `_config/sources.yaml` 是唯一一個人跟機器都會寫的檔

它同時是人維護的來源清單，也是鏈的狀態存放處。每班第一步的
`pulse-robots-recheck.py --stale-days 1 --apply --revive` 會就地改寫這兩個欄位，
異動記進 `_probe/source-history.jsonl`，然後隨資料 commit 直推 `main`：

```
lifecycle    robots_ok
```

實例：`4ce6043`（2026-07-25 05:21，bot 直推）把 `src-kol-raschka` 的
`robots_ok: null → true`、`lifecycle: dormant → probing`——robots 重驗實測放行，
機器自己改的，沒有經過 PR。

**所以這個檔的規矩按欄位分，不按檔案分。** 上面兩個欄位歸鏈；其餘一切（新增或
移除來源、`tier`、`role`、`quota_per_run`、`can_satisfy_primary`、`adapter`、
`coverage_watch` 的門檻）歸人，走第二條路開 PR。

兩個實務提醒：

**手改 `lifecycle` 沒有意義。** 下一次 robots 重驗會依實測結果覆蓋掉。要停用一條
來源，用人為停用那條路——`--revive` 刻意不碰人為停用的來源，把 `lifecycle` 直接
打成 `dormant` 則會被下一班救回來。

**寫回用 ruamel round-trip，註解會完整保留**（刻意的，`sources.yaml` 的註解是文件
的一部分），但手寫的對齊空白會被重排成 ruamel 的標準格式。所以你手改完 push 之
後，下一班常會出現一個「整份檔案都動了」的 diff——那是重排，不是有人偷改你的設
定，別追。`4ce6043` 那個 1019 行的 diff 就是這樣來的（前一次人手編輯是 `22eefde`）。

### 二、其他一律走 PR

```
scripts/**  .github/workflows/**  _config/**  *.md  其餘所有檔案
（`_config/sources.yaml` 的 lifecycle / robots_ok 除外——那兩欄歸鏈，見上）
（`_config/narratives.yaml` 的 now / next 除外——那兩段歸鏈，見上）
```

含腳本、CI、`_config/*.yaml`（門檻、來源、實體字典）、文件。判斷邏輯與門禁門檻
都住在這裡，這一層是「規則決定發不發」的規則本身——沒被審過就不該生效。

流程：

```bash
git checkout -b fix/短描述        # 或 docs/ chore/ feat/
# 改、測
python3 scripts/selftest.py            # 這一支才是門檻：CI 跑它，它紅就別推
python3 scripts/test-pulse-score.py    # lib/quality 與 lib/cluster 的離線單元測試
git commit                        # commit message 寫「為什麼」，不是「改了什麼」
git push -u origin fix/短描述
# 開 PR
```

**兩支測試不是同一件事，別只跑第二支。** `selftest.py` 是這個 repo 的門檻——
八百多條判準，`data-refresh.yml` 的 Config invariants 那一步跑的就是它，紅了 CI 就紅。
`test-pulse-score.py` 只有兩百多行，範圍是 `lib/quality.py` 與 `lib/cluster.py`。

這一段是 2026-08-13 補的：在那之前這裡只寫了第二支，而半夜那條潤稿鏈的
routine 是照這份文件寫的——於是「改完碼要跑的測試」這句話，在整個系統裡指向的
是覆蓋率最小的那一支。沒有人會發現，因為它永遠是綠的。

**`codegraph affected` 要帶 `--filter`，否則它回傳空的。** 2026-09-12 起這個 repo
用 CodeGraph 建索引；2026-11-30 起索引住專用 worktree `~/Developer/ai-pulse-wt/codegraph`（固定在 origin/main，
不在主 clone，不入庫）。查之前先跑
`python3 "/Users/vincent/AI Memory/03 - Jobs/codegraph-fresh.py" --refresh <這個 repo 或任一個 worktree>`，
它 fetch、切到 origin/main、sync 並核對索引 commit；MCP 帶 `projectPath`、CLI 帶 `-p` 指那個 worktree。
圖上是 origin/main 的碼，你分支新加的檔不在圖上，餵進 `affected` 也回空。做法在
`/Users/vincent/AI Memory/05 - Resources/CODEGRAPH-AGENT-INSTRUCTIONS.md`〈索引維護〉。
它可以從 diff 反推哪些測試會被波及：

```bash
base=$(git merge-base origin/main HEAD) || { echo "merge-base 失敗：origin/main 不存在或與 HEAD 無共同祖先" >&2; exit 1; }
tracked=$(git diff --name-only "$base") || { echo "git diff 失敗（base=$base）" >&2; exit 1; }
untracked=$(git ls-files --others --exclude-standard) || { echo "git ls-files 失敗" >&2; exit 1; }
changed=$(printf '%s\n%s\n' "$tracked" "$untracked" | sort -u | sed '/^$/d')
[ -n "$changed" ] || { echo "變更清單是空的（base=$base）：先確認 diff 基準，不要拿空清單去餵 affected" >&2; exit 1; }
printf '%s\n' "$changed" | codegraph affected -p ~/Developer/ai-pulse-wt/codegraph --stdin --quiet --filter "scripts/*test*.py"
```

**每一步各自驗證，不合成一條管線。** 2026-09-25 以前這裡是 `{ git diff …; git ls-files …; } | sort -u | codegraph affected …`
一行：`origin/main` 不存在時 `merge-base` 失敗，`git diff` 拿到空字串當基準，整條只把 untracked 檔餵給
`affected`，照樣 exit 0。又是「工具跑了、沒報錯、給一個縮水的答案」。

**diff 的基準是 `origin/main` 的 merge-base，不是 `HEAD`。** `git diff --name-only HEAD` 比的是
工作樹對 HEAD：一 commit 就空了，已提交還沒 merge 的改動全部不在清單裡，untracked 的新檔
也不會出現。這一段原本就是那樣寫的（2026-09-12 修），跟下面 filter 那個坑同一種病。

那個 `--filter` **不是可選的**。auto-detect 只認慣例命名（`test_*.py`、`*_test.py`、
`__tests__/`），而這個 repo 的門檻叫 `scripts/selftest.py`，一條都對不上。不帶 filter
時它回傳**空清單**——而空清單讀起來跟「這次改動沒波及任何測試」一模一樣。實測過：
把 `scripts/selftest.py` 自己放進去跑，auto-detect 一樣是空的。

同一種病換個形狀：工具跑了、沒報錯、給一個空答案，所以沒有人會發現。`affected` 的
輸出只是選測試的參考，`selftest.py` 不論它說什麼都要跑。

**帶了 `--filter` 也會回空的情況：改的是 `scripts/pulse-*.py` 本人。** selftest 對這幾支是
`importlib.util.spec_from_file_location` 動態載入（檔名有連字號，`import` 不了），圖裡沒有
import 邊，而 `affected` 遞移的是 import 依賴——所以 `pulse-monitor.py`、`pulse-probe.py`
餵進去一律空清單（2026-09-14 實測，`lib/sources.py` 同一條命令會吐 `selftest.py`）。
它只對 `lib/*.py` 有答案。這裡的空清單同樣不代表沒有測試受影響：selftest 對那兩支各有
幾十條判準。

---

## PR 內容要求

**commit message 與 PR 說明寫「為什麼」。** diff 已經說了改什麼，重複一遍沒有
資訊量。要寫的是：原本會怎麼壞、壞的時候看得出來嗎、為什麼選這個修法。

**靜默失敗要講清楚。** 這個系統最貴的壞法不是報錯，是數字看起來正常但其實是空
轉。如果修的是這一類，說明裡要寫「原本壞掉的時候儀表板會顯示什麼」。

**刻意不做的事要寫出來。** 順手擴大 blast radius 是這個 repo 最容易犯的錯（例：
為了讓 `keywords` 欄位好看而擴充 `STOP_WORDS`，結果悄悄改掉聚類結果）。把「我
本來可以順便改但沒改，理由是 X」寫進說明，審的人才知道你想過。

**證據要能重跑。** 說「修好了」要附能複製的驗證：測試輸出、對真實 vault 的實跑
數字、或重現腳本。實跑數字前後都要有。

**假問題比不報問題更糟（紅線 8：對自己誠實）。** 懷疑的東西先驗證再開 PR。驗不
出來就明講「查過、不成立、不開 PR」，不要為了湊產出硬送。

---

## 一定要走 PR 而且要特別小心的三類

**排名 / 門檻 / schema（紅線 9：docs-first）。** 改 `_config/gate.yaml` 門檻、
`lib/cluster.py` 的 `STOP_WORDS`、評分權重、frontmatter 欄位——先改對應說明文件
（本 repo 的 schema 說明住在腳本 docstring 與 `_config/*.yaml` 註解裡），再改
碼，附遷移與回滾方式。

`STOP_WORDS` 特別容易誤傷：它參與 `title_similarity`，也就是參與「兩則標題算不
算同一個 Event」。加一個詞就是改聚類結果，而且沒有任何測試會紅。

**任何會讓既有資料改變判定結果的改動。** 典型例子：偵測用的正則。`lib/notes.py`
的 `PLACEHOLDER_RE` 認得簡體舊寫法，是因為 vault 裡有既有 Event 用舊寫法；拿掉
它，那些未潤稿的事件會突然通過 `placeholder_content`，佔位文字直接上線。改這種
東西之前，先問「磁碟上已經存在的資料會不會因此換一個結局」。

**確定性（紅線 1）。** 這條鏈對外的承諾是同輸入同輸出。任何 `list(某個 set)`、
任何字典迭代順序、任何 `Date.now()` 進到輸出的地方，都是在破壞這個承諾。CPython
的字串雜湊每個行程都重新隨機化，所以「跑兩次比一比」在同一個行程裡驗不出來——
測試要寫死期望值。

---

## 憑證

**token 只出現在 clone / push 指令裡，絕不寫進這個 repo 任何檔案、不寫進 commit、
不印在摘要裡。**（紅線 6）
