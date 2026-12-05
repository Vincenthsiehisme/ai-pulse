---
generated_day: '2026-12-05'
generator: scripts/pulse-dictionary-gaps.py
---

# 字典補漏候選（跨天累積）

語料範圍：**128 天**（2026-07-24 … 2026-12-05），去重後 **8532** 列。
晉升門檻：跨 ≥2 來源、≥3 次（`gate.yaml` 的 `clustering.unknown_entity`，與 `_probe/<日>/report.md`
的當班區塊讀同一份）。

**這一頁不會自己改字典。** 它只是把「機器一直看到、字典裡卻沒有」的詞
累積起來給人看。要不要收，是人的決定——收錄邊界見
`_config/entities.yaml` 的 `meta`。

## 達標候選

| 候選 | 次數 | 來源數 |
|---|---|---|
| Show HN | 268 | 2 |
| Apple | 183 | 6 |
| Amazon | 146 | 7 |
| Jensen Huang | 90 | 7 |
| Here | 85 | 9 |
| LLMs | 78 | 14 |
| CEO | 77 | 7 |
| There | 76 | 10 |
| September | 71 | 8 |
| LLM | 71 | 13 |
| They | 70 | 9 |
| U.S | 70 | 8 |
| Trump | 65 | 5 |
| After | 64 | 6 |
| China | 63 | 9 |
| November | 62 | 8 |
| Muse | 62 | 6 |
| One | 60 | 10 |
| October | 58 | 8 |
| Huang | 57 | 6 |
| Python | 54 | 5 |
| Pro | 53 | 8 |
| When | 50 | 13 |
| With | 50 | 10 |
| Chinese | 49 | 8 |
| Linux | 49 | 6 |
| San Francisco | 48 | 9 |
| Rust | 47 | 3 |
| AI-powered | 46 | 10 |
| Android | 44 | 4 |
| July | 43 | 9 |
| AI-generated | 42 | 9 |
| IPO | 42 | 9 |
| Windows | 41 | 6 |
| Astra | 41 | 7 |
| These | 40 | 8 |
| Last | 40 | 7 |
| Wednesday | 37 | 5 |
| SpaceX | 37 | 9 |
| August | 37 | 8 |
| Tuesday | 36 | 6 |
| June | 35 | 7 |
| Building | 35 | 14 |
| API | 35 | 6 |
| Best Buy | 35 | 2 |
| Monday | 34 | 7 |
| Learn | 34 | 6 |
| Friday | 34 | 4 |
| Research | 33 | 6 |
| Elon Musk | 33 | 5 |
| Some | 32 | 8 |
| YouTube | 32 | 7 |
| Samsung | 32 | 5 |
| Europe | 31 | 8 |
| Thursday | 31 | 6 |
| While | 31 | 4 |
| Over | 30 | 7 |
| Mac | 29 | 4 |
| Fable | 29 | 8 |
| America | 28 | 8 |

## 單來源高頻（觀察用，不列入晉升）

冷啟階段來源少、詞彙不重疊時，「跨多來源」門檻結構上難以成立，
上面那張表會永遠是空的——看起來機制在跑，實際永遠不輸出。
這一區讓收割機制在那個階段也看得見，**但它不是一份比較寬鬆的晉升清單**，
是一份觀察清單，不得直接寫進字典。

| 候選 | 次數 | 唯一來源 |
|---|---|---|
| The Download | 98 | src-media-mit-techreview |
| TechCrunch Disrupt | 77 | src-media-techcrunch |
| Tags | 44 | src-kol-simonwillison |
| A Blog | 40 | src-hf-blog |
| Hi HN | 37 | src-hn-frontpage |
| Datasette | 32 | src-kol-simonwillison |
| Register | 32 | src-media-techcrunch |
| Launch HN | 31 | src-hn-frontpage |
| The Verge | 28 | src-media-theverge |
| MIT Technology Review | 28 | src-media-mit-techreview |
| Opt | 27 | src-media-theverge |
| Import AI | 23 | src-kol-importai |
| Highlights | 21 | src-gh-vllm-releases |
| Ask HN | 21 | src-hn-frontpage |
| Is Hiring | 21 | src-hn-frontpage |
| Hey HN | 20 | src-hn-frontpage |
| GeForce NOW | 19 | src-nvidia-blog |
| The Stepback | 17 | src-media-theverge |
| Installer No | 16 | src-media-theverge |
| Verge-iest | 16 | src-media-theverge |
| Installer | 16 | src-media-theverge |
| The Algorithm | 14 | src-media-mit-techreview |
| Roundtables | 14 | src-media-mit-techreview |
| Verge | 13 | src-media-theverge |
| FCC | 12 | src-media-theverge |
| PlayStation | 12 | src-media-theverge |
| Disrupt | 12 | src-media-techcrunch |
| VCs | 12 | src-media-techcrunch |
| TechCrunch Founder Summit | 12 | src-media-techcrunch |
| YC S26 | 11 | src-hn-frontpage |
| Victoria Song | 11 | src-media-theverge |
| Apple TV | 10 | src-media-theverge |
| Series A | 10 | src-media-techcrunch |
| Optimizer | 10 | src-media-theverge |
| Startup Battlefield | 10 | src-media-techcrunch |
| Moscone West | 10 | src-media-techcrunch |
| October Prime Day | 10 | src-media-theverge |
| AMENDMENTS | 9 | src-ep-itre |
| Establishing | 9 | src-ep-itre |
| Regulations | 9 | src-ep-itre |
| European Biotech Act | 9 | src-ep-itre |
| Code | 9 | src-hn-frontpage |
| Open-source | 9 | src-hn-frontpage |
| Datasette Agent | 9 | src-kol-simonwillison |
| At TechCrunch Disrupt | 8 | src-media-techcrunch |
| Decoder | 8 | src-media-theverge |
| Bose | 8 | src-media-theverge |
| Thankfully | 8 | src-media-theverge |
| Nintendo Switch | 8 | src-media-theverge |
| Woot | 7 | src-media-theverge |
| Galaxy Z Fold | 7 | src-media-theverge |
| Spider-Man | 7 | src-media-theverge |
| Innovators Under | 7 | src-media-mit-techreview |
| IBM Granite | 7 | src-hf-blog |
| YC S23 | 7 | src-hn-frontpage |
| Zelda | 7 | src-media-theverge |
| RCE | 7 | src-hn-frontpage |
| YC W24 | 7 | src-hn-frontpage |
| On Equity | 7 | src-media-techcrunch |
| YC F26 | 7 | src-hn-frontpage |

## 這一頁不保證什麼

- **不保證候選是實體。** 收割只做拉丁字與括號內字串的字面規則
  （`pulse-probe.harvest_candidates`），沒有任何語意判斷。
- **中文的無括號新詞抽不出來。** 中文沒有詞邊界，這是已知缺口，
  不是這一頁漏算。中文來源進來之後這一頁會系統性低估。
- **次數是「相異項目」不是「出現行數」。** 同一則新聞在 feed 上掛三天，
  只算一次。跨天直接累加行數會虛胖一倍——那個坑 `items_observed` 踩過。
- **簡繁不互通。** 正規化那一層刻意不做簡繁轉換，所以同一個詞的兩種寫法
  會分別計數，兩邊都可能因此構不到門檻。
