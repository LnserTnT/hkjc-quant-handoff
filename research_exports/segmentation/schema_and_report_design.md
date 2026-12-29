# Schema 變更建議＋分組報表設計（2026-12-29，方案未實施）

## A. 新增欄位／schema 建議（全部附加式，唔覆寫原始資料）

### A1. 賽事主檔 races_segment（新表，一場一行，Phase 1 實施時建立）
`race_id, meeting_date, venue_code, race_no, s1_country, s1_course, surface, surface_raw, distance_m, distance_band, class_code_hk, s1_grade_code, s1_grade_raw, rating_range_raw, pre_race_going, result_going, race_type, race_segment_id, scheduled_off_time, actual_off_time, actual_off_time_status(verified|unknown), actual_off_time_source, classification_version, classified_at, classification_source, audit_note`
- 來源優先：空間賽事主檔匯出（待唯讀核實欄位完整性）＞官方賽果頁（授權閘門內樣本）＞人工核實標記。唔猜測，缺=UNK/NULL。
- 回填舊 37 場即時賽事＋未來每場自動分類；歷史特徵庫只加 venue×distance_band 衍生欄（附加檔，唔改原檔），class/surface 保持 UNKNOWN 直至有合法來源。

### A2. 快照／帳本／影子附加欄（衍生視圖或附加 CSV，原始檔不動）
- odds_snapshots 衍生：`race_segment_id, time_confidence, post_scheduled_flag(timeToOffSeconds<0), t5_eligible_scheduled(0<=t<=300)`
- ledger 衍生：`race_segment_id, venue_code, distance_band, class_or_grade`（經 race_id 連接主檔）
- shadow 衍生：同上，令 LogLoss/Brier 可分組。
- 每批分類產出 audit：`classification_audit.csv`（race_id、欄位、舊值、新值、來源、版本、時間），可重跑、可還原。

### A3. 交接包建議（等 A 任務完成後協調，唔自行改 manifest）
新增 `race_segments.csv` 入 daily 包；manifest 加 classification_version 與各 venue 場數；schema 升版須 A 審核＋用戶批准推送。

## B. 分組績效報表設計

### B1. 分層原則
逐層睇，唔全交叉：L0 全體 → L1 venue(ST/HV/S1) → L2 venue×surface、venue×distance_band、venue×class/grade（各自獨立表）→ L3 兩維交叉（只限樣本達標組合）。pool（WIN/PLA）同 time_confidence 作篩選器，唔同 segment 混。
每組必附：場數、凍結匹數、注數；**樣本標示**：場數<50 或注數<30 標「樣本不足，不下結論」；50–199 場「診斷級」；≥200 場「可談校準」。

### B2. 指標（每組一行）
賽事數、出賽/凍結匹數、正式注數、勝出數、勝率（附 Wilson 95% CI）、平均賠率、LogLoss（主力/市場/影子分開）、Brier（定義固定：每匹行平均，跨系統換算註明）、校準偏差（預測-實際，熱門/冷門分帶）、ROI（附 bootstrap 95% CI，按賽事日重抽）、累計盈虧、Max Drawdown、市場基準 ROI（同注單用市場概率假設）、模型 ROI、EV 分帶命中。
- ROI/勝率 CI 跨 0/打和線一律標「未證明」；短期高 ROI 組別加多重比較警告。
- 舊規則期注（legacy）與暫定規則注分開列，唔混算；S1 永遠獨立成組，唔入本地合計結論（合計只作帳本對數）。

### B3. 產出格式
`segment_report_YYYY-MM-DD.csv`（機讀）＋`.md`（人讀，結論先行）；每期註明資料截止、分類版本、time_confidence 分布、未分類場數。Phase 2 先用現有 28 場已跑＋歷史特徵庫（venue×distance_band）出首版，標明樣本限制。
