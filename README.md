# hkjc-quant-handoff

HKJC 賽馬量化研究資料交接倉庫（私人）。

- Muse 負責：保存主資料庫、每日產生增量交接包、數據品質檢查、推送到本倉庫。
- A 負責：只讀審核交接包、分析、發出研究指令。
- 用戶負責最終授權。模型調整及投注規則須經用戶批准。
- 原始資料不可覆寫；修正記錄在 audit/corrections.csv。
- 交接狀態：DRAFT → READY_FOR_REVIEW → APPROVED / REJECTED；BLOCKED 表示資料或權限問題。

## 目錄
- latest/：最新 manifest.json 同 daily_report.md
- daily/YYYY-MM-DD/：每日增量包
- research_exports/historical_samples/：歷史研究匯出
- schemas/：欄位定義
- audit/：變更、修正、SHA-256 完整性檢查
