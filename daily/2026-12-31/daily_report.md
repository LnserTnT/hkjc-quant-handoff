# 交接報告 2026-12-31（handoff 2026-12-31-001）

狀態：READY_FOR_REVIEW（每日自動交接，2026-12-31 增量；靜日，無賽事）
上一 handoff：2026-12-30-001（已推送，watermark 快照 146362、投注 150）

## 本次增量（2026-12-31，自上一包起）
- 新增快照：564 行（id 146363–146926，全部 2027-01-01 沙田 ST R1–R11 排位擷取；兩次擷取：2026-12-30T18:43:28.648Z manual 282 行、2026-12-31T04:04:01.040Z scheduled 282 行；WIN 282、PLA 282；bucket：other 564）
- 賠率狀態：missing 296 行、missing_placeholder 259 行（oddsRaw=999、oddsValue 全 null，守衛正常運作）、ok 9 行；ok 行入面 oddsValue=1.0 有 3 行（語義未核實，≤1.0 守衛未啟用、等 A 意見，唔作可靠 EV 證據）；無效賠率不入 EV
- 新增投注：0 注（value_candidates.csv／ledger_delta.csv 只有表頭）
- 新增異常：0（修正紀錄仍為已知 119 筆，全部 missing_placeholder、修正值 null；entryAnomalies 0）
- 新增影子場次：0 場（累計 37 場不變；shadow_records.csv 只有表頭）
- raceSegments：完整現行主檔 59 行（daily/2026-12-31/race_segments.csv），無新增場次；2027-01-01 ST R1–R11 going 由 UNKNOWN 更新為 GOOD；actual_off_time 全 null／unknown、time_confidence 全 scheduled_relative_only。predictionRecords 新增 0
- combo 研究：exportHandoff 另帶 comboPairDividends 160 行、comboStrategyRecords 432 行（top4-qin-qpl-strategies-2026-12-30），無變動，本包不重複
- 紙上帳戶：結餘 $731.00、可用 $731.00、已結算 150 注（18 贏 132 輸）、待結算 0；總盈虧 $-269.00（樣本仍細，未證明可盈利）
- 主力模型：stack-prior-0.14-0.78-2026-12-20-main（文獻先驗，未驗證）；賠率守衛：odds-guard-2026-12-22-v1，版本無變動

## 品質檢查（全部通過）
- snapshot ids unique & contiguous：PASS（564 rows 146363-146926）
- no oddsValue >=999 or <=0：PASS（ok 行 oddsValue 範圍 1–3.8，含 1.0 x3 未核實語義，見上）
- oddsRaw>=999 => missing_placeholder & null：PASS（placeholder rows 259）
- invalid/missing odds null (never EV)：PASS（non-ok 555, all oddsValue null）
- hasMore all false at end：PASS
- modelVersion unchanged：PASS
- guardVersion unchanged：PASS
- corrections unchanged 119：PASS
- bets new 0, entered-before-off n/a：PASS
- bankroll reconciles：PASS（{'available': 731, 'balance': 731, 'pendingCount': 0, 'pendingStake': 0, 'settledCount': 150, 'starting': 1000, 'totalProfit': -269, 'voidCount': 0, 'wonCount': 18}）
- shadow races unchanged 37, new 0：PASS
- raceSegments 59 (0 new, 11 going updated)：PASS
- entryAnomalies 0 / predictionRecords new 0：PASS

## 本包內容
- daily/2026-12-31/：daily_report.md、odds_snapshots.csv（564 行）、value_candidates.csv（0 行）、anomalies.csv（零新增，只有表頭）、ledger_delta.csv（0 注）、model_status.json、shadow_records.csv（0 行）、race_segments.csv（59 行完整主檔）
- latest/manifest.json、latest/daily_report.md、latest/model_status.json、audit/checksums.sha256、audit/change_log.csv、audit/file_locations.csv 已更新；原始舊檔不覆寫，audit/corrections.csv 無新增
- research_exports/feature_store_v2.csv.gz 維持 local_only，不推送；今日研究檔不在本包範圍
- 匯出方式：exportHandoff 唯讀（sinceSnapshotId=146362、sinceBetId=150、sincePredictionId=0，hasMore 最終皆 false），未呼叫 refresh，未改模型/T-5/注碼/帳本
- 推送成功後 watermark 先推進至快照 146926、投注 150；推送失敗唔推進
