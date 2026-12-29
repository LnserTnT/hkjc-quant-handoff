# HKJC 官方香港賽馬歷史資料可取得性調查（2016–2025，沙田／跑馬地）

- 調查日期：2026-12-21（香港時間）
- 範圍：只查 HKJC 官方網站 `racing.hkjc.com` 及官方子站（`www.hkjc.com` 等）的公開頁面。
- 方法：搜尋官方頁面 + 抽查開啟少量舊日期頁面核實欄位。**沒有批量抓取、沒有繞過登入、沒有下載數據集。**
- 證據標示：下文分「實測開啟」（調查當日直接開啟頁面核實）與「搜尋結果顯示」（搜尋索引有該頁，未逐一開啟）。凡未核實者一律寫「未核實」，不推測。

## 結論先行

| 資料類別 | 官方可取得性 | 一句講晒 |
|---|---|---|
| 賽果／派彩（逐場） | ✅ 有存檔 | HTML 逐場頁，抽查到 2016、2019、2023、2025 年頁面，甚至早於 2016；但未證明 2016–2025 每個賽日完整無缺 |
| 分段時間 | ✅ 有存檔 | HTML 全日／逐場頁，抽查到 2016、2017 年頁面；分段米數定義未在抽查頁明示 |
| 馬匹往績／檔案 | ⚠️ 部分 | 現役馬只顯示近三季往績；退役馬頁存在但完整性未逐一核實 |
| 排位（Declared Starters） | ⚠️ 現時有、歷史未核實 | 現時賽事有 HTML 及 XML zip；2016–2025 歷史排位存檔未找到證據 |
| 騎師／練馬師檔案 | ⚠️ 部分 | 只見現季／上季統計證據；歷史逐季檔案未核實，建議由賽果逐場重建 |
| 場地狀況（Going） | ✅ 隨賽果頁 | 賽果頁及分段頁均有 Going 與賽道配置；獨立天氣／降雨存檔未找到 |
| 最終派彩 | ✅ 有 | 賽果頁派彩表列各彩池勝出組合及每注派彩（HK$） |
| 「Win Odds」欄 | ⚠️ 疑似最終獨贏賠率 | 與獨贏派彩大致對應，但官方定義未核實，不可當開跑前快照 |
| 歷史賠率快照（T-60／T-30／T-10） | ❌ 官方未找到 | 未找到官方存檔頁或下載；只能由即時系統前瞻記錄，或另覓授權第三方 |
| 歷史彩池投注額／各馬投注額 | ❌ 官方未找到 | 未找到官方歷史存檔 |
| 官方批量下載（CSV／Excel／API） | ❌ 未見 | 主要格式 HTML；另有 PDF 賽程表、現時排位 XML zip。未見歷史數據字典或保存期限承諾 |

**最重要限制**：官方公開可讀 ≠ 獲授權批量抓取或再分發。HKJC 版權頁明言未獲事先書面許可，禁止轉載、發放或擅用網站內容（見下「條款」一節）。批量建庫前應先取得書面許可或法律意見；`racing.hkjc.com/robots.txt` 實際內容本輪**未核實**，自動化收集前必須先查。

---

## 1. 賽果／派彩存檔

- **URL 模式**：`https://racing.hkjc.com/{語言}/local/information/archive/localresults?racedate=YYYY/MM/DD&racecourse=ST|HV&RaceNo=N`
  - 全日版：`.../archive/resultsall?racedate=YYYY/MM/DD`（可加 `&Racecourse=ST`）
- **實測開啟（2026-12-21）**：
  - https://racing.hkjc.com/zh-hk/local/information/archive/localresults?racedate=2016/10/08&racecourse=ST&RaceNo=1 （2016-10-08 沙田 R1）
  - https://racing.hkjc.com/en-us/local/information/archive/localresults?racedate=2019/06/02&racecourse=ST&RaceNo=11 （2019-06-02 沙田 R11）
- **搜尋結果顯示**：2016 年多個沙田日期、2016-01-06 及 2016-03-09 跑馬地、2023-11-05、2024-05-19、2024-11-03、2025-06-25 跑馬地、2025-10-08 跑馬地、2025-12-17 跑馬地等頁面；全日版例子 https://racing.hkjc.com/en-us/local/information/archive/resultsall?racedate=2023/11/05 。亦見早於 2016 的頁面，例如 https://racing.hkjc.com/en-us/local/information/archive/localresults?racedate=2007/09/19&racecourse=HV&RaceNo=3 及 2004、2005、2006、2008 年頁面，顯示存檔起點早於 2016。
- **覆蓋結論**：2016–2025 期間多個年份、沙田及跑馬地均有頁面存在；但**未逐日核實，未證明每個賽日完整無缺**，亦未核實取消／延期賽日的呈現方式。
- **欄位（實測）**：賽事日期、馬場、場次及括號內編號（Race Index，例如 2016-10-08 R1 為 (84)、2019-06-02 R11 為 (713)）、班次、路程、評分範圍、場地狀況（Going）、賽事名稱、跑道類型及欄位賽道（例如 Turf - "B+2" Course、ALL WEATHER TRACK）、獎金、累計時間及分段時間；逐匹：名次、馬號、馬名連品牌編號（例如 T153、B285）、騎師、練馬師、實際負磅、排位體重（Declar. Horse Wt.）、檔位、落後頭馬距離（LBW）、沿途走位、完成時間、獨贏賠率（Win Odds）；派彩表：彩池、勝出組合、派彩（HK$）；競賽事件報告；勝出馬匹血統。退出馬匹在報告或名次欄以 WV 等標示（有實例）。
- **賽果頁缺欄**：未見開賽時間、天氣、評分（Rtg）、配備（Gear）、馬齡。評分／配備要靠馬匹往績頁補（見第 3 節，有近三季限制）；開賽時間靠排位頁（歷史存檔未核實，見第 4 節）。
- **格式／下載**：HTML 網頁，未見官方 CSV／Excel 批量下載。
- **更新／保存期限**：未見官方承諾或說明；存檔可查到早於 2016 的例子，但不保證永久保存。

## 2. 分段時間存檔

- **URL 模式**：`https://racing.hkjc.com/en-us/local/information/archive/displaysectionaltime?racedate=DD/MM/YYYY&All=True`（全日）或 `&RaceNo=N`（逐場）。注意日期格式與賽果頁不同（DD/MM/YYYY）。
- **實測開啟（2026-12-21）**：https://racing.hkjc.com/en-us/local/information/archive/displaysectionaltime?racedate=27/12/2017&All=True （2017-12-27 跑馬地全日）
- **搜尋結果顯示**：2016-01-09、2016-03-28、2016-06-19、2016-10-08、2016-11-02 沙田，2016-03-23 跑馬地等頁面；亦有 2009–2012 年頁面。未證明全期完整。
- **欄位（實測）**：Meeting Date、馬場、Race No、班次、路程、評分範圍、草地／全天候、賽道、Going、賽事名稱、Race Time（累計分段）、Sectional Time；逐匹：名次、馬號、馬名連品牌編號、每段沿途位置及落後領放馬距離、每段分段時間、完成時間。
- **注意**：分段數目隨路程而變；抽查頁**未明示每段米數定義**。最後 400 米／200 米時間須先核實官方分段定義，不可自行假設各路程分段一致。
- **格式／下載**：HTML，未見批量下載。

## 3. 馬匹往績／檔案

- **URL 模式**：
  - 現役馬：`https://racing.hkjc.com/en-us/local/information/horse?HorseId=HK_YYYY_XXXX`
  - 退役／其他馬：`.../otherhorse?horseid=HK_YYYY_XXXX`（搜尋結果顯示，例如 HK_2024_K095、HK_2023_J089、HK_2012_P267、HK_1996_P177）
  - 晨操記錄：`.../trackworkresult?horseid=HK_YYYY_XXXX`（搜尋結果顯示，例如 https://racing.hkjc.com/en-us/local/information/trackworkresult?horseid=HK_2025_L129 ，含日期、類型、馬場／跑道、操練內容、配備）
- **實測開啟（2026-12-21）**：https://racing.hkjc.com/en-us/local/information/horse?HorseId=HK_2024_K542 （LUCRATIVE EIGHT，品牌編號 K542）
- **穩定 ID**：形式為 `HK_年份_品牌編號`；品牌編號如 K542、T153、B285。年份部分的含意（進口／登記年份等）**未核實**，不可自行解釋。品牌編號在賽果頁、分段頁、往績頁一致出現，可作跨表連接鍵；但舊年代品牌編號格式不同（例如 CH242、CE143、CC104，見 2003–2007 年賽果頁搜尋結果），跨年代連接須處理格式變化。
- **覆蓋限制（重要）**：現役馬頁標示「Horse Form Records (Recent 3 seasons)」，即只顯示近三季往績——**不能靠現役馬頁重建 2016–2025 全期往績**。退役馬頁有完整往績的例子，但覆蓋範圍未逐一核實。部分馬頁註明「All horse information is calculated since 1979-80 racing season」（搜尋結果顯示）。
- **欄位（實測）**：馬名、品牌編號、原產地／年齡、毛色／性別、進口類型、季內及總獎金、1-2-3-Starts、近 10 賽日出賽數、現時位置及抵達日期、進口日期、練馬師、馬主、現時評分、季初評分、父系／母系；往績表逐場：Race Index、名次、日期、馬場／跑道／賽道、路程、場地狀況代碼（G）、班次、檔位、評分（Rtg）、練馬師、騎師、LBW、Win Odds、實際負磅、沿途走位、完成時間、排位體重、配備（Gear）、重溫連結。配備代碼表在頁面列出，含首次／更換／除下符號。
- **注意**：頁面上的現時年齡／現時評分是查詢當刻值，不可倒推為歷史賽前值；往績表內的逐場評分／配備才是該場紀錄。海外往績的 Win Odds 為海外參考賠率、沿途走位標準各國不同（頁面免責聲明，搜尋結果顯示）。
- 官方 PDF formsheet 搜尋見 `https://racing.hkjc.com/racing/content/english/pp_formsheet/fse_H451.pdf` 一類檔案，主要係海外往績／新馬資料；是否涵蓋 2016–2025 本地逐場**未核實**。
- **格式／下載**：HTML（另有個別 PDF），未見批量下載。

## 4. 排位（Declared Starters／Race Card）

- **現時賽事**：官方有 Declared Starters 頁及 MCS XML zip。搜尋結果顯示（2026-12-21，索引約 1 日前）：
  - http://racing.hkjc.com/Racing/Info/MCS/English/racing/prerace/dstr/20261213_ST0000_S_DSTR.xml.zip （2026-12-13 沙田）
  - http://racing.hkjc.com/Racing/Info/MCS/English/racing/prerace/dstr/20261202_HV0000_S_DSTR.xml.zip （2026-12-02 跑馬地）
- **欄位（搜尋結果顯示）**：賽日、馬場、賽道配置、場次、開跑時間、評分範圍、路程、賽事名稱、班次、獎金；逐匹：馬號、馬名、品牌編號、檔位、配備、騎師（含見習減磅）、負磅、評分、馬匹體重、上次勝出體重及日期、練馬師；後備馬（Standby Declared Starters）；出賽馬匹數目。
- **歷史覆蓋**：以上證據只屬現時／近期賽事。**2016–2025 歷史排位存檔、保存期限、XML 是否保留舊賽日，全部未核實**；搜尋只見 2001–2004 年個別大賽 race card 專題頁，不證明一般賽事歷史排位存在。
- **含意**：歷史賽前評分／配備／開賽時間若排位存檔不存在，只能靠馬匹往績頁逐場補（評分、配備）及賽程表（開跑時間或需其他來源），且受近三季限制。相反，XML zip 適合**前瞻記錄**未來賽事排位（仍須先確認條款許可）。
- **格式／下載**：HTML + XML zip（現時賽事）。

## 5. 騎師／練馬師檔案

- **URL 模式（搜尋結果顯示）**：
  - 騎師：`.../jockeyprofile?jockeyid=XXX`（例子 FEL、PMF、CCY、HEL、BHW、MHT、RRG）
  - 練馬師：`.../trainerprofile?trainerid=XXX` 或 `TrainerId=XXX`（例子 LFC、SWY、NPC、EDJ、MKL、YCH、CCW）
  - 練馬師逐場記錄：`.../trainerpastrec?trainerid=XXX&season=Current|Previous`
- **欄位（搜尋結果顯示）**：年齡、背景、成就、香港生涯勝場、現季截至某賽日統計、國籍／獎金、勝場、總騎乘／出賽、亞季軍、勝率、近 10 賽日勝場；練馬師逐場記錄含 Race Index、馬匹、名次、跑道／賽道、路程、Going、檔位、評分、Win Odds、騎師、配備、體重、實際負磅、頭三名馬匹。
- **覆蓋限制**：本輪只見 Current／Previous Season 證據；**官方可否查 2016–2025 每季騎練檔案，未核實**。騎師 pastrec 模式未實測。
- **穩定 ID**：短代碼（XXX）；是否終身穩定、重名／改碼規則**未核實**。賽果頁只顯示騎練姓名（縮寫形式），跨年代對照須建姓名↔代碼對照表並處理同名。
- **建議**：歷史騎練逐場表現由賽果頁逐場重建，再以官方代碼對照；不要用現季勝率倒推歷史。

## 6. 賽程、場地狀況、天氣

- **賽程存檔（搜尋結果顯示）**：https://racing.hkjc.com/en-us/local/information/fixture?CalYear=2016&CalMonth=01 顯示 2016 年 1 月月曆及沙田／跑馬地、日／夜、草地／混合標示；未實測逐年完整性。
- **賽程表 PDF（搜尋結果顯示）**：例如 https://racing.hkjc.com/image/201511/201516_Program-Jan-e.pdf ，含賽日、馬場、Course Selection（B+2、A、C 等）、每場路程／班次總數。屬賽前計劃、可能更改，不可代替賽果頁的實際 Going。
- **場地狀況**：賽果頁及分段頁均有實際 Going 與賽道欄位配置（實測，見第 1、2 節），是官方歷史場地狀況的主要來源。
- **天氣／降雨／欄位位置獨立存檔**：本輪未找到，列**未核實**。如需天氣歷史，香港天文台屬非 HKJC 來源，須另行調查。

## 7. 賠率與派彩：三者必須分清

### 7.1 最終派彩（Dividend）✅

賽果頁派彩表列各彩池勝出組合及派彩（HK$）。實測例子：2016-10-08 沙田 R1 獨贏派彩 HK$63.00；2019-06-02 沙田 R11 獨贏派彩 HK$51.00。派彩單位（每 $10 注）頁面未逐項標示，建庫時須按官方投注規則核實，不可假設。

### 7.2 賽果頁「Win Odds」欄 ⚠️ 疑似最終獨贏賠率，官方定義未核實

- 實測對照：2016-10-08 R1 冠軍 Win Odds 6.3、獨贏派彩 HK$63.00；2019-06-02 R11 冠軍 Win Odds 5.1、獨贏派彩 HK$51.00。搜尋結果另有 2025-06-25 跑馬地 R3 冠軍 Win Odds 31、獨贏派彩 HK$313.00，顯示兩者大致對應但可有四捨五入差異。
- 抽查頁文字**未明確標示** Win Odds 為「最終賠率／closing odds」，其計算時點與四捨五入規則**未核實**。
- 結論：Win Odds 只可標記為「疑似最終獨贏賠率（官方定義未核實）」，**不可當作開跑前 60／30／10 分鐘賠率快照**，亦不可與派彩混為一談（派彩是實際每注派彩金額，Win Odds 是賠率顯示值）。

### 7.3 歷史賠率快照（T-60／T-30／T-10）與彩池投注額 ❌ 官方未找到

- 本輪官方搜尋未找到歷史賠率快照存檔頁、下載或歷史彩池投注額／各馬投注額存檔。
- 官方即時賠率屬投注網站／App 即時服務（例如 https://m.hkjc.com/en/betting-apps-and-website.html 搜尋結果稱有 real-time odds、results and dividends），不構成歷史存檔證據。
- 搜尋曾出現第三方付費數據商聲稱提供 odds movements、closing odds、pool investments；屬非官方來源，本報告不採納為官方證據，其授權與品質須另行調查。
- **含意**：若模型需要臨場賠率快照，官方歷史路徑目前不通；可行方向只有（a）由現在起前瞻記錄即時賠率（須先確認條款許可）、（b）取得授權第三方歷史賠率、或（c）只用 Win Odds／派彩作最終市場基準並明示限制。

## 8. 格式、下載、更新與保存期限（總覽）

- 主要格式：HTML 逐頁（賽果、分段、往績、騎練、賽程）。
- 可下載檔案證據：現時排位 MCS XML zip、賽程表 PDF、個別 formsheet PDF。**未見**歷史 CSV／Excel／API 批量下載、數據字典、更新頻率說明或保存期限承諾。
- 存檔深度：賽果及分段頁均見早於 2016 的例子（賽果見 2003–2008 年、分段見 2009–2012 年，搜尋結果顯示），但深度不等于完整性保證。

## 9. 穩定 ID 總覽

| 實體 | 官方 ID 形式 | 穩定性 |
|---|---|---|
| 賽事 | 日期 + 馬場（ST／HV）+ 場次；頁面另有括號 Race Index（如 (84)、(713)） | Race Index 跨季是否唯一**未核實**；建議用複合鍵「日期+馬場+場次」並保留 Race Index 作對照 |
| 馬匹 | 品牌編號（如 K542）及完整 HorseId `HK_YYYY_XXXX` | 品牌編號跨頁一致；舊年代格式不同（CH242 等）；年份含意未核實 |
| 騎師／練馬師 | 短代碼（如 FEL、LFC） | 終身穩定性、改碼規則未核實；賽果頁只有姓名縮寫 |

## 10. 使用條款／robots

- **版權頁**：https://www.hkjc.com/english/corporate/corp_copyright.asp （中文版 https://www.hkjc.com/chinese/corporate/corp_copyright.asp ）。搜尋結果顯示其內容要旨：網站全部內容及資料屬香港賽馬會所有並受版權保護；未獲馬會事先書面許可，禁止轉載、發放或擅用網站任何內容或資料。
- **免責聲明**：https://www.hkjc.com/en-us/disclaimer 。搜尋結果顯示要旨：馬會不就資訊的準確性、及時性或完整性作任何明示或默示保證；使用資訊的風險由使用者承擔。
- 馬匹頁另有免責聲明：內容只供參考、不應視為投注建議（搜尋結果顯示）。
- **robots**：`racing.hkjc.com/robots.txt` 實際內容本輪**未核實**；第三方網站對 `hkjc.com`／`speedbet.hkjc.com` robots 的描述不能代替 racing 子站規則。自動化收集前必須直接查閱並遵守。
- 會員平台條款、投注網站 disclaimer 與 racing 資訊頁條款的適用範圍是否一致，**未核實**，不可混用。
- **實務結論**：公開可讀不等於獲授權批量抓取、建庫或再分發。批量收集前應先取得 HKJC 書面許可或法律意見，並遵守 robots 與合理請求頻率；本調查本身只做少量抽查開啟。

## 11. 對第一階段建庫的建議（只就官方來源）

1. **可即時做 20–50 場樣本**：以賽果頁（逐場）+ 分段頁（全日）為骨幹，欄位已足夠建 `races`／`runners`／`dividends`／`sectional_times` 初版；馬匹往績頁補評分／配備，但須記錄每匹馬往績的覆蓋季數，缺失如實標示。
2. **先核實三件事再擴大**：（a）2016–2025 賽日清單完整性（用 fixture 存檔逐月對照賽果頁存在性，抽查而非批量）；（b）Win Odds 官方定義與派彩單位；（c）分段時間每段米數定義。
3. **歷史排位與騎練逐季檔案**：官方證據不足，樣本階段先標缺失；騎練表現由賽果重建。
4. **賠率快照**：官方歷史路徑未找到，須由 A／用戶決定前瞻記錄或授權第三方；在決定前，模型只能用疑似最終 Win Odds 作市場基準並明示限制。
5. **授權先行**：批量抓取或再分發前，先處理版權許可與 robots 核實；未獲許可前只做少量人工抽查樣本。

## 證據 URL 清單（抽查日期 2026-12-21）

實測開啟：

- https://racing.hkjc.com/zh-hk/local/information/archive/localresults?racedate=2016/10/08&racecourse=ST&RaceNo=1
- https://racing.hkjc.com/en-us/local/information/archive/localresults?racedate=2019/06/02&racecourse=ST&RaceNo=11
- https://racing.hkjc.com/en-us/local/information/archive/displaysectionaltime?racedate=27/12/2017&All=True
- https://racing.hkjc.com/en-us/local/information/horse?HorseId=HK_2024_K542

搜尋結果顯示（未逐一開啟）：

- https://racing.hkjc.com/en-us/local/information/archive/resultsall?racedate=2023/11/05
- https://racing.hkjc.com/en-us/local/information/archive/localresults?racedate=2007/09/19&racecourse=HV&RaceNo=3
- https://racing.hkjc.com/en-us/local/information/trackworkresult?horseid=HK_2025_L129
- http://racing.hkjc.com/Racing/Info/MCS/English/racing/prerace/dstr/20261213_ST0000_S_DSTR.xml.zip
- http://racing.hkjc.com/Racing/Info/MCS/English/racing/prerace/dstr/20261202_HV0000_S_DSTR.xml.zip
- https://racing.hkjc.com/en-us/local/information/fixture?CalYear=2016&CalMonth=01
- https://racing.hkjc.com/image/201511/201516_Program-Jan-e.pdf
- https://racing.hkjc.com/racing/content/english/pp_formsheet/fse_H451.pdf
- https://m.hkjc.com/en/betting-apps-and-website.html
- https://www.hkjc.com/english/corporate/corp_copyright.asp
- https://www.hkjc.com/chinese/corporate/corp_copyright.asp
- https://www.hkjc.com/en-us/disclaimer
