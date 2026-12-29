# 香港賽馬歷史數據：GitHub／開源數據集調查

調查日期：2026-12-21（香港時間）
目標範圍：2016–2025 年沙田及跑馬地賽事
調查方式：只查公開頁面、README 及數據集說明；**沒有批量下載任何未知授權數據**。凡頁面沒有明確證據者，一律標「未核實」，不作推測。

## 結論先行

1. **覆蓋最貼合目標的是 `sleepingarhat/tianxi-racing`**：聲稱 2016–2026 全量歷史賽果、CSV、每日更新，含賽果、派彩、每 200 米分段時間、馬匹／騎師／練馬師 profile 與往績。但 repo 根目錄未見明確開源授權檔，README 只有含糊的「許可 & 使用條款」段落，且項目同時是商業產品。**在取得作者明確授權前，不應批量下載或再分發**；可作欄位設計與完整性核對的參考，或先聯絡作者確認研究用途授權。
2. **授權最清晰、又覆蓋目標年份中段的是 Kaggle 兩個數據集**：
   - Jeffrey Muller《Hong Kong horse races from 2013 to 2020》：CC BY-SA 4.0，沙田＋跑馬地，`races.csv`＋`performances.csv`，但欄位完全未有文件說明，須先取小樣本核對欄位才可用。
   - Bogdan Doicin《Horse Racing Results 2017-2020》：Apache 2.0，欄位有逐項說明，含馬／騎師／練馬師 ID 及「went off」賠率（即最終／臨場賠率，非時間快照），但無派彩、無分段時間。
3. **歷史臨場賠率快照（T-60／T-30／T-10）在開源來源中基本不存在。** 開源數據的賠率幾乎全部是賽果頁的最終賠率或派彩；有時間戳的賠率序列只見於付費供應商（見文末對照）或需由即日起自行前瞻收集。這一點與 `jerrydaphantom/hkjc-ml-research` 的結論一致：HKJC 不提供歷史即時賠率檔案。
4. 因此第一版資料庫的現實路線是：**以官方 HKJC 賽果頁自行建立 2016–2025 賽果／派彩／分段時間底庫**（欄位最完整、來源最權威），開源數據集只作交叉核對與缺口填補；臨場賠率快照由即日起前瞻記錄，歷史回測先用最終賠率並明確標示其限制（不可當作決策時點可得價格）。

## 總覽表

| # | 來源 | 覆蓋 | 規模（有證據者） | 格式 | 授權 | 賠率性質 | 派彩 | 分段 | 適合作第一版？ |
|---|---|---|---|---|---|---|---|---|---|
| 1 | sleepingarhat/tianxi-racing (GitHub) | 2016–2026 聲稱全量 | 訓練窗口約 8,058 場／~98k 行（2026-05-28 口徑）；CSV 總量 ~90MB | CSV (utf-8-sig) | **未見明確授權** | 賽果頁賠率（推定最終，未核實）；無歷史快照證據 | 有（多池） | 有，每 200m | 欄位參考／待授權後才可作底庫 |
| 2 | Kassden/iMa (GitHub) | benchmark 1997-06-02–2025-12-27 | 22,146 場／271,868 出賽行 | CSV.gz 等（repo 內） | 未核實；README 警告再分發前查 source-registry | builder 區分時間戳賠率／最終賠率／派彩；歷史快照覆蓋未核實 | 有 | 有 | 方法參考；數據再用須先核授權 |
| 3 | jerrydaphantom/hkjc-ml-research (GitHub) | 2020-01-01–2026-03-29 | 5,282 場／64,091 完賽行 | 私有 SQLite；公開 repo 無原始數據 | 代碼 MIT；**明確不分發 HKJC 原始數據** | `win_odds`（當前場次賠率，時間點未明示） | 未核實 | 未包含（列作未來工作） | 否（無數據可下載）；方法參考 |
| 4 | Jeffrey Muller (Kaggle) | 2013–2020 | performances.csv 7.58MB；行數未核實 | CSV | CC BY-SA 4.0 | 未核實（欄位無文件） | 未核實 | 未核實 | 可作交叉核對；須先驗欄位 |
| 5 | Bogdan Doicin (Kaggle) | 2017–2020 | 未核實 | CSV (zip) | Apache 2.0 | 「went off」最終賠率 | 無 | 無 | 可作輔助／特徵核對 |
| 6 | Lantana Camara (Kaggle) | 2014–16 賽季（標題稱 2014-17） | 1,561 場（頁面聲稱） | zip，兩表以 race_id 連結 | **Unknown** | 未核實 | 未核實 | 未核實 | 否（授權不明、年份偏早） |
| 7 | HorseBaby (Kaggle) | 未核實（2018-06 更新） | 未核實 | zip，多表 | CC BY-NC-SA 4.0 | 未核實 | 未核實 | 未核實 | 非商業研究可考慮；須先驗內容 |
| 8 | Graham Daley (Kaggle) | 1997–2005（日期被混淆） | 6,348 場（第三方引用，未核實） | CSV | CC0 | win/place odds（開賽時） | 有 win/place dividend | 有（領放馬分段） | 否（年份不符）；schema 參考 |
| 9 | socialsmoker223/hkjc-scraper (GitHub) | 工具；聲稱 pre-2024 可經直接 URL 取得 | 不適用 | JSON／SQLite 輸出 | 未核實 | performance 含 `win_odds`（賽果頁） | 有 | 有（逐匹） | 工具參考；非數據集 |
| 10 | j-csc/HK-Horse-Racing-Data-Scraper (GitHub) | 工具 | 不適用 | CSV 輸出 | 未核實 | 未核實 | 未核實 | 未核實 | 工具參考；維護狀態未核實 |

## 逐項記錄

### 1. sleepingarhat/tianxi-racing（天喜數據庫）

- URL：https://github.com/sleepingarhat/tianxi-racing （搜尋結果原文連結為 https://@github.com/sleepingarhat/tianxi-racing ）
- 覆蓋：README 聲稱「2016–2026 全量歷史賽果 + 每日自動爬取」；數據層為 `data/2016/ … 2026/`，每個賽馬日 5 類 artefact：`results_YYYY-MM-DD.csv`（25 欄：名次、馬名、馬號、騎師、練馬師、距離、場地、賠率、完成時間、位差、配備…）、`commentary`、`dividends`（獨贏、位置、連贏、位置Q、三重彩、六環彩等）、`sectional_times`（每 200m）、`video_links`。
- 其他表：馬匹 profile（品種、產地、年齡、血統、進口日期、練馬師、馬主、當前評分、cohort code、首／末出賽日期）、每匹馬完整出賽紀錄（21 欄）、晨操、獸醫、血統（聲稱 6,068 匹）；練馬師 67 位、騎師約 100 位 profile 及往績；試閘結果（18 欄）；排位表；賽期年曆。
- 規模證據：LightGBM 訓練窗口 2016-09-01 起約 8,058 場／~98k 行（2026-05-28 口徑）；結構化數據總量 ~90MB CSV。總場數／總行數的即時數字只在生產 D1 徽章，未能核實確切值。
- 格式：CSV（UTF-8-BOM），schema 聲稱穩定、欄序固定；亦有公開 API。
- 授權：**repo 根目錄檔案清單未見 LICENSE**。README「許可 & 使用條款」只說 HKJC 原始賽果為公開資訊、本 repo 只做結構化重組、下游請尊重 HKJC rate contract；沒有授予複製／再分發數據的明確條款。項目同時有付費會員產品。→ **未知授權，不批量下載。**
- 最後更新：每日自動更新（多個 GitHub Actions workflow）；repo 建立於 2026-04-12，commits 4,919（查閱時）。
- 來源聲明：以 Selenium／httpx 爬取 racing.hkjc.com 賽果、排位、試閘、晨操、傷患、年曆頁面。
- 質量風險：
  - 賠率欄位來自賽果頁，應為最終賠率而非決策時點快照；README 未明示賠率定義與時間點，未核實。
  - 馬匹識別以 cohort code（XNNN）及 `HK_YYYY_BRAND` horseid 並存，跨表連結一致性未核實。
  - README 自述曾有嚴重 bug（2026-05-09 賽果 R1 重複 9 次、R2–R11 缺失），其後加 guard；歷史 backfill 是否有同類污染未核實，須抽樣對官方賽果核對。
  - profile 類欄位（如「當前評分」）是現時值，若誤用於歷史特徵會造成前視偏差；往績表是否 point-in-time 未核實。
- 評估：欄位與覆蓋是所有開源來源中最貼合 2016–2025 目標，適合作**欄位設計藍本與完整性對照**；作底庫前必須先取得作者書面授權，並抽樣核對官方賽果。

### 2. Kassden/iMa

- URL：https://github.com/kassden/ima/blob/HEAD/README.md
- 覆蓋：全歷史 benchmark 使用 1997-06-02 至 2025-12-27 共 22,146 場、271,868 出賽行；固定留出期 2022-01-05 至 2025-12-27 共 3,322 場。官方賽果收集範例為 2018-07-01 至 2025-12-31，較舊賽季以 reconciled runner archive 作賽日索引。
- 欄位／結構：`track/` 歷史數據集與 schema；`data/processed/historical/runners.csv.gz` 為 canonical runners；builder 明確**將賽前排位表與時間戳賠率，與最終賠率、賽果、派彩分開**，並輸出分段時間、馬匹快照、晨操、試閘、評語、獸醫／事件敘述。逐欄定義未逐一核實。
- 格式：CSV.gz 及 repo 內其他產物（未逐一核實）。
- 授權：README 未見授權聲明；並明言「See `docs/data/source-registry.json` before redistributing any third-party archive」。→ **再用／再分發前必須先查 source registry 與授權，未核實前不批量下載。**
- 最後更新：查閱時 README 含至 2025-12-27 的 benchmark；確切最後 commit 日期未核實。
- 來源聲明：官方 HKJC 賽果收集（checkpointed／resumable）＋第三方 runner archive 對賬；即時收集經公開 HKJC 賠率應用，含 WIN/PLACE 價格與彩池投注額 metadata，馬匹以穩定 HKJC horse identifier 連結。
- 質量風險：歷史時間戳賠率的實際覆蓋年份與密度未核實（README 只證明 builder 架構區分之）；第三方 archive 的來源與授權鏈未核實；舊 joblib 產物有版本／安全警告（作者自述）。
- 評估：**方法論參考價值高**（point-in-time 分離、市場 vs 基本面 benchmark、留出期設計）；數據本身在授權未明前不作底庫。

### 3. jerrydaphantom/hkjc-ml-research

- URL：https://github.com/jerrydaphantom/hkjc-ml-research/blob/HEAD/README.md
- 覆蓋：2020-01-01 至 2026-03-29；清洗後建模集 5,282 場、64,091 完賽行、4,089 匹馬、96 位騎師、105 位練馬師。
- 欄位：逐匹一行建模表；歷史特徵包括馬匹出賽／勝出／前三率、同場地／同路程／同跑道往績、騎師／練馬師往績、馬–騎、馬–練互動、路程、檔位、場內馬數、負磅；market-aware 特徵集含 `win_odds`。退賽、異常狀態、平頭、取消場次在清洗時分開處理。
- 格式：私有 scraper＋SQLite；**公開 repo 只含研究 pipeline、結果 CSV 與圖，不含原始數據**。
- 授權：代碼 MIT；明言「does not redistribute raw Hong Kong Jockey Club data」。
- 來源聲明：自建 scraper 收集 HKJC 賽果頁（私有）。
- 質量風險／關鍵結論：作者明確指出 HKJC 不提供歷史即時賠率檔案，決策時點賠率須前瞻收集或外購；`win_odds` 的確切時間定義未明示。分段時間未包含，列作未來工作。
- 評估：無數據可下載；其「市場資訊極有價值、瓶頸在決策時點數據」的結論與特徵／校準方法值得參考。

### 4. Jeffrey Muller — Hong Kong horse races from 2013 to 2020（Kaggle）

- URL：https://www.kaggle.com/datasets/jeffreymuller/hong-kong-horse-races-from-2013-to-2020
- 覆蓋：2013–2020，只含沙田及跑馬地。
- 欄位：`races.csv`（每場一行）＋`performances.csv`（每匹馬每場一行，7.58MB）；**作者明言欄位說明「will be described soon」，至今未補**。是否有賠率／派彩／分段時間：未核實。馬匹資料、配備、晨操、獸醫、天氣屬作者「本地已提取、未格式化」清單，不在現行檔案內。
- 格式：CSV（zip 下載）。
- 授權：**CC BY-SA 4.0**（Kaggle 頁面明示）。
- 最後更新：2020-12-23，version 2。
- 來源聲明：作者自行收集；原始來源未明示，未核實。
- 質量風險：欄位無文件、ID 定義不明、賠率定義不明；使用前必須取小樣本逐欄核對，並與官方賽果抽樣對照。
- 評估：授權清晰且覆蓋 2016–2020 目標前段，適合作**交叉核對來源**；欄位未驗證前不作主底庫。

### 5. Bogdan Doicin — Horse Racing Results 2017-2020（Kaggle）

- URL：https://www.kaggle.com/datasets/bogdandoicin/horse-racing-results-2017-2020
- 覆蓋：2017–2020 香港賽事。
- 欄位（作者逐項說明）：日期、馬場（沙田／跑馬地）、場次、路程、跑道（草地／全天候）、獎金、檔位、騎師、騎師負磅、馬匹出生地、年齡、練馬師、完成時間、走位闊度（Path）、最終名次、FG rating（作者自製速度正規化指標）、Odds、賽事類型、HorseId、JockeyId、TrainerID。無派彩、無分段時間、無場地狀況（未見於欄位清單）。
- 格式：CSV（zip）。
- 授權：**Apache 2.0**。
- 最後更新：2023-06-13，version 4。
- 來源聲明：取自 HKJC 網站。
- 質量風險：Odds 定義為「the odds the horse went off at」，即最終／臨場賠率，**不是時間快照**；FG rating 為作者自製指標，定義與可重現性未核實，不可與其他速度指數混用；ID 是否為官方穩定 ID 未核實；馬名欄位未見於說明。
- 評估：授權清晰、欄位有文件，適合作 2017–2020 段的輔助核對與特徵原型；不足以單獨支撐第一版（缺派彩／分段／場地狀況）。

### 6. Lantana Camara — Hong Kong Horse Racing Results 2014-17 Seasons（Kaggle）

- URL：https://www.kaggle.com/datasets/lantanacamara/hong-kong-horse-racing
- 覆蓋：頁面稱 2014–16 賽季共 1,561 場本地賽事（標題稱 2014-17，兩者不一致，未核實）。
- 欄位：兩表以 `race_id` 連結，含 `finishing_position`（特殊事件另見 HKJC 說明頁）；其餘欄位未逐一核實。第三方項目引用同名數據為 `race-result-race.csv`／`race-result-horse.csv`、30,189 行、19 變量，與頁面 1,561 場口徑未能對齊，未核實。
- 格式：zip。
- 授權：**Unknown**（Kaggle 頁面明示）。
- 最後更新：2017-08-18，version 5。
- 來源聲明：擷取自 HKJC 網站。
- 質量風險：授權不明、覆蓋口徑矛盾、年代偏早（目標期只沾邊 2016）。
- 評估：不建議作第一版來源。

### 7. HorseBaby — Horse Racing Dataset for Experts (Hong Kong)（Kaggle）

- URL：https://www.kaggle.com/datasets/hrosebaby/horse-racing-dataset-for-experts-hong-kong
- 覆蓋：年份未核實；2018-06-01 更新，version 3。
- 欄位：聲稱含歷史賽果、評語、試閘、晨操、馬匹資料；逐欄定義、賠率／派彩／分段是否存在：未核實。
- 格式：zip，多表（見 `barrier.csv` 等）。
- 授權：**CC BY-NC-SA 4.0**（非商業、相同方式分享）。
- 來源聲明：收集自 HKJC 及其他公開網站；由 HorseBaby 支援。
- 質量風險：內容與年份未核實；NC 條款限制商業用途，項目若涉商業化須另行處理。
- 評估：非商業研究可列作候選，須先取樣本驗內容與年份。

### 8. Graham Daley — Horse Racing in HK（Kaggle，經典數據集）

- URL：https://www.kaggle.com/datasets/gdaley/hkracing
- 覆蓋：約 1997–2005（第三方引用 1997-06-02 至 2005-08-28、6,348 場，未逐一核實）；**日期被作者混淆**（間距保留、真實日期不公開），馬／騎師名稱不包含。
- 欄位：`races.csv` 含 race_id、日期（混淆）、馬場、場次、跑道配置（欄位位置）、跑道類型、路程、場地狀況、評分範圍、獎金、班次、領放馬分段時間（sec_time1–7 及逐段 time1–7）、頭四名馬號與位置派彩、頭馬馬號與獨贏派彩（含平頭）；`runs.csv` 含 race_id、馬號、horse_id、名次、勝出標記、落後馬位、年齡等（其後欄位未逐一核實；通行版本另含 rating、配備、負磅、檔位、win/place odds、jockey/trainer id，未在本調查逐欄核實）。
- 格式：CSV。
- 授權：**CC0（Public Domain）**。
- 最後更新：2019-11-17，version 2。
- 來源聲明：「obtained from various free sources」，未逐項列明。
- 質量風險：年份完全在目標期之外、日期混淆、ID 為匿名編號不能與官方 ID 對接。
- 評估：只作 schema 與研究方法參考（Benter 等文獻的常用公開集），不作 2016–2025 底庫。

### 9. socialsmoker223/hkjc-scraper（工具，非數據集）

- URL：https://github.com/socialsmoker223/hkjc-scraper/blob/HEAD/docs/user_guide.md
- 性質：HKJC 賽果擷取工具；輸出 `races`／`performance`／`dividends`／`incidents`／`horses`／`jockeys`／`trainers`／`sectional_times` JSON，可建 SQLite 資料庫（表含 dividends、sectional_times 等）。performance 範例含 `win_odds`。
- 聲稱 pre-2024 歷史賽事不在網站下拉選單但可經直接 URL 取得（未核實其最早年份與完整性）。
- 授權：未核實（未見授權聲明）。
- 評估：可參考其輸出 schema 與擷取方式；自行擷取官方數據前須確認 HKJC 使用條款與合理速率，工具授權未明前不直接複用代碼。

### 10. j-csc/HK-Horse-Racing-Data-Scraper（工具，非數據集）

- URL：https://github.com/j-csc/HK-Horse-Racing-Data-Scraper
- 性質：HKJC 網站擷取／整理／視覺化工具，CSV 輸出；聲稱已完成獸醫紀錄、penetrometer、馬匹資料、roarers、排位表等 scraper，舊版在 `old/`。
- 授權、最後更新、欄位細節：未核實。
- 評估：工具參考；維護狀態未核實，不作數據來源。

## 付費來源對照（非開源，僅說明賠率快照缺口）

以下不是開源數據集，列出只為證明「歷史時間戳賠率」目前主要經付費渠道取得，供 A 決定是否採購或前瞻自建：

- **Renavon / hkjc.guru**：獨贏／位置收市賠率及賠率變動序列回溯至 2021-12-08， exotic 池至 2024-10-01；賽果回溯至 1977 年（379,248 行）；分段時間、派彩、彩池投注額另有數據集。付費訂閱／檔案購買。URL：https://renavon.com/data/hkjc/hkjc_odds_final 、https://renavon.com/datasets
- **Sports Data Vault**：聲稱 2015-09 起每場賽果、走位、分段、最終賠率、全池派彩（9,687 場／120,899 出賽行，至 2026-12-16）；賠率 ticks 只由 2026/27 賽季起（歷史季 odds_ticks 為 0）。全檔案 US$99。URL：https://sportsdatavault.com/en/data/
- **Horse Race Database (HRDB)**：聲稱 1979 年起 30,112 場／365,326 出賽行，含逐匹分段（2008 年起）、2000 年起派彩約 300,000 行；付費檔案／API。URL：https://horseracedatabase.com/hong-kong-horse-racing-datasets/

以上供應商聲稱均未經本調查獨立核實，採購前須取樣本驗證覆蓋、欄位定義與授權範圍（尤其再分發與商業用途）。

## 對第一版資料庫的建議

1. **主底庫**：自行由 HKJC 官方賽果頁建立 2016–2025 賽果／派彩／分段時間（官方為最權威來源，欄位可對齊 A 的七大類需求）；擷取須遵守官方條款與合理速率，保留原始檔與擷取日期。
2. **交叉核對**：以 CC BY-SA 的 Jeffrey Muller（2013–2020）與 Apache 2.0 的 Bogdan Doicin（2017–2020）核對場次完整性、名次與最終賠率；兩者授權清晰，但欄位／定義須先驗證。
3. **欄位藍本**：參考 tianxi-racing 的 25 欄賽果 schema 與五類 artefact 分工、iMa 的 point-in-time 分離原則；兩者數據在授權未明前不批量下載，如需使用先聯絡作者。
4. **賠率**：歷史期先用最終賠率／官方派彩，並在所有回測中標明「決策時點不可得、僅作市場基準與結算」；T-60／T-30／T-10 快照由即日起前瞻記錄（現行空間已有開跑前 5 分鐘凍結機制可延伸），或評估付費供應商 2021 年後的變動序列。
5. **ID 策略**：以官方 horseid（HK_YYYY_XXXX）為馬匹主鍵、官方騎師／練馬師 code 為主鍵；開源集的匿名／自編 ID 只作對照，不作主鍵。

## 未核實事項清單

- tianxi-racing 與 iMa 的數據授權條款（未見明確授權檔）。
- tianxi-racing 賽果「賠率」欄的確切定義（最終賠率抑或派彩換算）與歷史 backfill 完整性。
- iMa 歷史時間戳賠率的實際覆蓋年份與密度；其第三方 archive 來源。
- Jeffrey Muller 數據集的全部欄位定義、行數、賠率／派彩／分段是否存在。
- Bogdan Doicin 數據集的行數、ID 是否官方 ID、FG rating 定義。
- Lantana Camara 數據集的真實覆蓋與行數口徑。
- HorseBaby 數據集的年份覆蓋與欄位。
- socialsmoker223/hkjc-scraper 與 j-csc 工具的授權與維護狀態。
- 各付費供應商的聲稱覆蓋與欄位定義（未取樣本核實）。
