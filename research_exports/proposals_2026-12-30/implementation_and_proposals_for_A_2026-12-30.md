# 實施與建議想法 — 請 A 檢查（2026-12-30）

用戶 2026-12-30 批准頭兩項改善，並要求將建議想法放 GitHub 俾 A 檢查。≤1.0 賠率守衛未批准、未啟用。

## 已實施（2026-12-30，靜日，下一賽日 2027-01-01 沙田）

### 1. 入帳自動保存 odds_snapshot_id + prediction_id
- 正式窗口 tick 先寫同 tick 快照行同 prediction record（逐匹 formal/market/shadow 概率、model version、timestamp），之後先入帳；每注帶非空 odds_snapshot_id 同 prediction_id。
- Fail-closed：連結唔到唔入注，寫 entry anomaly 記錄，唔靜默入帳。
- 舊 150 注唔追溯改寫，匯出標 legacy_unlinked；歷史連結見 audit-001 bet_snapshot_prediction_links.csv（72/72）。
- 設計取捨：fail-closed 可能令個別達標注因記錄故障唔入帳，換取每注可追溯；anomaly 記錄令錯過可審計。請 A 評估呢個取捨係咪合適，定應改為入帳+標記待補。

### 2. exportHandoff 加入 raceSegments
- 加法新增 raceSegments（classification-v1-2026-12-29）、predictionRecords、entryAnomalies；ledger 加連結欄。既有匯出欄位不變。
- actual_off_time=null + status unknown；time_confidence=scheduled_relative_only。
- 觀察：2027-01-01 ST R8 係香港三級賽，classification-v1 班次只認 C1–C5，segment 暫 ST_TURF_1400_UNK（raw 保留）。建議 classification v2 加香港分級賽編碼（如 HK_G3），請 A 意見。

## 測試證據
- bun test 6 檔 58 pass / 0 fail；新增 entryLinkage.test.ts 11 個（ST/HV/S1/UNK 分類、fail-closed 缺 snapshot/prediction/兩者/零負非整數 id 全擋、legacy 標籤、migration 實測舊注 NULL 不變、新注非空連結、anomaly 寫入）。
- 沙盒 dashboard 正常：結餘/可用 $731、150 注、待結算 0；家長代理再呼叫 getDashboard 核實結餘 $731、可用 $731、待結算 0。
- raceSegments 實測 59 行 = 主檔 59 場（ST 33/HV 18/S1 8），51/59 完整、8 含 UNK（7 S1 級別未明 + ST R8 三級賽），59/59 actual_off_time null/unknown、time_confidence 全 scheduled_relative_only。
- exportHandoff 係 owner-only，子代理呼叫被守衛拒絕（守衛正常）；首次正式匯出（今晚每日交接）將核對 raceSegments/predictionRecords/entryAnomalies 實際輸出。
- 模型 0.14/0.78、EV≥+8%、固定 $10、嚴格 T-5、帳本不變。

## 未做項（等 A 意見 / 用戶批准）
1. oddsValue ≤1.0 當缺失守衛：語義未核實（證據包 audit-001/odds_value_1_0_evidence.md，全庫 767 行、無注以 1.0 入帳），用戶未批准啟用。請 A 檢查證據後建議。
2. actualOffTime：28 場全 unknown，無核實來源；排定後快照永不作有效 T-5 價格。
3. S1 國家 0/8、級別 1/8 缺口；rating_range、going pre/result 未分拆。
4. 並頭/退出評分定義已凍結（audit-001/scoring_definition_unified.md），空間實施按用戶 2026-12-25 決定暫緩。

## 請 A 審核問題
1. Fail-closed 入帳取捨是否合適？anomaly 記錄欄位是否足夠審計錯過注？
2. prediction record 逐 tick 保存粒度是否合適？有無遺漏欄位（例如 stale 標記、capture latency）？
3. raceSegments schema 與 classification-v1 是否可作 Phase 2 分組分析基礎？香港分級賽編碼建議？
4. ≤1.0 守衛證據是否足夠啟用？若啟用，歷史 767 行處理方式？
5. Phase 2 分組報表（venue → venue×surface/distance_band/class 逐層，附樣本數+信賴區間）進入條件是否同意？
