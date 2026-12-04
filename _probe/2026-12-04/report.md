# probe report 2026-12-04

M1 產出。來源數與條目數不是驗收標準，下面兩個比率才是。

## 兩個決定性比率

| track | 條目 | 5a author 有值 | 5b 可解析自然人 | 實體命中率 |
|---|---|---|---|---|
| aggregator | 30 | 30/30 = 100% | 0/30 = 0% | 4/30 = 13% |
| kol | 110 | 60/110 = 55% | 60/110 = 55% | 36/110 = 33% |
| media | 80 | 80/80 = 100% | 78/80 = 98% | 36/80 = 45% |
| official | 235 | 48/235 = 20% | 25/235 = 11% | 161/235 = 69% |

- **5a（author 有值）只用來偵測 adapter 解析失敗**，不作任何人物層判斷。M1 實測 120/120 有值卻幾乎不可用，這個數字單獨看會騙人。
- **5b（可解析自然人）才決定人物層與獨立性升級有沒有用。**官方線若過低，people.yaml 只在 KOL 線生效。
- **實體命中率**決定字典往哪長。低命中不代表字典爛，可能是語料型態與假設不符。

### author 分類分佈（5b 的組成）

| kind | 筆數 | 計入 5b |
|---|---|---|
| none | 237 |  |
| person | 153 | ✓ |
| handle | 52 |  |
| multi_person | 10 | ✓ |
| org | 3 |  |

分類全為字面規則，無推論。判不出來一律 unknown 且不計入 5b（保守預設）。
`multi_person` 是共同作者串，本專案判定為可解析到自然人；
若要嚴格採「單一自然人」，把它移出 PERSON_KINDS 即可。

### 分類抽樣（供人工校準規則）

| author 原值 | 判定 | 來源 |
|---|---|---|
| khluu | handle | src-gh-vllm-releases |
| NVIDIA Writers | org | src-nvidia-blog |
| Matthew Leib | person | src-nvidia-blog |
| Ayush Gupta, Hima Varshini Surisetty, Sreevidya Bollineni, V | multi_person | src-msr-blog |
| Anson Ho | person | src-msr-blog |
| Kirsten Korosec | person | src-media-techcrunch |
| David Kuszmar | person | src-media-ieee-spectrum |
| Anritsu | handle | src-media-ieee-spectrum |
| Thomas Macaulay | person | src-media-mit-techreview |
| Jeremy Hsu | person | src-media-arstechnica |
| Tim Bradshaw, Financial Times | multi_person | src-media-arstechnica |
| Stevie Bonifield | person | src-media-theverge |
| Nathan Lambert | person | src-kol-interconnects |
| Ethan Mollick | person | src-kol-oneusefulthing |
| Sebastian Raschka, PhD | person | src-kol-raschka |
| cbeuw | handle | src-hn-frontpage |

## 命中的實體型別分佈

- company: 129
- product_line: 88
- product: 24
- technology: 20
- framework: 17
- infrastructure: 6

## 字典補漏候選（未命中且跨來源出現）

晉升門檻：跨 ≥2 來源、≥3 次（`gate.yaml` 的 `clustering.unknown_entity`）。只列達標者，避免一次性雜訊灌進字典。

**這一區只算本輪。** 跨天累積的那份在 `_dashboards/dictionary-gaps.md`。

| 候選 | 次數 | 來源數 |
|---|---|---|
| Huang | 12 | 3 |
| Amazon | 9 | 4 |
| LLMs | 9 | 5 |
| Jensen Huang | 8 | 4 |
| LLM | 7 | 5 |
| Building | 6 | 5 |
| When | 6 | 3 |
| Here | 6 | 4 |
| U.S | 5 | 3 |
| Fast | 5 | 2 |
| Earth | 5 | 3 |
| China | 5 | 2 |
| Trump | 5 | 3 |
| Learn | 4 | 3 |
| From | 4 | 4 |
| Thursday | 4 | 4 |
| Wednesday | 4 | 3 |
| Learning | 4 | 2 |
| Congress | 4 | 3 |
| November | 4 | 3 |
| Podcast | 4 | 2 |
| Apple | 3 | 3 |
| Linux | 3 | 2 |
| Watch | 3 | 2 |
| AI-assisted | 3 | 3 |
| Frontier | 3 | 3 |
| Python | 3 | 3 |
| Live | 3 | 2 |
| AI-generated | 3 | 3 |
| SpaceX | 3 | 3 |
| Working | 3 | 3 |
| Edition | 3 | 2 |
| Several | 3 | 3 |
| December | 3 | 3 |

### 單來源高頻（觀察用，不列入晉升）

目前活躍來源 21 條。來源數少時「跨 ≥2 來源」門檻結構上難以成立，
上表為空不代表收割機制壞掉。此區僅供觀察，不得直接寫進字典。

| 候選 | 次數 | 唯一來源 |
|---|---|---|
| Highlights | 17 | src-gh-vllm-releases |
| D.C | 7 | src-nvidia-blog |
| Release Notes | 5 | src-gh-vllm-releases |
| Datasette | 5 | src-kol-simonwillison |
| Astra | 4 | src-openai-blog |
| Argon | 4 | src-deepmind-blog |
| GTC Washington | 4 | src-nvidia-blog |
| America | 3 | src-nvidia-blog |
| Tuesday | 3 | src-nvidia-blog |
| The Download | 3 | src-media-mit-techreview |
| Datasette Advent Day | 3 | src-kol-simonwillison |
| Updated | 3 | src-kol-lilianweng |
| Enough Data Part | 3 | src-kol-lilianweng |
| Show HN | 3 | src-hn-frontpage |

## 來源狀態

| source | track | status | items | new | backfill | robots | error |
|---|---|---|---|---|---|---|---|
| src-arxiv-cs-cl | official | skipped_lifecycle | 0 | 0 |  | None | dormant |
| src-ec-digital-strategy | official | skipped_lifecycle | 0 | 0 |  | None | dormant |
| src-consilium-press | official | skipped_lifecycle | 0 | 0 |  | None | dormant |
| src-ep-itre | official | skipped_lifecycle | 0 | 0 |  | None | dormant |
| src-openai-blog | official | 200 | 50 | 3 |  | True |  |
| src-anthropic-news | official | 200 | 40 | 0 |  | True |  |
| src-gh-vllm-releases | official | 200 | 20 | 0 |  | None |  |
| src-gh-openai-codex | official | error | 0 | 0 |  | None | ValueError: upstream: body too large |
| src-deepmind-blog | official | 200 | 30 | 0 |  | True |  |
| src-hf-blog | official | 200 | 20 | 2 |  | True |  |
| src-nvidia-blog | official | 200 | 18 | 3 |  | True |  |
| src-msr-blog | official | 200 | 10 | 0 |  | True |  |
| src-meta-research | official | 200 | 10 | 0 |  | True |  |
| src-xai-news | official | 200 | 37 | 0 |  | True |  |
| src-mistral-news | official | 200 | 0 | 0 |  | True |  |
| src-qwen-blog | official | 304 | 0 | 0 |  | True |  |
| src-amd-ir | official | robots_unknown | 0 | 0 |  | None | robots.txt 取不到，保守跳過 |
| src-media-venturebeat | media | 429 | 0 | 0 |  | True |  |
| src-media-techcrunch | media | 200 | 20 | 10 |  | True |  |
| src-media-ieee-spectrum | media | 200 | 20 | 1 |  | True |  |
| src-media-mit-techreview | media | 200 | 10 | 3 |  | True |  |
| src-media-theregister | media | robots_disallow | 0 | 0 |  | False |  |
| src-media-arstechnica | media | 200 | 20 | 4 |  | True |  |
| src-media-theverge | media | 200 | 10 | 9 |  | True |  |
| src-kol-karpathy | kol | 200 | 10 | 0 |  | True |  |
| src-kol-simonwillison | kol | 200 | 20 | 3 |  | True |  |
| src-kol-interconnects | kol | 200 | 20 | 0 |  | True |  |
| src-kol-thezvi | kol | robots_unknown | 0 | 0 |  | False | robots.txt 回 401/403，取不到內容，保守跳過（非站方拒絕） |
| src-kol-oneusefulthing | kol | 200 | 20 | 0 |  | True |  |
| src-kol-lilianweng | kol | 200 | 20 | 0 |  | True |  |
| src-kol-importai | kol | robots_unknown | 0 | 0 |  | False | robots.txt 回 401/403，取不到內容，保守跳過（非站方拒絕） |
| src-kol-raschka | kol | 200 | 20 | 0 |  | True |  |
| src-hn-frontpage | aggregator | 200 | 30 | 29 |  | True |  |

`skipped_lifecycle` = 未被請求，error 欄顯示其 lifecycle 值。
`robots_unknown` = robots.txt 取不到而保守跳過，不是對方拒絕（含 401/403：拿不到檔案，多半是 WAF 擋雲端 IP）。
`robots_disallow` = robots.txt 取得成功且明文 Disallow —— 只有這個才是站方政策，也只有這個可以拿來降級。


## 零產出診斷（status 200 但 0 筆）

一條「200 / 0 筆」有兩種完全不同的成因：**站方那邊沒有東西**，或**我們這邊接不上**。兩者在來源狀態表上印起來一模一樣，於是零產出的
來源只能靠人翻語料去猜。這張表把它們分開；判準是
`pulse-probe.zero_yield_reason()`，規格見 `references/health-alarms.md`〈零產出不是沉默〉。

| source | 判定 | 是誰那邊 | 說明 |
|---|---|---|---|
| src-mistral-news | `hints_matched_nothing` | 我們 | index 有 1 張子 sitemap，hints ['news', 'blog'] 一張都沒命中——**是我們的設定對不上，不是站上沒東西**；候選：https://mistral.ai/sitemap-0.xml |

### 中途數字（過濾前後各剩幾條）

- `src-mistral-news`：kind=sitemapindex；index 1 張、hints ['news', 'blog'] 命中 0 張（上限 3）、展開 0 張、抓成功 0 張；index 候選 https://mistral.ai/sitemap-0.xml；過濾前 0 條 URL、url_prefix `/news/`、過濾後 0 條

樣本只印過濾**前**的前三條 URL——過濾後的樣本回答不了「為什麼被濾掉」。
只有連結，不抓內文（紅線 7 的合規邊界沒有變）。


## 本輪已知缺口（勿當成已實現）

- 簡繁正規化：**未啟用**（未啟用時，簡體別名不會命中繁體寫法，反之亦然）
- 中文候選詞收割僅限括號內字串；無括號的中文新詞抽不出來
- 本腳本不聚類、不評分、不開 gate——這些比率只描述語料，不代表 pipeline 效能
- `seen.json` 無保留策略，會單調成長；`_corpus` 全量進版控的問題同理未解
- backfill 以「該來源首次抓取」判定，首跑當天發布的新文章會被誤標為存量
- author 分類是字面規則，可能誤判；請對照上面的分類抽樣校準
