# Phase 1 分類實施報告（2026-12-29 segmentation-001）

狀態：本地完成，**未推送**，等用戶批准。模型／EV 門檻／注碼／T-5／帳本零改動；原始快照／帳本零覆寫（全部附加檔）。

## 空間賽事主檔唯讀核實（getdashboard，2026-12-29 夜馬進行中）
- meetings 5 個、48 場（ST 22＝12-20 11＋12-26 11；HV 18＝12-23 9＋12-29 9；S1 8＝12-27）。
- 每場欄位：name、track（草地／全天候跑道／泥地）、course（賽道或 S1 賽馬場名）、distance、going（單一值，無 pre/result 分拆）、raceClass（香港班次；S1 多數空白、僅 R7 一級賽）、postTime、status、places。
- **主檔無**：S1 國家、rating_range、獨立 race_type、actualOffTime。唔猜測，標 UNK/UNKNOWN/unknown。

## 分類覆蓋（classification-v1-2026-12-29）
- 48/48：venue、surface、distance_m＋band、going_code、s1_course（8/8）。
- 香港班次 40/40；S1 級別 1/8（G1），其餘 7 場 unresolved；S1 國家 0/8 unresolved。
- race_type 43/48（由賽名「讓賽／新馬」確定性映射，其餘 UNKNOWN）。
- 完整 segment（無 UNK）41/48；S1 7 場 segment 含 UNK（級別缺）。
- 回填連結：帳本 128/128 注、影子 374/374 行、快照 122,746/122,746 行（37 場）全部連結 race_segment_id；unresolved 0。
- 時間：全部 scheduled_relative_only；actual_off_time 空＋status unknown；負 timeToOff 2,658 行保留，嚴格 T-5 窗（0–300 秒）1,682 行，bucket 唔作準。

## 檔案
race_segments.csv（48）、classification_audit.csv（336）、ledger_segment_links.csv（128）、shadow_segment_links.csv（374）、snapshot_segment_coverage.csv（37）、race_master_source_evidence.json、coverage_stats.json、build_phase1.py、space_export_change_spec.md、manifest.json；schemas/race_segments_schema.json；audit/validate_schemas.py 已加 race_segments 檢查＋多 package manifest override。

## 未做／BLOCKED
- 空間 exportHandoff 前瞻擴充：今晚賽事進行中唔改空間程式（避免影響 T-5 入帳／結算），規格見 space_export_change_spec.md，賽後經用戶批准實施，屆時新場自動分類。
- S1 國家／級別、rating_range、going pre/result 分拆、actualOffTime：主檔無來源，交 A／待合法來源，唔推測。
- 推送：等用戶批准（paths-file 已備）。
