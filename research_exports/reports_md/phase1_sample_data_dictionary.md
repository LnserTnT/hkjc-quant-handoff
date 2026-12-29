# 數據字典 — 第一階段小型測試樣本（24 場）

- 建立日期：2026-12-21
- 主來源：HKJC 官方賽果頁 `localresults` + 分段時間頁 `displaysectionaltime`（英文版），原始 HTML 存於 `raw/`，未修改。
- 重建方式：`python3 import_sample.py`（只讀 `raw/`，不連網，可重複執行）。
- `known_at` 分類：`pre_race`＝賽前已知的資訊（可作預測輸入）；`post_race`＝賽後才知道（只可作標籤／結算，**不可作賽前特徵**）；`static`＝識別資料；`derived`＝由本樣本計算。
- 所有表均含 `source_url`（官方頁面 URL）同 `fetched_at`（原始檔擷取時間，HKT，ISO 8601）。
- **重要**：賽果頁沒有評分（Rating）、配備（Gear）、馬齡、開賽時間、天氣。本樣本不虛構這些欄位；`post_time`、`weather` 保留為全空欄以標示缺口。

## races.csv（每場一行）

| 欄位 | 定義 | known_at |
|---|---|---|
| race_id | 複合鍵 `YYYY-MM-DD_ST\|HV_Rn`（本項目自訂，官方無單一 ID） | static |
| race_date | 比賽日期 | pre_race |
| racecourse_code / racecourse_name | ST=沙田、HV=跑馬地 | pre_race |
| race_no | 當日場次 | pre_race |
| race_index | 官方頁括號內編號（如 (84)）；跨季唯一性未核實，只作對照 | static |
| race_class_raw | 官方原文，如 `Class 4 - 1200M - (60-40)` | pre_race |
| distance_m | 路程（米），由 race_class_raw 抽取 | pre_race |
| rating_range | 評分範圍，如 `60-40`（賽事級別，**不是**逐匹評分） | pre_race |
| going | 場地狀況官方原文（GOOD、GOOD TO FIRM 等）；實際狀況，賽前公布值可能不同 | post_race（公布值為 pre_race，須另源核實） |
| race_name | 賽事名稱 | pre_race |
| course_raw | 官方原文，如 `TURF - "B+2" Course`、`ALL WEATHER TRACK` | pre_race |
| track_type | TURF／AWT，由 course_raw 衍生 | derived |
| rail_course | 草地賽道欄位配置（A／B／B+2／C／C+3）；AWT 場次為空 | pre_race |
| prize_hkd | 總獎金（港元） | pre_race |
| cumulative_times_raw | 領放馬累計分段時間原文 | post_race |
| leader_sectional_times_raw | 領放馬分段時間原文（2025 年頁面含 200 米子分段，原文保留） | post_race |
| n_runners_listed | 賽果頁列出馬匹數（含退出／未能完成） | post_race |
| post_time | 開賽時間——**賽果頁沒有，全空** | pre_race（缺失） |
| weather | 天氣——**賽果頁沒有，全空** | pre_race（缺失） |

## runners.csv（每匹馬每場一行）

| 欄位 | 定義 | known_at |
|---|---|---|
| race_id / horse_no | 賽事鍵／馬號 | static |
| horse_brand_no | 品牌編號（如 T153、J146），跨頁一致的馬匹識別碼 | static |
| horse_name | 馬名（英文，官方頁原文） | static |
| jockey_name / trainer_name | 騎師／練馬師姓名縮寫（賽果頁原文；官方短代碼不在此頁） | pre_race |
| actual_weight_lb | 實際負磅（磅） | pre_race |
| declared_horse_weight_lb | 宣佈馬匹體重（磅） | pre_race |
| draw | 檔位 | pre_race |
| finish_position_raw | 官方名次原文（數字、`4 DH` 平頭、UR、FE、WV-A 等） | post_race |
| finish_position | 整數名次；未能完成／退出為空 | post_race |
| status | finished／finished_dead_heat／官方狀態碼（UR=騎師墮馬、FE=馬匹跌倒、WV-A=退出等，原文保留） | post_race |
| lbw_raw | 落後頭馬距離原文（馬位，含 N／SH／HD 等縮寫，未換算） | post_race |
| running_positions_raw | 沿途走位原文（各檢查點名次，以 `\|` 分隔） | post_race |
| finish_time_raw / finish_time_sec | 完成時間原文／換算秒數 | post_race |
| win_odds_raw | 賽果頁 Win Odds 原文（見 odds.csv 說明） | post_race 公布 |

## horses.csv／jockeys.csv／trainers.csv（樣本內維度表）

由 runners.csv 聚合，只反映本樣本出現次數，**不是**完整歷史檔案。

| 欄位 | 定義 | known_at |
|---|---|---|
| horse_brand_no | 馬匹識別碼 | static |
| horse_name_latest_in_sample | 樣本內最近一次出現的馬名 | derived |
| n_appearances_in_sample／n_rides_in_sample／n_runners_in_sample | 樣本內出現次數 | derived |
| first_seen_in_sample／last_seen_in_sample | 樣本內首次／最後出現日期 | derived |
| jockey_name／trainer_name | 姓名縮寫（暫作鍵；同名／改名風險未處理，正式建庫須對照官方代碼） | static |

## odds.csv（每匹馬一行，只有獨贏）

| 欄位 | 定義 | known_at |
|---|---|---|
| race_id／horse_no／horse_brand_no | 鍵 | static |
| pool | 固定 `WIN` | static |
| odds_value | 賽果頁 Win Odds 數值 | post_race 公布 |
| odds_type | 固定 `final_win_odds_unverified_definition`：疑似最終獨贏賠率，官方定義／計算時點未核實 | static |
| odds_timestamp | **全空**——不是時間快照，沒有 T-60／T-30／T-10 資訊 | — |
| odds_timestamp_note | 明示非賽前快照 | static |

警告：不可將 odds_value 當作開跑前任何時點可得價格模擬入帳；只可作最終市場基準並明示限制。

## dividends.csv（每個彩池每個勝出組合一行）

| 欄位 | 定義 | known_at |
|---|---|---|
| race_id | 賽事鍵 | static |
| pool | 彩池官方名稱（WIN、PLACE、QUINELLA、QUINELLA PLACE、TIERCE、TRIO、FIRST 4、QUARTET、FORECAST、DOUBLE／TREBLE 等跨場池亦保留） | static |
| winning_combination | 勝出組合（馬號，逗號分隔；跨場池以 `/` 分隔） | post_race |
| dividend_hkd_raw | 官方派彩原文（含 `NOT WIN`） | post_race |
| dividend_hkd | 數值派彩（港元）；`NOT WIN` 為空 | post_race |
| dividend_unit_note | 派彩單位（每注金額）賽果頁未標示，建庫前須按官方投注規則核實 | static |

## sectional_times.csv（每匹馬每段一行）

| 欄位 | 定義 | known_at |
|---|---|---|
| race_id／horse_no／horse_brand_no／horse_name | 鍵 | static |
| finish_order_raw | 分段頁名次原文（含 DH／狀態碼） | post_race |
| section_no | 第幾段（1 起；段數隨路程而變，每段米數定義官方頁未明示，**不可假設各路程一致**） | static |
| position_at_section | 該段檢查點名次 | post_race |
| margin_behind_leader_raw | 落後領放馬距離原文（馬位縮寫，未換算） | post_race |
| sectional_time_sec | 該段分段時間（秒） | post_race |
| sub_split_times_raw | 200 米子分段原文；只有 2025 年樣本頁面有此格式，舊年份為空——**格式跨年不一致，合併前須處理** | post_race |
| finish_time_raw | 完成時間原文（分段頁） | post_race |

## 已知缺失欄位（A 需求中本樣本未提供）

- 逐匹評分（Rating）、配備及變更、馬齡：賽果頁沒有；馬匹往績頁只有近三季，樣本階段未抓取。
- 開賽時間、天氣、降雨：賽果頁沒有。
- 賠率時間快照（T-60／T-30／T-10）、彩池投注額：官方歷史存檔未找到。
- 騎師／練馬師官方代碼：賽果頁只有姓名縮寫。
- 馬匹往績（同路程／同場地表現等）：須由全量賽果逐場重建，樣本太小不計算。
