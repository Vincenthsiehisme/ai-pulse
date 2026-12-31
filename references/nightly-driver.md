# 夜班的階段機器：把十七步從散文變成碼

> 這份是**規格**，`scripts/pulse-nightly.py`（階段機器）與 `scripts/nightly-shell.sh`
> （外殼）是它的實作，`scripts/enrich-runbook.md` 是寫的人那一邊的規則。
> 不一致時以本檔為準，**先改本檔再改碼**（紅線 9）。

## 為什麼要有這一層

`enrich-runbook.md` 是一份 356 行的散文，它要求執行的那一方照著跑十七步，而**其中
十幾步是純腳本**。夜班每一晚都在做同一件事：讀那份散文、判斷現在該跑哪一支、
讀它的 exit code、決定那個數字是「沒事」「沒東西」還是「出事了」。

那是把確定性工作交給模型。這個 repo 記錄過的夜班事故，幾乎全發生在這一層：

| 日期 | 發生什麼 | 這一層怎麼擋 |
|---|---|---|
| 2026-08-12 | prep 沒跑，拿**上一班留在 repo 裡的** worklist 把昨天已潤好的 10 則整批重寫，當天該潤的 7 則一則沒碰。commit 訊息看起來很正常 | worklist 的新鮮度由狀態檔記，交棒時對帳 |
| 2026-08-16 | `digest-prep` 跑在 `gate` 之前，挑不到東西**而且不報錯**，只安靜產出一份空清單 | 順序寫死在階段表，前置沒過就不跑 |
| 2026-07-28 | `github-desc-apply` 回 3（收到了但一條都沒過關）被寫成「今晚沒東西要翻」，連續好幾晚沒人發現 | exit code 的語意寫成表，判讀只寫一次 |
| 2026-07-24 | Actions 誤點 96 分鐘，潤稿端 clone 到昨天的 repo，worklist 空，整晚「正常無事」 | `precheck` 是階段之一，今日語料沒到就停（2026-09-24 起不補跑，見下方〈precheck：語料沒到就停，不補抓〉） |
| 2026-08-16 | 「今晚沒素材」跟「今晚有素材而沒寫」在 git 裡長得一模一樣 | 每一段的結果都留痕，包含被跳過的那些 |
| 2026-09-20 | 雲端排程把 session 的工作樹 checkout 在一支臨時分支上，不是 `main`；commit 那一關擋得住，但擋在 commit 才發現，敘述工作早就寫完、錢也花了 | `align-main` 排在最前面，在花任何一分錢寫敘述之前就把「跑在哪一支」定案（見下方〈對齊 main〉） |
| 2026-09-22、09-23 | 雲端排程比誤點的 Actions 早到，`precheck` 自己補跑抓取；Actions 中途把同一天的語料推上 main，夜班最後 push 被拒，兩晚成果都落在 `nightly/` 備援分支 | `precheck` 不再補跑，語料沒到就停（見下方〈precheck：語料沒到就停，不補抓〉） |

七條事故，一個形狀：**判斷的規則寫在散文裡，而散文每晚被重新讀一次。**

## 兩種階段

**`run`**：跑一支腳本。driver 知道它的 exit code 表、要從輸出抓哪一行進摘要。

**`narrative`**：停下來交棒。driver 印出「現在要誰寫什麼、清單在哪、幾筆、結果寫到哪個檔」，然後**以 exit 10 結束**。寫的那一方（排程 agent、互動 session、或人）寫好 JSON 再叫一次 driver，它從狀態檔接回去。

exit 10 是刻意選的：0 是跑完、1 是有事要人看、2 是壞了，**10 是「還沒完，等你」**。三種在 shell 裡分得開，排程那一層才寫得出正確的迴圈。

## 階段表

順序就是 runbook 的順序。**依賴有兩種，混成一種會讓整條鏈在最平常的夜晚停掉**：

```
after   順序依賴：前面那一段沒壞就往下走。前面被跳過是正常的
needs   產出依賴：前面那一段必須真的產出了東西，否則這一段無事可做
```

多數夜晚 `enrich-worklist` 是空的（沒有新事件要潤），那一晚 `enrich-write` 與
`enrich-apply` 都會 `skipped`。若 `gate` 也算成「前置沒產出」而跟著跳過，
dashboard、weekly、narrative、render 會一路連帶跳掉，**整條鏈在最平常的一晚等於
沒跑**，而狀態檔上每一格都寫著 `skipped`，看起來像一切正常。所以 `gate` 對
`enrich-apply` 是 `after`。

反過來 `weekly-prep` 對 `gate` 是 `needs`：它挑的是已發布的事件，
gate 沒真的跑過就挑不到，而且不會報錯（2026-08-16）。每一個 `*-apply` 對它自己那一段
`*-write` 也是 `needs`：那一段被跳過就沒有 result 檔可以寫回。

| # | id | 類型 | 做什麼 | 前置 |
|---|---|---|---|---|
| 0 | `align-main` | align | **先確認站在 `main`、跟 origin 對齊**，再清掉根目錄殘留的敘述產物（見下方〈對齊 main〉） | 無（第一步，前面 stop 會直接終止整輪） |
| 1 | `precheck` | precheck | 今日 `_probe/<date>/report.md`（Actions 那班 probe 的產物）在不在；**不在就 stop，不補跑抓取**（見下方〈precheck：語料沒到就停，不補抓〉） | 無 |
| 2 | `enrich-prep` | run | `pulse-enrich-prep.py` | after precheck |
| 3 | `enrich-write` | narrative | 事件潤稿（六層 prose） | needs enrich-prep；worklist 非空 |
| 4 | `enrich-apply` | run | `--dry-run` 再正式 | **needs** enrich-write |
| 5 | `gate` | run | `pulse-gate.py` | **after** enrich-apply（整段跳過照跑） |
| 6 | `dashboard` | run | `pulse-dashboard.py` | needs gate |
| 7 | `weekly-prep` | run | `pulse-weekly.py prep` | **needs gate**（2026-08-16 那次事故的形狀） |
| 8 | `weekly-write` | narrative | 本週重點 0 到 3 則；交壞了記 noted，不擋整晚 | needs weekly-prep；候選非空 |
| 9 | `weekly-check` | run | `--dry-run` 再正式；dry-run 有退件先**退回 weekly-write 重寫一次** | **needs** weekly-write |
| 10 | `weekly-verify` | narrative | 逐句核對，**另一個模型**；兩個模型一樣就不交這一棒，記 noted | needs weekly-check；有句子 |
| 11 | `weekly-apply` | run | 寫 `_weekly/<日期>.json`，**前面跳過或壞掉也要跑** | needs weekly-prep、after weekly-verify |
| 12 | `narrative-prep` | run | `pulse-narrative-prep.py` | needs gate |
| 13 | `narrative-write` | narrative | 主線 `now`／`next` | needs narrative-prep；worklist 非空（多數夜晚是空的） |
| 14 | `narrative-apply` | run | `--dry-run` 再正式 | **needs** narrative-write |
| 15 | `github-desc-write` | narrative | 榜單中文描述。**清單由 Actions 那班準備**，driver 只讀 | 無（worklist 存在且非空） |
| 16 | `github-desc-apply` | run | `--dry-run` 再正式；dry-run 有退件先**退回 github-desc-write 重寫一次**（見下方〈退件退回重寫一次〉） | **needs** github-desc-write |
| 17 | `title-write` | narrative | Event 中文標題。清單同樣由 Actions 準備 | 無（worklist 存在且非空） |
| 18 | `title-apply` | run | `--dry-run` 再正式；dry-run 有退件先**退回 title-write 重寫一次** | **needs** title-write |
| 19 | `render` | run | `pulse-render.py` | 無（前面 stop 會直接終止整輪） |
| 20 | `commit` | commit | **先確認站在 `main`**，再擋白名單外的改動，然後 `git add -A` ＋ 有變更才 commit ＋ push；main push 失敗改推 `nightly/<日期>-<sha>` 分支（見下方〈push main 失敗時的備援〉），回 `noted` 不是 `stop` | after render |
| 21 | `monitor` | run | `pulse-monitor.py --top 5`，**不准帶警報旗標** | 無（排在 commit 之後：摘要要帶推上去之後的狀態） |

`monitor` 那一條的禁令不是這裡新增的：判準讀本地 `git log`，在 push 之前它會讀到
自己剛建、還沒推出去的那顆 commit 然後回一盞綠燈。理由全文在
`references/health-alarms.md`，selftest 另有一條擋 runbook 出現帶旗標的呼叫。

## exit code 怎麼判讀

每一支的 code 意思不一樣，這張表是唯一的真相源（**從碼讀出來的，不是從 runbook 抄的**）：

| 腳本 | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| `pulse-enrich-prep` | ok | | 壞了 → stop | |
| `pulse-enrich-apply` | ok | **有拒寫**（已潤過的事件）→ 記進摘要，繼續 | | |
| `pulse-weekly` prep | ok | 記進摘要，繼續 | | |
| `pulse-weekly` check | ok | 有退件，或寫稿的結果不能用 → 記進摘要，繼續 | | |
| `pulse-weekly` apply | ok | 有擋下的，或這一天失敗 → 記進摘要，繼續 | | |
| `pulse-narrative-prep` | ok | | 壞了 → stop | |
| `pulse-narrative-apply` | ok | 有退件 → 記進摘要，繼續 | 壞了 → stop | |
| `pulse-github-desc-apply` | ok | **有退件，也有過關的** → 記進摘要，繼續 | 榜與 worklist 都讀不到（**量不到**） | **收到了但一條都沒過關** |
| `pulse-title-apply` | ok | 有退件 → 記進摘要，繼續 | 壞了 → stop | |
| `pulse-gate` | ok | | 壞了 → stop | |
| `pulse-dashboard` | ok | 壞了 → stop | | |
| `pulse-render` | ok | | | |

本週重點那三條都不擋 push：寫不出重點，不該讓當晚的潤稿與發布一起沒了。首頁會留住上一版並標出日期，
監控連兩天沒有結果就叫（`references/weekly.md`〈壞了會看到什麼〉）。

`github-desc-apply` 的 2 與 3 **一定要分開**。2 是抓取鏈那邊出事，3 是這一段沒有成果。
2026-07-28 之前這支一律回 0，於是「25 條全退」在摘要上長得跟「今晚沒東西要翻」一樣。

1 是 2026-10-04 補的，跟 `pulse-title-apply` 的 1 同一個意思。在那之前部分退件也回 0：
2026-10-03 那晚清單 79 筆、交回 79 筆、只寫入 46 筆，33 筆因為超過 60 字被退件，
摘要上那一格是 `ok rc=0`，狀態檔也沒有留輸出（`keeps_output()` 只留 `noted` 的），
退件理由只活在雲端 session 的 stdout 裡。10-01、10-02 兩晚清單各 25 筆、
寫入只有 17 與 13 筆，差額去了哪裡同樣看不到。

## 交棒協定

driver 停在 narrative 階段時，印出的東西要讓接手的一方**不必再讀 runbook 也知道要做什麼**：

```
[narrative] enrich-write
[model] write
  清單：_probe/enrich-worklist.json（7 筆，prep 於 2026-09-15T19:12:03Z 產出）
  規則：scripts/enrich-runbook.md〈流程 步驟 2-3〉與〈speak-human-tw 規則摘要〉
  產出：enrich-result.json（dict keyed by event_id）
  紅線：判斷不由你決定發不發、只依證據不編造、去 AI 口吻
```

第二行是這一棒的角色。`check` 只有 weekly-verify 用，外殼看到它就換成 `NIGHTLY_CHECK_MODEL`。

**規則本身不複製到這裡。** runbook 是那一邊的正本，driver 只指過去。同一句規則兩份，
改一處忘一處，而讀的人不知道哪份是真的。

收回來的時候 driver 檢查三件事，任一不過就 exit 2 並指名：

1. 結果檔存在且是合法 JSON
2. **它對應的是這一輪的 worklist**（狀態檔記著 prep 的時間戳與筆數）
3. 結果的 key 是 worklist 的子集（多出來的 key 代表寫的人拿錯清單）

第 3 條有兩種模式，因為六段的產物形狀不一樣：

```
keyed    dict keyed by worklist 的 key 欄位。enrich（id）、narrative（slug）、
         github-desc（full_name）、title（id）、weekly-verify（句子 id）都是這種，比對 key 的子集關係
single   單一物件。weekly-write 交的是 stories 與 threads，沒有 key 可以比對，
         只驗它是一個非空的物件，內容由 pulse-weekly.py 的退件規則管
```

第 2 條是 2026-08-12 那次事故的補丁。那一晚的 worklist 是上一班留在 repo 裡的，
而它躺在那裡是因為它進版控，不是因為它是今天的。

## 退件退回重寫一次

`github-desc-apply` 與 `title-apply` 這兩段，apply 的 `--dry-run` 回「有退件」的離開碼時，
driver **先不正式寫入**，把對應的 `*-write` 那一段改回 `waiting`、把 dry-run 的輸出
（每一條退件的理由與譯文）印給寫的那一方，以 exit 10 結束。寫的人只改被退的那幾條、
存回同一個結果檔，再叫一次 driver；driver 重新對帳、再跑一次 dry-run，這一次不管
結果如何都正式寫入，退件照樣記進摘要。

```
github-desc-write ok ─► apply --dry-run rc=1 ─► 退回 github-desc-write（waiting，exit 10）
                                              └► 寫的人改被退的那幾條 ─► run
github-desc-write ok ─► apply --dry-run rc=1 ─► 已退回過一次 ─► apply 正式寫入 rc=1 → noted
```

為什麼要有這一步：上限、黑名單這些退件規則是機械的，寫的人看得到理由就改得掉，
但退件理由原本只在第二天的摘要裡，而寫的人第二天是另一個 session。2026-10-03
那晚 33 筆退件幾乎全是「超過 60 字」，交棒訊息裡明寫了 ≤60 字也一樣——數中文字數
不是模型可靠的事，看到「81 字，超過 60」再改才可靠。

| 規則 | 理由 |
|---|---|
| **一晚只退回一次**（`MAX_BOUNCES = 1`） | 退回第二次還改不好的，多半是規則跟這一條本身合不來（例如整句是產品名），再退只是燒錢。第二次照樣正式寫入，退件進摘要，隔天 prep 會再排 |
| **只有宣告了 `bounce` 的 apply 會退回** | 兩段翻譯與本週重點的退件都是寫的人改得掉的；enrich、narrative 的退件常是證據不足或清單過期，退回去也寫不出來 |
| **哪些離開碼算「有退件」寫在階段表**（`bounce.codes`） | desc 是 1 與 3，title 與 weekly-check 是 1。title 的 1 也包含「拒寫」（譯文已經有效，清單是舊的），那種寫的人不用動，交棒訊息明寫只改 `[退件]` |
| **退回過幾次記在 `*-write` 那一格**（`bounces`、`bounce_rc`） | 摘要那一行接一句「dry-run 退件後退回重寫過 1 次」。退回是一個被記錄的事件，不是安靜重試 |
| **交棒訊息寫明結果檔放在 repo 根目錄**（`result_line()`，一般交棒與退回共用） | 只寫檔名的話，寫作端要自己猜位置，而它剛讀完的清單在 `_probe/`。2026-12-24 那晚退回的 title-write 存成 `_probe/title-zh-result.json`，快照比對照規矩擋下，整晚不 commit，當天已寫好的每日精選一起沒了 |
| **重新對帳照舊** | 第二次交回來一樣檢查 worklist 沒被換、key 是子集；退回不放寬任何一條 |
| **兩段 apply 的摘要那一格抓總結行**（`summary_grep`） | `過關 46／退件 33；…`、`寫入 1 則，退件 0 則`，不是只有 `rc=0`。全部過關的晚上也看得到翻了幾條 |

外殼（`nightly-shell.sh`）的 `NIGHTLY_MAX_HANDOFF` 預設 10：六段交棒加三次退回是 9，
還在上限內。雲端 routine 沒有這個外殼，迴圈由 prompt 第 2 步的「回 10 就照交棒訊息寫、
再跑一次」驅動，退回的交棒訊息走同一條路，prompt 不用改。

## 狀態檔

`_probe/nightly-run.json`，**進版控**，理由跟 `_weekly/` 一樣：
一晚一次 diff 不是噪音，而「今晚沒事做」跟「今晚沒跑到」在 git 裡不能長得一樣。

時間戳一律走 `lib/clock.utc_stamp()`（`2026-09-15 19:08Z`，分鐘精度）。**腳本不自己
取日期**，那是 `lib/clock.py` 的獨佔職責，selftest 有一條掃全 repo 擋這件事。

```json
{
  "date": "2026-09-15",
  "started_at": "2026-09-15 19:08Z",
  "updated_at": "2026-09-15 19:41Z",
  "finished": false,
  "stages": [
    {"id": "precheck", "status": "ok", "note": "今日 corpus 已就緒", "at": "..."},
    {"id": "enrich-prep", "status": "ok", "note": "待 enrich=7 已跳過=3",
     "worklist": {"path": "_probe/enrich-worklist.json", "count": 7, "at": "..."}},
    {"id": "enrich-write", "status": "waiting"}
  ]
}
```

`status` 六種，**各自代表不同的動作**，不要合併：

```
ok        跑完，沒事
skipped   前置不成立而跳過（例：worklist 是空陣列）→ 這是正常的一晚
absent    該有的東西不存在（例：Actions 沒準備清單）→ **這不是 skipped**，是別人出事了
waiting   停在這裡等人寫
noted     跑了，有事要人看（退件、拒寫、壞檔），但不擋後面
stop      壞了，整條停住
```

`skipped` 與 `absent` 分開是 runbook 反覆強調的那件事：清單是空陣列代表今晚沒東西要
做，檔案不存在代表上游那一班出事了，兩者要人做的動作完全不同。

## 摘要

runbook 步驟 18 列了六七行必須貼進摘要的輸出，漏掉 prep 那一行就**證明不了清單是
今晚產的**。driver 從狀態檔組這份摘要，不靠人記得貼。

摘要寫進 `_probe/nightly-run.json` 之外，也印到 stdout 供呼叫端轉發。**它要落在一個
人看得到的地方**，那是呼叫端的責任，不是這一層的。

## 外殼：迴圈是 shell 的

`scripts/nightly-shell.sh` 是呼叫端。它做的事只有一件：driver 回 10 就把那份交棒訊息
原樣餵給一個**獨立的** `claude -p`，寫完再叫 driver 接回去。

```
driver 回 10 ──► claude -p（只有 Read/Write/Glob/Grep）──► 寫出 result 檔 ──► driver 接回
```

**一棒一個 session，不是一個 session 裡開 subagent。** headless 開得了 subagent
（2026-09-15 實測 `spawned: 1, completed: 1`），但用不到，而且一棒一個 session 更好：

```
context 最小   每一棒只看到自己那一段的清單，看不到別段的
成本可預測     五段各自獨立，一段爆掉不會把整晚的 context 拖著
失敗隔離       某一棒寫壞了，driver 在對帳時擋下來，其餘的狀態還在
```

**寫作端的工具白名單是它能造成的傷害上限**：`Read Write Edit Glob Grep`，沒有 Bash。
Edit 是 2026-12-04 補的：退件退回重寫那一棒要改已經寫好的交棒檔，寫作端會用 Edit，白名單沒有它時
（分支實跑 run `47215093761` 的 title-write 第二棒）7 次 Edit 全被拒，退件照舊。Edit 跟 Write 一樣改得到
任何檔，改了哪些由下面的快照比對守。
拿不到 Bash 就跑不了 apply、commit、push，所以「判斷不由你決定」那條紅線不只是
寫在 prompt 裡的一句話，是它辦不到的事。selftest 有一條擋 `bypassPermissions`
與 `--dangerously-skip-permissions`：那兩個旗標會讓白名單失效，而失效的時候
畫面上什麼都看不出來。

**派工第一行是身分句**（「你是 ai-pulse 夜班的寫作端，不要跑任何啟動序列」）。
少了它，全域 `CLAUDE.md` 的啟動序列會讓寫作端去讀 vault 的 profile 與日誌，
而那一段工作一個字都用不到。

**交棒次數有上限**（`NIGHTLY_MAX_HANDOFF`，預設 10）。沒有上限的迴圈會在 driver
因為某個沒想到的狀態一直回 10 的時候，整晚反覆叫 claude。那是會燒錢的失敗模式，
而且它不會報錯。

**寫作端只准寫交棒檔，外殼每一棒都比對。** 比對是 `scripts/nightly-writer-check.py`：交出去之前
`snapshot` 拍一張工作樹快照（repo 全部的檔，加上 `.git/` 的 config、hooks、info、HEAD，各自的大小、mtime、mode），
寫完 `check` 再拍一張比。變了、而且不是 `ROOT_RESULT_FILES` 的路徑，外殼 exit 2，不交回 driver。為什麼要這一關：
雲端 routine 有 `nightly-guard.py` 擋（`references/nightly-guard.md`），Actions 上那支 hook 不作用
（它只認雲端 session 與 routine 的身分句）。寫作端改了 `scripts/` 底下任何一支、或寫一顆
`__pycache__/*.pyc`（`git status` 看不見），driver 下一步就執行它，而那個 job 帶著能推 `main` 的 token。
`Write` 寫不到啟動目錄之外是 Claude Code 自己的邊界，這一關只管 repo 與 `.git/`；比對副本放在 repo 外，
靠的也是這條邊界。

**比對本身不能執行寫作端碰得到的任何東西。** 2026-12-04 PR #117 的 Codex 審查兩輪各抓到一條「比對抓到之前，
寫作端的碼已經帶著 API key 執行了」，追下去還有第三條，所以比對腳本：

- **不呼叫 git。** `.git/config` 的 `core.fsmonitor`、`core.hooksPath`、`filter.*`（配 `.gitattributes`）在
  `git ls-files` 讀 index 時就會執行。只看檔案系統（`os.lstat`）。
- **只 import 標準庫、跑副本、帶 `-I`。** 直接跑 repo 裡的腳本會把那個資料夾放進 `sys.path` 最前面，
  寫作端在旁邊放一支跟標準庫同名的 `.py`，比對自己 import 時就執行了；寫作端改寫比對腳本本身，比對就永遠放行。
  外殼在第一棒之前把它複製到 repo 外的暫存目錄，之後一律 `python -I <副本>`。
- **比大小、mtime、mode，不比內容雜湊。** snapshot 與 check 之間只有寫作端在動（driver 不在這段時間跑），
  Write／Edit 一定更新 mtime，寫作端沒有工具改回去。`.git/` 的 index、objects、logs 不比：Claude Code 自己跑
  `git status` 也會動 index，而它們是資料、不會被執行。

**寫作端碰得到什麼，這一份是封閉清單**：

- **它執行的程式**：工具只有 `Read Write Edit Glob Grep`，沒有 Bash、沒有網路。Claude Code 自己會在
  工具前後跑 settings 裡的 hook，而 repo 的 `.claude/settings.json` 掛著跑 repo 內 Python 的 hook：寫作端
  先改寫那支，它就會在快照比對之前帶著 API key 被執行。所以寫作端一律 `--setting-sources user`，不載入
  repo 的設定（Actions 上沒有 user 設定）。不用 `--bare`：它連工具組都換成極簡版（只剩 Bash、Edit、Read，沒有
  Write），寫作端建不了交棒檔，分支實跑 run `47223481053` 交棒 8 次全空轉。
  寫作端的 `GIT_DIR` 指到不存在的地方：Claude Code 自己也會跑 git，寫作端先改 `.git/config` 的
  `core.fsmonitor`，同一個 session 裡的 git 就會執行它，等不到比對。寫作端用不到 git。
- **它寫得到、之後會被執行的地方**：repo 工作樹（driver 跑的 Python、外殼自己）、`.git/` 的設定與 hooks，
  由上面的比對擋；比對自己不執行它們。比對擋下之後也一樣：外殼交出去之前在 repo 外立一個汙染標記，
  比對過了才拆；沒過、寫作端出錯或被逾時砍掉，標記留著，摘要與收尾就只用 `cp` 留救援包、上傳 artifact，
  不碰 git、不跑 repo 的碼（Codex 審 #117 第四輪：比對擋下之後，收尾的 `git status` 照樣執行了寫作端寫的
  fsmonitor，而這個 job 能推 main）。下一個 job（`finish`）是全新的 checkout，不受影響。
- **它讀得到的祕密**：行程環境裡的 `ANTHROPIC_API_KEY`、actions/checkout 存在 `.git/config` 的 GitHub token。
  沒有網路，唯一的外流路徑是寫進交棒檔、被 commit 進公開 repo，所以比對同時掃變了的檔有沒有這兩樣的
  原文，有就 exit 2、只列路徑。**只抓原文**：被 prompt injection 的寫作端把 key 編碼過再寫，掃描抓不到。
  這一層由使用者裁定接受（2026-12-04），止損靠 console 替這把 key 設的每月花費上限；要防到編碼那一層，
  得把寫作端放進讀不到 secret 的隔離環境，沒做。

所以整條鏈的分工是：**迴圈是 shell 的、判斷是 driver 的、寫作才是 LLM 的**。
這個 repo 對外的承諾（runtime 0 LLM 判斷）在這裡照樣成立：LLM 一個判斷都不做，只寫字。

### precheck：語料沒到就停，不補抓

**這是 2026-09-24 改的。** 在那之前，`precheck` 看到今日 `_corpus/<date>/` 不在，會自己
補跑一次 robots-recheck → probe → score → cluster。那條後路是 2026-09-15 在本機 launchd
上設計的，當時本機網路全通，補跑抓到的東西跟 Actions 一樣。搬到雲端排程
（`claude.ai/code/routines`）之後，這個前提沒了，而沒有任何東西檢查到：

```
2026-09-23 雲端補跑   33 條來源  200 的只有 2 條（src-anthropic-news、src-msr-blog）
                      24 條 robots.txt 取不到、2 條 GitHub http 403、5 條 dormant
                      官方線 50 則
同一天 Actions         438 則，四條線
```

所以補跑在雲端只要走到就是壞的，差別只在壞成哪一種：

- **撞到 Actions。** Actions 誤點落在夜班執行窗裡，會把同一天的語料先推上 `main`，夜班最後
  push 必然 non-fast-forward。2026-09-22、09-23 兩晚都是這樣，成果落在 `nightly/` 備援分支，
  而備援分支併不回去：兩邊抓的是同一天，`_corpus/<date>/`、`_probe/state.json` 等檔一定衝突。
  在 push 那一步加「fetch 後重推」救不了同一個衝突。
- **沒撞到。** 夜班先推，main 上就多一份只有兩條來源的語料，當晚的潤稿與每日精選用它做，
  摘要只多一行「今晚由潤稿端補跑抓取」。2026-09-17、09-21 兩晚是這樣（各 10 則，同一天 Actions
  438、458 則）。

補跑原本擋的是 2026-07-24 那種空轉：比 Actions 早到，拿昨天的 repo 整晚「正常無事」。那件事
現在由停下來擋：**語料沒到就 stop**，note 指名缺哪一天，exit 2。

「語料到了沒」看的是 `_probe/<date>/report.md`，不是 `_corpus/<date>/`。`pulse-probe.py` 只替有
資料列的來源寫 `_corpus/<date>/<source>.jsonl`，整班都回 304 或 0 筆的時候那個目錄根本不會建，
但報告、`source-runs.jsonl` 與 commit 照寫、exit 0。拿目錄當證據，會把合法的空班誤判成 Actions
還沒到，整晚停掉（連空日該寫的 retrospective 都沒寫）。報告跟 corpus 是同一次執行寫的，有 corpus
的日子一定有報告，所以換判準只在空班那一天換結局。這也是 `lib/corpus.run_days()` 判「這班跑過了」
用的同一個判準，報告因此走原子寫入（`references/atomic-writes.md`）。

已知不擋的一種：Actions 誤點到跨 UTC 午夜，報告寫的是前一天、夜班算的是後一天，會停住。
近半個月最晚 20:10Z，離午夜還有近四小時；真的發生是大聲停住、隔天那一班照樣把待潤事件挑回來，
不為它加判斷。stop 不寫 `finished`，同一個
UTC 日之後再觸發一次，`precheck` 會重新判斷，不需要 `--reset`。**重新判斷不等於重新拉資料**：雲端排程每次觸發都是全新 clone，
下一次拿得到 Actions 剛推上的語料；在同一個工作樹手動重跑則要先自己 `git pull --ff-only`，driver 不替你拉。
`align-main` 在同一輪只跑一次，而且站在 `main` 上時本來就不 fetch，它不是用來拉新資料的。

**什麼時候觸發是排程那一層的責任，不在這支 driver 裡。** 夜班要在 `data-refresh.yml` 那一班
收工之後才開跑，而 Actions 的 cron 是「最早不早於」，近半個月實際開跑落在 17:53–20:08Z，
排在 16:00Z。固定時鐘挑哪個時間都是在賭誤點。

### 觸發：Actions 推完語料，同一個 workflow 接著跑夜班

**這是 2026-12-04 改的。** 夜班是 `data-refresh.yml` 裡接在 `refresh` 後面的 `nightly` job：語料推上
`main` 之後，同一個 workflow run 接著 checkout `main`、跑 `scripts/nightly-shell.sh`。寫作端的
`claude -p` 吃 repo secret `ANTHROPIC_API_KEY`，按量計費，不屬於任何 claude.ai 組織。

為什麼要改：2026-09-28 起觸發是 `refresh` 最後一步 POST 雲端 routine 的 `/fire`。routine 掛在某個
claude.ai 組織的方案底下；2026-12-03 那個組織的 Claude Code 網頁版停用，`/fire` 照樣回 HTTP 200
與 session 網址，那個 session 卻沒有執行。那晚沒有潤稿，站停在前一天，而 Actions 全綠：`/fire`
那一步只量得到「叫了」，量不到「跑了」。換成在 Actions 裡跑，叫跟跑是同一件事，沒跑就是那個 job 紅。
2026-09-24 之前的時鐘觸發與 09-28 的 `/fire` 改道，經過在 git 歷史與 `BACKLOG.md`
〈兩條夜間鏈只靠時鐘耦合〉。

規則：

- **只認 `schedule` 那一班，手動 Run 要明講。** 白天手動 `workflow_dispatch` 一次也跑夜班的話，
  那個 UTC 日的一輪會在晚上真正那班之前就用掉。手動 Run 要勾 `fire_nightly` 才跑，預設不勾。
- **條件綁 `refresh` 的 push 那一步成功，不綁整個 job；掛 `always()`。** `refresh` 最後還有
  selftest，它紅了語料照樣已經在 `main` 上，夜班照跑。push 失敗時 `main` 上沒有今天的語料，不跑：
  那一晚要紅的是 push。`refresh` 用 job output `pushed`（push 那一步的 `outcome`）把這件事交出去。
- **checkout `main`，不是觸發當下那顆。** 預設的 `github.sha` 是 `refresh` push 之前的 commit。
- **API key 只掛在跑外殼那一步。** 掛在 job 層，同一個 job 裡每一步、包括跑 repo 腳本的那幾步都拿得到。
  key 沒設那一步直接紅，不跑外殼，原因寫進 step summary。
- **夜班 job 每一步都有自己的逾時，job 的（120 分）大於它們的總和**（外殼那一步 45 分）。 job 逾時會把整個 job 砍掉，後面的摘要、成本與
  狀態收尾都不跑；step 逾時只讓這一步紅，收尾照樣跑。
- **model 寫完整 id（`claude-sonnet-5-5`）、CLI 釘版本。** alias 或 latest 一漂，`--output-format json`
  的欄位與計價跟著漂，成本帳就量不到。
- **外殼的離開碼照 driver 的判讀**：0 綠；1 是跑完但有事要人看，綠、標 warning；2 是壞了，紅。
- **收尾是確定性步驟，不交給 LLM。** 成本帳一顆（〈一晚花多少錢〉）、狀態檔一顆
  （`chore: nightly run state <日>`，見〈狀態檔的最後一段不在同一顆 commit 裡〉），只准狀態檔一個檔；
  工作樹還有別的改動（driver 中途停下的半成品）就不 commit 狀態檔、紅燈，成本那顆照樣推。夜班紅了也照樣收尾。
  push 重試三次，還是推不上 main 就把整個 HEAD 推到 `nightly/<日>-<sha>` 備援分支，跟 driver 的備援同一個形狀
  （〈push main 失敗時的備援〉），不 rebase、不強推。推之前先把 commit bundle、狀態檔、成本列包一份，
  收尾那一步紅了就上傳成 artifact `nightly-rescue`（保留 14 天）：推不上去多半是網路或 GitHub，備援 push 走同一條路。
  救援包是收尾那一步的第一件事：狀態檔、成本列、`git status` 先存，bundle 在 commit 之後補上。
  摘要（`pulse-nightly.py summary`）寫進那一班的 step summary。
- **部署與死人開關在最後的 `finish` job。** 用 `GITHUB_TOKEN` 推的 commit 不觸發 `pages.yml`
  （GitHub 擋工作流互相觸發），所以 2026-12 以前站台其實靠雲端夜班的 push 才部署。`finish` 用
  `gh workflow run pages.yml`（workflow_dispatch 是例外）叫部署，再跑死人開關。它在夜班紅了也跑：
  語料要部署，死人開關正是要在夜班壞的那晚叫。死人開關以前排在夜班之前，量到的永遠是「今晚還沒潤」。
- **驗分支用 `nightly_only`。** 手動 Run 勾它：跳過 `refresh`，把分支的碼併上 `origin/main`、在本機叫
  `main`（`align-main` 只肯在 `main` 上跑），driver 帶 `--no-push`，成本與狀態檔不 commit。花的是真的額度。

已知不擋的兩種：

- **Re-run。** 在 Actions 頁對 `schedule` 那一班按 Re-run，`github.event_name` 仍然是 `schedule`，
  會再跑一次夜班。第一次跑完了，第二次 driver 印「已經跑完」。Re-run 是人的動作，人知道自己在補什麼。
- **Actions 跨過 UTC 午夜。** probe 用開跑當下的 UTC 日寫 `_probe/<日>/`，driver 也用跑起來當下的
  UTC 日找報告。2026-08-27 那班 08-28 00:39Z 才收工、報告寫成 `2026-08-28`。兩種壞法：整班都在午夜
  之後，夜班做的是 D+1，當晚 D+1 真正那班再跑時 driver 說「已經跑完」，那一班的語料沒潤（2026-11-25、
  11-27 兩晚就是這樣：`refresh` 23:52Z、23:49Z 才跑，跟前一班落在同一個 UTC 日）。排程班碰到這種情況
  driver 回 2、`nightly` job 紅（workflow 只在 schedule 設 `NIGHTLY_ALREADY_DONE_FAILS=1`），不再整班綠；probe 在午夜前、
  夜班在午夜後，夜班找不到 D+1 的報告，停在 precheck。同一個 workflow 裡兩個 job 隔幾分鐘，第二種的
  機會比 `/fire` 時更小，但沒有消失。根治是 driver 吃語料日期參數，這一版沒做，記在 `BACKLOG.md`
  〈兩條夜間鏈只靠時鐘耦合〉。

### 對齊 main：開跑前，不是 commit 前

**這是 2026-09-20 才長出來的一關。** 雲端排程（`claude.ai/code/routines`）把 session
的工作樹 checkout 在一支平台自建的臨時分支上（例如 `claude/gifted-faraday-nzxg63`），
不是 `main`。`align-main` 加之前，這件事要等到 `commit` 那一關的
`on_target_branch()` 才會被發現——但那時候敘述工作（`enrich-write` 到
`title-write`）早就跑完、`claude -p` 的錢也花了，整晚的成果因為卡在 commit
而全部推不上去。09-18、09-19 兩晚能推上 main，是那兩晚的寫作端自己讀了
`pulse-nightly.py` 的碼、臨時做了 `git checkout main && git merge --ff-only
origin/main` 才過的，**不是這支 driver 保證的**；09-20 沒有人做這件事，
就整晚白跑。`align-main` 把同一個對齊挪到最前面，在花任何一分錢之前就把
「跑在哪一支」定案。

**只在工作樹乾淨時切分支。** 站在別的分支又有未提交改動，代表有人正在用這個
工作樹做別的事，driver 沒有能力判斷那些改動該留還是該丟，不猜，停下來——跟
下面〈commit 前的兩道關〉的「地點錯了，內容再乾淨也是推到錯的地方」是同一個
判斷，只是這裡反過來：**內容不乾淨，連地點都不猜著換。**

**對齊失敗（`git fetch`／`checkout`／`merge --ff-only` 任何一步非零）一律 stop**，
不猜怎麼合併。`merge --ff-only` 理論上不該失敗——這支分支是這次 session 才剛從
遠端建的，本地 `main` 應該是 `origin/main` 的祖先——但「理論上不該發生」正是這個
repo 記過最多次的一句話，真的發生時交給人，不是找一種合併策略把它兜過去。

**同一次順手清掉根目錄殘留的敘述產物**（`ROOT_RESULT_FILES`：`enrich-result.json`、
`weekly-result.json`、`weekly-verdict.json`、`narrative-result.json`、`title-zh-result.json`、
`github-desc-result.json`）。這五個檔只該在同一輪的兩次 `run` 之間短暫存在——
2026-09-15 一次手動實跑後忘了收，本機排程往後三晚都拿它們當成「這一輪的結果」
對帳，一直卡在 `enrich-write`。清理跟分支對齊放進同一個階段，是因為兩者要的
「只做一次」保證完全一樣：`align-main` 一旦記成 `ok`／`noted`，同一個 UTC 日
之後每次 `run` 都會跳過它，天然不會清到正在交棒中的檔。**清掉的東西要留痕**：
回傳被刪的檔名，寫進這一段的 note，不要默默刪掉——「今天特別乾淨」跟「有東西
被默默清掉」在摘要上不能長得一樣。

### commit 前的兩道關，順序不能換

**一、站在哪一支。** 排程跑的是本機工作樹，而工作樹會停在人上次切過去的地方：
某支 feature 分支、某次 review 留下的 detached HEAD 都算。不是 `main` 就 stop，
並說出實際在哪一支。

這擋的是 2026-09-11 那次事故的**另一半**。那一晚活做完了、commit 也建了，而它落在
一支 session 自己的分支上、沒有到 `main`，三天沒有人知道。那次的原因在 Cowork 那一邊，
搬到本機之後同一個形狀換一個入口回來：只要工作樹剛好停在別的分支，夜班就會把一整晚
的資料 commit 推到那裡去。夜班沒有能力判斷那支分支該不該收，所以不猜，停下來。

**二、改動的路徑。** 白名單外的東西一律不推（碼、CI、`_config` 的判斷邏輯走 PR）。

順序不能換：先確認地點，再確認內容。地點錯了的話，內容再乾淨也是推到錯的地方。

### push main 失敗時的備援：改推分支，不是 stop

2026-09-18 加。這條鏈原本只在本機 launchd 跑，push 失敗的成本是「重試一次」；
但雲端排程（`claude.ai/code/routines`）跑在拋棄式容器裡，**commit 建了、push
不出去，資料就跟著容器一起永久消失**——2026-08-05、2026-09-11 兩次事故都是
這個形狀，只是那時候活還沒做完就先斷在別的地方，這次要擋的是「活做完了、
commit 也建了，最後一步失手」。

所以 `main` push 失敗時不再直接 `stop`：改推 `nightly/<UTC 日期>-<short-sha>`，
status 回 `noted`——資料沒丟，只是要人手動把這支分支併回 `main`。連備援分支
都推不上去才是真的 `stop`。分支名**不沿用**舊 routine 用過的 `claude/` 前綴：
上面〈狀態檔的最後一段不在同一顆 commit 裡〉附近的歷史裡，`references/
health-alarms.md` 記過 9 支 `claude/*` 的舊命名殘留 ref 讓「未收分支」警報分
不清哪些早就進了 `main`，這裡換一個新前綴，不要跟那批混在一起。

推分支「成功」不等於遠端真的收到——這條鏈過去的失效模式就是「自己以為推上去
了」，所以推完要 `git fetch origin` 再 `git branch -r --contains <sha>` 親眼
確認一次，兩者都寫進這一階段的 note。

### 一晚花多少錢，要是一個被記錄的量

**量不到跟 0 不一樣。** 一晚每一段都跳過是真的 0；沒有人把數字傳回來是量不到。
兩者長得一樣的話，「這條鏈很便宜」跟「沒有人在量」就分不出來，而那是這份文件
從第一行講到現在的同一個形狀。所以量不到的那一格寫 `null`、印原因，不寫 `0`。

數字有三個來源，看夜班跑在哪裡：

- **Actions（2026-12-04 起的正常路徑）。** 跟本機外殼一樣記回狀態檔，另外每一棒把 `claude -p` 的
  JSON 回應交給 `nightly-cost.py --cli-row`，在 repo 外的暫存檔附加帳本一行（`lib/nightcost.cli_row()`）；
  收尾由 workflow 跑 `nightly-cost.py --commit-rows` 一次併進帳本並 commit（作者 `ai-pulse-cost`，訊息
  `chore: nightly cost <日>`，跟雲端那種同一個格式），push 由 workflow 那一步做。一棒一個 session、一行，
  `date` 取狀態檔那一天（讀不到就不寫，不猜），金額直接取 `total_cost_usd`：API key 按量計費，CLI 回的
  就是實際花費，`price_table` 記 `claude-cli-total_cost_usd`，跟照牌價換算的那種分得開。CLI 沒回
  `total_cost_usd` 時 `usd_equiv` 是 `null`、`note` 寫原因。
- **本機外殼。** 外殼用 `--output-format json` 叫寫作端，把 `total_cost_usd` 記回
  狀態檔那一段的 `cost_usd`，摘要印當晚總額。2026-09-15 實測（sonnet，一份 40 則
  Event 的 vault）：`title-write` 那一棒 3 筆標題翻譯花 `USD 0.2708`。
- **雲端排程。** 寫作端跟迴圈是同一個 agent，沒有外殼替它記。改由收尾的 Stop hook
  `scripts/nightly-cost.py` 讀平台給的 transcript（hook stdin 的 `transcript_path`）
  自己算，寫進 `_probe/nightly-cost.jsonl`，並自己 commit、push（條件與它為什麼不經過
  守門，見 `references/nightly-guard.md`〈成本帳：守門之外唯一會 commit 的程式〉）。

**雲端的算法**（純函式在 `scripts/lib/nightcost.py`）：

- **主檔加上 subagent 的 transcript 一起讀。** subagent 的 request 不在主檔裡，存在
  `<transcript 去掉 .jsonl>/subagents/` 底下（含 `workflows/` 之類的巢狀目錄）的 `*.jsonl`，
  主檔只留 `Agent` 的 tool_use（2026-09-30 在本機 `~/.claude/projects/` 實查過這個結構）。
  只讀主檔會安靜少算 subagent 那一截。目錄不存在就是沒有 subagent；目錄或檔讀不到、任何一行
  不是合法 JSON，那一行的 `usd_equiv` 寫 `null`、`note` 寫哪個檔哪一行。`date` 只看主檔。
  **主檔也是同一套**：主 transcript 任何一行不是合法 JSON，同樣寫 `null` 與檔名、行號。守門讀
  transcript 的函式會安靜跳過壞行（它只要找第一則訊息），成本帳不能沿用：跳過的那一行可能正是
  一個 request，少算了還照樣給金額。
- 只看 `type: assistant` 而且帶 `message.usage` 的行。同一個 request 在 transcript
  裡會拆成好幾行（一個 content block 一行，`usage` 每行重複），所以**同一個
  `requestId` 只算一次**，沒有 `requestId` 就看 `message.id`，兩個都沒有就一行算一個。
  同一個 key 出現好幾次時取最後一行的 `usage`。
- 分五類加總：`input_tokens`、`output_tokens`、`cache_read_input_tokens`、cache 寫 5 分鐘
  （`usage.cache_creation.ephemeral_5m_input_tokens`）、cache 寫 1 小時
  （`usage.cache_creation.ephemeral_1h_input_tokens`），依 `message.model` 分開算。
- 等價 USD ＝ 各類 token ÷ 1,000,000 × 下表單價，加總後四捨五入到小數 6 位。
  這是 **API 牌價的等價值**，不是帳單：雲端排程走訂閱額度，實際扣的不是這個數字。
  它回答的是「這一晚如果照 API 計價值多少」，拿來比晚與晚之間的量級。
- **算不出來就寫 `null`**，token 照記，`note` 寫原因：
  - 表外的 model，而且那個 model 在這個 session 有非零的 token（token 全是 0 的列，例如
    平台自己插的 `<synthetic>` 訊息，不管單價是多少都是 0，不讓那一行變成量不到）。
  - 有 cache 寫卻沒有 5m／1h 的拆分，或 5m＋1h 加總跟 `cache_creation_input_tokens`
    不相等，**大於、小於都算**：兩種寫入價差 1.6 倍，猜一種等於編一個數字。
  - `usage.speed` 不是標準速度（`standard`），或 `usage.server_tool_use` 有非零用量
    （例如 `web_search_requests`）：牌價表沒有這兩種的價，照標準價算就是少算。

**牌價表**（每百萬 token 美元；來源：claude-api skill 的模型表與 prompt-caching
說明，2026-09-25 取）：

| model | input | output | cache 讀 | cache 寫 5 分鐘 | cache 寫 1 小時 |
|---|---|---|---|---|---|
| `claude-sonnet-5-5` | 2.00 | 10.00 | 0.20 | 2.50 | 4.00 |

表的版本記在每一行帳本的 `price_table`（`claude-api-2026-09-25`）。改牌價就換一個
版本字串，舊的行不回頭重算：那一晚是照哪一版算的，要看得出來。

**帳本**：`_probe/nightly-cost.jsonl`，進版控，**一個 session 一行**，key 是 `session_id`：

```json
{"date": "2026-09-30", "session_id": "…", "requests": 41,
 "by_model": {"claude-sonnet-5-5": {"requests": 41, "input": 120, "output": 38000,
              "cache_read": 5200000, "cache_write_5m": 0, "cache_write_1h": 310000,
              "cache_write_unsplit": 0, "usd_equiv": 2.8}},
 "input": 120, "output": 38000, "cache_read": 5200000, "cache_write_5m": 0,
 "cache_write_1h": 310000, "usd_equiv": 2.8, "price_table": "claude-api-2026-09-25",
 "note": null}
```

`date` 是 transcript 第一筆帶時間戳的紀錄的 UTC 日期，也就是 session 開始那天；
跨 UTC 午夜的 session 不換天。同一天可以有好幾行（例如白天手動觸發一次、當晚排程再一次），
讀的那一方依 `date` 加總。整檔原子寫。

**量到第一次工作樹乾淨的 Stop 為止，每個 session 只 commit 一次。** Stop 每收尾一輪就觸發
一次；工作樹還有帳本以外的改動（通常是 driver 寫的狀態檔還沒被 agent commit）時 hook 整個
跳過，第一次看到工作樹乾淨的那一輪才寫帳本、commit、push。之後 HEAD 的帳本已經有這個
`session_id`，同一個 session 再觸發 Stop 就整個跳過，不寫也不 commit。代價是那一輪之後
被多擋的幾輪不記：少記的是收尾那幾輪的 token，換來的是不會每擋一輪就又 commit、又 push、
又製造下一輪的競態。

**誰讀它**：

- 摘要「寫作端成本」那一行。driver **只在建立新一天的狀態檔時**讀帳本一次，把 `date`
  等於昨天（UTC）的所有行加總放進 `state["cost_prev"]`，同一天之後的 `run` 不再改它。
  不這樣做的話，同一晚 Stop 之後再 `run` 一次，今天記到的金額會混進來，摘要中途改字，
  守門的 Stop 比對就對不上（`summary_lines(state)` 只吃狀態檔，簽名不動）。昨天任一行
  `usd_equiv` 是 `null`，那天的金額就是 `null`，原因列出那幾行的 `note`，不把 `null` 當 0 加。
  那一行有五種長相：本機外殼有 `cost_usd` 時照舊印當晚總額；否則
  - 有前一晚金額：`前一晚 USD x（API 等價，<日期>，收尾 hook 記）`
  - 前一晚量不到：`前一晚**量不到**（<日期>，<原因>）`
  - 昨天沒有任何行：`前一晚沒有帳本紀錄（最近一筆 <日期>）`，**不把更早那晚標成前一晚**
  - 帳本完全沒有早於今天的行：`帳本還沒有紀錄`
- `pulse-monitor.py` 人看的報告的「夜班成本」段：依 `date` 把同一天的多行加總，任一行
  `null` 那天就是量不到、不當 0 加。印近 7 天與近 30 天的等價 USD 合計、有金額的天數、
  量不到的天數與 `null` 的行數（兩個都印：一天兩個 session 都量不到，天數是 1、行數是 2）、
  窗口內沒有帳本行的天數（從帳本第一行的日期起算，窗口不含今天）。讀不到帳本就明說讀不到。

**這一層只負責記，不負責省。** 要不要設上限、超過就只跑 A 與 B3，那是人的決定，
而人要先看得到數字才決定得了。

**已知的競態。** 同一個 Stop 事件的多支 hook 是並行的，平台自己的 Stop 檢查可能在
成本 hook commit 與 push 完成之前看到改動，多擋一輪。因為同一個 session 只 commit 一次，
多擋的那幾輪不再寫帳本、不再 commit，所以不會循環；代價是那幾輪的 token 不記。
上線第一晚看 run log 判讀有沒有多出來的輪、有幾輪。

### 一個 UTC 日一輪，而台北的凌晨屬於前一個 UTC 日

`_probe/nightly-run.json` 的 `date` 用 UTC，一個 UTC 日只跑一輪（enrich 與敘事刷新
本來就冪等）。**台北 04:47 等於 UTC 前一天 20:47**，所以同一個 UTC 日會被兩個不同的
台北日碰到：白天手動跑一次、當晚排程再跑一次，第二次會看到「今天已經跑完」。

那個判斷是對的，**安靜地結束不對**。2026-09-15 差點這樣過去：白天手動 kickstart 跑
了一輪（UTC 03:32），當晚 04:47 那班（UTC 20:47，同一個 UTC 日）會什麼都不做、
一個字都不印，log 上只有一片空白——而「今晚沒事做」跟「今晚沒跑到」在一片空白上
長得一模一樣。

所以第二次碰到的時候印出完整摘要加一句說明，並告訴人 `run --reset` 可以重跑。
**要不要重跑是人的決定**：白天那一輪如果跑在 Actions 之前（像 2026-09-15 那次），
當晚的新事件就要等下一個 UTC 日才潤，延一天；那可能可以接受，也可能不行，
判準這一層不替人決定。

### 狀態檔的最後一段不在同一顆 commit 裡

`monitor` 排在 `commit` 之後（摘要要帶推上去之後的狀態），所以它跑完寫回狀態檔的
那一次，**已經在那顆 commit 之外**。實務上那一段會在下一晚的資料 commit 裡進去。

知道就好，不另外補一顆 commit：多一顆只為了記自己的結尾，成本高於它的價值。
要看某一輪的完整結尾，看本機的狀態檔或 log，不要只看 git。

## 這一層不保證什麼

- **不保證寫的人寫得好。** driver 檢查的是清單對不對得上、JSON 合不合法，不看內容
  品質。那是 apply 的退件規則與人的事。
- **不保證跑得完。** 中途 `stop` 就是停住，狀態檔留在那裡，明晚重跑。enrich 與敘事
  刷新都冪等，這是 runbook 原本就有的性質，driver 沒有改變它。
- **不保證 Actions 那一班有跑。** `precheck` 只看今日 probe 報告在不在，不在就停。
  排程在 Actions 收工之後才觸發夜班，是觸發那一層的責任（見〈觸發：Actions 推完語料，同一個 workflow 接著跑夜班〉），
  這一層只負責「沒到就不做」。
- **不取代 runbook。** 寫的那一方仍然照 runbook 寫。這一層拿走的是順序、exit code
  判讀、摘要組裝這些不該由模型每晚重做一次的東西。
