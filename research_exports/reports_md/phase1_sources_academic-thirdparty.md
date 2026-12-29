# 學術／大學／第三方香港賽馬歷史數據集調查（目標 2016–2025）

調查日期：2026-12-21（香港時間）
範圍：學術論文數據是否公開、大學倉庫、Kaggle／學術倉庫、可信第三方（包括商業）數據集、香港賽馬分段時間／速度指數來源。
原則：只記錄有 URL 證據嘅事實；供應商自述未經我哋下載核實嘅，一律標「供應商聲稱／未核實」；搵唔到就寫搵唔到，唔推測。

## 結論先行

1. **冇搵到任何公開嘅學術／大學數據集覆蓋 2016–2025 香港賽馬逐場資料。** 經典論文（Benter、Sung & Johnson、Lessmann 等）嘅數據全部係舊年代（1986–2008 為主），而且**冇公開釋出**——論文只公布方法、變量定義同匯總結果，原始逐場數據要向作者／專業投注團隊索取，實際上攞唔到。
2. **Kaggle 有幾個免費香港賽馬數據集**，但覆蓋零碎（1997–2005、2013–2020、2017–2020、2014–17 賽季、2024 樣本），欄位字典唔完整，來源同授權鏈唔清晰，只適合作交叉核對同原型開發，唔適合作正式研究主數據。
3. **真正覆蓋 2016–2025 完整逐場資料嘅，只有商業第三方**：HRDB（HorseRaceDatabase）同 Renavon／HKJC Guru 兩家聲稱有 1970 年代至今賽果、2008 年起逐匹分段時間、派彩同最終賠率；Horsorion 聲稱有 40+ 年歷史連時間序列賠率但要 NDA。全部要付費，購買前必須索取樣本逐欄核對。
4. **歷史賠率快照（T-60／T-30／T-10）係最稀缺嘅一環**：公開免費來源完全冇；商業來源入面只有 Renavon 聲稱有獨贏／位置賠率變動歷史，但只去到 **2021 年 12 月**，2016–2021 年 11 月嘅臨場賠率快照，今次調查**冇搵到任何來源**。其餘來源只有最終賠率（closing odds）或官方派彩，兩者唔可以當快照用。
5. **分段時間**：HKJC 官方有公布（SpeedPOWER 說明三段定義），第三方（HRDB、Renavon）聲稱 2008 年起逐匹分段；但各家分段定義唔同（官方三段 vs 每 400 米 checkpoint vs 最多六段），唔可以混用，必須保存原始定義。
6. **速度指數**：冇公開、定義透明嘅香港速度指數歷史數據庫。HKJC SpeedPOWER 速度指數、香港速度報告（HKSR）、GLD、Mark Read 全部係專有計算，方法唔完全公開；要用速度指數，最好自己用官方完成時間＋分段時間按公開方法自建，唔好買黑箱指數再同其他指數混埋。

---

## 一、學術論文數據：是否公開

### 1.1 Benter (1994)《Computer Based Horse Race Handicapping and Wagering Systems: A Report》

- URL（論文全文鏡像）：https://gwern.net/doc/statistics/decision/1994-benter.pdf
- 數據：1986 年 9 月至 1993 年 6 月皇家香港賽馬會全部賽事，3,198 場（論文自述）。
- 是否公開：**否**。論文只公布模型結構、校準表同匯總統計，冇釋出逐場數據，亦冇數據倉庫連結。後人複製研究（例如 Acta Machina 註解版 https://actamachina.com/posts/annotated-benter-paper ）要用自己另外收集嘅 HKJC 歷史獨贏賠率（1979–2023，337,003 行）重做，證明原數據攞唔到。
- 賠率：論文用市場（公眾）估計，即最終賠率推算，唔係時間快照。
- 可靠程度：方法學權威；數據本身不可取得，對 2016–2025 樣本無直接用途，只作方法參考。

### 1.2 Sung & Johnson 系列

- Sung & Johnson (2005)：英國平地賽 1996–1999 年 16,836 場訓練、2000 年 1,929 場測試，70 變量多項 logit。**係英國數據，唔係香港**。證據：https://www.sciencedirect.com/topics/engineering/positive-expectation
- Sung & Johnson (2007)《Comparing the effectiveness of one- and two-step conditional logit models》：英國馬場數據。全文：https://www.ubplj.org/index.php/jpm/article/download/419/450/1317
- Sung & Johnson (2010) 等綜述香港研究，但香港逐場數據冇公開釋出。
- 結論：**Sung & Johnson 冇公開香港數據集**；我哋現行主力模型用嘅 0.14／0.78 係文獻係數，唔係由公開數據複製得出。

### 1.3 Lessmann、Sung、Johnson 等（香港 4,276 場）

- 數據：1998 年 9 月 6 日至 2008 年 7 月 8 日香港 4,276 場、55,690 匹出賽馬，41 個自變量。關鍵句：「supplied by a professional betting team who use them to inform their betting decisions」——即變量由**專業投注團隊提供**，屬專有數據。
- 證據：https://www.researchgate.net/publication/303522905_Bridging_the_Divide_in_Financial_Market_Forecasting_Machine_Learners_vs_Financial_Economists ；會議版（UNLV 大學倉庫）：https://oasis.library.unlv.edu/gaming_institute/2013/may29/22/
- 是否公開：**否**。大學倉庫只有會議論文／投影片，冇數據檔。Lessmann et al. (2010) 隨機森林研究用 1,000 場香港賽事，同樣冇釋出數據。
- 賠率：市場賠率作支配預測變量（最終賠率口徑），冇時間快照證據。

### 1.4 其他學術研究（數據均未公開釋出）

| 研究 | 數據 | 是否公開 | 證據 URL |
|---|---|---|---|
| Silverman & Suchard，Journal of Prediction Markets | 香港 3,681 場、186 個往績協變量，由 HKJC 官方賽事紀錄收集 | 否，只公布方法同結果 | http://scribd.com/document/499600588/SILVERMAN （鏡像，可靠度中） |
| Hierarchical Bayesian 分析（JPM 2012） | 2005 年 9 月至 2009 年 12 月由 HKJC 官網下載，2,973 場、36,006 個觀察 | 否 | https://www.ubplj.org/index.php/jpm/article/download/590/628/1832 |
| Bacon-Shone & Woods《Modeling Money Bet on Horse Races in Hong Kong》（Handbook of Sports and Lottery Markets, 2008） | 香港投注金額模型，31 個自變量附錄 | 否，只公布變量定義 | https://bettingbooks.org/books/Handbook-of-Sports-and-Lottery-Markets.pdf |
| 中大（CUHK）畢業專題《Betting Odds Calculation with Machine Learning》(2022) | 自行由 HKJC 收集 2008 年 6 月 6 日至 2021 年 10 月 17 日 9,191 場 | 報告公開，**數據檔未見公開下載**（未核實有冇附 repo） | https://cuhkqa.mirrorweb.com/qa/20260127001515mp_/https://www.cse.cuhk.edu.hk/lyu/_media/thesis/report-2102-2.pdf?id=students%3Afyp&cache=cache |

**學術部分總結**：所有經典研究都係「自己由 HKJC 收集數據 + 只公布方法」，冇一個將逐場數據放入公開倉庫。呢個係我哋要預期嘅常態：2016–2025 數據要靠官方來源自建，或向商業第三方購買，唔會有學術免費午餐。

---

## 二、Kaggle／公開倉庫數據集

注意：Kaggle 頁面標示嘅授權係上載者聲稱嘅授權，**唔代表上載者擁有 HKJC 原始數據嘅再分發權**；正式研究使用前要自行評估授權鏈風險。以下覆蓋同欄位均為頁面自述，未下載核實。

### 2.1 Horse Racing in HK（gdaley）

- URL：https://www.kaggle.com/datasets/gdaley/hkracing
- 覆蓋：1997–2005，約 6,348 場、4,405 匹馬（第三方文章轉述，頁面本身未明言年份——未核實）。
- 檔案：`races.csv`（race_id、日期、場地 ST/HV、路程、班次、獎金、名次組合等）、`runs.csv`（馬匹、檔位、評分、win_odds、place_odds、won、place 等）。
- 重要限制：**日期被刻意遮蔽**（唔係真實日期，只保留間隔）；馬匹／騎師姓名被移除。win_odds／place_odds 係開賽時賠率（最終賠率口徑），冇時間快照。
- 授權：頁面未見明確授權標示（未核實）。
- 可靠程度：中——被大量後續研究引用作 Benter 複製基準，但年份太舊、日期遮蔽，對 2016–2025 無直接用途。

### 2.2 Horse Racing Dataset for Experts (Hong Kong)（HorseBaby）

- URL：https://www.kaggle.com/datasets/hrosebaby/horse-racing-dataset-for-experts-hong-kong
- 覆蓋：頁面未明言起訖年份；2018 年 6 月更新，聲稱 2018–19 賽季起喺 HorseBaby 網站提供線上服務。實際覆蓋年份**未核實**，估計主要係 2018 年之前。
- 內容：歷史賽果、評語（comments）、試閘（barrier trials）、晨操（track work）、馬匹資料；由 HKJC 同其他公開網站收集。
- 授權：CC BY-NC-SA 4.0（非商業）。
- 賠率：頁面未明言有冇賠率欄位、係最終賠率定派彩——**未核實**。
- 可靠程度：中低——欄位字典唔完整，要下載先知實際內容；HorseBaby 網站現況未核實。

### 2.3 Hong Kong horse races from 2013 to 2020（Jeffrey Muller）

- URL：https://www.kaggle.com/datasets/jeffreymuller/hong-kong-horse-races-from-2013-to-2020/versions/2
- 覆蓋：2013–2020，沙田＋跑馬地；`races.csv` + `performances.csv`（7.58 MB），共 28 欄。
- 欄位字典：**缺失**——頁面寫「Features will be described soon」，至今未補。
- 授權：CC BY-SA 4.0。
- 賠率：未明言——**未核實**（要下載檢查有冇賠率欄、係咩口徑）。
- 可靠程度：中低——年份同目標部分重疊（2016–2020），可作交叉核對，但冇字典、冇來源說明，唔可作主數據。

### 2.4 Horse Racing Results 2017–2020（Bogdan Doicin）

- URL：https://www.kaggle.com/datasets/bogdandoicin/horse-racing-results-2017-2020/code
- 覆蓋：2017–2020，由 HKJC 網站取得。
- 欄位（頁面有字典）：日期、馬場、場次、路程、跑道面、獎金、檔位、騎師、負磅、出生地、馬齡、練馬師、完成時間、沿途走位（Path）、名次、FGrating（作者自創嘅時間標準化指標，定義只係一句話）、Odds（「went off at」即最終賠率）、賽事類型、HorseId、JockeyId、TrainerID。
- 授權：Apache 2.0（上載者聲稱）。
- 賠率：只有最終賠率，冇快照，冇派彩欄（未核實）。
- 可靠程度：中——有字典、有 ID，但 FGrating 係未驗證嘅自創指標，唔好直接用；年份只覆蓋目標一半。

### 2.5 Hong Kong Horse Racing Results 2014–17 Seasons

- 經 Kaggle notebook 引用得知存在（`race-result-horse.csv`、`race-result-race.csv`）：https://www.kaggle.com/code/guowindy/hong-kong-horse-racing-explained-with-data/input
- 覆蓋：2014–17 賽季，含馬名、馬匹編號（如 K019）、騎師、練馬師、負磅、評分等。
- 授權／賠率欄位：**未核實**（未直接打開數據集頁）。
- 可靠程度：未核實。

### 2.6 Hong Kong Horse Racing ML Dataset (2024 Sample)（DatasetLabs）

- URL：https://www.kaggle.com/datasets/datasetlabs/hong-kong-horse-racing-ml-dataset-2024-sample
- 覆蓋：免費樣本約 1,000 行 2024 年賽果＋試閘＋幾個月排位表；完整版 2023–2026 賣 US$99（Gumroad）。
- 內容聲稱：point-in-time 賽前排位、官方評分、賽果含派彩賠率（payout odds）、落敗馬位（LBW）、horse_id／race_id 可 join。
- 賠率：聲稱係 payout odds（派彩口徑），唔係快照；完整版欄位未核實。
- 可靠程度：低至中——商業引流樣本，來源同授權唔透明，購買前要索取欄位字典同樣本核對。

**Kaggle 總結**：免費數據只夠拼湊 2013–2020 嘅部分年份，2021–2025 基本空白（除商業樣本），而且每份嘅賠率口徑、ID 系統、欄位定義都唔一致，合併成本高、錯誤風險大。定位應該係「交叉核對同原型」，唔係主數據。

---

## 三、商業第三方數據集（覆蓋 2016–2025 嘅主要候選）

以下全部係供應商自述，**未經我哋下載核實**；價格為調查當日頁面標示，可能變動。

### 3.1 HRDB（HorseRaceDatabase）

- URL：https://horseracedatabase.com/hong-kong-horse-racing-datasets/ ；API：https://horseracedatabase.com/product/hk-api/
- 聲稱覆蓋：賽事 30,112 場（1979 年 9 月 22 日至 2026 年 10 月）、出賽紀錄 365,326 行、馬匹 16,541、騎師 606、練馬師 505。
- 表同欄位（聲稱）：
  - Races：日期、馬場、場次、賽事編號、班次、路程、評分範圍、場地狀況、賽事類型、跑道面、出賽馬數、獎金；最多六段嘅累計時間同分段時間。
  - Records（逐匹）：名次、馬號、負磅、宣佈體重、檔位、落後距離、**win odds、place odds**、每段位置／距離／時間、完成時間、騎師／練馬師 ID。
  - Racecards（賽前已知）：評分及變化、最佳時間、距上次出賽日數、配備、優先次序、馬主、父系母系、進口類別、近期往績。
  - 派彩：約 300,000 行，2000 年 9 月起，彩池、勝出組合、派彩金額（港元）。
  - 獸醫紀錄：53,966 條，2016 年 9 月起（多數 2019 年後）。
  - 逐匹分段時間：2008 年起，2009 年後覆蓋約 97–98% 出賽馬。
- 格式／取得：CSV、SQL、JSON、MySQL／PostgreSQL dump；歷史包一次性購買或每日更新服務；API 按計劃限歷史窗口（Premium 由 2016 年起）同每月呼叫量。
- 賠率口徑：win／place odds 估計係最終賠率（頁面未明言，**未核實**）；**冇聲稱有賠率時間快照**。派彩另表提供，兩者分開，符合我哋要求。
- 可靠程度：中高（供應商）——欄位同起始年份講得具體、肯講例外（分段／獸醫／派彩各自起始年），係好跡象；但未下載樣本核對前唔可作準。購買前必須：索取 2016、2020、2025 各一個賽日樣本，核對 ID 穩定性、賠率口徑、分段定義、派彩單位。

### 3.2 Renavon／HKJC Guru

- URL：https://hkjc.guru/data ；https://hkjc.guru/pricing ；分段：https://renavon.com/data/hkjc/hkjc_sectional_times ；賠率：https://renavon.com/data/hong-kong-horse-racing-odds ；賠率表：https://renavon.com/data/hkjc/hkjc_odds_combinations ；賽果表：https://renavon.com/data/hkjc/hkjc_race_results
- 聲稱覆蓋：賽果 379,248 行（1977 年 5 月至今）；分段時間 184,456 行（2008 年 4 月至今）；賽事目錄 31,068 場（1977 年起）。
- 分段時間細節（聲稱，重要）：逐匹最後一段時間幾乎全部有、第一段約一半、每段 checkpoint 分段少於 2%——即分段完整度遠低過 HRDB 聲稱嘅 97–98%，兩家定義／完整度講法唔一致，必須用樣本核對邊個啱。
- **賠率歷史（今次調查唯一嘅快照來源）**：獨贏／位置賠率變動由 **2021 年 12 月 8 日**起，其他彩池（連贏、位置Q、二重彩、單T、四連環、孖寶等）由 2024 年 10 月 1 日起；每行一次賠率變動，含 snapshot_timestamp（聲稱係 HKJC 公布時間，UTC）、odds_type、combination、odds_value；輪詢頻率隨年代變化（臨場 30 分鐘內約每 1–5 分鐘）；聲稱有 18 個賽日完全冇賠率（逐一列出日期）；訂閱只包滾動 24 個月，深歷史要一次性買 archive（US$499）。
- 其他表：closing odds（最終賠率，獨贏／位置同樣由 2021 年 12 月起）、彩池投注額（2026 年 1 月起）、騎師／練馬師排名時間序列（2025 年 12 月起）——後兩者對 2016–2025 回測無用。
- 價格（聲稱）：archive 一次性 US$149–499／表；Racing Pass Pro US$149／月或 US$1,490／年；Enterprise（連賠率歷史）US$499／月。
- 授權：組織內商業使用，唔可再分發原始匯出（頁面自述，購買時以條款為準）。
- 可靠程度：中（供應商）——賠率快照嘅覆蓋、缺口、輪詢頻率講得異常詳細，肯列出缺失賽日，係可信跡象；但 12.99 億行賠率表規模驚人，儲存同查詢成本要預算；而且佢自述係 scrape HKJC 來源，授權鏈要喺購買前問清楚。**2016–2021 年 11 月快照仍然冇**。

### 3.3 Horsorion

- URL：https://www.horsorion.com/en/open-data/
- 免費樣本：2025 年 7 月 16 日跑馬地 9 場 CSV，欄位含 Race_Key、Horse_ID、名次、完成時間、檔位、評分、練馬師、騎師、Win_Odds（最終賠率）、負磅、宣佈體重、配備；聲稱研究／教學／新聞／AI 訓練免費使用，要註明來源，唔可轉售作商業即時數據服務。
- 完整版：聲稱 40+ 年歷史、分段時間、**時間序列賠率**、獸醫紀錄，NDA 下交付——覆蓋年份、快照頻率、價格全部**未核實**，要聯絡供應商先知。
- 可靠程度：未核實——樣本可以即刻下載驗證欄位質素，係低成本嘅供應商試金石。

### 3.4 STRIDE 賽研

- URL：https://stridehkracing.com/hkjc-betting-data?lang=en
- 聲稱：歷史賽果連最終獨贏賠率 2023 年 9 月 13 日至 2026 年 7 月 15 日；賽前賠率快照覆蓋 2026 年 9 月至 11 月（未來日期，屬預售／未核實）。
- 對 2016–2025 目標基本無用，記錄在案即可。

### 3.5 其他專有來源（唔適合作研究主數據）

- Mark Read 數據庫：聲稱 25 年亞洲賽馬數據、專有 Weight-Speed Ratings、分段時間，屬投注基金內部系統，冇公開數據產品證據。http://markread.com.au/our-funds/technology.aspx
- GLD Racing 速度指數：聲稱 48,557 個香港出賽紀錄校準跨地區速度指數，方法文章公開但數據唔公開售賣（未核實有冇數據產品）。https://www.gldracing.com/guides/gld-speed-figures-methodology-track-variants-guide
- 香港速度報告 HKSR：速度評分、步速評分、Trendlines，訂閱報告形式，唔係原始數據。https://hongkongspeed.com/insights-hong-kong-racing-glossary

---

## 四、分段時間同速度指數來源專節

### 4.1 分段時間定義（唔同來源唔同，唔可混用）

| 來源 | 定義 | 證據 |
|---|---|---|
| HKJC SpeedPOWER（官方說明） | 三段：起點至 800 米點、800 米至 400 米、400 米至終點；第一段長度隨路程變；未經場地變量調整 | https://www.hkjc.com/english/formguide/formstudy_help.asp |
| HRDB（聲稱） | 最多六段，逐匹每段位置／距離／時間，2008 年起 | https://horseracedatabase.com/hong-kong-horse-racing-datasets/ |
| Renavon（聲稱） | 每 400 米 checkpoint 時間同位置；但完整度低（見 3.2） | https://renavon.com/data/hkjc/hkjc_sectional_times |

要點：官方三段定義同第三方六段／400 米定義唔係同一回事；買任何一家之前，要索取分段欄位字典，確認每段起訖點、係累計定分段時間、缺失點處理。保存原始時間格式同官方定義，唔好自行換算後丟棄原始值。

### 4.2 速度指數

- HKJC SpeedPOWER 速度指數：官方產品，由完成時間經當日場地變量同受阻情況調整；計算細節唔完全公開，歷史指數冇批量下載證據（未核實）。
- 第三方指數（HKSR、GLD、Mark Read）全部專有，定義互不相同，**唔可以將唔同指數放埋同一欄**。
- 建議：速度特徵自己用官方完成時間＋分段時間＋場地狀況，按公開文獻方法（標準時間、場地變量）自建，定義完全掌握喺自己手，先可以跨年份一致同驗證。

---

## 五、賠率數據專節（最重要嘅缺口）

| 賠率類型 | 免費來源 | 商業來源 | 備註 |
|---|---|---|---|
| 最終獨贏／位置賠率（closing） | Kaggle 2017–2020、2013–2020（未核實欄位） | HRDB（1979 年起聲稱）、Renavon（2021 年 12 月起 closing 表；賽果表 odds 欄去到 1977 年聲稱） | 最終賠率同派彩唔同：派彩經抽水同進位，最終賠率係彩池關閉時顯示價 |
| 官方派彩（獨贏／位置／其他池） | Kaggle 2024 樣本聲稱 payout odds（未核實） | HRDB 派彩表（2000 年 9 月起聲稱）、Renavon 派彩表 | 結算回測要用派彩，唔可用最終賠率代替 |
| 賠率時間快照 T-60／T-30／T-10 | **冇** | Renavon（2021 年 12 月 8 日起獨贏／位置，輪詢 1–5 分鐘） | **2016–2021 年 11 月快照：今次調查冇搵到任何來源** |
| 彩池投注額歷史 | 冇 | Renavon（2026 年 1 月起） | 對歷史回測無用；往後要自己即時記錄 |

含義：2016–2025 回測如果要用「臨場賠率」做市場基準或入帳模擬，2016–2021 年只能用最終賠率近似，並必須喺報告明示呢個限制（最終賠率包含最後幾分鐘資金流，用佢模擬 T-30 入帳會高估可得價格資訊）；2021 年 12 月之後先有真快照可用。呢個係研究設計要正面處理嘅結構性缺口，唔係買多一份數據就解決到。

---

## 六、建議（俾 A 決策）

1. **主數據二揀一試樣**：HRDB 同 Renavon 各索取／下載免費樣本（Renavon 有免費樣本、HRDB 聲稱可要求樣本、Horsorion 有免費單日 CSV），用同一賽日（例如 2025 年 7 月 16 日跑馬地）三方對照官方賽果，核對：ID 穩定性、欄位字典、分段定義同完整度、賠率口徑、派彩單位、缺失處理。邊家樣本對唔上官方，邊家出局。
2. **賠率快照**：如果研究設計需要 T-30／T-10 入帳模擬，Renavon archive（2021 年 12 月起）係唯一已知來源；2016–2021 年接受最終賠率近似並明示限制，或將快照回測期縮到 2022 年起、2016–2021 只做模型訓練。
3. **Kaggle 只作交叉核對**：2013–2020 同 2017–2020 兩份可以免費下載，用嚟驗證商業數據嘅賽果／最終賠率欄位，唔好作主數據。
4. **速度指數自建**，唔買黑箱。
5. **授權**：任何商業購買前，書面確認使用範圍（研究、紙上投注、模型訓練）、再分發限制，同埋供應商數據來源嘅合法性陳述；Kaggle 免費數據嘅授權鏈風險要記錄在案。
6. 未核實事項清單：HorseBaby 實際覆蓋年份同賠率欄位；2014–17 Kaggle 數據集授權；HRDB win odds 口徑；Horsorion 完整版覆蓋同價格；CUHK 專題有冇公開數據 repo。呢啲要下載／聯絡先可以核實，唔好估。

---

## 附：主要 URL 清單

學術：
- https://gwern.net/doc/statistics/decision/1994-benter.pdf
- https://actamachina.com/posts/annotated-benter-paper
- https://www.ubplj.org/index.php/jpm/article/download/419/450/1317
- https://www.ubplj.org/index.php/jpm/article/download/590/628/1832
- https://www.researchgate.net/publication/303522905_Bridging_the_Divide_in_Financial_Market_Forecasting_Machine_Learners_vs_Financial_Economists
- https://oasis.library.unlv.edu/gaming_institute/2013/may29/22/
- https://bettingbooks.org/books/Handbook-of-Sports-and-Lottery-Markets.pdf

Kaggle：
- https://www.kaggle.com/datasets/gdaley/hkracing
- https://www.kaggle.com/datasets/hrosebaby/horse-racing-dataset-for-experts-hong-kong
- https://www.kaggle.com/datasets/jeffreymuller/hong-kong-horse-races-from-2013-to-2020/versions/2
- https://www.kaggle.com/datasets/bogdandoicin/horse-racing-results-2017-2020/code
- https://www.kaggle.com/datasets/datasetlabs/hong-kong-horse-racing-ml-dataset-2024-sample

商業第三方：
- https://horseracedatabase.com/hong-kong-horse-racing-datasets/
- https://horseracedatabase.com/product/hk-api/
- https://hkjc.guru/data
- https://hkjc.guru/pricing
- https://renavon.com/data/hkjc/hkjc_sectional_times
- https://renavon.com/data/hong-kong-horse-racing-odds
- https://renavon.com/data/hkjc/hkjc_odds_combinations
- https://www.horsorion.com/en/open-data/
- https://stridehkracing.com/hkjc-betting-data?lang=en

分段／速度：
- https://www.hkjc.com/english/formguide/formstudy_help.asp
- https://hongkongspeed.com/insights-hong-kong-racing-glossary
- https://www.gldracing.com/guides/gld-speed-figures-methodology-track-variants-guide
