# 交接報告 2026-12-30（handoff 2026-12-30-001）

狀態：READY_FOR_REVIEW（每日自動交接，2026-12-30 增量；靜日，無賽事）
上一 handoff：2026-12-29-001（已推送，watermark 快照 146080、投注 150）

## 本次增量（2026-12-30，自上一包起）
- 新增快照：282 行（id 146081–146362，全部 2027-01-01 沙田 ST R1–R11 排位擷取，擷取時間 2026-12-30T04:00:57.481Z；WIN 141、PLA 141；bucket：other 282）
- 賠率狀態：missing 282 行（oddsRaw／oddsValue 全 null，賠率未開出）、ok 0、missing_placeholder 0（無 999 佔位）；無效賠率不入 EV
- 新增投注：0 注（value_candidates.csv／ledger_delta.csv 只有表頭）
- 新增異常：0（修正紀錄仍為已知 119 筆，全部 missing_placeholder、修正值 null；entryAnomalies 0）
- 新增影子場次：0 場（累計 37 場不變；shadow_records.csv 只有表頭）
- raceSegments：exportHandoff 今日起帶 raceSegments（用戶 2026-12-30 批准頭兩項改善）；本包附完整現行主檔 59 行（daily/2026-12-30/race_segments.csv），其中新增 11 場為 2027-01-01 ST；actual_off_time 全 null／unknown、time_confidence 全 scheduled_relative_only。predictionRecords 新增 0（正式窗口 tick 先寫快照＋prediction 再入帳、fail-closed，2027-01-01 起首用）
- 入帳政策變更（用戶 2026-12-30 17:42 HKT 批准）：S1 只收集唔入帳（s1_collect_only_2026-12-30），正式入帳只限 ST／HV；香港模型／EV≥+8%／固定 $10／嚴格 T-5 不變，帳本不追溯。詳見 research_exports/proposals_2026-12-30/（今日已推送）
- combo 研究：exportHandoff 另帶 comboPairDividends 160 行、comboStrategyRecords 432 行（top4-qin-qpl-strategies-2026-12-30）；研究檔今日已推送 research_exports/top4_strategies_2026-12-30/，本包不重複
- 紙上帳戶：結餘 $731.00、可用 $731.00、已結算 150 注（18 贏 132 輸）、待結算 0；總盈虧 $-269.00（樣本仍細，未證明可盈利）
- 主力模型：stack-prior-0.14-0.78-2026-12-20-main（文獻先驗，未驗證）；賠率守衛：odds-guard-2026-12-22-v1，版本無變動

## 品質檢查（全部通過）
- snapshot ids unique & contiguous：PASS（282 rows 146081-146362）
- no oddsValue >=999 or <=0：PASS
- oddsRaw>=999 => missing_placeholder & null：PASS（placeholder rows 0）
- invalid/missing odds null (never EV)：PASS（non-ok 282, all oddsValue null）
- hasMore all false at end：PASS
- modelVersion unchanged：PASS
- guardVersion unchanged：PASS
- corrections unchanged 119：PASS
- bets new 0, entered-before-off n/a：PASS
- bankroll reconciles：PASS（{'available': 731, 'balance': 731, 'pendingCount': 0, 'pendingStake': 0, 'settledCount': 150, 'starting': 1000, 'totalProfit': -269, 'voidCount': 0, 'wonCount': 18}）
- shadow races unchanged 37, new 0：PASS
- raceSegments 59 (11 new 2027-01-01 ST)：PASS
- entryAnomalies 0 / predictionRecords new 0：PASS

## 本包內容
- daily/2026-12-30/：daily_report.md、odds_snapshots.csv（282 行）、value_candidates.csv（0 行）、anomalies.csv（零新增，只有表頭）、ledger_delta.csv（0 注）、model_status.json、shadow_records.csv（0 行）、race_segments.csv（59 行完整主檔）
- latest/manifest.json、latest/daily_report.md、latest/model_status.json、audit/checksums.sha256、audit/change_log.csv、audit/file_locations.csv 已更新；原始舊檔不覆寫，audit/corrections.csv 無新增
- 今日研究檔（research_exports/*_2026-12-30/）已於日間分批推送，本包不重複；research_exports/feature_store_v2.csv.gz 維持 local_only，不推送
- 匯出方式：exportHandoff 唯讀（sinceSnapshotId=146080、sinceBetId=150，hasMore 最終皆 false），未呼叫 refresh，未改模型/T-5/注碼/帳本
- 推送成功後 watermark 先推進至快照 146362、投注 150；推送失敗唔推進
