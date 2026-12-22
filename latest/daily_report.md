# 交接報告 2026-12-22（handoff 2026-12-22-005）

狀態：READY_FOR_REVIEW（每日自動交接，零增量）

## 本次增量
- 上一 handoff：2026-12-22-004；watermark：快照 864、投注 56
- 新增快照：0；新增投注：0；新增異常：0（修正紀錄仍為已知 119 筆，全部 missing_placeholder、修正值 null）
- 紙上帳戶：結餘 $1,134、可用 $1,134、已結算 56 注（8 贏 48 輸）、待結算 0
- 主力模型：stack-prior-0.14-0.78-2026-12-20-main（文獻先驗，未驗證）；賠率守衛：odds-guard-2026-12-22-v1，版本無變動

## 品質檢查（全部通過）
- odds>=999 必須 missing_placeholder 且 odds_value 為空：基準 864 行違規 0，placeholder 119 行
- 無效賠率不入 EV：value_candidates 25 個預覽賠率全部有效；本次無新增候選／投注
- 快照 id 無重複（864 個唯一）；投注 entered_at 全部早於開跑
- bankroll 與 ledger 一致：56 筆、利潤 +$134、結餘 $1,134
- modelVersion 無故變動：無

## 本包內容
- daily/2026-12-22/handoff-005/：零增量 odds_snapshots.csv、value_candidates.csv、anomalies.csv、ledger_delta.csv（只有表頭）、model_status.json、daily_report.md
- 今日基準包 daily/2026-12-22/ 原始檔保留不覆寫；latest/manifest.json 與 latest/daily_report.md 更新至 005
- 下一賽日：2026-12-23 跑馬地 9 場（18:40–22:50），T-5 入帳照舊

## 暫定入帳規則生效（2026-12-23 02:31 HKT，用戶批准）

- entry_policy_version: provisional_fixed10_ev8_t5_2026-12-23
- 每注固定 $10；獨贏/位置 EV >= +8% 先入帳；嚴格 T-5；連贏/位置Q 保守門檻不變
- 舊 56 注唔追溯，新注分開統計；帳本 $1,134 / 已結算 56 / 待結算 0
- 測試: bun test entryPolicy+oddsGuard 21 pass / 0 fail / 136 expect
