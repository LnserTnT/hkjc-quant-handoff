# hkjc-historical 第三批：2016–17 至 2020–21 馬季

由零開始收集的香港賽馬資料，只取自香港賽馬會官方網站的繁體中文頁面（racing.hkjc.com）。沒有使用任何第三方資料。

本批涵蓋 2016-09-03 至 2021-07-14，共 4,116 場賽事，包括退款或取消但仍有紀錄的賽事。2026–27 馬季的第一批資料另見 pull request #4；2021–22 至 2025–26 馬季的第二批資料另見 pull request #5。本批放在獨立資料夾，可獨立合併，不改動其他檔案。

| 馬季 | 賽期表賽馬日 | races | runners | dividends | sectionals | incidents | incidents_narrative_derived_by_horse | comments_on_running |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2020-21 | 88 | 835 | 10316 | 16676 | 10251 | 835 | 9482 | 10197 |
| 2019-20 | 89 | 845 | 10426 | 15881 | 10311 | 828 | 9471 | 10227 |
| 2018-19 | 89 | 822 | 9988 | 15451 | 9871 | 812 | 8953 | 9765 |
| 2017-18 | 88 | 807 | 10009 | 15279 | 9894 | 807 | 8862 | 9794 |
| 2016-17 | 88 | 807 | 10193 | 15266 | 10078 | 807 | 8714 | 10003 |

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
