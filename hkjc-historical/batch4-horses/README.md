# hkjc-historical 第四批：馬匹資料、試閘，以及現役馬的晨操、獸醫及從化搬遷紀錄

由零開始收集的香港賽馬資料，只取自香港賽馬會官方網站的繁體中文頁面（racing.hkjc.com 的 zh-hk 路徑）。沒有使用任何第三方資料。

本批放在獨立資料夾 `hkjc-historical/batch4-horses/`，可獨立合併，不改動其他檔案。只包含 CSV，不含 JSONL 及原始網頁。

## 範圍

- 馬匹資料及往績：十年本地賽果（2016-17 至 2026-27）中出現過的全部 6,050 匹馬。
- 試閘結果：2016-09-01 至 2026-12-31 期間的試閘日。
- 晨操、獸醫紀錄及從化搬遷紀錄：只包括優先組別，共 1,123 匹。這包括現役馬匹資料頁的 1,108 匹，以及 2027-01-01 沙田排位表中另外 15 匹尚未出現在上述賽果馬匹名單的馬。2027-01-01 沙田 141 匹出賽馬全部在這 1,123 匹之內。
- 其餘 4,942 匹舊馬或已退役馬的晨操、獸醫及搬遷紀錄仍在收集，會在之後的批次提供。已抽查的舊馬頁多數沒有這些紀錄：晨操及獸醫頁會轉到舊馬資料頁，搬遷頁多數顯示沒有相關資料。

## 數量

以下列數使用 CSV 讀取器計算，不含標題列。

| 檔案 | 列數 |
|---|---:|
| horses/horse_profiles.csv | 6050 |
| horses/horse_form_records.csv | 121680 |
| barrier_trials/barrier_trial_batches.csv | 7826 |
| barrier_trials/barrier_trial_runners.csv | 64078 |
| current_horses/trackwork_horse_status.csv | 1123 |
| current_horses/trackwork_2020.csv | 160 |
| current_horses/trackwork_2021.csv | 2554 |
| current_horses/trackwork_2022.csv | 14267 |
| current_horses/trackwork_2023.csv | 51880 |
| current_horses/trackwork_2024.csv | 155995 |
| current_horses/trackwork_2025.csv | 347012 |
| current_horses/trackwork_2026_01_06.csv | 276034 |
| current_horses/trackwork_2026_07_12.csv | 319657 |
| current_horses/vet_horse_status.csv | 1123 |
| current_horses/veterinary_records.csv | 1363 |
| current_horses/movement_horse_status.csv | 1123 |
| current_horses/conghua_movements.csv | 14005 |

晨操紀錄原本是一個 203 MB 的 CSV，共 1,167,559 筆。按 `work_date` 的年份拆分；2026 年檔案仍超過 90 MB，所以再拆成 1 月至 6 月及 7 月至 12 月。各拆分檔列數相加為 160 + 2,554 + 14,267 + 51,880 + 155,995 + 347,012 + 276,034 + 319,657 = 1,167,559。每個拆分檔都保留標題列。

優先組別核對：

| 資料 | 有頁面的馬匹 | 有紀錄的馬匹 | 紀錄列數 | 日期範圍 |
|---|---:|---:|---:|---|
| 晨操 | 1123 | 1122 | 1167559 | 2020-08-12 至 2026-12-31 |
| 獸醫紀錄 | 1123 | 677 | 1363 | 2021-01-25 至 2026-12-30 |
| 從化搬遷 | 1123 | 1093 | 14005 | 2020-07-27 至 2026-12-31 |

2027-01-01 沙田 141 匹出賽馬都有這三類頁面。其中 141 匹有晨操紀錄，141 匹有搬遷紀錄，78 匹有獸醫紀錄。

## 已知缺口

- 舊馬資料頁不顯示馬齡。`horse_profiles.csv` 的 `age` 在這些頁面留空，並在 `age_missing_reason` 註明原因。
- 晨操：優先組別中 1 匹（HK_2025_L381）的晨操頁轉到舊馬資料頁，沒有晨操表。
- 獸醫紀錄：444 匹的官方頁顯示「找不到資料」，另有 2 匹（HK_2024_K323、HK_2025_L381）轉到舊馬資料頁。這些馬匹沒有獸醫紀錄列，狀態記在 `vet_horse_status.csv`。
- 從化搬遷：30 匹的官方頁顯示沒有相關資料，狀態記在 `movement_horse_status.csv`。
- 晨操紀錄有 8 組完全相同的重複列。這些重複來自官方頁面本身，同一頁列出兩次相同紀錄，並非整理時產生，因此保留。
- 試閘：逐日查核 2016-09-01 至 2026-12-31，共 3,774 日，其中 1,529 日有試閘。沒有試閘的日子官方頁顯示「沒有相關資料」，不寫入結果。

## 資料來源

資料來源是香港賽馬會官方網站，只使用繁體中文（zh-hk）頁面。

| 資料 | 網址格式 | 收集時間（香港時間） |
|---|---|---|
| 馬匹資料及往績 | `https://racing.hkjc.com/zh-hk/local/information/horse?horseid=HK_YYYY_XNNN&Option=1`（舊馬會轉到 `/zh-hk/local/information/otherhorse?horseid=...`） | 2026-12-31 13:04 至 14:53 |
| 試閘結果 | `https://racing.hkjc.com/zh-hk/local/information/archive/btresult?Date=YYYY/MM/DD` | 2026-12-31 15:07 至 16:18 |
| 晨操紀錄 | `https://racing.hkjc.com/zh-hk/local/information/trackworkresult?horseid=HK_YYYY_XNNN` | 優先組別：2026-12-31 20:35 至 2027-01-01 00:57 |
| 獸醫紀錄 | `https://racing.hkjc.com/zh-hk/local/information/ovehorse?horseid=HK_YYYY_XNNN` | 2026-12-31 17:46 至 2027-01-01 01:26 |
| 從化搬遷紀錄 | `https://racing.hkjc.com/zh-hk/local/information/movementrecords?horseid=HK_YYYY_XNNN` | 2026-12-31 17:46 至 2027-01-01 01:55 |

每筆紀錄都保留來源網址（`source_url`）及擷取時間（`fetched_at`，香港時間）。

## 檔案說明

- `horses/`：馬匹資料及馬匹往績。往績包含每場評分。
- `barrier_trials/`：試閘組別及試閘出賽紀錄。
- `current_horses/`：優先組別的晨操、獸醫及搬遷紀錄，以及每匹馬是否有該類頁面的狀態檔。
- `sha256_manifest.csv`：本批每個檔案的列數、大小及 SHA-256。清單本身不列入清單。

## 限制

- 原始網頁未放入本批，保存在收集者電腦上，並附有 SHA-256。
- 資料版權屬香港賽馬會。馬會版權說明禁止未經書面許可轉載或發放其網站內容。
