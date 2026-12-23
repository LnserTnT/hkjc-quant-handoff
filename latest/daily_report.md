# 交接報告 2026-12-23（handoff 2026-12-23-001）

狀態：READY_FOR_REVIEW（每日自動交接，2026-12-23 跑馬地賽日增量）
上一 handoff：2026-12-22-015；watermark 起點：快照 864、投注 56

## 本次增量
- 新增快照：25,344 行（id 865–26208，全部 2026-12-23 跑馬地 WIN/PLA 各 12,672 行；bucket：other 19,080、T-60 2,544、T-30 2,016、T-10 1,008、T-5 696）
- 新增投注：26 注（id 57–82，全部 provisional_fixed10_ev8_t5_2026-12-23、每注固定 $10、嚴格 T-5 內入帳；PLA 23 注、WIN 3 注；2 贏 24 輸，盈虧 $-179.50）
- 新增異常：0（修正紀錄仍為已知 119 筆，全部 missing_placeholder、修正值 null；本次快照 oddsStatus 全部 ok）
- 紙上帳戶：結餘 $954.50、可用 $954.50、已結算 82 注（10 贏 72 輸）、待結算 0；總盈虧 $-45.50（樣本仍細，未證明可盈利）
- 主力模型：stack-prior-0.14-0.78-2026-12-20-main（文獻先驗，未驗證）；賠率守衛：odds-guard-2026-12-22-v1，版本無變動

## 品質檢查（全部通過）
- snapshot ids unique & contiguous increment：PASS（25344 rows id 865-26208）
- no oddsValue >=999 or <=0：PASS（violations 0）
- oddsRaw>=999 => missing_placeholder & oddsValue null：PASS（violations 0; raw>=999 total 0）
- invalid odds not in EV (all new bets valid odds)：PASS（26 bets）
- bets entered before off, strict T-5：PASS（minutesBeforeOff 0.1-4.1）
- bets fixed $10 & EV>=+8%：PASS（min EV 8.0014%）
- modelVersion unchanged：PASS（stack-prior-0.14-0.78-2026-12-20-main）
- guardVersion unchanged：PASS（odds-guard-2026-12-22-v1）
- bankroll reconciles：PASS（1134 + (-179.5) = 954.5; settled 82）
- corrections unchanged 119 resolved：PASS（119）

## T-5 影子對照（9 場，只記錄不改入帳）
- 平均 Log Loss（越低越準）：正式 2.0758、純市場 2.0232、影子估計版 2.0091；9 場樣本極細，不作結論
- 影子 EV>=+8% 假設入帳：0 匹（shadowWouldEnter 全場合計 0）
- 獨一前領：R5 11 號（frontCount=1），該場頭馬 6 號，未命中；其餘場次 frontCount：R1=0、R2=0、R3=0、R4=0、R5=1、R6=2、R7=2、R8=0、R9=0
- 逐匹明細見 daily/2026-12-23/shadow_records.csv（108 行）

## 本包內容
- daily/2026-12-23/：daily_report.md、odds_snapshots.csv、value_candidates.csv（26 注已入帳候選）、anomalies.csv（零新增，只有表頭）、ledger_delta.csv、model_status.json、shadow_records.csv
- latest/manifest.json、latest/daily_report.md、latest/model_status.json、audit/checksums.sha256、audit/change_log.csv 已更新；原始舊檔不覆寫，audit/corrections.csv 無新增
- 匯出方式：exportHandoff 唯讀分頁（sinceSnapshotId=864、sinceBetId=56，6 頁攞齊），未呼叫 refresh，未改模型/T-5/注碼/帳本

## 推送分檔說明（odds_snapshots）
- 完整 odds_snapshots.csv（25,344 行，SHA-256 478e6f5e1cfa8e6f179061694246bd357d9834f4d533e8a7a482ee92cb46c3ea）因 GitHub MCP push 單次請求上限（HTTP 413，單檔 5.4MB 已實測被拒）未能原檔推送，保留本地。
- repo 內改放 4 個 part 檔（各含表頭）：odds_snapshots_part01.csv（6,336 行，id 865–7200）、odds_snapshots_part02.csv（6,336 行，id 7201–13536）、odds_snapshots_part03.csv（6,336 行，id 13537–19872）、odds_snapshots_part04.csv（6,336 行，id 19873–26208）。
- 合併方式：保留 part01 表頭，依序接上 part02–04 去表頭內容，即還原完整檔（已驗證逐行一致）。
- manifest/checksums 只列 repo 內實際存在的 part 檔；完整檔雜湊如上。
