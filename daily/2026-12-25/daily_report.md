# 交接報告 2026-12-25（handoff 2026-12-25-001）

狀態：READY_FOR_REVIEW（每日交接；相對上一包 2026-12-24-001 為零增量，今次推送同時補推未推送嘅 12-24 包）
上一 handoff：2026-12-24-001；上一已推送 handoff：2026-12-23-001；watermark 起點（已推送）：快照 26208、投注 82

## 本次增量
- 相對上一包（2026-12-24-001）新增快照：0 行；新增投注：0 注；新增異常：0
- 相對已推送 watermark 新增快照：294 行（id 26209–26502，全部 2026-12-26 沙田 R1–R11、WIN/PLA 各 147 行，bucket 全部 other，擷取時間 2026-12-24T04:00:57.504Z）；呢批已喺 daily/2026-12-24/odds_snapshots.csv，唔重複放入 12-25 包，今次推送一併補推 12-24 包檔案
- 賠率狀態：294 行全部 oddsStatus=missing、oddsRaw/oddsValue 均為 null（12-26 賽事賠率擷取時未開出，守衛正確標記缺失，不入 EV、不入價值組、不入帳；不是 999 佔位異常）
- 紙上帳戶：結餘 $954.50、可用 $954.50、已結算 82 注（10 贏 72 輸）、待結算 0；總盈虧 $-45.50（樣本仍細，未證明可盈利）
- 主力模型：stack-prior-0.14-0.78-2026-12-20-main（文獻先驗，未驗證）；賠率守衛：odds-guard-2026-12-22-v1，版本無變動
- 影子記錄：exportHandoff 回傳 9 場為已匯出嘅 2026-12-23 同一批（id 60,62,65,68,71,74,76,77,78），無新增，不重複匯出

## 品質檢查（全部通過）
- snapshot ids unique & contiguous increment vs pushed watermark：PASS（294 rows id 26209-26502; daily/2026-12-24 csv ids match export exactly）
- no oddsValue >=999 or <=0：PASS（violations 0）
- oddsRaw>=999 => missing_placeholder & oddsValue null：PASS（violations 0; raw>=999 total 0）
- invalid/missing odds carry null oddsValue (never enter EV)：PASS（294 missing-odds rows, all oddsValue null）
- invalid odds not in EV / bets entered before off：PASS（0 new bets）
- modelVersion / guardVersion unchanged：PASS
- bankroll reconciles with ledger counts：PASS（balance 954.5; settled 82; pending 0）
- corrections unchanged 119 resolved, all missing_placeholder with corrected value null：PASS
- next watermarks after successful push：snap 26502 bet 82

## 本包內容
- daily/2026-12-25/：daily_report.md、odds_snapshots.csv（零增量，只有表頭）、value_candidates.csv（表頭）、anomalies.csv（表頭）、ledger_delta.csv（表頭）、model_status.json
- 今次推送同時包括 daily/2026-12-24/ 六檔（上一包未推送，避免缺口）
- latest/manifest.json、latest/daily_report.md、latest/model_status.json、audit/checksums.sha256、audit/change_log.csv 已更新；原始舊檔不覆寫，audit/corrections.csv 無新增
- 匯出方式：exportHandoff 唯讀（sinceSnapshotId=26208、sinceBetId=82，一頁攞齊，hasMore 皆 false），未呼叫 refresh，未改模型/T-5/注碼/帳本
