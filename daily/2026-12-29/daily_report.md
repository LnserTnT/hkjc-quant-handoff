# 交接報告 2026-12-29（handoff 2026-12-29-001）

狀態：READY_FOR_REVIEW（每日自動交接，2026-12-29 增量；連同今日待推送的 audit-001、segmentation-001 及研究報告一併推送）
上一 handoff：2026-12-28-001（已推送，watermark 快照 123040、投注 128）

## 本次增量（2026-12-29，自上一包起）
- 新增快照：23,040 行（id 123041–146080，全部 2026-12-29 跑馬地 HV R1–R9；擷取 2026-12-29T07:42:56.612Z 至 2026-12-29T15:09:56.841Z；WIN 11,520、PLA 11,520；bucket：other 17,592、T-60 2,184、T-30 1,824、T-10 888、T-5 552）
- 賠率狀態：ok 23,040 行、missing 0、missing_placeholder 0（無 999 佔位）
- 新增投注：22 注（id 129–150；位置 16、獨贏 6、連贏／位置Q 0；R5 無入帳；每注固定 $10、EV ≥ +8%、開跑前 1.1–4.1 分鐘入帳）
- 投注結果：1 贏 21 輸，今日淨 $-168.50（唯一贏注 R4 位置「鵲橋飛昇」派彩 $51.50）
- 新增異常：0（修正紀錄仍為已知 119 筆，全部 missing_placeholder、修正值 null）
- 新增影子場次：9 場（108 匹凍結行，累計 37 場）；平均 Log Loss 正式 1.8480、純市場 1.7485、影子 1.7162（未修正定義，樣本仍細，不下結論；影子假設入帳 0 匹，獨一前領 R7、R8 兩匹均未勝出）
- 紙上帳戶：結餘 $731.00、可用 $731.00、已結算 150 注（18 贏 132 輸）、待結算 0；總盈虧 $-269.00（樣本仍細，未證明可盈利）
- 主力模型：stack-prior-0.14-0.78-2026-12-20-main（文獻先驗，未驗證）；賠率守衛：odds-guard-2026-12-22-v1，版本無變動

## 連同推送的今日待推送包（不重複計算為今日增量）
- daily/2026-12-29/audit-001/（2026-12-29-audit-001）及 daily/2026-12-29/segmentation-001/（2026-12-29-segmentation-001，classification-v1-2026-12-29）：今日日間整包、狀態 READY_FOR_REVIEW_PENDING_USER_PUSH_APPROVAL，隨本包推送；含更新的 audit/validate_schemas.py、audit/file_locations.csv、schemas/race_segments_schema.json
- research_exports/reports_md/（用戶 2026-12-29 批准推送俾 A 查看，見其 index.md）及 research_exports/segmentation/ 分類方案檔，隨本包推送
- research_exports/feature_store_v2.csv.gz 維持 local_only，不推送（歷史資料只作內部研究）

## 品質檢查（全部通過）
- snapshot ids unique & contiguous：PASS（23040 rows 123041-146080）
- no oddsValue >=999 or <=0：PASS
- oddsRaw>=999 => missing_placeholder & null：PASS（placeholder rows 0）
- invalid/missing odds null (never EV)：PASS（non-ok 0）
- hasMore all false at end：PASS
- modelVersion unchanged：PASS
- guardVersion unchanged：PASS
- corrections unchanged 119：PASS
- bets ids contiguous：PASS
- bets entered before off, T-5 window：PASS（[1.1, 2.1, 3, 3.1, 4.1]）
- bets entered_at < scheduled off (tz-aware)：PASS
- bets fixed10 EV>=8% valid odds：PASS
- bankroll reconciles：PASS（{'available': 731, 'balance': 731, 'pendingCount': 0, 'pendingStake': 0, 'settledCount': 150, 'starting': 1000, 'totalProfit': -269, 'voidCount': 0, 'wonCount': 18}）
- shadow new 9 races：PASS

## 本包內容
- daily/2026-12-29/：daily_report.md、odds_snapshots.csv（23,040 行，完整檔本地保留）及 odds_snapshots_part01–04.csv（推送分檔）、value_candidates.csv（22 行）、anomalies.csv（零新增，只有表頭）、ledger_delta.csv（22 注）、model_status.json、shadow_records.csv（108 行）
- latest/manifest.json、latest/daily_report.md、latest/model_status.json、audit/checksums.sha256、audit/change_log.csv、audit/file_locations.csv 已更新；原始舊檔不覆寫，audit/corrections.csv 無新增
- 匯出方式：exportHandoff 唯讀分頁（sinceSnapshotId=123040 起 5 頁至 146080、sinceBetId=128，hasMore 最終皆 false），未呼叫 refresh，未改模型/T-5/注碼/帳本
- 推送成功後 watermark 先推進至快照 146080、投注 150；推送失敗唔推進
