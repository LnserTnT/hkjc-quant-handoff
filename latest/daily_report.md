# 交接報告 2026-12-28（handoff 2026-12-28-001）

狀態：READY_FOR_REVIEW（每日自動交接，2026-12-28 增量，連同未推送的 2026-12-27-001 一併推送）
上一 handoff：2026-12-27-001（已整包、未推送）；再上一包 2026-12-26-001 已推送；已推送 watermark 起點：快照 101284、投注 120

## 本次增量（2026-12-28，自上一包起）
- 新增快照：216 行（id 122825–123040，全部 2026-12-29 跑馬地 HV R1–R9 預覽，擷取時間 2026-12-28T04:00:57.684Z，bucket 全為 other；WIN 108、PLA 108）
- 賠率狀態：ok 2 行（oddsValue 1.0）、missing 96 行、missing_placeholder 118 行（oddsRaw 999、oddsValue null，賠率未開出，守衛正確處理，唔入 EV）
- 新增投注：0 注
- 新增異常：0（修正紀錄仍為已知 119 筆，全部 missing_placeholder、修正值 null）
- 新增影子場次：0（累計仍 28 場）
- 紙上帳戶：結餘 $899.50、可用 $899.50、已結算 128 注（17 贏 111 輸）、待結算 0；總盈虧 $-100.50（樣本仍細，未證明可盈利）
- 主力模型：stack-prior-0.14-0.78-2026-12-20-main（文獻先驗，未驗證）；賠率守衛：odds-guard-2026-12-22-v1，版本無變動

## 連同推送的未推送包（2026-12-27-001，不重複計算為今日增量）
- 快照 21,540 行（id 101285–122824，2026-12-27 S1 R1–R8，part01–04 分檔，完整檔本地保留）及投注 8 注（id 121–128）隨本包一併推送；自已推送 watermark 起合計快照增量 21,756 行、投注增量 8 注
- 推送成功後 watermark 先推進至快照 123040、投注 128；推送失敗唔推進

## 品質檢查（全部通過）
- snapshot ids unique & contiguous increment vs previous package：PASS（216 rows id 122825-123040）
- no oddsValue >=999 or <=0：PASS（violations 0）
- oddsRaw>=999 => missing_placeholder & oddsValue null：PASS（118 placeholder rows）
- invalid/missing odds carry null oddsValue (never enter EV)：PASS（214 non-ok rows, all oddsValue null）
- new bets valid odds / entered before off / fixed10 EV>=8%：PASS（0 bets）
- modelVersion unchanged：PASS（stack-prior-0.14-0.78-2026-12-20-main）
- guardVersion unchanged：PASS（odds-guard-2026-12-22-v1）
- bankroll reconciles with ledger counts：PASS（balance 899.5; settled 128; pending 0）
- corrections unchanged 119 resolved：PASS（119）
- hasMore all false：PASS（single page）

## 本包內容
- daily/2026-12-28/：daily_report.md、odds_snapshots.csv（216 行）、value_candidates.csv（零新增，只有表頭）、anomalies.csv（零新增，只有表頭）、ledger_delta.csv（零新增，只有表頭）、model_status.json、shadow_records.csv（零新增，只有表頭）
- daily/2026-12-27/ 全包（未推送）連同推送；latest/manifest.json、latest/daily_report.md、latest/model_status.json、audit/checksums.sha256、audit/change_log.csv 已更新；原始舊檔不覆寫，audit/corrections.csv 無新增
- 匯出方式：exportHandoff 唯讀（sinceSnapshotId=122824、sinceBetId=128，hasMore 皆 false），未呼叫 refresh，未改模型/T-5/注碼/帳本
