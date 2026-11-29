---
generated_day: '2026-11-29'
generator: scripts/pulse-dictionary-gaps.py
---

# 字典補漏候選（跨天累積）

語料範圍：**123 天**（2026-07-24 … 2026-11-29），去重後 **8126** 列。
晉升門檻：跨 ≥2 來源、≥3 次（`gate.yaml` 的 `clustering.unknown_entity`，與 `_probe/<日>/report.md`
的當班區塊讀同一份）。

**這一頁不會自己改字典。** 它只是把「機器一直看到、字典裡卻沒有」的詞
累積起來給人看。要不要收，是人的決定——收錄邊界見
`_config/entities.yaml` 的 `meta`。

## 達標候選

| 候選 | 次數 | 來源數 |
|---|---|---|
| Show HN | 256 | 2 |
| Apple | 178 | 6 |
| Amazon | 132 | 5 |
| Here | 80 | 9 |
| Jensen Huang | 80 | 7 |
| LLMs | 75 | 14 |
| There | 75 | 10 |
| CEO | 75 | 7 |
| September | 71 | 8 |
| They | 69 | 9 |
| LLM | 68 | 13 |
| U.S | 63 | 8 |
| Trump | 62 | 5 |
| Muse | 62 | 6 |
| After | 59 | 6 |
| One | 58 | 10 |
| October | 57 | 8 |
| November | 57 | 7 |
| China | 56 | 9 |
| Pro | 53 | 8 |
| Python | 52 | 5 |
| With | 50 | 10 |
| When | 49 | 13 |
| San Francisco | 48 | 9 |
| AI-powered | 46 | 10 |
| Chinese | 46 | 8 |
| Linux | 46 | 6 |
| Rust | 45 | 3 |
| Android | 44 | 4 |
| Huang | 43 | 6 |
| July | 42 | 9 |
| Astra | 41 | 7 |
| IPO | 41 | 8 |
| AI-generated | 40 | 9 |
| Last | 39 | 7 |
| Windows | 38 | 6 |
| These | 37 | 8 |
| August | 36 | 8 |
| API | 35 | 6 |
| June | 34 | 7 |
| Wednesday | 33 | 5 |
| Research | 33 | 6 |
| Tuesday | 33 | 6 |
| Learn | 33 | 6 |
| SpaceX | 33 | 7 |
| Elon Musk | 32 | 5 |
| Samsung | 32 | 5 |
| Friday | 32 | 4 |
| Monday | 31 | 6 |
| Building | 31 | 13 |
| Some | 31 | 8 |
| While | 31 | 4 |
| Europe | 30 | 8 |
| Fable | 29 | 8 |
| YouTube | 29 | 7 |
| Over | 29 | 7 |
| Pixel | 28 | 3 |
| Thursday | 27 | 6 |
| From | 27 | 12 |
| Mac | 27 | 4 |

## 單來源高頻（觀察用，不列入晉升）

冷啟階段來源少、詞彙不重疊時，「跨多來源」門檻結構上難以成立，
上面那張表會永遠是空的——看起來機制在跑，實際永遠不輸出。
這一區讓收割機制在那個階段也看得見，**但它不是一份比較寬鬆的晉升清單**，
是一份觀察清單，不得直接寫進字典。

| 候選 | 次數 | 唯一來源 |
|---|---|---|
| The Download | 93 | src-media-mit-techreview |
| TechCrunch Disrupt | 77 | src-media-techcrunch |
| Tags | 44 | src-kol-simonwillison |
| Hi HN | 36 | src-hn-frontpage |
| A Blog | 33 | src-hf-blog |
| Register | 32 | src-media-techcrunch |
| Launch HN | 31 | src-hn-frontpage |
| Best Buy | 30 | src-media-theverge |
| The Verge | 28 | src-media-theverge |
| Opt | 27 | src-media-theverge |
| MIT Technology Review | 27 | src-media-mit-techreview |
| Datasette | 27 | src-kol-simonwillison |
| Import AI | 22 | src-kol-importai |
| Highlights | 21 | src-gh-vllm-releases |
| Ask HN | 21 | src-hn-frontpage |
| Is Hiring | 21 | src-hn-frontpage |
| Hey HN | 20 | src-hn-frontpage |
| GeForce NOW | 19 | src-nvidia-blog |
| The Stepback | 17 | src-media-theverge |
| Committee | 15 | src-ep-itre |
| Installer No | 15 | src-media-theverge |
| Verge-iest | 15 | src-media-theverge |
| Installer | 15 | src-media-theverge |
| The Algorithm | 13 | src-media-mit-techreview |
| Roundtables | 13 | src-media-mit-techreview |
| Verge | 13 | src-media-theverge |
| FCC | 12 | src-media-theverge |
| Disrupt | 12 | src-media-techcrunch |
| TechCrunch Founder Summit | 12 | src-media-techcrunch |
| YC S26 | 11 | src-hn-frontpage |
| PlayStation | 11 | src-media-theverge |
| Victoria Song | 11 | src-media-theverge |
| VCs | 11 | src-media-techcrunch |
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
| IBM Research | 9 | src-hf-blog |
| Series A | 9 | src-media-techcrunch |
| At TechCrunch Disrupt | 8 | src-media-techcrunch |
| Code | 8 | src-hn-frontpage |
| Datasette Agent | 8 | src-kol-simonwillison |
| Thankfully | 8 | src-media-theverge |
| Nintendo Switch | 8 | src-media-theverge |
| Woot | 7 | src-media-theverge |
| Galaxy Z Fold | 7 | src-media-theverge |
| Spider-Man | 7 | src-media-theverge |
| Decoder | 7 | src-media-theverge |
| Bose | 7 | src-media-theverge |
| Innovators Under | 7 | src-media-mit-techreview |
| YC S23 | 7 | src-hn-frontpage |
| Zelda | 7 | src-media-theverge |
| RCE | 7 | src-hn-frontpage |
| YC W24 | 7 | src-hn-frontpage |

## 這一頁不保證什麼

- **不保證候選是實體。** 收割只做拉丁字與括號內字串的字面規則
  （`pulse-probe.harvest_candidates`），沒有任何語意判斷。
- **中文的無括號新詞抽不出來。** 中文沒有詞邊界，這是已知缺口，
  不是這一頁漏算。中文來源進來之後這一頁會系統性低估。
- **次數是「相異項目」不是「出現行數」。** 同一則新聞在 feed 上掛三天，
  只算一次。跨天直接累加行數會虛胖一倍——那個坑 `items_observed` 踩過。
- **簡繁不互通。** 正規化那一層刻意不做簡繁轉換，所以同一個詞的兩種寫法
  會分別計數，兩邊都可能因此構不到門檻。
