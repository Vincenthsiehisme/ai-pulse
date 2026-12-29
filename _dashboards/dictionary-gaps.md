---
generated_day: '2026-12-29'
generator: scripts/pulse-dictionary-gaps.py
---

# 字典補漏候選（跨天累積）

語料範圍：**150 天**（2026-07-24 … 2026-12-29），去重後 **9816** 列。
晉升門檻：跨 ≥2 來源、≥3 次（`gate.yaml` 的 `clustering.unknown_entity`，與 `_probe/<日>/report.md`
的當班區塊讀同一份）。

**這一頁不會自己改字典。** 它只是把「機器一直看到、字典裡卻沒有」的詞
累積起來給人看。要不要收，是人的決定——收錄邊界見
`_config/entities.yaml` 的 `meta`。

## 達標候選

| 候選 | 次數 | 來源數 |
|---|---|---|
| Show HN | 306 | 2 |
| Apple | 198 | 7 |
| Amazon | 169 | 7 |
| Jensen Huang | 100 | 7 |
| Here | 96 | 9 |
| There | 92 | 10 |
| LLMs | 82 | 14 |
| CEO | 82 | 7 |
| LLM | 81 | 13 |
| They | 79 | 9 |
| China | 77 | 9 |
| After | 76 | 6 |
| September | 75 | 8 |
| U.S | 74 | 8 |
| One | 74 | 11 |
| Muse | 73 | 6 |
| Trump | 70 | 5 |
| November | 69 | 8 |
| October | 65 | 8 |
| Linux | 64 | 6 |
| Huang | 61 | 6 |
| With | 59 | 10 |
| Pro | 59 | 9 |
| When | 57 | 13 |
| Python | 56 | 5 |
| Chinese | 53 | 8 |
| Rust | 53 | 3 |
| Windows | 53 | 6 |
| Android | 53 | 4 |
| San Francisco | 50 | 10 |
| AI-generated | 49 | 9 |
| AI-powered | 48 | 10 |
| Ask HN | 48 | 2 |
| July | 46 | 10 |
| These | 46 | 8 |
| Astra | 45 | 7 |
| SpaceX | 44 | 9 |
| Last | 44 | 7 |
| Best Buy | 43 | 2 |
| IPO | 42 | 9 |
| Tuesday | 40 | 7 |
| Learn | 40 | 6 |
| Opus | 40 | 7 |
| API | 40 | 6 |
| Wednesday | 39 | 5 |
| Building | 39 | 14 |
| Monday | 38 | 7 |
| YouTube | 38 | 7 |
| August | 38 | 8 |
| Europe | 37 | 9 |
| December | 37 | 7 |
| Elon Musk | 37 | 5 |
| While | 37 | 4 |
| Research | 36 | 8 |
| Mac | 36 | 5 |
| June | 35 | 7 |
| Some | 35 | 9 |
| Samsung | 35 | 5 |
| Friday | 35 | 4 |
| Over | 34 | 7 |

## 單來源高頻（觀察用，不列入晉升）

冷啟階段來源少、詞彙不重疊時，「跨多來源」門檻結構上難以成立，
上面那張表會永遠是空的——看起來機制在跑，實際永遠不輸出。
這一區讓收割機制在那個階段也看得見，**但它不是一份比較寬鬆的晉升清單**，
是一份觀察清單，不得直接寫進字典。

| 候選 | 次數 | 唯一來源 |
|---|---|---|
| The Download | 111 | src-media-mit-techreview |
| TechCrunch Disrupt | 77 | src-media-techcrunch |
| Datasette | 57 | src-kol-simonwillison |
| Tags | 55 | src-kol-simonwillison |
| A Blog | 48 | src-hf-blog |
| Hi HN | 38 | src-hn-frontpage |
| The Verge | 34 | src-media-theverge |
| MIT Technology Review | 33 | src-media-mit-techreview |
| Register | 32 | src-media-techcrunch |
| Opt | 31 | src-media-theverge |
| Launch HN | 31 | src-hn-frontpage |
| Import AI | 24 | src-kol-importai |
| Highlights | 23 | src-gh-vllm-releases |
| Is Hiring | 23 | src-hn-frontpage |
| Hey HN | 21 | src-hn-frontpage |
| The Stepback | 20 | src-media-theverge |
| GeForce NOW | 19 | src-nvidia-blog |
| Datasette Advent Day | 19 | src-kol-simonwillison |
| Datasette Agent | 18 | src-kol-simonwillison |
| Installer No | 18 | src-media-theverge |
| Verge-iest | 18 | src-media-theverge |
| Installer | 18 | src-media-theverge |
| The Algorithm | 17 | src-media-mit-techreview |
| Verge | 17 | src-media-theverge |
| PlayStation | 16 | src-media-theverge |
| Roundtables | 16 | src-media-mit-techreview |
| FCC | 14 | src-media-theverge |
| VCs | 13 | src-media-techcrunch |
| Nintendo Switch | 13 | src-media-theverge |
| Open-source | 12 | src-hn-frontpage |
| Victoria Song | 12 | src-media-theverge |
| Disrupt | 12 | src-media-techcrunch |
| TechCrunch Founder Summit | 12 | src-media-techcrunch |
| YC S26 | 11 | src-hn-frontpage |
| Apple TV | 11 | src-media-theverge |
| Series A | 11 | src-media-techcrunch |
| Optimizer | 11 | src-media-theverge |
| Tell HN | 11 | src-hn-frontpage |
| Zelda | 10 | src-media-theverge |
| RCE | 10 | src-hn-frontpage |
| Thankfully | 10 | src-media-theverge |
| Startup Battlefield | 10 | src-media-techcrunch |
| Moscone West | 10 | src-media-techcrunch |
| October Prime Day | 10 | src-media-theverge |
| AMENDMENTS | 9 | src-ep-itre |
| Establishing | 9 | src-ep-itre |
| Regulations | 9 | src-ep-itre |
| European Biotech Act | 9 | src-ep-itre |
| Related | 9 | src-hn-frontpage |
| Decoder | 9 | src-media-theverge |
| YC S23 | 9 | src-hn-frontpage |
| At TechCrunch Disrupt | 8 | src-media-techcrunch |
| Woot | 8 | src-media-theverge |
| Bose | 8 | src-media-theverge |
| IBM Granite | 8 | src-hf-blog |
| RAMageddon | 7 | src-media-theverge |
| CES | 7 | src-media-theverge |
| Galaxy Z Fold | 7 | src-media-theverge |
| Target | 7 | src-media-theverge |
| Spider-Man | 7 | src-media-theverge |

## 這一頁不保證什麼

- **不保證候選是實體。** 收割只做拉丁字與括號內字串的字面規則
  （`pulse-probe.harvest_candidates`），沒有任何語意判斷。
- **中文的無括號新詞抽不出來。** 中文沒有詞邊界，這是已知缺口，
  不是這一頁漏算。中文來源進來之後這一頁會系統性低估。
- **次數是「相異項目」不是「出現行數」。** 同一則新聞在 feed 上掛三天，
  只算一次。跨天直接累加行數會虛胖一倍——那個坑 `items_observed` 踩過。
- **簡繁不互通。** 正規化那一層刻意不做簡繁轉換，所以同一個詞的兩種寫法
  會分別計數，兩邊都可能因此構不到門檻。
