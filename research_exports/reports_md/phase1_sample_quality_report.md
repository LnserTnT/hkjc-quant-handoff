# 數據品質報告 — 第一階段小型測試樣本（24 場，phase-2 自動生成）

- 自動生成：`import_sample.py`（import_sample.py phase2-2026-12-21），2026-12-21T21:45:49+08:00 HKT；由 CSV + `download_manifest.json` + `validation_report.json` 生成，勿手改。
- 來源：HKJC 官方 `localresults` + `displaysectionaltime`；原始 HTML 存 `raw/`，未修改。
- Manifest：32 個原始檔，全部有 SHA-256／bytes／URL／filesystem mtime；只有 1 個有真 HTTP 擷取記錄（`raw/_fetch_manifest.json`），其餘標 `unknown_legacy_no_http_record`——mtime 不是擷取時間證據，CSV `captured_at` 相應留空，`fetched_at` 為 phase-1 相容欄（= raw mtime）。
- 分段配對：逐場 `<div id="RaceN">` 結構配對 + 標題場次驗證 + 恰好一張分段表；配不到即跳過該場並記入 validation errors，不再 zip。

## 樣本構成

| race_id | 班次-路程 | 跑道 | Going（賽果頁） | 列出馬匹 |
|---|---|---|---|---|
| 2016-01-06_HV_R1 | Class 5 - 1200M - (40-15) | TURF | GOOD | 12 |
| 2016-01-06_HV_R4 | Class 4 - 1650M - (60-40) | TURF | GOOD | 12 |
| 2016-01-06_HV_R8 | Class 3 - 1200M - (80-60) | TURF | GOOD | 12 |
| 2016-10-08_ST_R1 | Class 4 - 1200M - (60-40) | TURF | GOOD TO FIRM | 9 |
| 2016-10-08_ST_R4 | Class 4 - 1400M - (60-40) | TURF | GOOD TO FIRM | 14 |
| 2016-10-08_ST_R8 | Class 2 - 1600M - (100-80) | TURF | GOOD TO FIRM | 14 |
| 2019-06-02_ST_R2 | Class 4 - 1000M - (60-40) | TURF | GOOD TO FIRM | 14 |
| 2019-06-02_ST_R6 | Class 4 - 1200M - (60-40) | TURF | GOOD TO FIRM | 14 |
| 2019-06-02_ST_R11 | Class 2 - 1200M - (100-80) | TURF | GOOD TO FIRM | 14 |
| 2019-06-05_HV_R2 | Class 5 - 1650M - (40-0) | TURF | GOOD | 12 |
| 2019-06-05_HV_R5 | Class 4 - 1650M - (60-40) | TURF | GOOD | 12 |
| 2019-06-05_HV_R8 | Class 2 - 1800M - (100-80) | TURF | GOOD | 12 |
| 2022-01-05_HV_R2 | Class 4 - 1200M - (60-40) | TURF | GOOD | 12 |
| 2022-01-05_HV_R5 | Class 4 - 1650M - (60-40) | TURF | GOOD | 12 |
| 2022-01-05_HV_R8 | Class 3 - 1200M - (80-60) | TURF | GOOD | 12 |
| 2022-01-16_ST_R1 | Class 5 - 1650M - (40-0) | AWT | GOOD | 14 |
| 2022-01-16_ST_R5 | Class 4 - 1400M - (60-40) | TURF | GOOD | 14 |
| 2022-01-16_ST_R9 | Class 2 - 1200M - (100-80) | TURF | GOOD | 12 |
| 2025-06-25_HV_R2 | Class 4 - 1200M - (60-40) | TURF | GOOD TO FIRM | 12 |
| 2025-06-25_HV_R5 | Class 3 - 1000M - (80-60) | TURF | GOOD TO FIRM | 12 |
| 2025-06-25_HV_R8 | Class 3 - 1650M - (80-60) | TURF | GOOD TO FIRM | 12 |
| 2025-10-04_ST_R1 | Class 5 - 1650M - (40-0) | AWT | GOOD | 13 |
| 2025-10-04_ST_R2 | Class 5 - 1400M - (40-0) | TURF | GOOD TO FIRM | 14 |
| 2025-10-04_ST_R3 | Class 4 - 1650M - (60-40) | AWT | GOOD | 14 |

## 各表行數（與 phase-1 baseline 比較）

| 表 | 行數 | baseline | 差異 |
|---|---|---|---|
| races.csv | 24 | 24 | +0 |
| runners.csv | 304 | 304 | +0 |
| horses.csv | 300 | 300 | +0 |
| jockeys.csv | 54 | 54 | +0 |
| trainers.csv | 33 | 33 | +0 |
| odds.csv | 304 | 304 | +0 |
| dividends.csv | 415 | 415 | +0 |
| sectional_times.csv | 1092 | 1092 | +0 |

## 缺失率（逐欄，只列有缺失者）

- races：`rail_course` 3/24（12.5%）；`post_time` 24/24（100.0%）；`weather` 24/24（100.0%）；`captured_at` 23/24（95.8%）
- runners：`finish_position` 4/304（1.3%）；`finish_time_sec` 4/304（1.3%）；`captured_at` 292/304（96.1%）
- horses：`captured_at` 288/300（96.0%）
- jockeys：`captured_at` 50/54（92.6%）
- trainers：`captured_at` 31/33（93.9%）
- odds：`odds_timestamp` 304/304（100.0%）；`captured_at` 292/304（96.1%）
- dividends：`dividend_hkd` 36/415（8.7%）；`captured_at` 400/415（96.4%）
- sectional_times：`margin_behind_leader_raw` 7/1092（0.6%）；`sectional_time_sec` 4/1092（0.4%）；`sub_split_times_raw` 941/1092（86.2%）；`finish_time_raw` 13/1092（1.2%）；`captured_at` 1092/1092（100.0%）

## 驗證結果（schema／主鍵／外鍵／配對）

- 整體：PASS（errors 0，warnings 0）
- 配對 WIN：24/24
- 配對 PLACE：24/24
- 配對 sectional_runners：304/304

## 已知限制（供 A 審核）

1. 無賠率快照：odds 只有賽果頁 Win Odds（`final_win_odds_unverified_definition`），不可模擬臨場入帳價格。
2. 無逐匹評分／配備／馬齡、無開賽時間／天氣（賽果頁沒有，全空標示）。
3. 分段每段米數定義官方頁未明示；2025 年 200 米子分段與舊年份格式不一致，不可直接拼欄比較。
4. 派彩單位頁面未標示；Going 為賽果頁公布值，未證明等於賽前公布值。
5. 騎練以姓名縮寫為鍵，同名／改名風險未驗證；正式建庫須官方代碼對照。
6. 歷史 raw 大部分無真 HTTP 擷取記錄（見 manifest），擷取時間不可追溯證明。
7. 分層抽樣非隨機樣本，只供欄位與質量審核，不可作模型訓練或績效推論。
8. 公開可讀 ≠ 授權批量建庫；擴大收集前須 HKJC 書面許可或法律意見。

## 重現方式

```bash
cd ~/workspace/horse-racing-research/phase1/sample
python3 import_sample.py            # 重建 CSV + manifest + validation + 本報告（不連網）
python3 import_sample.py --validate-only
python3 generate_quality_report.py  # 只由現有 CSV/manifest/validation 重生本報告
```
