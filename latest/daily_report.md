# 交接報告 2027-01-01（handoff 2027-01-01-001）

狀態：READY_FOR_REVIEW（每日自動交接，2027-01-01 增量；沙田賽日 11 場）
上一 handoff：2026-12-31-001（已推送，watermark 快照 146926、投注 150）

## 本次增量（2027-01-01，自上一包起）
- 新增快照：33,602 行（id 146927–180966，全部 2027-01-01 沙田 ST R1–R11；WIN 16,801、PLA 16,801；bucket：other 26,292、T-60 2,940、T-30 2,466、T-10 1,212、T-5 692，bucket 係最近標記、唔係嚴格時間窗，分析要用實際秒數）
- 快照 id 跳號：438 個 id、17 段（163593-163620, 166329-166356, 168771-168784, 171003-171030, 173223-173250, 173435-173462, 175035-175062, 175219-175246, 177135-177162, 177291-177318, 178375-178390, 178491-178506, 179371-179398, 180183-180210, 180267-180294, 180771-180798, 180827-180854）exportHandoff 無回傳；跳號集中喺場次完結後嘅 tick、大小同已完場次馬匹數×2 吻合，原因未核實，唔估算填補、唔當已遺失嘅正式記錄
- 賠率狀態：ok 33,602 行；dataStatus stale 28 行（2027-01-01T08:58:01.694Z 一個 tick，R10 WIN/PLA）；ok 行入面 oddsValue=1.0 有 86 行（語義未核實，≤1.0 守衛未啟用、等 A 意見，唔作可靠 EV 證據）；無效賠率不入 EV
- 新增投注：30 注（id 151–180，全部沙田；位置 25、獨贏 5，連贏/位置Q 0；每注固定 $10、EV ≥ +8%、嚴格開跑前 5 分鐘內；第 170 注喺排定開跑前 0.458 秒入帳、minutesBeforeOff 記錄為 0），1 贏 29 輸、今日淨 -$181.50；30 注全部 linkStatus=linked，oddsSnapshotId 同匯出快照行逐注對得上（場次/彩池/馬號/賠率一致），predictionId 1–17
- 新增異常：0（修正紀錄仍為已知 119 筆，全部 missing_placeholder、修正值 null；entryAnomalies 0）
- 新增影子場次：11 場（累計 48 場；今日 141 匹凍結行，平均 Log Loss 正式 2.3756、純市場 2.3616、影子 2.3597，未修正定義；影子 EV≥+8% 假設入帳 0 匹；獨一前領 R1 6號、R6 12號、R10 10號均未勝出）
- raceSegments：完整現行主檔 59 行（daily/2027-01-01/race_segments.csv），無新增場次；2027-01-01 ST R1–R11 race_status 由 DECLARED 更新為 RESULT，R5–R8 scheduled_off_time 各延後 5 分鐘；actual_off_time 全 null/unknown、time_confidence 全 scheduled_relative_only。predictionRecords 新增 17
- combo 研究：exportHandoff 另帶 comboPairDividends 204 行（今日 +44）、comboStrategyRecords 531 行（今日 +99，top4-qin-qpl-strategies-2026-12-30，hkExactRaces 51），本包不重複；R8/R9 研究檔已另外推送（R9 commit c049d41），不在本包範圍
- 紙上帳戶：結餘 $549.50、可用 $549.50、已結算 180 注（19 贏 161 輸）、待結算 0；總盈虧 $-450.50（樣本仍細，未證明可盈利）
- 主力模型：stack-prior-0.14-0.78-2026-12-20-main（文獻先驗，未驗證）；賠率守衛：odds-guard-2026-12-22-v1，版本無變動

## 品質檢查（全部通過）
- snapshot ids unique: PASS（33602 rows 146927-180966）
- no oddsValue >=999 or <=0: PASS
- oddsRaw>=999 => missing_placeholder & null: PASS（placeholder rows 0）
- invalid/missing odds null (never EV): PASS（non-ok 0）
- modelVersion unchanged: PASS
- guardVersion unchanged: PASS
- corrections unchanged 119: PASS
- entryAnomalies 0: PASS
- bets entered strict T-5, stake10, EV>=8%, ST only, linked snapshot matches: PASS（30 bets）
- bankroll reconciles: PASS（{'available': 549.5, 'balance': 549.5, 'pendingCount': 0, 'pendingStake': 0, 'settledCount': 180, 'starting': 1000, 'totalProfit': -450.5, 'voidCount': 0, 'wonCount': 19}）
- shadow races 48 total, 11 new: PASS
- predictionRecords new 17: PASS
- raceSegments 59, 0 new: PASS
- hasMore all false at end: PASS
- snapshot id gaps noted, not backfilled: PASS（438 ids / 17 ranges，見上）

## 本包內容
- daily/2027-01-01/：daily_report.md、odds_snapshots.csv（33,602 行，本地完整檔）+ 6 個 part 檔（每 part 6,336 行、尾 part 1,922 行，推送用 part）、value_candidates.csv（30 行）、anomalies.csv（零新增，只有表頭）、ledger_delta.csv（30 注）、model_status.json、shadow_records.csv（141 行）、race_segments.csv（59 行完整主檔）
- latest/manifest.json、latest/daily_report.md、latest/model_status.json、audit/checksums.sha256、audit/change_log.csv、audit/file_locations.csv 已更新；原始舊檔不覆寫，audit/corrections.csv 無新增
- research_exports/feature_store_v2.csv.gz 維持 local_only，不推送
- 匯出方式：exportHandoff 唯讀（sinceSnapshotId=146926、sinceBetId=150、sincePredictionId=0，分頁至 hasMore 全 false），未呼叫 refresh，未改模型/T-5/注碼/帳本
- 推送成功後 watermark 先推進至快照 180966、投注 180；推送失敗唔推進
