# hkjc-historical

由零開始收集的香港賽馬資料，只取自香港賽馬會官方網站的繁體中文頁面（racing.hkjc.com，以及取消賽事的官方公告 racingnews.hkjc.com）。沒有使用任何第三方資料。

## 本批內容（2026–27 馬季第一批）

- 涵蓋 2026-09-06 至 2026-12-29，共 33 個本地賽馬日（沙田及跑馬地）。2026-09-20 沙田賽馬日已由馬會公告取消。
- `2026-27/races.csv`：325 場賽事，其中 2026-11-14 沙田第 6 場取消。
- `2026-27/runners.csv`：4,080 筆馬匹出賽紀錄，其中 4,022 筆有名次。
- `2026-27/dividends.csv`：5,307 筆派彩，包括所有官方公布的彩池及退款。
- `2026-27/sectionals.csv`：4,052 筆逐匹分段時間。
- `2026-27/incidents.csv`：4,080 筆競賽事件報告原文。
- `2026-27/comments_on_running.csv`：4,024 筆沿途走勢評述及配備。
- `schemas/`：欄位定義。
- `audit/`：核對報告、異常核實、馬會頁面類別清單及 SHA-256 校驗。
- `scripts/`：收集及整理程式。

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
