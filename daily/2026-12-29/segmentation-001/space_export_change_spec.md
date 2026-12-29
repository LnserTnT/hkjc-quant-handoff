# 空間 exportHandoff 前瞻擴充規格（賽後實施，須用戶批准）

只加法：exportHandoff 回傳新增 `raceSegments` 陣列（每場一行，欄位同 schemas/race_segments_schema.json），由既有 meetings/races 主檔衍生，分類規則 classification-v1-2026-12-29（surface 草地=TURF/全天候跑道=AW/泥地=DIRT；班次一至五班=C1–C5；S1 一/二/三級賽=G1/G2/G3 其餘 UNKNOWN；distance_band 1000–1200/1400–1650/1800–2000/2200+；segment={venue}_{surface}_{distance}_{class_or_grade}，缺=UNK）。
actual_off_time 保持 null＋status unknown 直至有核實來源；time_confidence=scheduled_relative_only。
禁止改動：入帳路徑、模型、EV 門檻、注碼、結算、既有匯出欄位。實施後實測 exportHandoff raceSegments 行數＝主檔場數、getdashboard 正常、帳本不變。
