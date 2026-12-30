# historical_race_segments.csv 資料來源

本檔說明 `historical_race_segments.csv` 的來源與整理方式。

## 來源鏈

1. 原始賽事資料來自香港賽馬會網站 [racing.hkjc.com](https://racing.hkjc.com/) 的公開賽果頁。
2. 第三方專案 [sleepingarhat/tianxi-racing](https://github.com/sleepingarhat/tianxi-racing) 收集並公開這些賽果。
3. 第三方專案 [nicknickng2020/hkjc-racing-db](https://github.com/nicknickng2020/hkjc-racing-db) 把 tianxi-racing 的資料整理成去重後的 SQLite。該專案 README 寫明數據來源是 `sleepingarhat/tianxi-racing`。
4. 本檔使用的是該 SQLite 的發布檔 [hkjc.sqlite.gz](https://github.com/nicknickng2020/hkjc-racing-db/releases/download/latest-data/hkjc.sqlite.gz) 的本地副本。本地 `hkjc.sqlite.gz` 的 SHA-256 是 `39fa4ebc17fdb5718f28531b4ba4962c1e884cb668ec3815367578c8562eaafe`，解壓後 `hkjc.sqlite` 的 SHA-256 是 `e26f2911cfd226c7149dff40c9d69901a59f08efeb85f110ddd8da064c96d868`。
5. 班次、途程、跑道和場地狀況取自這個 SQLite 的 `runners` 表，按每場賽事保留一列。

## 整理方式

- 涵蓋 2016-01-01 至 2026-12-20，共 9,090 場。
- `race_id` 格式與交接包一致，例如 `2016-01-01_ST_R1`。沙田記為 `ST`，跑馬地記為 `HV`。
- `surface` 由 `course_code` 推得：`AWT` 記為 `AW`（全天候），其餘記為 `TURF`（草地）。
- `course` 保留來源的跑道原文，例如 `草地 - "B+2" 賽道`。
- SQLite 另有 2026-11-14 沙田第 6 場，該場標記為取消，沒有班次、途程、跑道和場地狀況，因此不在本檔內。
- 9,090 場都有跑道和場地狀況。其中 8,628 場有班次及途程；462 場缺少班次及途程，保留空白。
- 場地狀況沒有區分賽前和賽後，不能直接當作賽前已知資料。

## 欄位

| 欄位 | 意思 |
|---|---|
| race_id | 賽事識別，格式為日期_馬場_場次 |
| date | 賽事日期 |
| venue_code | 馬場，ST 為沙田，HV 為跑馬地 |
| race_no | 當日場次 |
| surface | 跑道種類，TURF 為草地，AW 為全天候 |
| course | 來源記錄的跑道原文 |
| race_class | 班次，缺少時留空 |
| distance_m | 途程，單位米，缺少時留空 |
| going | 場地狀況，未區分賽前和賽後 |

## 使用限制

這份資料由第三方整理的香港賽馬歷史資料衍生，只供內部研究，沿用既有第三方歷史資料的使用限制。香港賽馬會的版權說明禁止未經書面許可轉載或發放其網站內容。本倉庫目前是公開的。
