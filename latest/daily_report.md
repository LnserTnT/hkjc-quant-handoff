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

## P0 樣本外驗證 v2（歷史特徵底庫，2026-12-23）

- 來源: hkjc-racing-db sqlite（112,906 行，2016-2026，9,091 場）+ tianxi-racing 原始存檔對照；兩 repo 無 LICENSE，僅內部研究
- 測試期 2024-2025（1,683 場，訓練 <=2022，2023 緩衝）
- 純市場 Log Loss 0.2378 / ROI -14.9%；ability-recon 0.2601 / -22.5%；Stacking 0.14/0.78 未調整 0.2398 / -12.5%
- 三者 ROI 全負，無模型證明可盈利；win_odds 疑似最終賠率非 T-5，市場佔便宜
- 詳見 research_exports/oos_report_v2_2026-12-23.md；feature_store_v2.csv.gz 本地保留未推送（binary）

## Stacking 係數重新估計（研究 only，2026-12-23，用戶批准執行）

- 訓練 <=2022（5,706 場）條件 logit MLE：beta1 ability-recon -0.0652 (SE 0.0272)、beta2 market 1.0861 (SE 0.0235)；先驗 0.14/0.78 被強烈拒絕，收縮過度
- 測試 2024-2025：估計版 Log Loss 0.2375（純市場 0.2378、先驗版 0.2398），高機會率組校準改善（45.9% vs 實際 47.2%），ROI -14.6% 仍負
- 正式模型冇改；估計版建議只作影子，等 T-5 快照 + 即時 v2 重估
- 詳見 research_exports/coefficient_estimation_2026-12-23.md

## 歷史深入分析 + T-5 模板（2026-12-23）

- Ablation: 上仗名次、騎師往績勝率最重要；練馬師/負磅/休息日數幾乎無增量
- 高機會率校準: 先驗 Stack >0.30 組低估 +8.3pp（測試期），收縮過度，沙田大過跑馬地
- 分組: 跑馬地難預測過沙田；ROI 絕大多數分組全負，無分組證明可盈利
- EV 警告: 先驗版 EV>0.30 候選 ROI -80.1%，高 EV 主要係被高估冷門
- T-5 驗證模板已試跑成功（1,683 場），50/100 場真快照即可用
- 詳見 research_exports/deep_analysis_2026-12-23.md

## Backtest 迭代（2026-12-23，有紀律時間分割）

- 無任何方向做到正 ROI
- 估計版/純市場 EV>=+8% 候選 0 注；先驗版 EV>=8% 測試期 4,561 注 ROI -41.0%，門檻愈高愈差
- 高機會率全買最接近打和（-14.9%），本質買熱門食抽水
- 特徵精簡 slim4 接近 full，ROI 無改善；位置池 NOT_COMPUTABLE；滾動窗口校準改善穩定但 ROI 每年全負
- 詳見 research_exports/backtest_iteration_2026-12-23.md

## 小規模假設測試（2026-12-23）

- 五假設無一可信正 ROI
- 冷門過濾改善 -41.0% 至 -24.6% 仍遠差過抽水；場地限定唔係出路；騎師近期代理變差唔採用
- p>0.25 熱門組 -12.6% 最接近打和；低頻嚴格組合 0 注不可驗證
- T-5 優先驗證: 極高EV冷門護欄標記、p>0.25 熱門影子對照
- 詳見 research_exports/hypothesis_tests_2026-12-23.md

## 第三輪假設測試（2026-12-23）

- 獨一前領馬子集訓練 +19.3%（1,409 注）、測試 +17.1%（435 注），但事後子集多重比較、2016 年驅動、逐年波動大、最終賠率非 T-5，未證明 edge
- 快步速利後上唔成立；同場地同距離、中等分歧比、濕地專家、降班全負
- 建議只列 T-5 影子優先觀察，唔改入帳規則
- 詳見 research_exports/hypothesis_tests_round3_2026-12-23.md

## 下一階段研究（2026-12-23，A五項指令第1/2/4項）

- 獨一前領嚴格驗證未通過：2023 獨立年 ROI -33.6%（217 注），所有期間 bootstrap 95% CI 跨 0，維持影子觀察，前瞻 >=200 場再判
- 保守下限 EV 過濾唔到冷門，唔建議採用
- 基本面 softmax 重建 Log Loss 0.2578，仍差過純市場 0.2378
- 第3項快照路徑賽後核對；第5項位置池暫緩涉及改正式規則，等用戶決定
- 詳見 research_exports/next_stage_2026-12-23.md
