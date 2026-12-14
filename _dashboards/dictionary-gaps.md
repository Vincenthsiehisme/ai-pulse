---
generated_day: '2026-12-14'
generator: scripts/pulse-dictionary-gaps.py
---

# 字典補漏候選（跨天累積）

語料範圍：**136 天**（2026-07-24 … 2026-12-14），去重後 **9022** 列。
晉升門檻：跨 ≥2 來源、≥3 次（`gate.yaml` 的 `clustering.unknown_entity`，與 `_probe/<日>/report.md`
的當班區塊讀同一份）。

**這一頁不會自己改字典。** 它只是把「機器一直看到、字典裡卻沒有」的詞
累積起來給人看。要不要收，是人的決定——收錄邊界見
`_config/entities.yaml` 的 `meta`。

## 達標候選

| 候選 | 次數 | 來源數 |
|---|---|---|
| Show HN | 282 | 2 |
| Apple | 187 | 6 |
| Amazon | 158 | 7 |
| Jensen Huang | 97 | 7 |
| Here | 91 | 9 |
| There | 81 | 10 |
| LLMs | 80 | 14 |
| CEO | 80 | 7 |
| LLM | 78 | 13 |
| They | 74 | 9 |
| September | 71 | 8 |
| U.S | 71 | 8 |
| China | 67 | 9 |
| After | 67 | 6 |
| Trump | 66 | 5 |
| November | 65 | 8 |
| Muse | 65 | 6 |
| One | 61 | 10 |
| October | 61 | 8 |
| Huang | 60 | 6 |
| Pro | 57 | 9 |
| Python | 55 | 5 |
| Linux | 55 | 6 |
| When | 54 | 13 |
| With | 54 | 10 |
| Chinese | 51 | 8 |
| San Francisco | 50 | 10 |
| Rust | 49 | 3 |
| AI-powered | 47 | 10 |
| AI-generated | 47 | 9 |
| Android | 47 | 4 |
| July | 46 | 10 |
| Windows | 45 | 6 |
| Last | 44 | 7 |
| Astra | 43 | 7 |
| SpaceX | 42 | 9 |
| IPO | 42 | 9 |
| These | 41 | 8 |
| Tuesday | 40 | 7 |
| Wednesday | 39 | 5 |
| Learn | 38 | 6 |
| August | 38 | 8 |
| Best Buy | 38 | 2 |
| Building | 37 | 14 |
| API | 37 | 6 |
| YouTube | 36 | 7 |
| June | 35 | 7 |
| Elon Musk | 35 | 5 |
| Research | 34 | 7 |
| Monday | 34 | 7 |
| Friday | 34 | 4 |
| While | 33 | 4 |
| Samsung | 33 | 5 |
| Xbox | 33 | 2 |
| Europe | 32 | 8 |
| Some | 32 | 8 |
| Mac | 32 | 4 |
| Thursday | 31 | 6 |
| Over | 31 | 7 |
| Fable | 30 | 8 |

## 單來源高頻（觀察用，不列入晉升）

冷啟階段來源少、詞彙不重疊時，「跨多來源」門檻結構上難以成立，
上面那張表會永遠是空的——看起來機制在跑，實際永遠不輸出。
這一區讓收割機制在那個階段也看得見，**但它不是一份比較寬鬆的晉升清單**，
是一份觀察清單，不得直接寫進字典。

| 候選 | 次數 | 唯一來源 |
|---|---|---|
| The Download | 103 | src-media-mit-techreview |
| TechCrunch Disrupt | 77 | src-media-techcrunch |
| Tags | 46 | src-kol-simonwillison |
| Datasette | 45 | src-kol-simonwillison |
| A Blog | 44 | src-hf-blog |
| Hi HN | 37 | src-hn-frontpage |
| Register | 32 | src-media-techcrunch |
| Launch HN | 31 | src-hn-frontpage |
| The Verge | 31 | src-media-theverge |
| Opt | 29 | src-media-theverge |
| Ask HN | 29 | src-hn-frontpage |
| MIT Technology Review | 28 | src-media-mit-techreview |
| Import AI | 24 | src-kol-importai |
| Highlights | 22 | src-gh-vllm-releases |
| Is Hiring | 21 | src-hn-frontpage |
| Hey HN | 20 | src-hn-frontpage |
| GeForce NOW | 19 | src-nvidia-blog |
| The Stepback | 19 | src-media-theverge |
| Installer No | 17 | src-media-theverge |
| Verge-iest | 17 | src-media-theverge |
| Installer | 17 | src-media-theverge |
| The Algorithm | 15 | src-media-mit-techreview |
| PlayStation | 15 | src-media-theverge |
| Roundtables | 15 | src-media-mit-techreview |
| Datasette Agent | 14 | src-kol-simonwillison |
| Verge | 14 | src-media-theverge |
| FCC | 13 | src-media-theverge |
| Disrupt | 12 | src-media-techcrunch |
| VCs | 12 | src-media-techcrunch |
| Nintendo Switch | 12 | src-media-theverge |
| TechCrunch Founder Summit | 12 | src-media-techcrunch |
| YC S26 | 11 | src-hn-frontpage |
| Series A | 11 | src-media-techcrunch |
| Victoria Song | 11 | src-media-theverge |
| Code | 10 | src-hn-frontpage |
| Apple TV | 10 | src-media-theverge |
| Optimizer | 10 | src-media-theverge |
| Startup Battlefield | 10 | src-media-techcrunch |
| Moscone West | 10 | src-media-techcrunch |
| October Prime Day | 10 | src-media-theverge |
| AMENDMENTS | 9 | src-ep-itre |
| Establishing | 9 | src-ep-itre |
| Regulations | 9 | src-ep-itre |
| European Biotech Act | 9 | src-ep-itre |
| Open-source | 9 | src-hn-frontpage |
| RCE | 9 | src-hn-frontpage |
| Datasette Advent Day | 9 | src-kol-simonwillison |
| At TechCrunch Disrupt | 8 | src-media-techcrunch |
| Decoder | 8 | src-media-theverge |
| Bose | 8 | src-media-theverge |
| YC S23 | 8 | src-hn-frontpage |
| Thankfully | 8 | src-media-theverge |
| Related | 7 | src-hn-frontpage |
| RAMageddon | 7 | src-media-theverge |
| Woot | 7 | src-media-theverge |
| Galaxy Z Fold | 7 | src-media-theverge |
| Spider-Man | 7 | src-media-theverge |
| Innovators Under | 7 | src-media-mit-techreview |
| Browser | 7 | src-hn-frontpage |
| IBM Granite | 7 | src-hf-blog |

## 這一頁不保證什麼

- **不保證候選是實體。** 收割只做拉丁字與括號內字串的字面規則
  （`pulse-probe.harvest_candidates`），沒有任何語意判斷。
- **中文的無括號新詞抽不出來。** 中文沒有詞邊界，這是已知缺口，
  不是這一頁漏算。中文來源進來之後這一頁會系統性低估。
- **次數是「相異項目」不是「出現行數」。** 同一則新聞在 feed 上掛三天，
  只算一次。跨天直接累加行數會虛胖一倍——那個坑 `items_observed` 踩過。
- **簡繁不互通。** 正規化那一層刻意不做簡繁轉換，所以同一個詞的兩種寫法
  會分別計數，兩邊都可能因此構不到門檻。
