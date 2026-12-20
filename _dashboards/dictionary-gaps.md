---
generated_day: '2026-12-20'
generator: scripts/pulse-dictionary-gaps.py
---

# 字典補漏候選（跨天累積）

語料範圍：**142 天**（2026-07-24 … 2026-12-20），去重後 **9412** 列。
晉升門檻：跨 ≥2 來源、≥3 次（`gate.yaml` 的 `clustering.unknown_entity`，與 `_probe/<日>/report.md`
的當班區塊讀同一份）。

**這一頁不會自己改字典。** 它只是把「機器一直看到、字典裡卻沒有」的詞
累積起來給人看。要不要收，是人的決定——收錄邊界見
`_config/entities.yaml` 的 `meta`。

## 達標候選

| 候選 | 次數 | 來源數 |
|---|---|---|
| Show HN | 289 | 2 |
| Apple | 196 | 7 |
| Amazon | 163 | 7 |
| Jensen Huang | 98 | 7 |
| Here | 93 | 9 |
| There | 86 | 10 |
| LLMs | 81 | 14 |
| CEO | 81 | 7 |
| LLM | 79 | 13 |
| They | 76 | 9 |
| September | 73 | 8 |
| U.S | 73 | 8 |
| China | 73 | 9 |
| After | 72 | 6 |
| Muse | 71 | 6 |
| One | 70 | 11 |
| November | 67 | 8 |
| Trump | 66 | 5 |
| October | 62 | 8 |
| Huang | 61 | 6 |
| Linux | 59 | 6 |
| Pro | 58 | 9 |
| Python | 56 | 5 |
| When | 56 | 13 |
| With | 55 | 10 |
| Chinese | 52 | 8 |
| San Francisco | 50 | 10 |
| Android | 50 | 4 |
| Rust | 49 | 3 |
| AI-generated | 49 | 9 |
| Windows | 48 | 6 |
| AI-powered | 47 | 10 |
| July | 46 | 10 |
| These | 46 | 8 |
| Last | 44 | 7 |
| Astra | 43 | 7 |
| SpaceX | 42 | 9 |
| IPO | 42 | 9 |
| Tuesday | 40 | 7 |
| Best Buy | 40 | 2 |
| Wednesday | 39 | 5 |
| Learn | 39 | 6 |
| API | 38 | 6 |
| YouTube | 38 | 7 |
| August | 38 | 8 |
| Building | 37 | 14 |
| Monday | 36 | 7 |
| While | 36 | 4 |
| June | 35 | 7 |
| Research | 35 | 8 |
| Elon Musk | 35 | 5 |
| Europe | 34 | 9 |
| Some | 34 | 9 |
| Mac | 34 | 5 |
| Samsung | 34 | 5 |
| Ask HN | 34 | 2 |
| Friday | 34 | 4 |
| Xbox | 33 | 2 |
| Thursday | 31 | 6 |
| From | 31 | 12 |

## 單來源高頻（觀察用，不列入晉升）

冷啟階段來源少、詞彙不重疊時，「跨多來源」門檻結構上難以成立，
上面那張表會永遠是空的——看起來機制在跑，實際永遠不輸出。
這一區讓收割機制在那個階段也看得見，**但它不是一份比較寬鬆的晉升清單**，
是一份觀察清單，不得直接寫進字典。

| 候選 | 次數 | 唯一來源 |
|---|---|---|
| The Download | 108 | src-media-mit-techreview |
| TechCrunch Disrupt | 77 | src-media-techcrunch |
| Tags | 52 | src-kol-simonwillison |
| Datasette | 51 | src-kol-simonwillison |
| A Blog | 46 | src-hf-blog |
| Hi HN | 37 | src-hn-frontpage |
| The Verge | 32 | src-media-theverge |
| Register | 32 | src-media-techcrunch |
| Opt | 31 | src-media-theverge |
| Launch HN | 31 | src-hn-frontpage |
| MIT Technology Review | 28 | src-media-mit-techreview |
| Import AI | 24 | src-kol-importai |
| Is Hiring | 23 | src-hn-frontpage |
| Highlights | 22 | src-gh-vllm-releases |
| Hey HN | 21 | src-hn-frontpage |
| The Stepback | 20 | src-media-theverge |
| GeForce NOW | 19 | src-nvidia-blog |
| Datasette Agent | 18 | src-kol-simonwillison |
| Installer No | 18 | src-media-theverge |
| Verge-iest | 18 | src-media-theverge |
| Installer | 18 | src-media-theverge |
| The Algorithm | 16 | src-media-mit-techreview |
| Verge | 16 | src-media-theverge |
| PlayStation | 15 | src-media-theverge |
| Roundtables | 15 | src-media-mit-techreview |
| FCC | 14 | src-media-theverge |
| VCs | 13 | src-media-techcrunch |
| Datasette Advent Day | 13 | src-kol-simonwillison |
| Open-source | 12 | src-hn-frontpage |
| Victoria Song | 12 | src-media-theverge |
| Disrupt | 12 | src-media-techcrunch |
| Nintendo Switch | 12 | src-media-theverge |
| TechCrunch Founder Summit | 12 | src-media-techcrunch |
| YC S26 | 11 | src-hn-frontpage |
| Apple TV | 11 | src-media-theverge |
| Series A | 11 | src-media-techcrunch |
| Optimizer | 11 | src-media-theverge |
| Code | 10 | src-hn-frontpage |
| Startup Battlefield | 10 | src-media-techcrunch |
| Moscone West | 10 | src-media-techcrunch |
| October Prime Day | 10 | src-media-theverge |
| AMENDMENTS | 9 | src-ep-itre |
| Establishing | 9 | src-ep-itre |
| Regulations | 9 | src-ep-itre |
| European Biotech Act | 9 | src-ep-itre |
| Related | 9 | src-hn-frontpage |
| YC S23 | 9 | src-hn-frontpage |
| RCE | 9 | src-hn-frontpage |
| Thankfully | 9 | src-media-theverge |
| At TechCrunch Disrupt | 8 | src-media-techcrunch |
| Woot | 8 | src-media-theverge |
| Decoder | 8 | src-media-theverge |
| Bose | 8 | src-media-theverge |
| IBM Granite | 8 | src-hf-blog |
| Zelda | 8 | src-media-theverge |
| RAMageddon | 7 | src-media-theverge |
| Galaxy Z Fold | 7 | src-media-theverge |
| Spider-Man | 7 | src-media-theverge |
| Innovators Under | 7 | src-media-mit-techreview |
| Browser | 7 | src-hn-frontpage |

## 這一頁不保證什麼

- **不保證候選是實體。** 收割只做拉丁字與括號內字串的字面規則
  （`pulse-probe.harvest_candidates`），沒有任何語意判斷。
- **中文的無括號新詞抽不出來。** 中文沒有詞邊界，這是已知缺口，
  不是這一頁漏算。中文來源進來之後這一頁會系統性低估。
- **次數是「相異項目」不是「出現行數」。** 同一則新聞在 feed 上掛三天，
  只算一次。跨天直接累加行數會虛胖一倍——那個坑 `items_observed` 踩過。
- **簡繁不互通。** 正規化那一層刻意不做簡繁轉換，所以同一個詞的兩種寫法
  會分別計數，兩邊都可能因此構不到門檻。
