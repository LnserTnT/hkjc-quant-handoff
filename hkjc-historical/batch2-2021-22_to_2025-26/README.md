# hkjc-historical 第二批：2021–22 至 2025–26 馬季

由零開始收集的香港賽馬資料，只取自香港賽馬會官方網站的繁體中文頁面（racing.hkjc.com）。沒有使用任何第三方資料。

本批涵蓋 2021-09-05 至 2026-07-15，共 4,248 場賽事，包括退款或取消但仍有紀錄的賽事。2026–27 馬季的第一批資料另見 pull request #4。本批放在獨立資料夾，可獨立合併，不改動其他檔案。

| 馬季 | 賽期表賽馬日 | races | runners | dividends | sectionals | incidents | incidents_narrative_derived_by_horse | comments_on_running |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2025-26 | 89 | 868 | 10947 | 14090 | 10869 | 10961 | - | 10797 |
| 2024-25 | 88 | 850 | 10476 | 13830 | 10411 | 10477 | - | 10341 |
| 2023-24 | 89 | 841 | 10082 | 13623 | 9995 | 9455 | 605 | 9901 |
| 2022-23 | 89 | 845 | 10284 | 16861 | 10195 | 837 | 9302 | 10104 |
| 2021-22 | 89 | 844 | 10139 | 16800 | 10083 | 836 | 9382 | 10006 |

以上數量使用 CSV 讀取器計算，不含標題列。

## 檔案說明

- 每個馬季資料夾內有該馬季的 CSV。
- `incidents.csv`：新格式按每匹馬記錄，舊格式每場一筆完整敘述，以 `format` 欄區分。
- `incidents_narrative_derived_by_horse.csv`：由舊格式整段敘述按馬名推算拆出的逐匹版本，不是官方逐匹報告。沒有此類紀錄的馬季不附此檔。
- `schemas/`：更新後的欄位定義。
- `audit/`：各馬季核對報告、完整性和 SHA-256 校驗。審計報告中的原始網頁路徑指向收集者電腦，原始網頁未上傳。
- `scripts/`：更新後的收集及整理程式，包含舊格式競賽事件的解析修正。
- `sha256_manifest.csv`：本批檔案的 SHA-256 校驗碼。

每筆紀錄都保留來源網址（`source_url`）及擷取時間（`fetched_at`，香港時間）。缺失資料保留空白，並另有欄位說明缺失原因。

## 資料來源頁面

- 賽果及派彩：`https://racing.hkjc.com/zh-hk/local/information/localresults`
- 分段時間：`https://racing.hkjc.com/zh-hk/local/information/displaysectionaltime`
- 沿途走勢評述：`https://racing.hkjc.com/zh-hk/local/information/corunning`
- 競賽事件報告：`https://racing.hkjc.com/zh-hk/local/information/racereportfull`
- 賽期表：`https://racing.hkjc.com/zh-hk/local/information/fixture`

## 限制

- 馬會沒有保存任何賽前賠率、逐組合賠率、彩池投注額、預定或實際開跑時間及天氣的歷史紀錄。
- 賽果頁的獨贏賠率是最終賠率，屬賽後資料，不能當作賽前賠率使用。
- 場地狀況是官方賽後紀錄。
- 原始網頁未放入本倉庫，保存在收集者電腦上，並附有 SHA-256。
- 資料版權屬香港賽馬會。馬會版權說明禁止未經書面許可轉載或發放其網站內容。
