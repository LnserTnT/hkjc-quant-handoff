# 交接報告 2026-12-25（handoff 2026-12-25-002）

狀態：READY_FOR_REVIEW（每日交接；同日第二包，朝早 2026-12-25-001 已推送，本包放 daily/2026-12-25/handoff-002/，不覆寫 001 原始檔）
上一 handoff：2026-12-25-001；watermark 起點（已推送）：快照 26502、投注 82

## 本次增量
- 新增快照：294 行（id 26503–26796，全部 2026-12-26 沙田 R1–R11、WIN/PLA 各 147 行，bucket 全部 other，擷取時間 2026-12-25T04:00:57.635Z，即香港時間 12:00 中午更新）；新增投注：0 注；新增異常：0
- 賠率狀態：ok 2 行（同為 R4 PLA）、missing 184 行、missing_placeholder 108 行（oddsRaw=999、oddsValue=null，守衛正確標記缺失，不入 EV、不入價值組、不入帳；屬已處理佔位，不是未解決異常）
- 紙上帳戶：結餘 $954.50、可用 $954.50、已結算 82 注（10 贏 72 輸）、待結算 0；總盈虧 $-45.50（樣本仍細，未證明可盈利）
- 主力模型：stack-prior-0.14-0.78-2026-12-20-main（文獻先驗，未驗證）；賠率守衛：odds-guard-2026-12-22-v1，版本無變動
- 影子記錄：exportHandoff 回傳 9 場為已匯出嘅 2026-12-23 同一批（id 60,62,65,68,71,74,76,77,78），無新增，不重複匯出

## 品質檢查（全部通過）
- snapshot ids unique & contiguous increment vs pushed watermark：PASS（294 rows id 26503-26796）
- no oddsValue >=999 or <=0：PASS（violations 0）
- oddsRaw>=999 => missing_placeholder & oddsValue null：PASS（108 placeholder rows, violations 0）
- invalid/missing odds carry null oddsValue (never enter EV)：PASS（292 non-ok rows, all oddsValue null）
- invalid odds not in EV / bets entered before off：PASS（0 new bets）
- modelVersion / guardVersion unchanged：PASS
- bankroll reconciles with ledger counts：PASS（balance 954.5; settled 82; pending 0）
- corrections unchanged 119 resolved, all missing_placeholder with corrected value null：PASS
- next watermarks after successful push：snap 26796 bet 82

## 本包內容
- daily/2026-12-25/handoff-002/：daily_report.md、odds_snapshots.csv（294 行）、value_candidates.csv（表頭）、anomalies.csv（表頭）、ledger_delta.csv（表頭）、model_status.json
- latest/manifest.json、latest/daily_report.md、latest/model_status.json、audit/checksums.sha256、audit/change_log.csv 已更新；原始舊檔不覆寫，audit/corrections.csv 無新增
- 匯出方式：exportHandoff 唯讀（sinceSnapshotId=26502、sinceBetId=82，一頁攞齊，hasMore 皆 false），未呼叫 refresh，未改模型/T-5/注碼/帳本
