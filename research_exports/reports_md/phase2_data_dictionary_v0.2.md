# 數據字典 v0.2 — 香港賽馬歷史數據庫（第二階段）

- 版本：0.2（2026-12-21），回應 A 第一階段審核。
- 基礎：phase1 24場樣本八表；本版**不批准直接訓練**，先升級 point-in-time 語義。
- 時間：所有時間戳 ISO 8601；儲存 UTC（`...Z`），另供 Asia/Hong_Kong（`...+08:00`）。日期欄 `race_date` 為香港日期。
- 三個時間概念分開：理論可知（known_at）、來源公布（source_published_at/available_at）、我方取得（captured_at_utc）。歷史回填嘅 captured_at 係 2026 年擷取時間，**唔代表當年決策時已取得**；可用性判斷只睇 available_at ≤ decision_cutoff 且 availability_verified=yes。
- decision_cutoff 預設 T-5（預定開跑前5分鐘）；歷史 post_time 缺失時 cutoff 為 NULL，該場不可做 T-5 可執行性宣稱。
- 未核實一律 NULL + availability_verified=no，唔填推測值。

## 通用 provenance 欄（每表）

- `source_url`：官方來源頁URL（known_at=static；verified=不適用；yes）
- `captured_at_utc`：我方實際HTTP擷取時間（UTC, ISO8601）（known_at=derived；verified=不適用；no）
- `captured_at_hkt`：captured_at_utc換算Asia/Hong_Kong（ISO8601+08:00）（known_at=derived；verified=不適用；no）
- `fetched_at`：舊欄：原始檔mtime推算時間（HKT）（known_at=derived；verified=不適用；no）
- `source_version`：來源及格式版本標籤（如localresults_html_2016/2025_subsplit）（known_at=static；verified=不適用；no）
- `parser_version`：解析程式版本（known_at=derived；verified=不適用；yes）

## 關鍵修正（A 指示）

- Going：`pre_race_going`（賽前公布，歷史存檔未找到，NULL）≠ `result_going`（賽果頁賽後紀錄，原 going 改名）。
- 騎師：`declared_jockey_*` ≠ `actual_jockey_*`，另加 `jockey_change_at`；賽果頁只有 actual，declared 保持 NULL。
- 負磅/體重：保留 `actual_weight_lb`、`declared_horse_weight_lb`，定義同公布時間未核實，availability_verified=no，確認前不作已驗證賽前特徵。
- 評分/配備：`rating_at_declaration`、`gear_at_declaration` 無可靠歷史賽前版本前保持 NULL，禁止現時值倒推。
- 出賽數：`declared_starters_count`/`actual_starters_count`/`withdrawn_count`/`runner_status_at_decision` 分開；`n_runners_listed` 只係賽果頁列出數。
- 分段：`section_index` 只係序號；`segment_start_m/end_m/distance_m/timing_definition` 未核實 NULL；`section_schema_version` 區分舊格式與 2025 200米子分段，子分段分開處理。

## 逐表逐欄

完整逐欄 point-in-time 資訊見 `availability_matrix.csv`（下表為摘要，matrix 為權威版本）。

### races

| 欄位 | 定義 | known_at | available_at | verified | status |
|---|---|---|---|---|---|
| race_id | 複合鍵YYYY-MM-DD_ST|HV_Rn（自訂） | static | 賽程公布後 | yes | existing |
| season_id | 香港賽馬年度（如2025-26；曆年7月後屬下季，邊界須核實） | derived | 賽程公布後 | no | new |
| race_date | 比賽日期 | pre_race | 賽程公布時 | yes | existing |
| racecourse_code | ST沙田/HV跑馬地 | pre_race | 賽程公布時 | yes | existing |
| racecourse_name | 馬場名稱 | pre_race | 賽程公布時 | yes | existing |
| race_no | 當日場次 | pre_race | 賽程公布時 | yes | existing |
| race_index | 官方括號編號 | static | 賽果頁公布時（賽前可否取得未核實） | no | existing |
| race_class_raw | 班次-路程-評分範圍原文 | pre_race | 排位公布時（歷史排位存檔未核實） | no | existing |
| distance_m | 路程米 | pre_race | 賽程/排位公布時 | no | existing |
| rating_range | 賽事評分範圍（非逐匹評分） | pre_race | 排位公布時 | no | existing |
| pre_race_going | 賽前官方公布場地狀況 | pre_race | 賽前公布時（時間未核實） | no | new |
| result_going | 賽果頁Going（賽後紀錄，原going改名） | post_race | 賽後賽果公布時 | yes | new |
| going | 舊欄名，v0.2棄用，改result_going | post_race | 賽後 | yes | existing |
| race_name | 賽事名稱 | pre_race | 賽程公布時 | no | existing |
| course_raw | 跑道/欄位原文 | pre_race | 賽程/賽前公布（可能更改） | no | existing |
| track_type | TURF/AWT衍生 | derived | course_raw已知時 | no | existing |
| rail_course | 欄位賽道配置 | pre_race | 賽前公布（可能更改） | no | existing |
| prize_hkd | 總獎金 | pre_race | 賽程公布時 | no | existing |
| cumulative_times_raw | 領放累計時間原文 | post_race | 賽後 | yes | existing |
| leader_sectional_times_raw | 領放分段原文（2025含200米子分段） | post_race | 賽後 | yes | existing |
| n_runners_listed | 賽果頁列出馬匹數（含退出） | post_race | 賽後 | yes | existing |
| declared_starters_count | 宣佈出賽馬匹數 | pre_race | 排位公布時 | no | new |
| actual_starters_count | 實際出賽（開跑）馬匹數 | post_race | 開跑後確定 | no | new |
| withdrawn_count | 退出數=declared-actual（定義待確認） | derived | 開跑後 | no | new |
| post_time | 預定開跑時間（scheduled_off_time） | pre_race | 賽程/排位公布時 | no | existing |
| actual_off_time | 實際開跑時間 | post_race | 開跑時 | no | new |
| weather | 天氣 | pre_race | 賽前觀測/預報（定義待定） | no | existing |
### runners

| 欄位 | 定義 | known_at | available_at | verified | status |
|---|---|---|---|---|---|
| race_id | 賽事鍵 | static | 賽程公布後 | yes | existing |
| horse_no | 馬號 | pre_race | 排位公布時 | no | existing |
| horse_brand_no | 品牌編號 | static | 馬匹登記後 | yes | existing |
| horse_id_official | 官方HorseId HK_YYYY_品牌編號 | static | 馬匹登記後 | no | new |
| horse_name | 馬名原文 | static | 登記/排位時 | yes | existing |
| declared_jockey_name | 宣佈騎師 | pre_race | 排位公布時 | no | new |
| declared_jockey_id | 宣佈騎師官方代碼 | pre_race | 排位公布時 | no | new |
| actual_jockey_name | 實際出賽騎師（原jockey_name改名） | post_race | 開跑時確定；賽果頁賽後公布 | yes | new |
| actual_jockey_id | 實際騎師官方代碼 | post_race | 開跑後 | no | new |
| jockey_change_at | 騎師更換公布時間 | pre_race | 更換公布當刻 | no | new |
| jockey_name | 舊欄，v0.2改actual_jockey_name | post_race | 賽後 | yes | existing |
| trainer_name | 練馬師姓名縮寫 | pre_race | 排位公布時（賽果頁重刊） | no | existing |
| trainer_id | 練馬師官方代碼 | static | 登記後 | no | new |
| actual_weight_lb | Act. Wt.實際負磅（磅） | pre_race | 排位/過磅時（確切公布時間未核實） | no | existing |
| declared_horse_weight_lb | Declar. Horse Wt.宣佈馬匹體重（磅） | pre_race | 宣佈時（確切時間未核實） | no | existing |
| draw | 檔位 | pre_race | 排位抽籤後 | no | existing |
| rating_at_declaration | 宣佈時評分 | pre_race | 排位公布時 | no | new |
| gear_at_declaration | 宣佈時配備及變更 | pre_race | 排位公布時 | no | new |
| runner_status_at_decision | 決策時狀態（declared/standby/withdrawn等） | pre_race | decision_cutoff當刻 | no | new |
| finish_position_raw | 名次原文 | post_race | 賽後 | yes | existing |
| finish_position | 整數名次 | post_race | 賽後 | yes | existing |
| status | 完成狀態 | post_race | 賽後 | yes | existing |
| lbw_raw | 落後距離原文 | post_race | 賽後 | yes | existing |
| running_positions_raw | 沿途走位原文 | post_race | 賽後 | yes | existing |
| finish_time_raw | 完成時間原文 | post_race | 賽後 | yes | existing |
| finish_time_sec | 完成時間秒 | post_race | 賽後 | yes | existing |
| win_odds_raw | 賽果頁Win Odds原文 | post_race | 賽後公布 | yes | existing |
### horses

| 欄位 | 定義 | known_at | available_at | verified | status |
|---|---|---|---|---|---|
| horse_brand_no | 維度鍵（樣本內） | static | 樣本聚合時 | yes | existing |
| horse_name_latest_in_sample | 樣本內聚合統計 | derived | 樣本聚合時 | yes | existing |
| n_appearances_in_sample | 樣本內聚合統計 | derived | 樣本聚合時 | yes | existing |
| first_seen_in_sample | 樣本內聚合統計 | derived | 樣本聚合時 | yes | existing |
| last_seen_in_sample | 樣本內聚合統計 | derived | 樣本聚合時 | yes | existing |
### jockeys

| 欄位 | 定義 | known_at | available_at | verified | status |
|---|---|---|---|---|---|
| jockey_name | 維度鍵（樣本內） | static | 樣本聚合時 | yes | existing |
| n_rides_in_sample | 樣本內聚合統計 | derived | 樣本聚合時 | yes | existing |
| first_seen_in_sample | 樣本內聚合統計 | derived | 樣本聚合時 | yes | existing |
| last_seen_in_sample | 樣本內聚合統計 | derived | 樣本聚合時 | yes | existing |
### trainers

| 欄位 | 定義 | known_at | available_at | verified | status |
|---|---|---|---|---|---|
| trainer_name | 維度鍵（樣本內） | static | 樣本聚合時 | yes | existing |
| n_runners_in_sample | 樣本內聚合統計 | derived | 樣本聚合時 | yes | existing |
| first_seen_in_sample | 樣本內聚合統計 | derived | 樣本聚合時 | yes | existing |
| last_seen_in_sample | 樣本內聚合統計 | derived | 樣本聚合時 | yes | existing |
### odds

| 欄位 | 定義 | known_at | available_at | verified | status |
|---|---|---|---|---|---|
| race_id | 賽事鍵 | static | 賽程後 | yes | existing |
| horse_no | 馬號 | pre_race | 排位後 | no | existing |
| horse_brand_no | 品牌編號 | static | 登記後 | yes | existing |
| pool | WIN | static | — | yes | existing |
| pool_code | 彩池代碼WIN | static | — | yes | new |
| odds_value | Win Odds數值 | post_race | 賽後公布 | yes | existing |
| odds_type | final_win_odds_unverified_definition | static | — | yes | existing |
| odds_timestamp | 賠率時間戳 | post_race | 未知 | no | existing |
| odds_timestamp_note | 非快照說明 | static | — | yes | existing |
### dividends

| 欄位 | 定義 | known_at | available_at | verified | status |
|---|---|---|---|---|---|
| race_id | 賽事鍵（多場池為公布場次，見leg_race_reference） | static | 賽後 | yes | existing |
| pool | 彩池官方名稱原文 | static | 賽後公布 | yes | existing |
| pool_code | 標準代碼WIN/PLA/QIN/QPL/FCT/TCE/TRI/F4/QTT/DBL/TBL/DT/TT/SIXUP/CWIN等 | static | — | no | new |
| pool_scope | single_race/multi_race/composite | static | — | yes | new |
| leg_number | 關次序號（多場池） | static | 賽程公布時 | no | new |
| leg_race_reference | 各關對應race_id清單 | static | 賽程公布時 | no | new |
| winning_combination | 勝出組合原文 | post_race | 賽後 | yes | existing |
| dividend_hkd_raw | 派彩原文含NOT WIN | post_race | 賽後 | yes | existing |
| dividend_hkd | 派彩數值HK$ | post_race | 賽後 | yes | existing |
| settlement_unit_hkd | 派彩對應投注單位（HK$） | static | 規則生效期 | yes | new |
| dividend_status | paid/not_win/refund/jackpot_carryover/unknown | post_race | 賽後 | no | new |
| dividend_unit_note | 舊說明欄 | static | — | no | existing |
### sectional_times

| 欄位 | 定義 | known_at | available_at | verified | status |
|---|---|---|---|---|---|
| race_id | 賽事鍵 | static | 賽程後 | yes | existing |
| horse_no | 馬號 | pre_race | 排位後 | no | existing |
| horse_brand_no | 品牌編號 | static | 登記後 | yes | existing |
| horse_name | 馬名 | static | 登記後 | yes | existing |
| finish_order_raw | 分段頁名次原文 | post_race | 賽後 | yes | existing |
| section_no | 舊欄第幾段 | static | 賽後頁結構 | yes | existing |
| section_index | 分段序號（1起） | static | 賽後頁結構 | yes | new |
| segment_start_m | 段起點米數 | static | 定義公布時 | no | new |
| segment_end_m | 段終點米數 | static | 定義公布時 | no | new |
| segment_distance_m | 段長米數 | static | 定義公布時 | no | new |
| timing_definition | 計時定義原文/說明 | static | 定義公布時 | no | new |
| section_schema_version | 分段格式版本（如legacy_sections/2025_200m_subsplit） | static | 擷取時判定 | no | new |
| position_at_section | 檢查點名次 | post_race | 賽後 | yes | existing |
| margin_behind_leader_raw | 落後領放原文 | post_race | 賽後 | yes | existing |
| sectional_time_sec | 分段時間秒 | post_race | 賽後 | yes | existing |
| sub_split_times_raw | 200米子分段原文（只2025樣本） | post_race | 賽後 | yes | existing |
| sub_split_distance_m | 子分段距離 | static | 定義公布時 | no | new |
| finish_time_raw | 完成時間原文 | post_race | 賽後 | yes | existing |
### races

| 欄位 | 定義 | known_at | available_at | verified | status |
|---|---|---|---|---|---|
| source_url | 官方來源頁URL | static | 擷取時 | 不適用 | localresults/displaysectionaltime HTML（版本未標示） |
| captured_at_utc | 我方實際HTTP擷取時間（UTC, ISO8601） | derived | 擷取當刻 | 不適用 | manifest v0.2（待程式任務實作） |
| captured_at_hkt | captured_at_utc換算Asia/Hong_Kong（ISO8601+08:00） | derived | 擷取當刻 | 不適用 | manifest v0.2 |
| fetched_at | 舊欄：原始檔mtime推算時間（HKT） | derived | 擷取後 | 不適用 | phase1 sample |
| source_version | 來源及格式版本標籤（如localresults_html_2016/2025_subsplit） | static | 擷取時判定 | 不適用 | v0.2自訂標籤 |
| parser_version | 解析程式版本 | derived | 解析時 | 不適用 | import_sample.py（待加版本常數） |
### runners

| 欄位 | 定義 | known_at | available_at | verified | status |
|---|---|---|---|---|---|
| source_url | 官方來源頁URL | static | 擷取時 | 不適用 | localresults/displaysectionaltime HTML（版本未標示） |
| captured_at_utc | 我方實際HTTP擷取時間（UTC, ISO8601） | derived | 擷取當刻 | 不適用 | manifest v0.2（待程式任務實作） |
| captured_at_hkt | captured_at_utc換算Asia/Hong_Kong（ISO8601+08:00） | derived | 擷取當刻 | 不適用 | manifest v0.2 |
| fetched_at | 舊欄：原始檔mtime推算時間（HKT） | derived | 擷取後 | 不適用 | phase1 sample |
| source_version | 來源及格式版本標籤（如localresults_html_2016/2025_subsplit） | static | 擷取時判定 | 不適用 | v0.2自訂標籤 |
| parser_version | 解析程式版本 | derived | 解析時 | 不適用 | import_sample.py（待加版本常數） |
### horses

| 欄位 | 定義 | known_at | available_at | verified | status |
|---|---|---|---|---|---|
| source_url | 官方來源頁URL | static | 擷取時 | 不適用 | localresults/displaysectionaltime HTML（版本未標示） |
| captured_at_utc | 我方實際HTTP擷取時間（UTC, ISO8601） | derived | 擷取當刻 | 不適用 | manifest v0.2（待程式任務實作） |
| captured_at_hkt | captured_at_utc換算Asia/Hong_Kong（ISO8601+08:00） | derived | 擷取當刻 | 不適用 | manifest v0.2 |
| fetched_at | 舊欄：原始檔mtime推算時間（HKT） | derived | 擷取後 | 不適用 | phase1 sample |
| source_version | 來源及格式版本標籤（如localresults_html_2016/2025_subsplit） | static | 擷取時判定 | 不適用 | v0.2自訂標籤 |
| parser_version | 解析程式版本 | derived | 解析時 | 不適用 | import_sample.py（待加版本常數） |
### jockeys

| 欄位 | 定義 | known_at | available_at | verified | status |
|---|---|---|---|---|---|
| source_url | 官方來源頁URL | static | 擷取時 | 不適用 | localresults/displaysectionaltime HTML（版本未標示） |
| captured_at_utc | 我方實際HTTP擷取時間（UTC, ISO8601） | derived | 擷取當刻 | 不適用 | manifest v0.2（待程式任務實作） |
| captured_at_hkt | captured_at_utc換算Asia/Hong_Kong（ISO8601+08:00） | derived | 擷取當刻 | 不適用 | manifest v0.2 |
| fetched_at | 舊欄：原始檔mtime推算時間（HKT） | derived | 擷取後 | 不適用 | phase1 sample |
| source_version | 來源及格式版本標籤（如localresults_html_2016/2025_subsplit） | static | 擷取時判定 | 不適用 | v0.2自訂標籤 |
| parser_version | 解析程式版本 | derived | 解析時 | 不適用 | import_sample.py（待加版本常數） |
### trainers

| 欄位 | 定義 | known_at | available_at | verified | status |
|---|---|---|---|---|---|
| source_url | 官方來源頁URL | static | 擷取時 | 不適用 | localresults/displaysectionaltime HTML（版本未標示） |
| captured_at_utc | 我方實際HTTP擷取時間（UTC, ISO8601） | derived | 擷取當刻 | 不適用 | manifest v0.2（待程式任務實作） |
| captured_at_hkt | captured_at_utc換算Asia/Hong_Kong（ISO8601+08:00） | derived | 擷取當刻 | 不適用 | manifest v0.2 |
| fetched_at | 舊欄：原始檔mtime推算時間（HKT） | derived | 擷取後 | 不適用 | phase1 sample |
| source_version | 來源及格式版本標籤（如localresults_html_2016/2025_subsplit） | static | 擷取時判定 | 不適用 | v0.2自訂標籤 |
| parser_version | 解析程式版本 | derived | 解析時 | 不適用 | import_sample.py（待加版本常數） |
### odds

| 欄位 | 定義 | known_at | available_at | verified | status |
|---|---|---|---|---|---|
| source_url | 官方來源頁URL | static | 擷取時 | 不適用 | localresults/displaysectionaltime HTML（版本未標示） |
| captured_at_utc | 我方實際HTTP擷取時間（UTC, ISO8601） | derived | 擷取當刻 | 不適用 | manifest v0.2（待程式任務實作） |
| captured_at_hkt | captured_at_utc換算Asia/Hong_Kong（ISO8601+08:00） | derived | 擷取當刻 | 不適用 | manifest v0.2 |
| fetched_at | 舊欄：原始檔mtime推算時間（HKT） | derived | 擷取後 | 不適用 | phase1 sample |
| source_version | 來源及格式版本標籤（如localresults_html_2016/2025_subsplit） | static | 擷取時判定 | 不適用 | v0.2自訂標籤 |
| parser_version | 解析程式版本 | derived | 解析時 | 不適用 | import_sample.py（待加版本常數） |
### dividends

| 欄位 | 定義 | known_at | available_at | verified | status |
|---|---|---|---|---|---|
| source_url | 官方來源頁URL | static | 擷取時 | 不適用 | localresults/displaysectionaltime HTML（版本未標示） |
| captured_at_utc | 我方實際HTTP擷取時間（UTC, ISO8601） | derived | 擷取當刻 | 不適用 | manifest v0.2（待程式任務實作） |
| captured_at_hkt | captured_at_utc換算Asia/Hong_Kong（ISO8601+08:00） | derived | 擷取當刻 | 不適用 | manifest v0.2 |
| fetched_at | 舊欄：原始檔mtime推算時間（HKT） | derived | 擷取後 | 不適用 | phase1 sample |
| source_version | 來源及格式版本標籤（如localresults_html_2016/2025_subsplit） | static | 擷取時判定 | 不適用 | v0.2自訂標籤 |
| parser_version | 解析程式版本 | derived | 解析時 | 不適用 | import_sample.py（待加版本常數） |
### sectional_times

| 欄位 | 定義 | known_at | available_at | verified | status |
|---|---|---|---|---|---|
| source_url | 官方來源頁URL | static | 擷取時 | 不適用 | localresults/displaysectionaltime HTML（版本未標示） |
| captured_at_utc | 我方實際HTTP擷取時間（UTC, ISO8601） | derived | 擷取當刻 | 不適用 | manifest v0.2（待程式任務實作） |
| captured_at_hkt | captured_at_utc換算Asia/Hong_Kong（ISO8601+08:00） | derived | 擷取當刻 | 不適用 | manifest v0.2 |
| fetched_at | 舊欄：原始檔mtime推算時間（HKT） | derived | 擷取後 | 不適用 | phase1 sample |
| source_version | 來源及格式版本標籤（如localresults_html_2016/2025_subsplit） | static | 擷取時判定 | 不適用 | v0.2自訂標籤 |
| parser_version | 解析程式版本 | derived | 解析時 | 不適用 | import_sample.py（待加版本常數） |

## 使用規則

1. 賽前特徵只可用 known_at=pre_race/static/derived（且衍生輸入全部賽前）+ availability_verified=yes + available_at ≤ decision_cutoff 嘅欄。
2. post_race 欄只作標籤/結算/往績（下一仗 decision_cutoff 之前已公布者）。
3. odds.odds_value 係 final_win_odds_unverified_definition，只作 Track A 市場基準，不作賽前輸入/T-5 EV。
4. dividends 結算用 settlement_unit_hkd；歷史單位變化未核實前，ROI 須標假設。
