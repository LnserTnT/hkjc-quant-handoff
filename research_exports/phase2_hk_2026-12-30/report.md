# 下一階段報告：香港核心分類與 Phase 2 分組分析（2026-12-30）

依據用戶與 A 討論結論。無改模型權重（0.14/0.78）、EV 門檻（≥+8%）、注碼（固定 $10）、T-5 規則、正式帳本；無刪歷史資料；修正只加新檔，audit trail 見 `build_phase2.py` 及各 CSV。

## 已完成

1. **歷史 72 注**：全部保留及快照連結保留；52 注 prediction 晚入帳一 tick 只記錄時間差，不重建、不將事後 prediction 稱為入帳當刻預測。同類事件原則已記錄：保留原始、保留可確認連結、記錄異常及時間差、不刪不推測。
2. **未來連結**：2026-12-30 已實施入帳自動保存 odds_snapshot_id/prediction_id，失敗 fail-closed 寫 anomaly（見 proposals_2026-12-30）。本次無再改入帳路徑。
3. **香港核心口徑**：ST/HV 為核心；S1 繼續收集分類，不混算核心 ROI/盈虧/模型表現。現有帳本 150 注含 2026-12-27 S1 8 注（+$143.50），按不改正式帳本不追溯剔除，報表分列：香港核心 142 注盈虧 -$412.50（注額 $1,460，ROI -28.25%）；S1 歷史 8 注 +$143.50；合計 -$269.00，結餘 $731.00 一致。**未來 S1 不入帳屬入帳規則變更，本次未自行改空間邏輯，待用戶批准方案後實施。**
4. **香港分類 v2**（`race_classification_v2.csv`，48 場）：ST 22/HV 18/S1 8；香港 40 場 surface（TURF/AW）、精確途程+band、C2–C5、going、WIN/PLACE 池齊全；新增 `hk_grade_code`（HK_G1/G2/G3 由一/二/三級賽映射，與 C1–C5 分開）及 `hk_category`（分級 > Maiden > 班次）。本批香港賽事無分級賽/Maiden 實例（未來 2027-01-01 ST R8 三級賽將標 HK_G3）；規則已就緒。S1 國家 0/8、級別 1/8 維持 unresolved，不推測。
5. **294 行未連結**（`unmatched_294_explanation.csv`）：id 26503–26796，檔案位於 `daily/2026-12-25/handoff-002/odds_snapshots.csv` 巢狀目錄，分類覆蓋掃描只配 `daily/*/odds_snapshots.csv` 故漏計。294 行 raceId 全有、屬 2026-12-26 ST 11 場、主檔齊全，**非缺 race ID/主檔**；原始保留，現計為可連結，掃描應改 `daily/**/odds_snapshots.csv`。全庫快照 146,080 行 id 1–146080 連續。
6. **48 vs 59 場口徑**：48 場 = 截至 2026-12-29 分類回填（ST 22 含 12-20/12-26、HV 18 含 12-23/12-29、S1 8，全部已完成）；59 場 = 2026-12-30 空間主檔即時載入（ST 33/HV 18/S1 8），多出 11 場為 2027-01-01 沙田未來賽事。模型樣本只計已完成且有凍結記錄者：影子 37 場（HK 29：ST 11/HV 18；S1 8），未來賽事不入樣本。報表分列 races_classified 與 races_frozen_scored。
7. **oddsValue=1.0**（`odds_value_1_0_followup.csv`）：全庫現 846 行（audit 時 767 行，12-29 HV 新增 79 行），全 status ok、以 PLACE 池為主；原始保留、標 UNVERIFIED，不改 missing、不假設語義、不作可靠 EV 證據。後續證據：持續出現於新賽日，建議下次擷取保留原始回應片段核實（待批准改擷取記錄方式）。
8. **Phase 2 香港分組報表**（`phase2_hk_group_report.csv`）：按 venue → surface → distance_band → category → cross 分層，含場數/凍結匹數/注數/勝出/平均賠率/LogLoss（正式 vs 市場）/Brier/注額/盈虧/ROI/Max Drawdown/95% CI/小樣本標示。重點（全部 SMALL_SAMPLE，只觀察）：HK 核心 LogLoss 正式 2.1153 vs 市場 2.0765（29 場）；ST 2.3662 vs 2.3885（11 場）、HV 1.9619 vs 1.8859（18 場）；ST ROI -6.58%（94 注，CI 跨 0）、HV ROI -72.5%（48 注）。歷史特徵庫 venue×distance 聚合見 `historical_venue_distance_band.csv`（只 venue+distance，無班次/surface/going，win_odds 疑似最終賠率，第三方衍生只出聚合）。

## 未完成 / 待批准
- 未來 S1 不入帳：規則變更方案待用戶批准，未改空間。
- HK 分級賽/Maiden 實例驗證：待 2027-01-01 賽日主檔核實 HK_G3 標示。
- oddsValue=1.0 原始回應保留：待批准。
- actualOffTime 仍 unknown；time_confidence 全 scheduled_relative_only。
- Phase 3 walk-forward：樣本未足（HK 凍結 29 場），未開始。

## 測試
`build_phase2.py` 實測：snapshots_total=146080、odds1_rows=846、ledger=150（HK 142/S1 8）、HK 盈虧 -412.5 + S1 143.5 = -269.0 對帳結餘 $731。原始檔零覆寫。
