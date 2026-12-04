# enrich-runbook.md — Cowork 潤稿執行說明（Sprint 3c）

這份是給 **Cowork**（互動 session 或排程 Cowork 任務）照著做的 runbook。目的：把 pulse-cluster
產出的 `status: review` Event（六層 prose 還是「待編輯」佔位）潤成人話並過 speak-human-tw。

## 紅線（不可違反）

1. **判斷不由你決定。** 你只寫敘述。發不發是 3d gate 的規則決定，你不改 status、不改分數。
2. **只根據提供的證據寫，不編造。** worklist 每個 Event 附了綁定證據的標題 + 摘要。prose 只能講
   證據支持的內容。**不要瞎掰**——假故事比空話更糟，空話只是無聊，編造是說謊。

   **但「沒有內容」有三種，不能寫成同一句話。** worklist 每一筆證據都帶 `availability`
   與 `writing_hint`，照它寫。規格見 `references/evidence-availability.md`。

   ```
   has_text    內容在手上 → 照證據寫
   unfetched   我們沒抓到 → **不要寫進文章**。這是故障不是證據狀態，
               文章裡就當這一則只有標題；把它寫進收尾摘要讓人去修抓取端
   withheld    我們不取（站方宣告 ai-input=no、或 license 只允許標題連結）
               → 寫出來並且給連結：說明為什麼不轉述、原文在哪裡
   ```

   「（證據不足，待補）」只留給 `has_text` 而內容真的很薄的那一種——來源給了，
   而它給的就是這麼多。

   2026-08-13 踩到的：Grok Bot 那則三層寫「（證據不足，待補）」，下一個訊號寫
   「xAI 是否釋出功能說明」，而那份說明就在 `https://x.ai/bot`——連結躺在它自己的
   證據列裡。**系統在等一個它手上已經有的東西。** 空摘要的理由不是頁面沒內容，
   是我們照 `ai-input=no` 選擇不取。政策決定被寫成了證據狀態。
3. **去 AI 口吻。** 見下方規則摘要；出來的字要像一個犀利的人類分析師寫的，不是模型腔。

## 模式：跳過確認、事後摘要

這一步接進自動化工作流（排程任務半夜跑，沒有人即時確認）。依 speak-human-tw 的
「自動化工作流模式」，走 **跳過確認、事後摘要**：直接把分析出的改法全部套用，跑完由
`pulse-enrich-apply.py` 印一份事後摘要，交人（或 git diff）事後檢查。**不要**輸出一個沒人會回答的問句然後停住。

## 流程

1. **跑 prep**（確定性，先做）：
   ```
   VAULT_DIR=<vault> python scripts/pulse-enrich-prep.py
   ```
   產出 `_probe/enrich-worklist.json`。

2. **讀 worklist**，逐個 Event 寫六層 prose。每個 item 有：`title / fingerprint / facet /
   company_guess / independent_sources / evidence[{source_id,title,summary,url}]`。

3. **為每個 Event 產出結構化結果**（不是自由散文），組成一份 JSON：
   ```json
   {
     "<event_id>": {
       "summary":     "一句話 lead：這件事最重要的是什麼（≤50 字）",
       "fact":        "發生了什麼，具體、只講證據有的",
       "context":     "放在什麼背景才看得懂",
       "impact":      "對能力 / 成本 / 競爭結構的影響",
       "judgment":    "你的分析（rule-tag 由 apply 自動加，你不用寫待證實那句）",
       "next_signal": "接下來要觀察哪個可驗證訊號",
       "category":    "model-capability | product | research | policy | infra | capital | ...",
       "track":       "模型能力與研究 | Agent與軟體重構 | 產品與商業驗證 | 基礎設施與成本 | 資本與公司演化 | 全球創新版圖",
       "keywords":    ["3-6 個"],
       "company":     "修正後的公司名（company_guess 若是 industry 而證據看得出主體，改對）"
     }
   }
   ```
   存成 `enrich-result.json`。

   **值裡面不要寫 `## 事實` 這種段落標題，只放那一段的內文**——標題由
   `pulse-enrich-apply.py` 自己加。2026-08-10 之前這份範例把標題寫在值裡，
   於是檔案裡出現兩行一樣的標題，而 `pulse-gate` 取「標題到下一個 `##` 之間」
   時抽到 0 字，13 則事件全部掛 `thin_fact` 卡死、站上六天沒有新文章，
   而四個警報全綠。現在 apply 會把值開頭的標題剝掉（`strip_own_heading()`），
   所以寫了也不會壞——但別寫。經過見
   `references/incidents/2026-08-10-the-heading-that-emptied-the-fact.md`。

4. **跑 apply**（確定性寫回 + 後洗 + 事後摘要）：
   ```
   VAULT_DIR=<vault> python scripts/pulse-enrich-apply.py --in enrich-result.json --dry-run   # 先預覽
   VAULT_DIR=<vault> python scripts/pulse-enrich-apply.py --in enrich-result.json             # 正式寫入
   ```

5. **commit + push**（GitHub 鏈接上後由排程任務做；手動階段你自己 push）。

## speak-human-tw 規則摘要（寫的時候就套，別事後才補）

**先刪**：公式化開場（「在當今瞬息萬變的 AI 領域」「隨著 AI 快速發展」這類時代大帽子）、
通用積極結論（「未來充滿無限可能」「值得持續關注」）、對話殘留（「希望這對你有幫助」）。
第一句就要有只有這則 Event 才有的資訊。

**再具體化**：價值上升詞落地——「標誌著 / 見證了 / 奠定基礎 / 體現了 / 不僅僅是」改成具體事實，
寫不出來就刪。避免立場真空（「各有優缺點」「因人而異」）——給明確判斷，或標「（需補充）」。

**再降格式**：破折號每 300–500 字最多 1 次（多的改逗號 / 句號 / 冒號）；「不是 A，而是 B」整段最多一次；
「首先 / 其次 / 最後」三段式拆掉，服從邏輯不服從對稱；少用粗體。

**台灣在地化**：全形標點「，。：；！？「」（）、」；中國用語替換（視頻→影片、質量→品質、
信息→資訊、網絡→網路、軟件→軟體、默認→預設、智能→智慧、水平→水準…）。這層 `voice_clean.py`
會再兜一次底，但你寫的時候就該對。

**人味**：短句長句交錯、對事實做出反應而非只報告、資訊密度可以不平均（最有話說的那點給兩倍篇幅）。
但**人味是作者的不是你的**——別替作者發明沒有的立場或故事。

## 冪等 / 成本

- prep 只挑「還有待編輯佔位」的 Event；apply 寫完後佔位消失、`enriched: true`，下次 prep 自動跳過。
- 所以重跑不會重潤已潤的，成本只跟「新事件數」走。

## 自動化模式（無人值守的夜班）

**2026-12-04 起，無人值守的夜班是 `.github/workflows/data-refresh.yml` 的 `nightly` job**：語料推上 `main`
之後，同一個 workflow 跑 `scripts/nightly-shell.sh`，順序、判讀與交棒由 `scripts/pulse-nightly.py` 決定，
寫作端（`claude -p`）只拿到它那一棒的派工，照這份文件指名的那一節寫。環境（checkout、`pip install`、
CLI、API key、git 身份）由 workflow 準備，規格在 `references/nightly-driver.md`〈觸發〉〈外殼〉。
以前 Cowork 排程、雲端 routine 那種「clone 帶 token、照這節從頭跑」的前置不再適用，不要照抄。

下面的步驟是 driver 階段表的來源，也是寫作端讀規則的地方：步驟順序與「不在就停」由 driver 執行，
各段寫作的規則（A、B、C、C2、C3）照舊在這裡。人手動跑一次夜班時，用 `scripts/nightly-shell.sh`，
不要照這幾步手打。

1. 環境：`pip install -r requirements.txt --quiet`。
   **不要只裝 `pyyaml`。** 這條鏈其餘四支腳本（`pulse-probe.py`、
   `pulse-robots-recheck.py`、`pulse-source-health.py`、`scripts/selftest.py`
   的 `--apply` 測項）還要 `requests`、`feedparser`、`ruamel.yaml`，這裡只裝
   `pyyaml` 等於把同一份依賴拆成兩份，
   而且 `selftest.py` 少了 `ruamel.yaml` 不會印「缺套件」，是在一個看起來
   無關的斷言上直接 crash（見 `BACKLOG.md`〈新容器要先 `pip install
   ruamel.yaml`〉一節，2026-07-26 與 2026-08-21 兩次複量都踩到）。
   `requirements.txt` 是這條鏈唯一的依賴清單，CI 五個 workflow 也是照它裝，
   跟著它裝就不會漏。
2. git 身份：`git config user.name "ai-pulse-enrich" && git config user.email "ai-pulse-enrich@users.noreply.github.com"`
3. `export VAULT_DIR="$PWD"`

**0. 前置檢查：今晚的資料到底進來了沒**（一定要做，這是 2026-07-24 那次空轉的補丁）

夜班要在 GitHub Actions 那班（`data-refresh.yml`）收工之後才開跑。比它早到 → clone 到的是昨天的 repo
→ worklist 空 → 整晚看起來「正常無事」，其實今天的事件沒人潤。所以先確認資料在不在，**不在就停，不要自己補抓**：

```
TODAY=$(date -u +%F)
if [ -f "_probe/$TODAY/report.md" ]; then
  echo "[pre] 今日 probe 已就緒：_probe/$TODAY/report.md"
else
  echo "[pre] 今日 probe 報告不存在——Actions 那班還沒推上來，今晚不跑，停在這裡" >&2
  exit 2
fi
```

2026-09-24 以前這裡是「不在就自己補跑一次抓取」。那條後路在雲端排程上只要走到就是壞的：雲端補抓
33 條來源只連得到 2 條，而且跟 Actions 抓的是同一天，撞到 Actions 就 push 被拒（09-22、09-23），
沒撞到就把殘缺語料推上 main（09-17、09-21）。`scripts/pulse-nightly.py` 的 `precheck` 是這一步
的可執行版本，理由全文在 `references/nightly-driver.md`〈precheck：語料沒到就停，不補抓〉。

**A. 事件潤稿（敘述）**

> **第 4 步不可以跳過，也不可以拿倉庫裡現成的 `_probe/enrich-worklist.json` 就開始潤。**
> 那個檔是**上一班留下來的產物**，它躺在 repo 裡是因為它進版控，不是因為它是今天的。
> 2026-08-12 那晚就是這樣：prep 沒跑，於是拿 08-11 的清單把昨天已經潤好的 10 則
> 整批重寫了一遍，當天真正該潤的 7 則一則都沒碰，而 commit 訊息寫著
> `nightly: enrich + narrative 2026-08-12`、動了 18 個檔——看起來是健康的一晚。
> 現在 `pulse-enrich-apply.py` 會拒寫已經潤過的事件並回離開碼 1，所以跳過這一步
> 不再是安靜的錯，而是會當場停住的錯。經過見 `references/enrich-idempotence.md`。

4. prep：`python scripts/pulse-enrich-prep.py` → 讀 `_probe/enrich-worklist.json`。
   **這一步的輸出要貼進收尾摘要**（那一行長這樣：`pulse-enrich-prep  待 enrich=N  已 enrich 跳過=M`）
   ——它是唯一能證明「清單是這一輪產的」的東西。若為空陣列 → A 段跳過。
5. 依本檔「流程 步驟 2–3」的 schema 與 speak-human-tw 規則，為 worklist 每個 Event 產出 `enrich-result.json`（dict keyed by event_id）。紅線：判斷不由你決定發不發、只依證據不編造、去 AI 口吻。
6. apply：先 `python scripts/pulse-enrich-apply.py --in enrich-result.json --dry-run` 自檢，再正式 `python scripts/pulse-enrich-apply.py --in enrich-result.json`。

**B. 過門禁 + 索引**
7. `python scripts/pulse-gate.py && python scripts/pulse-dashboard.py`

**B2. 每日精選的選材（確定性，不寫散文）**

7.5. `python scripts/pulse-digest-prep.py` → 產出 `_probe/digest-worklist.json`。

   **一定要跑在第 7 步之後**：它挑的是「今晚通過門禁上線」的事件，
   gate 還沒跑就挑不到東西，而它不會報錯，只會安靜地產出一份空的清單。

   這一步**不寫任何文章**，只是把材料與關係線索備好。輸出那一行要進收尾摘要
   （`素材=N 則 配對=M 組`），跟 prep 那一行同樣的理由：它是唯一能證明
   「這一輪真的有挑過材料」的東西。看到 `[warn] 素材全部落在距離 2 以內`
   照樣往下跑，那是給寫的人看的提醒，不是錯誤。規格見
   `references/digest-framework.md`。

**B3. 每日精選的寫作（敘述；這是這條鏈唯一一段真的在寫文章的地方）**

7.6. 讀 `_probe/digest-worklist.json`，寫一份分層 JSON，然後
   `python scripts/pulse-digest-apply.py --in digest.json`。

   完整 schema 與每一條退件規則在 `references/digest-apply.md`，**以那一份為準**。
   這裡只講三件最容易寫錯的：

   - **不要交「文章全文」。** 這一版沒有 `body` 欄位。文章是 `sections[]` 依序組出來的，
     一段一個 section，**一個 section 只有一層**（A 證據內／B 背景知識／C 推論／
     D 原文有但我們沒取用）。分不出層的段落要拆開。
   - **C 級一定要寫 `counter`**，而且要寫得出一個真的別的解釋。「也可能不是」會被
     `counter_too_thin` 退掉，那不是刁難——一個沒跑過反例的推論，正是這一層要擋的東西。
   - **引用到「政策不取用」的來源時，一定要有一條 D 級指向原文連結。** worklist 的
     `availability.needs_source_link` 會標出來是哪幾則。沒寫會被 `withheld_without_d`
     退件。理由見 `references/evidence-availability.md`：寫「證據不足」是假的，
     而且把讀者擋在門外。

   - **`mode: retrospective` 一樣要寫。** 空日不是「沒東西可寫」，是「今天寫的是
     回頭看」——`digest-framework` §四整節在講這件事。素材只有一則也照寫，
     一則寫深比三則各說一句好（框架第一節）。開頭那句「今天沒有新上線的事件」
     由 apply 自動加，不用你寫。
     2026-08-16 那晚有 1 則 retrospective 素材而沒有產出文章，而當時這裡一個字
     都沒提空日。經過見 `references/digest-observability.md`。

   **退件不要繞過去。** 印出來的每一條都帶 rule id 與理由，照著改再送一次。
   **看到「已經存在」的拒寫訊息就停手，把訊息貼進摘要**——那代表今天已經有一份稿，
   而 digest 生成一次就定稿（審過的稿被隔天的班蓋掉，沒有人會發現）。
   覆寫要由人在白天決定，這一節不提供那個做法。

   **這一步失敗不擋 push**（同 7.5 的過渡期例外）：`Digests/` 目前還沒有下游消費者，
   寫不出來不影響當天的潤稿與發布。退件或當掉就把**完整輸出原樣**寫進摘要、繼續往下
   跑完 render 與 push。等 `pulse-digest-gate.py` 與 `/daily/` 那條線接上之後，
   **這個豁免要拿掉**。

   **但豁免不等於靜音。** apply 現在每次執行都寫 `_probe/digest-apply-last.json`
   （成功、退件、拒寫都寫），而第 17 步的監看會拿它跟當日 worklist 對帳，
   在你的摘要裡印一行「今晚有 N 則素材而沒有文章」。
   2026-08-16 之前這一步**只有成功才留痕跡**，於是「今晚沒素材」跟「今晚有素材
   但沒寫」在 git 裡長得一模一樣——那一晚就是這樣過去的。

7.7. `python scripts/pulse-digest-gate.py` → 算每一份 digest 的審核狀態，
   產 `_dashboards/digests.md`。

   **這一步不需要你做任何判斷，也不要你填那三格。** 三格是人白天填的。
   你只要跑它、把那一行輸出貼進收尾摘要（`draft=N reviewed=M rejected=K`），
   讓看摘要的人知道有幾份在等他。

   它印出來的「還缺什麼」也一併貼上——那是給人的待辦，不是錯誤。
   離開碼非 0 只有一種情況：有 digest 的 status 不屬於三桶，那代表檔案壞了，
   照 7.6 的規則寫進摘要、繼續往下跑。

   **看到 `stale_at`（內容改過、審核作廢）不要嘗試修**。那是人手改過檔案的痕跡，
   由人重審。規格 `references/digest-review.md`。

**C. 主線敘事刷新（只在有主線變動時；這也是敘述、同樣過 speak-human-tw）**
8. `python scripts/pulse-narrative-prep.py` → 讀 `_probe/narrative-worklist.json`。
   - **若為空陣列 → 整個 C 段跳過**（多數夜晚如此：只有某主線今晚新增／變動事件才會 dirty；dirty 由事件集合簽章決定，不由你判斷）。
   - 否則對每個 dirty 主線，依它的 `events`（附 title/summary/date/confidence/heat）**只重寫 `now` 與 `next` 兩段——thesis 與 lenses 不要動**。只依事件、不編造、套 speak-human-tw 自動化模式、去 AI 口吻。`now`＝這條線目前狀態；`next`＝接下來要觀察的可驗證訊號。
   - 組成 `narrative-result.json`：`{"<track-slug>":{"now":"...","next":"..."}, ...}`（只放 dirty 主線）。
   - `python scripts/pulse-narrative-apply.py --in narrative-result.json`（過 voice_clean、更新 updated、記錄簽章）。

**C2. GitHub 星速榜的中文描述（敘述；同樣過 speak-human-tw）**

repo 的 description 來自 GitHub API，是英文一行字。榜是給中文讀者看的，所以描述要翻。
翻譯是**敘述**不是判斷——排名、星速、上不上榜全部還是規則算的，你一個數字都不碰。

**2026-07-27 起，待譯清單由 Actions 那班準備好，你不必自己重建榜單。**
在此之前這裡有一步「先跑 `pulse-github.py` 重建榜單」，而你這個容器**沒有
`GITHUB_TOKEN`**，未認證額度很緊——那一步是整個 C2 唯一需要外部服務的地方，
而規定是「這步失敗就整段跳過」。實測結果：`_github/desc-zh.json` 在整個 git
歷史裡從來沒有出現過，榜上 225 條全是英文，而**沒有任何一天有人發現**。
（那一半已經修掉：`_dashboards/health.md` 現在每班印一行，分得出「量不到 /
從來沒翻過 / 有過然後停了」。）

9. 讀清單：`_probe/github-desc-worklist.json`（**已經在你 clone 下來的 repo 裡**）。
   - **檔案不存在 → C2 跳過**，並在收尾摘要寫「Actions 那班沒有準備清單」——
     那代表抓取鏈那邊出事了，不是今晚沒東西要翻。
   - **是空陣列 `[]` → C2 跳過**，這才是「今晚沒有東西要翻」（穩定之後多數夜晚
     如此：只有新上榜、或上游改了 description 的才會排進來）。
   - 兩者一定要分開寫進摘要。它們在磁碟上長得不一樣是刻意的：prep 量不到的時候
     **不覆寫**既有清單並回離開碼 2，不寫一份空陣列。
10. 逐條翻寫，組成 `github-desc-result.json`：`{"<owner/repo>": "中文描述", ...}`。規則：
    - **只翻 `desc` 那句，不加料。** 不知道這個 repo 在做什麼就照字面翻，不要靠印象補背景、
      不要寫「業界廣泛採用」這種原文沒有的話。worklist 只給你原文、語言、topics、星數。
    - **一行字，≤60 字**，寫成人看得懂的白話，不是詞典式硬翻。專有名詞（LLM、RAG、MCP、
      Kubernetes…）保留原文不要硬翻成中文。
    - 去 AI 腔：不要「值得關注」「無限可能」「賦能」「助力」「打造」「旨在」「隨著…」。
      apply 會擋掉這些字，退件不是靜靜丟掉，是印出來下次重排。
    - `stale_zh` 有值 ＝ 上游改了描述、舊譯文失效要重譯，不是新 repo。對照著改，別整句重寫。
11. apply：先 `--dry-run` 自檢，再正式寫入：
    ```
    python scripts/pulse-github-desc-apply.py --in github-desc-result.json --dry-run
    python scripts/pulse-github-desc-apply.py --in github-desc-result.json
    ```
    譯文存進 `_github/desc-zh.json`（**這個檔進版控**，所以翻過的不會白翻，明晚 Actions
    重建榜單時會自動掛回去）。原文永遠留在 `desc` 欄且前台一併顯示——譯文是二手的，
    讀者要能看到一手的那句。
    **你這個容器不會有 `dist/data/github.json`**（`dist/` 沒進版控），這是正常的：
    apply 讀不到榜就退去讀 `_probe/github-desc-worklist.json` 的原文，並印一行
    `[note] 讀不到 …，改用 worklist 的原文比對`。看到那一行不要當成錯誤。
    這種時候它**不會**去捏一份 `dist/data/github.json`——捏出來的那份是 `{"repos": []}`，
    同 session 後面的 prep 讀到它會印「今晚沒有東西要翻」。真正生效是下一班 Actions
    從 `desc-zh.json` 掛回去。

    **離開碼要看**：0＝全部過關；1＝有退件、也有過關的（2026-10-04 起，之前部分退件
    也回 0，摘要看不到）；2＝榜與 worklist 都讀不到（量不到，是抓取鏈那邊
    出事）；3＝**收到了但一條都沒過關**。3 不是「今晚沒東西要翻」，是這一段沒有成果，
    摘要要照這個寫。2026-07-28 之前這支一律回 0，於是「25 條全退」在摘要上長得跟
    「今晚沒東西要翻」一模一樣，連續好幾晚沒有人發現。

**C3. Event 標題的中文（敘述；同樣過 speak-human-tw）**

`Events/*.md` 的 `title` 是**來源的原始英文標題**。六層 prose 是中文、站台框架是
中文、只有標題不是——實測 2026-07-27，51 則 Event **全部** 51/51 英文標題。
而標題是讀者在首頁、時間軸、卡片上唯一會看到的那一行。

跟 C2 同一個形狀：清單由 Actions 那班準備好，你只負責翻。

12. 讀清單：`_probe/title-zh-worklist.json`（**已經在你 clone 下來的 repo 裡**）。
    - **檔案不存在 → C3 跳過**，收尾摘要寫「Actions 那班沒有準備清單」。
    - **是空陣列 `[]` → C3 跳過**，那是「今晚沒有新 Event 要翻」。
    - 兩者一定要分開寫進摘要。
13. 逐條翻寫，組成 `title-zh-result.json`：`{"<event_id>": "中文標題", ...}`。規則：
    - **只翻那句標題，不加料。** worklist 給你 `title` / `company` / `track` /
      `summary`（前 200 字）——`summary` 是**幫你讀懂那句在講什麼**的，不是要你
      把摘要塞進標題。原文沒有的資訊一個字都不要加。
    - **≤40 字**，比榜單描述短，因為它旁邊要並排原文，**兩行都得看得完**。
    - 專有名詞（NVIDIA、GPT-5.2、Kubernetes、MCP…）保留原文不要硬翻。
      版本號、產品名一個字都不要動——那是聚類的主鍵。
    - **整句標題本身就是一個名字**（產品、活動、計畫名，例如 `Claude Frontier Academy`），
      沒有可翻的字：**原樣照抄回來，一個字都不要改**。apply 只在譯文跟原文一字不差、
      而且原文看起來是名字時放行（判準見 `references/obsidian-schema.md`〈整句是名字的
      標題：原樣保留〉）；`Introducing GPT-5` 這種有動詞的照常翻。
    - 去 AI 腔：不要「值得關注」「賦能」「打造」「旨在」「隨著…」。
      apply 會擋掉這些字，退件不是靜靜丟掉，是印出來下次重排。
    - `stale_zh` 有值 ＝ **原文標題變了、舊譯文失效要重譯**，不是新的一則。
14. apply：先 `--dry-run` 自檢，再正式寫入：
    ```
    python scripts/pulse-title-apply.py --in title-zh-result.json --dry-run
    python scripts/pulse-title-apply.py --in title-zh-result.json
    ```
    譯文寫進 `Events/<id>.md` 的 `title_zh` 與 `title_zh_src`（**進版控**）。
    `title_zh_src` 是當下那句原文的雜湊：原文變了就自動失效、前台退回原文、
    並重新排進待譯清單。**原文永遠留在 `title` 欄且前台一併顯示**——譯文是
    二手的，讀者要能看到一手的那句。
    apply 有退件時回離開碼 1（不是失敗，是要你在摘要裡寫出退了幾條、為什麼）。

**C2、C3 被退回重寫時（driver 跑的夜班）**：`pulse-nightly.py` 跑 apply 的 `--dry-run`
有退件，會把 dry-run 的輸出原樣交回給你、再停一次（exit 10）。只改 `[退件]` 那幾條，
照退件理由改（最常見是超過字數），其他條原樣留著，存回同一個結果檔，再跑一次
`python3 scripts/pulse-nightly.py run`。`[拒寫]` 的不用動，那是清單舊了，不是你寫錯。
一晚只退回一次，第二次還被退的就照樣寫入並記進摘要。規格見
`references/nightly-driver.md`〈退件退回重寫一次〉。

**D. 產站 + 推回**
15. render：`python scripts/pulse-render.py`
16. 推回：
    `git add -A`
    `git diff --cached --quiet && echo "無變更" || (git commit -m "nightly: enrich + narrative $(date -u +%F)" && git push)`
17. 健康監看（純規則，只讀不寫）：`python scripts/pulse-monitor.py --top 5`
    把它的輸出原樣放進收尾摘要。**其中「每日精選」那一行是這一版新增的**：
    它拿當日 worklist 跟 `Digests/` 對帳，分得出「今晚沒素材」「今晚有素材而沒寫」
    「跑了但退件」三種。前面帶 ⚠ 就照抄進摘要，不要自己判斷要不要提。
    重點看三個數字：`probe_lag_days`（資料幾天沒更新）、
    `待處理`（扣掉 stale_backfill 這種設計上就該擋著的，真正卡住的有幾則）、`未 enrich`，
    外加最後那張覆蓋範圍表——「來源」那欄是 0 的必盯公司代表沒有任何來源在看它。

    **這一步只准是 `--top 5`，不要順手補上任何警報旗標。** 你在的這一邊推不上去，
    而那些判準讀的是本地 `git log`——它會讀到你自己剛剛建、還沒推出去的那顆
    commit，然後回報一盞綠燈。警報要長在推得上去的那一邊（`data-refresh.yml`），
    不是這裡。理由全文見 `references/health-alarms.md`。
    selftest 會擋：這份 runbook 裡不准出現帶警報旗標的 `pulse-monitor` 呼叫。
18. 收尾摘要：**prep 那一行原樣照貼**（`待 enrich=N  已 enrich 跳過=M`——沒有這一行就證明不了清單是今晚產的）、潤了幾則事件、gate 讓幾則上線、重寫了哪幾條主線敘事、翻了幾條 repo 描述與幾則 Event 標題
    （各退件幾條、為什麼）、push 的 commit hash
    （或「今晚無待潤事件、無主線變動」）、以及第 17 步的監看輸出。
    **C2 那一段要分開寫**，而且是四種不是兩種：「Actions 沒準備清單」（抓取鏈出事）／
    「清單是空的」（今晚沒東西要翻）／「apply 回 3」（收到了但一條都沒過關）／
    「apply 回 2」（榜與 worklist 都讀不到）。四件事要人做的動作完全不同，
    而在 2026-07-28 之前後面兩種在摘要上都會被寫成第二種。
    **「今晚沒事做」跟「今晚沒跑到」長得一樣**——所以摘要一定要帶監看數字，讓人一眼分得出來是哪一種。

失敗處理：任一步非預期失敗就停、印出錯誤、**不要 push 半成品**。enrich 與敘事刷新都冪等，明晚會再挑同一批。
