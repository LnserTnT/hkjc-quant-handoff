# 賽事分類及分組分析：資料審查與實施方案（2026-12-29）

狀態：**Phase 1 前審查／方案，未實施**。本文件只讀審查本地交接包、歷史研究檔；無改模型權重、EV 門檻、注碼、帳本、原始資料，無推送 GitHub。等用戶與 A 檢查後才入下一階段。

配套檔：`classification_dictionary.csv`（標準化字典）、`schema_and_report_design.md`（schema 變更建議＋分組報表設計）、`phase3_test_plan.md`（模型驗證計劃）。

---

## 0. 結論先行

1. **現有即時資料（交接包）只有 venue＋pool 可靠分類**：快照 122,746 行、37 場（ST 11／HV 9 已跑＋9 預覽／S1 8），venueCode、pool 100% 有值；但 surface、distance、class、going、race_type、S1 國家／賽馬場／當地級別**全部不在匯出欄位內**，現階段無法由交接包分類，須由空間賽事主檔補匯出或新增欄位（見 schema 建議）。
2. **歷史特徵庫（2016–2026，內部研究）有 venue＋distance**：110,986 行／9,090 場，ST 5,522 場、HV 3,568 場；distance 缺失 462 場（5.1%）；無 class／surface／going 欄位。官方 24 場樣本（phase1）則 class／distance／going／track 齊全，證明官方賽果頁可取得這些欄位，但全量歷史仍受授權閘門限制。
3. **S1 與本地差異已可見但樣本極細**：S1 只有 8 場、119 匹凍結行、8 注（+$143.50）；ST 11 場 94 注（-$64.50，含舊規則期）、HV 9 場 26 注（-$179.50）。三組不可混算結論，亦不可用 S1 8 注判優勢。
4. **race_segment_id 只作標識／篩選，唔係獨立模型單位**；分析分層逐層睇：venue → venue×surface → venue×distance_band → venue×class，唔一開始全交叉。每組附樣本數＋信賴區間，樣本不足標示唔下結論。
5. **時間可信度**：現有快照全部只有 scheduledOffTime，無 actualOffTime 欄位，故現有 122,746 行全屬 `scheduled_relative_only`（實際開跑時間未確認）；負 timeToOffSeconds 2,658 行保留唔刪，但不可作 T-5 證據。

---

## 1. 現有資料可用分類欄位清單（已驗證事實）

### 1.1 即時交接包（daily/2026-12-22 至 12-28，本地檔實測）

| 檔 | 行數 | 分類相關欄位 | 缺口 |
|---|---|---|---|
| odds_snapshots.csv（各日合計） | 122,746（id 唯一 122,746） | raceId（如 2026-12-27_S1_R1）、meetingDate、venueCode（ST/HV/S1）、raceNo、pool（WIN/PLA 各 61,373）、scheduledOffTime、timeToOffSeconds、snapshotBucket、oddsStatus、dataStatus（ok 118,839／missing 3,013／stale 894） | 無 surface、distance_m、class、going、race_type、actualOffTime、S1 國家／賽馬場／級別 |
| ledger_delta.csv（合計） | 128 注 | meetingDate、venueName（沙田/跑馬地/S1）、raceNo、pool（PLA 109／WIN 19）、stake/odds/ev/modelProb/marketProb、entry_policy_version、legacy_entry | 無 race_segment、distance、class、odds_snapshot_id（A 另一任務處理中） |
| shadow_records.csv（12-23/26/27） | 374 行（HV 108／ST 147／S1 119） | meetingDate、venueCode、raceNo、postTime、recordedAt、winnerNo、三者概率/EV/LogLoss | 同上無賽事屬性；winnerNo 並頭只計第一匹（已知缺口，用戶決定暫不修） |
| value_candidates.csv | 97 行 | raceNo、market、odds_snapshot_id、tier | 無 venue/segment（靠日期檔名推斷，脆弱） |

### 1.2 歷史資料

| 來源 | 規模 | 有 | 無 |
|---|---|---|---|
| feature_store_v2（第三方衍生，內部研究、唔外推） | 110,986 行／9,090 場，2016-01-01–2026-12-20 | date、venue（沙田/跑馬地）、distance_m、draw、win_odds（疑似最終賠率）、win/place 標籤 | class、surface、going、race_type、S1（全本地）、實際開跑時間 |
| phase1 官方 24 場樣本 | races 24／runners 304 | racecourse_code、race_class_raw、distance_m、going、track_type（TURF/AWT）、rail_course、rating_range | post_time 全缺、weather 全缺 |

推測（未驗證）：空間內部賽事主檔應有 distance/class/surface/going（介面有顯示排位），只是 exportHandoff 未匯出；須由空間唯讀核實後確認，唔可假設。

---

## 2. 標準化分類字典及 race_segment_id 規則（建議）

完整字典見 `classification_dictionary.csv`。要點：

- **venue_code**：`ST` 沙田／`HV` 跑馬地／`S1` 海外轉播。S1 另加 `s1_country`（ISO 3166 alpha-2）、`s1_course`（賽馬場英文名 slug）、`s1_grade_raw`（當地級別原文，如 G1/G2/Listed/Handicap/條件賽），保留原文＋標準化兩欄。
- **surface**：`TURF`／`AW`（全天候；官方樣本寫 AWT，統一映射 AW 並保留 raw）／海外其他（`DIRT`、`SYNTHETIC` 等按原文映射，未知 `UNKNOWN`）。
- **distance_m**：保留精確整數；`distance_band` 分析分組（見 §4 分布檢視）：`SPRINT_1000_1200`／`MILE_1400_1650`／`MIDDLE_1800_2000`／`LONG_2200P`／`OTHER`（如 1300、1700、2400 等界外值入 OTHER 並保留精確值，唔強行併入）。
- **class_code（香港）**：`C1`–`C5`／`MAIDEN`（新馬）／`GRIFFIN`／`SPECIAL`（特別賽事）／`UNKNOWN`；另保留 `rating_range_raw`。S1 唔套香港班次，用 `s1_grade_code`：`G1/G2/G3/LISTED/HANDICAP/CONDITIONS/MAIDEN/UNKNOWN`。
- **going_code**：保留 raw（如 GOOD TO FIRM），標準化大寫去空格；分 pre_race_going／result_going（沿用 A 第二階段決定）。
- **race_type**：`HANDICAP`／`CONDITIONS`／`MAIDEN`／`SPECIAL`／`UNKNOWN`（與 class 分開，唔混）。
- **pool**：`WIN`／`PLA`（現行；PLA 與 PLACE 統一映射並保留 raw）／`QIN` 連贏／`QPL` 位置Q（未來）。
- **time_confidence**：`verified_pre_off`／`scheduled_relative_only`／`actual_time_unknown`（定義見 §5）。
- **race_segment_id**：`{venue}_{surface}_{distance_m}_{class_or_grade}`，例 `ST_TURF_1200_C3`、`ST_AW_1650_C4`、`HV_TURF_1650_C3`、`S1_TURF_1600_G2`；S1 完整版加國家賽馬場前綴於獨立欄位，segment 本身保持短。缺欄位用 `UNK` 佔位（如 `HV_UNK_UNK_UNK`），唔猜測。segment 只作標識／篩選／分組鍵，唔係模型單位；原始欄位全部保留。

---

## 3. 舊資料可分類比例（實測）

| 資料集 | venue | pool | surface | distance | class/grade | going | 完整 segment |
|---|---|---|---|---|---|---|---|
| 即時快照 122,746 行 | 100% | 100% | 0% | 0% | 0% | 0% | 0%（缺賽事屬性） |
| 帳本 128 注 | 100%（venueName 映射） | 100% | 0% | 0% | 0% | 0% | 0% |
| 影子 374 行 | 100% | n/a（WIN） | 0% | 0% | 0% | 0% | 0% |
| 歷史特徵庫 9,090 場 | 100% | n/a | 0% | 94.9%（缺 462 場） | 0% | 0% | 0%（只可 venue×distance_band） |
| 官方樣本 24 場 | 100% | 100% | 100% | 100% | 100% | 100% | 100% |

無法分類紀錄：即時資料唔係「紀錄壞」，係匯出缺欄位——補匯出賽事主檔後，37 場（連今晚 HV 9 場）應可全部分類（待核實空間主檔完整性）。歷史特徵庫 462 場 distance 缺失保留標 `distance_unknown`，唔刪唔猜。

---

## 4. 分布（實測）

### 4.1 ST／HV／S1（即時，前瞻樣本）

| venue | 場數 | 快照行 | 影子凍結行（匹） | 正式注 | 注盈虧 |
|---|---|---|---|---|---|
| ST 沙田 | 11（12-26） | 38,062 | 147 | 94（含舊規則期注） | -$64.50 |
| HV 跑馬地 | 9 已跑（12-23）＋9 預覽（12-29，216 行） | 26,424 | 108 | 26 | -$179.50 |
| S1 海外 | 8（12-27） | 58,260 | 119 | 8 | +$143.50 |

注意：快照行數受輪詢時長影響（S1 全日擷取行數最多），唔代表樣本質素；有效樣本單位係「場」同「凍結匹數」。
T-5 窗口（0–300 秒，scheduled 相對）快照行：ST 752／HV 480／S1 450。負 timeToOff：HV 1,272／ST 1,210／S1 176（保留，見 §5）。

### 4.2 歷史分布（特徵庫 9,090 場，2016–2026）

- venue：ST 5,522 場（60.7%）／HV 3,568 場（39.3%）；無 S1。
- distance（場）：1000m 867／1200m 3,324／1400m 1,428／1600m 583／1650m 1,483／1800m 638／2000m 168／2200m 136／2400m 1／缺失 462。
- **分組界線檢視**：用戶初步界線大致合適，但 1650m（HV 主力途程，1,483 場）落在「1400–1600 一哩」之外，必須納入，建議一哩組改 **1400–1650**；2200+ 只有 137 場（1.5%），長途組樣本薄，報表須標示；2000m 168 場併入中距離合理。建議 band：1000–1200（4,191 場）／1400–1650（3,494）／1800–2000（806）／2200+（137）／unknown（462）。精確 distance_m 永遠保留，band 只作分析。
- class／surface／going：特徵庫無欄位，分布**查唔到**，唔估算。官方 24 場樣本（分層抽樣，唔代表母體）：TURF 21／AWT 3；Class 2–5 分別 4/4/11/5；going GOOD 14／GOOD TO FIRM 10。

---

## 5. 時間可信度（建議落實方式）

- `verified_pre_off`：有可靠證據快照喺實際開跑前取得（actualOffTime 有來源證據且 oddsTimestamp < actualOffTime）。
- `scheduled_relative_only`：只有 scheduledOffTime，timeToOffSeconds 以排定時間計。**現有全部 122,746 行屬此類**。
- `actual_time_unknown`：連排定時間都不可靠或缺失（現有 0 行；歷史特徵庫無時間欄位，屬此類，唔可用作 T-5 證據）。
- scheduled_off_time 與 actual_off_time 分開存；actual 未確認 = NULL＋`actual_off_time_status=unknown`，唔用排定時間冒充。
- 負 timeToOffSeconds 2,658 行：可能係延遲開跑、賽後輪詢或排定時間誤差，保留並標 `post_scheduled`，唔判定無效、唔刪；但 T-5 正式資格只認 0≤timeToOffSeconds≤300 且（未來）actual 證據，bucket 標籤唔作準（Track C 已證 bucket 非嚴格窗）。
- 舊資料可用於歷史分析，報表必須顯示 time_confidence 分布，唔同可信度唔混算 T-5 成績。

---

## 6. 三層架構（研究方向，唔即改模型）

- **L1 Global**：現行主力 stack-prior-0.14-0.78 ＋市場基準＋實力 v2 作比較基準，唔動權重。
- **L2 Group Calibration**：按 venue（先）、再 venue×surface／distance_band／class 逐層，檢查校準偏差（預測 vs 實際分帶、LogLoss/Brier 差、熱門/冷門偏差方向）；樣本門檻（建議：組別 ≥200 場先談校準參數，50–200 只報診斷，<50 只列樣本數）達標先研究分組校準（溫度/截距級，唔拆權重）。
- **L3 Hierarchical／Partial Pooling**：分層條件 logit，組別係數向全球均值收縮（shrinkage 強度由組內樣本同組間方差決定）；S1 因市場結構唔同，優先研究獨立截距/校準而非獨立模型。實施前須 Phase 3 walk-forward OOS 證據＋用戶批准。
- 待測試假設（唔係事實）：S1 市場效率/抽水結構與本地唔同令 EV 分布唔同；HV 1650m 與 ST 1600m 校準偏差唔同；AW 與 TURF 偏差唔同。全部要用分組報表＋OOS 驗證，唔可憑 8 場 S1 下結論。

---

## 7. 交付對照（用戶首輪 8 項）

1. 可用分類欄位清單 → §1。 2. 字典＋segment 規則 → §2＋`classification_dictionary.csv`。
3. 可分類比例／無法分類 → §3。 4. ST/HV/S1 分布 → §4.1。 5. 班次/途程/場地分布 → §4.2（class/surface 全量查唔到已明示）。
6. 分組報表設計 → `schema_and_report_design.md`。 7. 新增欄位/schema 建議 → 同檔。
8. 下一階段測試計劃 → `phase3_test_plan.md`。

未做（等批准）：Phase 1 實施（補匯出賽事主檔、回填分類欄位、audit trail 落地）、任何空間改動、GitHub 推送。
