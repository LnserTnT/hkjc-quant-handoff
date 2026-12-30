# HKJC Racing AI 研究資料庫 Data Dictionary

- 匯出時間：2026-12-30T09:25:36.291Z（UTC）
- 歷史回填維持 PAUSED_ACCESS_BLOCK：暫停所有回填、唔主動半開探測，優先保障正式賽事；本匯出只讀現有研究庫，零外部請求、零寫入。
- 有效場數：未完成：有效 504/1,000（原始 505，不完整 1 唔計）
- Core 實際可訓練：457 場；嚴格 Core：457 場（有效場同可訓練場分開統計）。
- 配備對帳：非空 98、有效已知 108、舊匯出口徑 108、missing_gear 6219；KNOWN_NONE 唔當缺失。
- 今晚 21:30 照交實際資料質素報告；未達 1,000 場維持未完成，唔為趕進度增加請求。
- 本文件只描述現有研究資料庫；暫時毋須開發新匯入功能，任何外部資料唔可直接寫入正式資料庫。

## ID 定義與資料表關聯

- **Race ID**：Race ID = YYYY-MM-DD_COURSE_raceNo（例 2026-12-23_HV_1）。日期為香港賽事日期，COURSE 只限 ST/HV，raceNo 為該賽日場次。同一賽事永遠同一 ID，匯入時唔可另造編號。
- **Horse ID**：Horse ID = 烙號 brand（例 K123）。研究庫無獨立馬匹主表，跨場歷史一律以 brand 連結；馬名 name 只作顯示（可能重名/改名），唔可作鍵。brand 缺失嘅出賽行唔可作跨場特徵。
- **Runner ID**：Runner ID = race_id + '_' + horse_no（例 2026-12-23_HV_1_11），代表一匹馬喺一場賽事嘅一次出賽；(race_id, horse_no) 唯一。
- **Sectional ID**：Sectional ID = runner_id + '_s' + segment_index（例 2026-12-23_HV_1_11_s4）；(race_id, horse_no, segment_index) 唯一。
- 關聯：research_races 1 ──< research_runners（race_id）
- 關聯：research_races 1 ──< research_sectionals（race_id）
- 關聯：research_runners 1 ──< research_sectionals（race_id + horse_no）
- 關聯：同一 brand 嘅 research_runners 跨場構成馬匹歷史（按 date/race_id 時間序）
- 關聯：research_backfill_queue/attempts 以 race_id 對應待回填/失敗賽事，唔係賽事資料本身
- 關聯：research_shadow_predictions 以 race_id 對應正式賽事，但只讀正式快照、獨立保存

## 單位

- 距離 distance：米（m）
- 重量 carried_weight/actual_weight/declared_weight/allowance/overweight/body_wt：磅（lb）
- 完成時間 finish_time_text：m:ss.cc；finish_time_sec/last400_sec/segment_time_sec/sub_splits：秒（s，REAL）
- 負距 margin_text：官方文字，以馬位（lengths）計，保留原文唔換算
- 評分 rating/rating_range：評分點（整數）
- 賠率 win_odds：十進制（含本金）
- 日期 date：YYYY-MM-DD（香港時間）；所有 *_at 時間戳：Unix epoch 毫秒（UTC），顯示時轉 HKT
- 回應時間 response_ms/last_response_ms：毫秒（ms）；檔案大小 size_bytes：bytes

## 缺失值處理

- 數值缺失用 NULL，文字缺失用空字串；永遠唔用 0、-1、'N/A' 冒充缺失（distance≤0、captured_at=0 係未記錄標記，驗收視為缺失）。NOT_APPLICABLE 只用於結構上不適用（非評分幅度賽事 rating_range、全天候 track），已解決、唔當缺失。
- 缺失唔填補：唔用賽後資料倒填賽前欄位（rating/gear），唔用完成時間推算分段，唔用平均值填重量/體重，唔虛構歷史 available_at/published_at。
- gear 統一四態 KNOWN_VALUE/KNOWN_NONE/MISSING/PARSE_ERROR。gear 非空只係 KNOWN_VALUE；KNOWN_NONE 必須有賽前排位證明，先計入已知且永不計 missing_gear；stored KNOWN_NONE 無證明降級 MISSING。
- DERIVED 欄位（finish_time_sec/last400_sec/early_position）標明 derived_note，來源缺失時 NULL，唔呈現為官方數據。
- availability_confidence=UNCONFIRMED、available_at=NULL 或 feature_cutoff 未記錄嘅賽前欄位，嚴格（防洩漏）回測唔得使用；賽後欄位只作嚴格之前日期歷史，同日唔互用。補 feature_cutoff 只係記錄規則，唔代表補造可用時間。
- 有效場定義：≥5 匹出賽記錄 + 有冠軍（placing=1）+ 分段覆蓋 ≥80%；只代表賽果/分段完整。Core 實際可訓練另加 distance>0、surface/track 已解決、≥8 出賽全名次、≥8 匹分段；嚴格 Core 再加 feature_cutoff，嚴格 Extended 再加 rating/gear 已知同可用時間已證明。失敗/不完整/隔離場次唔計入有效 1,000。
- 評分/配備缺失唔捨棄整場其他有效資料，按 Tier A/B/C 分層使用（A 三者覆蓋≥90%、B 分段≥90% 但評分/配備部分缺失、C 只有賽果）。
- 每行 missing_fields/missing_status 記錄已知缺失；匯入驗收要同實際 NULL/空字串核對一致。

## Database Schema（全部研究表）

### research_races（505 行）

研究庫賽事主表：一行一場歷史賽事（賽果層面），係有效場數計算嘅 commit marker——出賽/分段先寫、賽事行最後寫，中途失敗唔會計入。

- 主鍵：race_id
- 外部匯入：核心表（日後經批准先可匯入，見驗收條件）

| 欄位 | 類型 | DB 必填 | 匯入要求 | 單位 | 意義 | 缺失處理 |
|---|---|---|---|---|---|---|
| race_id | TEXT | 是 | required |  | Race ID：YYYY-MM-DD_COURSE_raceNo，例如 2026-12-23_HV_1；COURSE 只限 ST（沙田）/HV（跑馬地） |  |
| date | TEXT | 是 | required | YYYY-MM-DD | 賽事日期（香港時間） |  |
| course | TEXT | 是 | required |  | 馬場代碼 ST/HV |  |
| race_no | INTEGER | 是 | required | 場 | 場次編號（1 起） |  |
| distance | INTEGER | 是 | required | 米（m） | 路程 | ≤0 = 未記錄，驗收視為缺失，禁止入路程依賴特徵同 Core 可訓練集 |
| race_class | TEXT | 是 | optional |  | 班次（第五班至第一班／一至三級賽／表列賽／平磅賽／新馬賽；級別未確認時明確標類別） | 空字串 = 未記錄 |
| rating_range | TEXT | 是 | optional | 評分點 | 評分幅度（例如 40-0）；分級/表列/平磅/新馬等非評分幅度賽事寫 NOT_APPLICABLE | 空字串 = 未記錄；NOT_APPLICABLE 已解決、唔當缺失 |
| going | TEXT | 是 | optional |  | 場地狀況（例如 好地 / 好至快地） | 空字串 = 未記錄 |
| surface | TEXT | 是 | optional |  | 跑道種類（草地/全天候跑道） | 空字串 = 未記錄 |
| track | TEXT | 是 | optional |  | 草地移欄配置（A / B / C+3 等）；全天候跑道無草地移欄，寫 NOT_APPLICABLE | 空字串 = 未記錄；NOT_APPLICABLE 已解決、唔當缺失 |
| missing_status | TEXT | 是 | system |  | 賽事層面缺失狀態；完整寫入時為空字串 | 非空 = 該場有已知缺失，唔計有效場數前要先核查 |
| source | TEXT | 是 | required |  | 資料來源標識（頁面/檔案/供應者+版本），唔可空白冒充官方 | 空字串 = 未記錄來源，驗收時視為缺失 |
| captured_at | INTEGER | 是 | system | Unix epoch 毫秒（UTC） | 本系統擷取/寫入時間 | 0 = 未記錄（舊行） |
| applicable_at | INTEGER | 否（可 NULL） | optional | Unix epoch 毫秒（UTC） | 資料適用賽事開跑時間 | NULL = 開跑時間未知 |
| available_at | INTEGER | 否（可 NULL） | required | Unix epoch 毫秒（UTC） | 可用於預測嘅最早時間；賽後欄位唔可早於賽事公布 | NULL = 未確認，嚴格回測唔得使用 |
| effective_at | INTEGER | 否（可 NULL） | optional | Unix epoch 毫秒（UTC） | 資料生效/適用時間 | NULL = 未記錄 |
| feature_cutoff | TEXT | 是 | required |  | 特徵計算截止規則說明（防洩漏） | 空字串 = 未記錄 |
| data_as_of | INTEGER | 否（可 NULL） | optional | Unix epoch 毫秒（UTC） | 資料內容截至時間，唔等於公開時間 | NULL = 未記錄 |
| published_at | INTEGER | 否（可 NULL） | optional | Unix epoch 毫秒（UTC） | 實際公開時間；無法證明時必須 NULL，唔可估計 | NULL = 無法證明公開時間 |
| availability_confidence | TEXT | 是 | required |  | CONFIRMED_PRE_RACE_CARD / CONFIRMED_POST_RACE / CONFIRMED_CAPTURED / UNCONFIRMED | UNCONFIRMED 嚴格回測唔得使用 |

真實樣本（5 筆）：

```json
[
  {
    "race_id": "2026-12-23_HV_2",
    "date": "2026-12-23",
    "course": "HV",
    "race_no": 2,
    "distance": 1650,
    "race_class": "第四班",
    "rating_range": "60-40",
    "going": "好地",
    "surface": "草地",
    "track": "C+3",
    "source": "racing.hkjc.com LocalResults + displaysectionaltime（網站頁面，非授權 API）",
    "captured_at": 1798047187516,
    "applicable_at": 1798024200000,
    "missing_status": "",
    "available_at": null,
    "effective_at": null,
    "feature_cutoff": "賽果/分段屬賽後資料，只可作嚴格其後日期賽事嘅歷史特徵；唔可用於本場或同日較後場次預測。available_at 未能由已保存資料證明時保持 NULL，嚴格回測按日期先後同 availability_confidence 排除未確認欄位。",
    "data_as_of": null,
    "published_at": null,
    "availability_confidence": "UNCONFIRMED"
  },
  {
    "race_id": "2026-12-23_HV_1",
    "date": "2026-12-23",
    "course": "HV",
    "race_no": 1,
    "distance": 1650,
    "race_class": "第五班",
    "rating_range": "40-0",
    "going": "好地",
    "surface": "草地",
    "track": "C+3",
    "source": "racing.hkjc.com LocalResults + displaysectionaltime（網站頁面，非授權 API）",
    "captured_at": 1798047190058,
    "applicable_at": 1798022400000,
    "missing_status": "",
    "available_at": null,
    "effective_at": null,
    "feature_cutoff": "賽果/分段屬賽後資料，只可作嚴格其後日期賽事嘅歷史特徵；唔可用於本場或同日較後場次預測。available_at 未能由已保存資料證明時保持 NULL，嚴格回測按日期先後同 availability_confidence 排除未確認欄位。",
    "data_as_of": null,
    "published_at": null,
    "availability_confidence": "UNCONFIRMED"
  },
  {
    "race_id": "2026-12-23_HV_3",
    "date": "2026-12-23",
    "course": "HV",
    "race_no": 3,
    "distance": 2200,
    "race_class": "第三班",
    "rating_range": "80-60",
    "going": "好地",
    "surface": "草地",
    "track": "C+3",
    "source": "racing.hkjc.com LocalResults + displaysectionaltime（網站頁面，非授權 API）",
    "captured_at": 1798047191819,
    "applicable_at": 1798026000000,
    "missing_status": "",
    "available_at": null,
    "effective_at": null,
    "feature_cutoff": "賽果/分段屬賽後資料，只可作嚴格其後日期賽事嘅歷史特徵；唔可用於本場或同日較後場次預測。available_at 未能由已保存資料證明時保持 NULL，嚴格回測按日期先後同 availability_confidence 排除未確認欄位。",
    "data_as_of": null,
    "published_at": null,
    "availability_confidence": "UNCONFIRMED"
  },
  {
    "race_id": "2026-12-23_HV_4",
    "date": "2026-12-23",
    "course": "HV",
    "race_no": 4,
    "distance": 1200,
    "race_class": "第四班",
    "rating_range": "60-40",
    "going": "好地",
    "surface": "草地",
    "track": "C+3",
    "source": "racing.hkjc.com LocalResults + displaysectionaltime（網站頁面，非授權 API）",
    "captured_at": 1798047193110,
    "applicable_at": 1798027800000,
    "missing_status": "",
    "available_at": null,
    "effective_at": null,
    "feature_cutoff": "賽果/分段屬賽後資料，只可作嚴格其後日期賽事嘅歷史特徵；唔可用於本場或同日較後場次預測。available_at 未能由已保存資料證明時保持 NULL，嚴格回測按日期先後同 availability_confidence 排除未確認欄位。",
    "data_as_of": null,
    "published_at": null,
    "availability_confidence": "UNCONFIRMED"
  },
  {
    "race_id": "2026-12-23_HV_8",
    "date": "2026-12-23",
    "course": "HV",
    "race_no": 8,
    "distance": 1200,
    "race_class": "第三班",
    "rating_range": "80-60",
    "going": "好地",
    "surface": "草地",
    "track": "C+3",
    "source": "racing.hkjc.com LocalResults + displaysectionaltime（網站頁面，非授權 API）",
    "captured_at": 1798047196606,
    "applicable_at": 1798035300000,
    "missing_status": "",
    "available_at": null,
    "effective_at": null,
    "feature_cutoff": "賽果/分段屬賽後資料，只可作嚴格其後日期賽事嘅歷史特徵；唔可用於本場或同日較後場次預測。available_at 未能由已保存資料證明時保持 NULL，嚴格回測按日期先後同 availability_confidence 排除未確認欄位。",
    "data_as_of": null,
    "published_at": null,
    "availability_confidence": "UNCONFIRMED"
  }
]
```

### research_runners（6327 行）

出賽記錄表：一行一匹馬喺一場賽事嘅出賽（Runner）。Horse ID 用烙號 brand 跨場識別同一匹馬；無獨立馬匹主表，馬名唔係唯一鍵。

- 主鍵：id（= race_id + '_' + horse_no）
- 外部匯入：核心表（日後經批准先可匯入，見驗收條件）

| 欄位 | 類型 | DB 必填 | 匯入要求 | 單位 | 意義 | 缺失處理 |
|---|---|---|---|---|---|---|
| id | TEXT | 是 | required |  | Runner ID：race_id_horseNo，例如 2026-12-23_HV_1_11 |  |
| race_id | TEXT | 是 | required |  | 所屬賽事 Race ID，外鍵 → research_races.race_id |  |
| horse_no | INTEGER | 是 | required | 號 | 該場馬匹編號（馬號） |  |
| brand | TEXT | 是 | required |  | Horse ID：馬匹烙號（例如 K123），跨場唯一識別同一匹馬 | 空字串 = 烙號缺失，唔可作跨場歷史連結 |
| name | TEXT | 是 | required |  | 馬名（顯示用，唔保證唯一、可能改名） | 空字串 = 未記錄 |
| placing | INTEGER | 否（可 NULL） | required | 名 | 官方名次（1 = 冠軍） | NULL = 名次缺失/未公布；有效場必須有 placing=1 |
| draw | INTEGER | 否（可 NULL） | optional | 檔 | 檔位 | NULL = 未記錄 |
| jockey | TEXT | 是 | optional |  | 騎師 | 空字串 = 未記錄 |
| trainer | TEXT | 是 | optional |  | 練馬師 | 空字串 = 未記錄 |
| carried_weight | INTEGER | 否（可 NULL） | optional | 磅（lb） | 賽果頁負磅（實際負磅定義，見 actual_weight） | NULL = 未記錄，唔可填 0 |
| body_wt | INTEGER | 否（可 NULL） | optional | 磅（lb） | 排位體重 | NULL = 未記錄，唔可填 0 |
| margin_text | TEXT | 是 | optional | 馬位（文字） | 負距原文（頭馬距離，以馬位計，保留官方文字） | 空字串 = 缺失 |
| running_positions | TEXT | 是 | optional |  | 沿途走位原文（逐段位置） | 空字串 = 缺失 |
| finish_time_text | TEXT | 是 | optional | m:ss.cc（分:秒.百分秒） | 完成時間原文 | 空字串 = 缺失 |
| finish_time_sec | REAL | 否（可 NULL） | system | 秒（s） | DERIVED：由 finish_time_text 換算，唔係官方欄位 | NULL = 無法換算/原文缺失 |
| win_odds | REAL | 否（可 NULL） | optional | 十進制賠率（含本金） | 獨贏賠率（賽果頁公布值） | NULL = 未記錄 |
| rating | INTEGER | 否（可 NULL） | optional | 評分點 | 賽前評分；只接受賽前保存排位表/已驗證來源，賽後推算唔可冒充 | NULL = 缺失，唔可填 0 或用賽後評分倒填 |
| gear | TEXT | 是 | optional |  | 配備原文（例如 B/TT2）；真無配備同缺失靠 gear_status 分辨 | 空字串唔自動等於缺失：KNOWN_NONE 係已確認無配備，唔計 missing_gear；MISSING/PARSE_ERROR 先計缺失 |
| last400_sec | REAL | 否（可 NULL） | system | 秒（s） | DERIVED：官方最後分段時間（末段 400 米） | NULL = 無分段，唔可用完成時間推算冒充 |
| early_position | INTEGER | 否（可 NULL） | system | 名 | DERIVED：官方第 1 段位置（跑法指標） | NULL = 無分段 |
| derived_note | TEXT | 是 | system |  | 推算欄位說明；DERIVED 欄位永遠標明，唔呈現為官方數據 |  |
| missing_fields | TEXT | 是 | system |  | JSON 字串陣列：該行已知缺失欄位（margin/running_positions/sectional/rating/gear 等） |  |
| gear_status | TEXT | 是 | required |  | 統一四態：KNOWN_VALUE=有配備值；KNOWN_NONE=有賽前排位證明且配備欄空（真無配備）；MISSING=無賽前證明；PARSE_ERROR=解析失敗 | MISSING/PARSE_ERROR/空字串 = 配備未知；stored KNOWN_NONE 無賽前證明要降級 MISSING；KNOWN_NONE 永不當缺失 |
| declared_weight | INTEGER | 否（可 NULL） | optional | 磅（lb） | 公布負磅（排位表宣布值），同實際負磅分開永不混用 | NULL = 未有已驗證來源 |
| allowance | INTEGER | 否（可 NULL） | optional | 磅（lb） | 騎師減磅 | NULL = 未有已驗證來源 |
| overweight | INTEGER | 否（可 NULL） | optional | 磅（lb） | 超磅 | NULL = 未有已驗證來源 |
| actual_weight | INTEGER | 否（可 NULL） | optional | 磅（lb） | 實際負磅（賽果頁值） | NULL = 未記錄 |
| source | TEXT | 是 | required |  | 資料來源標識（頁面/檔案/供應者+版本），唔可空白冒充官方 | 空字串 = 未記錄來源，驗收時視為缺失 |
| captured_at | INTEGER | 是 | system | Unix epoch 毫秒（UTC） | 本系統擷取/寫入時間 | 0 = 未記錄（舊行） |
| applicable_at | INTEGER | 否（可 NULL） | optional | Unix epoch 毫秒（UTC） | 資料適用賽事開跑時間 | NULL = 開跑時間未知 |
| available_at | INTEGER | 否（可 NULL） | required | Unix epoch 毫秒（UTC） | 可用於預測嘅最早時間；賽後欄位唔可早於賽事公布 | NULL = 未確認，嚴格回測唔得使用 |
| effective_at | INTEGER | 否（可 NULL） | optional | Unix epoch 毫秒（UTC） | 資料生效/適用時間 | NULL = 未記錄 |
| feature_cutoff | TEXT | 是 | required |  | 特徵計算截止規則說明（防洩漏） | 空字串 = 未記錄 |
| data_as_of | INTEGER | 否（可 NULL） | optional | Unix epoch 毫秒（UTC） | 資料內容截至時間，唔等於公開時間 | NULL = 未記錄 |
| published_at | INTEGER | 否（可 NULL） | optional | Unix epoch 毫秒（UTC） | 實際公開時間；無法證明時必須 NULL，唔可估計 | NULL = 無法證明公開時間 |
| availability_confidence | TEXT | 是 | required |  | CONFIRMED_PRE_RACE_CARD / CONFIRMED_POST_RACE / CONFIRMED_CAPTURED / UNCONFIRMED | UNCONFIRMED 嚴格回測唔得使用 |

真實樣本（5 筆）：

```json
[
  {
    "id": "2026-12-23_HV_2_12",
    "race_id": "2026-12-23_HV_2",
    "horse_no": 12,
    "brand": "L241",
    "name": "總統輝煌",
    "placing": 1,
    "draw": 2,
    "jockey": "杜苑欣",
    "trainer": "沈集成",
    "carried_weight": 119,
    "body_wt": 1094,
    "margin_text": "---",
    "running_positions": "4 4 3 1",
    "finish_time_text": "1:39.90",
    "finish_time_sec": 99.9,
    "win_odds": 10,
    "rating": 42,
    "gear": "TT",
    "last400_sec": 22.63,
    "early_position": 4,
    "derived_note": "DERIVED: finish_time_sec 由官方完成時間文字換算；last400_sec = 官方最後分段時間（末段400米）；early_position = 官方第1段位置。推算欄位唔係官方數據。",
    "source": "LocalResults（名次/負距/走位/完成時間/負磅/體重）+ displaysectionaltime（分段） + 本系統賽前保存排位表（評分/配備）",
    "captured_at": 1798047187516,
    "applicable_at": 1798024200000,
    "missing_fields": "[]",
    "gear_status": "KNOWN_VALUE",
    "available_at": null,
    "effective_at": null,
    "feature_cutoff": "名次/走位/負距/完成時間/分段衍生欄位屬賽後資料，只可作嚴格其後日期賽事歷史特徵；rating/gear 只接受已保存賽前排位證明，available_at 未能證明時保持 NULL 並排除嚴格 Extended 回測。",
    "data_as_of": null,
    "published_at": null,
    "availability_confidence": "UNCONFIRMED",
    "declared_weight": null,
    "allowance": null,
    "overweight": null,
    "actual_weight": null
  },
  {
    "id": "2026-12-23_HV_2_2",
    "race_id": "2026-12-23_HV_2",
    "horse_no": 2,
    "brand": "L167",
    "name": "三寶進財",
    "placing": 2,
    "draw": 10,
    "jockey": "艾道拿",
    "trainer": "游達榮",
    "carried_weight": 135,
    "body_wt": 1169,
    "margin_text": "1/2",
    "running_positions": "1 1 1 2",
    "finish_time_text": "1:39.98",
    "finish_time_sec": 99.98,
    "win_odds": 18,
    "rating": 58,
    "gear": "CP/TT",
    "last400_sec": 22.99,
    "early_position": 1,
    "derived_note": "DERIVED: finish_time_sec 由官方完成時間文字換算；last400_sec = 官方最後分段時間（末段400米）；early_position = 官方第1段位置。推算欄位唔係官方數據。",
    "source": "LocalResults（名次/負距/走位/完成時間/負磅/體重）+ displaysectionaltime（分段） + 本系統賽前保存排位表（評分/配備）",
    "captured_at": 1798047187516,
    "applicable_at": 1798024200000,
    "missing_fields": "[]",
    "gear_status": "KNOWN_VALUE",
    "available_at": null,
    "effective_at": null,
    "feature_cutoff": "名次/走位/負距/完成時間/分段衍生欄位屬賽後資料，只可作嚴格其後日期賽事歷史特徵；rating/gear 只接受已保存賽前排位證明，available_at 未能證明時保持 NULL 並排除嚴格 Extended 回測。",
    "data_as_of": null,
    "published_at": null,
    "availability_confidence": "UNCONFIRMED",
    "declared_weight": null,
    "allowance": null,
    "overweight": null,
    "actual_weight": null
  },
  {
    "id": "2026-12-23_HV_2_1",
    "race_id": "2026-12-23_HV_2",
    "horse_no": 1,
    "brand": "L238",
    "name": "北斗福星",
    "placing": 3,
    "draw": 1,
    "jockey": "麥文堅",
    "trainer": "方嘉柏",
    "carried_weight": 135,
    "body_wt": 1162,
    "margin_text": "1-1/4",
    "running_positions": "6 7 6 3",
    "finish_time_text": "1:40.11",
    "finish_time_sec": 100.11,
    "win_odds": 3.1,
    "rating": 58,
    "gear": "B1/TT1",
    "last400_sec": 22.6,
    "early_position": 6,
    "derived_note": "DERIVED: finish_time_sec 由官方完成時間文字換算；last400_sec = 官方最後分段時間（末段400米）；early_position = 官方第1段位置。推算欄位唔係官方數據。",
    "source": "LocalResults（名次/負距/走位/完成時間/負磅/體重）+ displaysectionaltime（分段） + 本系統賽前保存排位表（評分/配備）",
    "captured_at": 1798047187516,
    "applicable_at": 1798024200000,
    "missing_fields": "[]",
    "gear_status": "KNOWN_VALUE",
    "available_at": null,
    "effective_at": null,
    "feature_cutoff": "名次/走位/負距/完成時間/分段衍生欄位屬賽後資料，只可作嚴格其後日期賽事歷史特徵；rating/gear 只接受已保存賽前排位證明，available_at 未能證明時保持 NULL 並排除嚴格 Extended 回測。",
    "data_as_of": null,
    "published_at": null,
    "availability_confidence": "UNCONFIRMED",
    "declared_weight": null,
    "allowance": null,
    "overweight": null,
    "actual_weight": null
  },
  {
    "id": "2026-12-23_HV_2_7",
    "race_id": "2026-12-23_HV_2",
    "horse_no": 7,
    "brand": "L144",
    "name": "頑童",
    "placing": 4,
    "draw": 4,
    "jockey": "楊明綸",
    "trainer": "鄭俊偉",
    "carried_weight": 125,
    "body_wt": 1132,
    "margin_text": "3-3/4",
    "running_positions": "8 8 8 4",
    "finish_time_text": "1:40.49",
    "finish_time_sec": 100.49,
    "win_odds": 7,
    "rating": 48,
    "gear": "H",
    "last400_sec": 22.82,
    "early_position": 8,
    "derived_note": "DERIVED: finish_time_sec 由官方完成時間文字換算；last400_sec = 官方最後分段時間（末段400米）；early_position = 官方第1段位置。推算欄位唔係官方數據。",
    "source": "LocalResults（名次/負距/走位/完成時間/負磅/體重）+ displaysectionaltime（分段） + 本系統賽前保存排位表（評分/配備）",
    "captured_at": 1798047187516,
    "applicable_at": 1798024200000,
    "missing_fields": "[]",
    "gear_status": "KNOWN_VALUE",
    "available_at": null,
    "effective_at": null,
    "feature_cutoff": "名次/走位/負距/完成時間/分段衍生欄位屬賽後資料，只可作嚴格其後日期賽事歷史特徵；rating/gear 只接受已保存賽前排位證明，available_at 未能證明時保持 NULL 並排除嚴格 Extended 回測。",
    "data_as_of": null,
    "published_at": null,
    "availability_confidence": "UNCONFIRMED",
    "declared_weight": null,
    "allowance": null,
    "overweight": null,
    "actual_weight": null
  },
  {
    "id": "2026-12-23_HV_2_11",
    "race_id": "2026-12-23_HV_2",
    "horse_no": 11,
    "brand": "L165",
    "name": "愛心萬里",
    "placing": 5,
    "draw": 7,
    "jockey": "巴度",
    "trainer": "姚本輝",
    "carried_weight": 120,
    "body_wt": 1157,
    "margin_text": "4",
    "running_positions": "7 6 7 5",
    "finish_time_text": "1:40.56",
    "finish_time_sec": 100.56,
    "win_odds": 6.7,
    "rating": 43,
    "gear": "V",
    "last400_sec": 23.01,
    "early_position": 7,
    "derived_note": "DERIVED: finish_time_sec 由官方完成時間文字換算；last400_sec = 官方最後分段時間（末段400米）；early_position = 官方第1段位置。推算欄位唔係官方數據。",
    "source": "LocalResults（名次/負距/走位/完成時間/負磅/體重）+ displaysectionaltime（分段） + 本系統賽前保存排位表（評分/配備）",
    "captured_at": 1798047187516,
    "applicable_at": 1798024200000,
    "missing_fields": "[]",
    "gear_status": "KNOWN_VALUE",
    "available_at": null,
    "effective_at": null,
    "feature_cutoff": "名次/走位/負距/完成時間/分段衍生欄位屬賽後資料，只可作嚴格其後日期賽事歷史特徵；rating/gear 只接受已保存賽前排位證明，available_at 未能證明時保持 NULL 並排除嚴格 Extended 回測。",
    "data_as_of": null,
    "published_at": null,
    "availability_confidence": "UNCONFIRMED",
    "declared_weight": null,
    "allowance": null,
    "overweight": null,
    "actual_weight": null
  }
]
```

### research_sectionals（22695 行）

分段時間表：一行一匹出賽馬嘅一段分段（segment）。段數隨路程而定（通常 3–6 段），最後一段為末段 400 米。

- 主鍵：id（= race_id + '_' + horse_no + '_s' + segment_index）
- 外部匯入：核心表（日後經批准先可匯入，見驗收條件）

| 欄位 | 類型 | DB 必填 | 匯入要求 | 單位 | 意義 | 缺失處理 |
|---|---|---|---|---|---|---|
| id | TEXT | 是 | required |  | Sectional ID：race_id_horseNo_sN，例如 2026-12-23_HV_1_11_s4 |  |
| race_id | TEXT | 是 | required |  | 所屬賽事 Race ID，外鍵 → research_races.race_id |  |
| horse_no | INTEGER | 是 | required |  | 該場馬匹編號，同 research_runners.horse_no 對應 |  |
| segment_index | INTEGER | 是 | required | 段 | 分段序號（1 起，最大者為末段） |  |
| position | INTEGER | 否（可 NULL） | optional | 名 | 該段位置（名次） | NULL = 未記錄 |
| margin_text | TEXT | 是 | optional | 馬位（文字） | 該段負距原文 | 空字串 = 缺失 |
| segment_time_sec | REAL | 否（可 NULL） | required | 秒（s） | 該段分段時間 | NULL/≤0/>60 = 異常，驗收計入異常數 |
| sub_splits | TEXT | 是 | optional | 秒（s） | JSON 數字陣列：200 米子分段時間 | [] = 無子分段 |
| raw_cell | TEXT | 是 | optional |  | 官方分段頁原始儲存格文字（審計追溯用） |  |
| missing_status | TEXT | 是 | system |  | 該段缺失狀態，完整時空字串 |  |
| source | TEXT | 是 | required |  | 資料來源標識（頁面/檔案/供應者+版本），唔可空白冒充官方 | 空字串 = 未記錄來源，驗收時視為缺失 |
| captured_at | INTEGER | 是 | system | Unix epoch 毫秒（UTC） | 本系統擷取/寫入時間 | 0 = 未記錄（舊行） |
| applicable_at | INTEGER | 否（可 NULL） | optional | Unix epoch 毫秒（UTC） | 資料適用賽事開跑時間 | NULL = 開跑時間未知 |
| available_at | INTEGER | 否（可 NULL） | required | Unix epoch 毫秒（UTC） | 可用於預測嘅最早時間；賽後欄位唔可早於賽事公布 | NULL = 未確認，嚴格回測唔得使用 |
| effective_at | INTEGER | 否（可 NULL） | optional | Unix epoch 毫秒（UTC） | 資料生效/適用時間 | NULL = 未記錄 |
| feature_cutoff | TEXT | 是 | required |  | 特徵計算截止規則說明（防洩漏） | 空字串 = 未記錄 |
| data_as_of | INTEGER | 否（可 NULL） | optional | Unix epoch 毫秒（UTC） | 資料內容截至時間，唔等於公開時間 | NULL = 未記錄 |
| published_at | INTEGER | 否（可 NULL） | optional | Unix epoch 毫秒（UTC） | 實際公開時間；無法證明時必須 NULL，唔可估計 | NULL = 無法證明公開時間 |
| availability_confidence | TEXT | 是 | required |  | CONFIRMED_PRE_RACE_CARD / CONFIRMED_POST_RACE / CONFIRMED_CAPTURED / UNCONFIRMED | UNCONFIRMED 嚴格回測唔得使用 |

真實樣本（5 筆）：

```json
[
  {
    "id": "2026-12-23_HV_2_12_s1",
    "race_id": "2026-12-23_HV_2",
    "horse_no": 12,
    "segment_index": 1,
    "position": 4,
    "margin_text": "2",
    "segment_time_sec": 29.45,
    "sub_splits": "[]",
    "raw_cell": "4 2 29.45",
    "source": "racing.hkjc.com displaysectionaltime",
    "captured_at": 1798047187516,
    "applicable_at": 1798024200000,
    "missing_status": "",
    "available_at": null,
    "effective_at": null,
    "feature_cutoff": "分段時間賽後公布，只可作嚴格其後日期賽事歷史特徵；唔可用於本場或同日較後場次，available_at 未能證明時保持 NULL。",
    "data_as_of": null,
    "published_at": null,
    "availability_confidence": "UNCONFIRMED"
  },
  {
    "id": "2026-12-23_HV_2_12_s2",
    "race_id": "2026-12-23_HV_2",
    "horse_no": 12,
    "segment_index": 2,
    "position": 4,
    "margin_text": "1-3/4",
    "segment_time_sec": 24,
    "sub_splits": "[]",
    "raw_cell": "4 1-3/4 24.00",
    "source": "racing.hkjc.com displaysectionaltime",
    "captured_at": 1798047187516,
    "applicable_at": 1798024200000,
    "missing_status": "",
    "available_at": null,
    "effective_at": null,
    "feature_cutoff": "分段時間賽後公布，只可作嚴格其後日期賽事歷史特徵；唔可用於本場或同日較後場次，available_at 未能證明時保持 NULL。",
    "data_as_of": null,
    "published_at": null,
    "availability_confidence": "UNCONFIRMED"
  },
  {
    "id": "2026-12-23_HV_2_12_s3",
    "race_id": "2026-12-23_HV_2",
    "horse_no": 12,
    "segment_index": 3,
    "position": 3,
    "margin_text": "1-3/4",
    "segment_time_sec": 23.82,
    "sub_splits": "[12.04,11.78]",
    "raw_cell": "3 1-3/4 23.82 12.04 11.78",
    "source": "racing.hkjc.com displaysectionaltime",
    "captured_at": 1798047187516,
    "applicable_at": 1798024200000,
    "missing_status": "",
    "available_at": null,
    "effective_at": null,
    "feature_cutoff": "分段時間賽後公布，只可作嚴格其後日期賽事歷史特徵；唔可用於本場或同日較後場次，available_at 未能證明時保持 NULL。",
    "data_as_of": null,
    "published_at": null,
    "availability_confidence": "UNCONFIRMED"
  },
  {
    "id": "2026-12-23_HV_2_12_s4",
    "race_id": "2026-12-23_HV_2",
    "horse_no": 12,
    "segment_index": 4,
    "position": 1,
    "margin_text": "1/2",
    "segment_time_sec": 22.63,
    "sub_splits": "[11.27,11.36]",
    "raw_cell": "1 1/2 22.63 11.27 11.36",
    "source": "racing.hkjc.com displaysectionaltime",
    "captured_at": 1798047187516,
    "applicable_at": 1798024200000,
    "missing_status": "",
    "available_at": null,
    "effective_at": null,
    "feature_cutoff": "分段時間賽後公布，只可作嚴格其後日期賽事歷史特徵；唔可用於本場或同日較後場次，available_at 未能證明時保持 NULL。",
    "data_as_of": null,
    "published_at": null,
    "availability_confidence": "UNCONFIRMED"
  },
  {
    "id": "2026-12-23_HV_2_2_s1",
    "race_id": "2026-12-23_HV_2",
    "horse_no": 2,
    "segment_index": 1,
    "position": 1,
    "margin_text": "1-1/4",
    "segment_time_sec": 29.13,
    "sub_splits": "[]",
    "raw_cell": "1 1-1/4 29.13",
    "source": "racing.hkjc.com displaysectionaltime",
    "captured_at": 1798047187516,
    "applicable_at": 1798024200000,
    "missing_status": "",
    "available_at": null,
    "effective_at": null,
    "feature_cutoff": "分段時間賽後公布，只可作嚴格其後日期賽事歷史特徵；唔可用於本場或同日較後場次，available_at 未能證明時保持 NULL。",
    "data_as_of": null,
    "published_at": null,
    "availability_confidence": "UNCONFIRMED"
  }
]
```

### research_backfill_state（1 行）

回填進度單例狀態（系統生成，唔接受外部匯入）。

- 主鍵：id（固定 1）
- 外部匯入：唔接受，系統生成

| 欄位 | 類型 | DB 必填 | 匯入要求 | 單位 | 意義 | 缺失處理 |
|---|---|---|---|---|---|---|
| id | INTEGER | 是 | not-importable |  | 單例主鍵，固定 1 |  |
| target_races | INTEGER | 是 | not-importable | 場 | 第一階段目標場數（1,000） |  |
| cursor_date | TEXT | 是 | not-importable | YYYY-MM-DD | 探索游標日期 |  |
| status | TEXT | 是 | not-importable |  | 回填狀態 |  |
| races_done | INTEGER | 是 | not-importable | 場 | 已完成場數（進度記錄） |  |
| last_run_at | INTEGER | 是 | not-importable | Unix epoch 毫秒 | 上次運行完成時間 |  |
| note | TEXT | 是 | not-importable |  | 進度備註 |  |

真實樣本（1 筆，全表只有咁多）：

```json
[
  {
    "id": 1,
    "target_races": 1000,
    "cursor_date": "2026-04-13",
    "status": "idle",
    "races_done": 504,
    "last_run_at": 1798090947679,
    "note": "本輪嘗試 1 場，成功 1，失敗 0，隔離 0，延後 17；有效 504/1000"
  }
]
```

### research_pdf_cache（3 行）

RaceCard PDF 每賽日快取（版本+checksum+原始檔 blob key），系統生成，唔接受外部匯入。

- 主鍵：date
- 外部匯入：唔接受，系統生成

| 欄位 | 類型 | DB 必填 | 匯入要求 | 單位 | 意義 | 缺失處理 |
|---|---|---|---|---|---|---|
| date | TEXT | 是 | not-importable | YYYY-MM-DD | 賽日日期 |  |
| url | TEXT | 是 | not-importable |  | 來源檔案 URL（記錄用） |  |
| http_status | INTEGER | 是 | not-importable |  | 取得時 HTTP 狀態碼 |  |
| size_bytes | INTEGER | 是 | not-importable | bytes | 檔案大小 |  |
| captured_at | INTEGER | 是 | not-importable | Unix epoch 毫秒 | 擷取時間 |  |
| parse_status | TEXT | 是 | not-importable |  | 解析狀態 |  |
| fields_json | TEXT | 是 | not-importable |  | 解析欄位/逐馬對齊結果 JSON |  |
| checksum | TEXT | 是 | not-importable |  | SHA-256 checksum |  |
| version | TEXT | 是 | not-importable |  | 檔案版本標識 |  |
| data_as_of | TEXT | 是 | not-importable |  | 資料截至（文字，唔等於公開時間） |  |
| published_at | INTEGER | 否（可 NULL） | not-importable | Unix epoch 毫秒 | 公開時間，無法證明時 NULL |  |
| availability_confidence | TEXT | 是 | not-importable |  | 可用性信心（UNCONFIRMED 嚴格回測唔用） |  |
| pdf_blob_key | TEXT | 是 | not-importable |  | 原始 PDF blob key（racecard-pdf/<date>.pdf） |  |

真實樣本（3 筆，全表只有咁多）：

```json
[
  {
    "date": "2026-12-23",
    "url": "https://racing.hkjc.com/racing/content/PDF/RaceCard/20261223_starter_all_chi.pdf",
    "http_status": 200,
    "size_bytes": 5592797,
    "captured_at": 1798049079100,
    "parse_status": "PARSED",
    "fields_json": "{\"pages\":35,\"textChars\":198355,\"checksum\":\"9e8c1606c58729b3f4306e9b632031ba1f2e195e00b9386b33577c96c33d1579\",\"parsedHorseBlocks\":95,\"savedEntries\":108,\"perHorseAlignment\":{\"key\":\"日期+馬場+場次+烙號（brand）；輔助：馬號/馬名/騎師/負磅\",\"aligned\":95,\"alignmentRatePct\":88,\"missing\":13,\"missingRatePct\":12,\"missingReason\":\"標題行格式未符解析規則（減磅標記/欄位順序變化等），逐馬缺失唔以多重集合代替\",\"ratingAccuracyPct\":100,\"gearAccuracyPct\":100,\"gearAccuracyNormalizedPct\":100,\"auxConsistentPct\":84.2,\"mismatchSample\":[{\"brand\":\"G095\",\"field\":\"aux\",\"pdf\":\"10/鍾…[截斷，原長 2457 字元]",
    "checksum": "9e8c1606c58729b3f4306e9b632031ba1f2e195e00b9386b33577c96c33d1579",
    "version": "starter_all_chi 2026-12-23",
    "data_as_of": "二○二六年十二月二十二日 出賽馬匹資料及往績 跑馬地夜賽 二",
    "published_at": null,
    "availability_confidence": "UNCONFIRMED",
    "pdf_blob_key": "racecard-pdf/2026-12-23.pdf"
  },
  {
    "date": "2026-12-26",
    "url": "https://racing.hkjc.com/racing/content/PDF/RaceCard/20261226_starter_all_chi.pdf",
    "http_status": 200,
    "size_bytes": 5273151,
    "captured_at": 1798126435952,
    "parse_status": "ARCHIVED",
    "fields_json": "{\"note\":\"長期保存原始 PDF 版本記錄（checksum）；解析驗證另行 probeRaceCardPdf\"}",
    "checksum": "72ef5a1263479bcf928bba3dbff3080ce7f08ce71f298bfd29b838570af738ff",
    "version": "starter_all_chi 2026-12-26",
    "data_as_of": "",
    "published_at": null,
    "availability_confidence": "CONFIRMED_CAPTURED",
    "pdf_blob_key": "racecard-pdf/2026-12-26.pdf"
  },
  {
    "date": "2026-12-29",
    "url": "https://racing.hkjc.com/racing/content/PDF/RaceCard/20261229_starter_all_chi.pdf",
    "http_status": 200,
    "size_bytes": 5258357,
    "captured_at": 1798385636568,
    "parse_status": "ARCHIVED",
    "fields_json": "{\"note\":\"長期保存原始 PDF 版本記錄（checksum）；解析驗證另行 probeRaceCardPdf\"}",
    "checksum": "49580f37ebedc146d545922e3e028cd97e5c8eaccaf31e9c890a6f3ee91c5d63",
    "version": "starter_all_chi 2026-12-29",
    "data_as_of": "",
    "published_at": null,
    "availability_confidence": "CONFIRMED_CAPTURED",
    "pdf_blob_key": "racecard-pdf/2026-12-29.pdf"
  }
]
```

### research_backfill_batches（4 行）

回填批次記錄（嘗試/成功/失敗/探索與下載 HTTP 分開計），系統生成。

- 主鍵：id（自增）
- 外部匯入：唔接受，系統生成

| 欄位 | 類型 | DB 必填 | 匯入要求 | 單位 | 意義 | 缺失處理 |
|---|---|---|---|---|---|---|
| id | INTEGER | 是 | not-importable |  | 批次編號 |  |
| started_at | INTEGER | 是 | not-importable | Unix epoch 毫秒 | 開始時間 |  |
| finished_at | INTEGER | 是 | not-importable | Unix epoch 毫秒 | 完成時間 |  |
| processed | INTEGER | 是 | not-importable | 場 | 成功場數（舊記錄語義） |  |
| failures | INTEGER | 是 | not-importable | 場 | 失敗場數 |  |
| retries | INTEGER | 否（可 NULL） | not-importable |  | 重試次數，舊批次 NULL 唔倒填 |  |
| total_after | INTEGER | 是 | not-importable | 場 | 批次後原始總場數 |  |
| note | TEXT | 是 | not-importable |  | 備註 |  |
| attempted | INTEGER | 否（可 NULL） | not-importable |  | 嘗試場數，舊批次 NULL |  |
| succeeded | INTEGER | 否（可 NULL） | not-importable |  | 成功場數，舊批次 NULL |  |
| quarantined | INTEGER | 是 | not-importable | 場 | 新隔離場數 |  |
| access_blocks | INTEGER | 是 | not-importable |  | 存取限制（403/429）次數 |  |
| deferred | INTEGER | 是 | not-importable | 場 | 熔斷延後場數 |  |
| status | TEXT | 是 | not-importable |  | RUNNING/COMPLETED/ABANDONED/COMPLETED_LEGACY 等 |  |
| heartbeat_at | INTEGER | 否（可 NULL） | not-importable | Unix epoch 毫秒 | 心跳時間 |  |
| valid_after | INTEGER | 否（可 NULL） | not-importable | 場 | 批次後有效場數 |  |
| discovery_http_attempts | INTEGER | 否（可 NULL） | not-importable |  | 探索階段 HTTP 嘗試次數，舊批次 NULL |  |
| discovery_http_failures | INTEGER | 否（可 NULL） | not-importable |  | 探索階段 HTTP 失敗次數 |  |
| download_http_attempts | INTEGER | 否（可 NULL） | not-importable |  | 場次下載 HTTP 嘗試次數 |  |
| download_http_failures | INTEGER | 否（可 NULL） | not-importable |  | 場次下載 HTTP 失敗次數 |  |

真實樣本（4 筆，全表只有咁多）：

```json
[
  {
    "id": 1,
    "started_at": 1798084647331,
    "finished_at": 1798084886762,
    "processed": 15,
    "failures": 3,
    "retries": null,
    "total_after": 490,
    "note": "本輪處理 15 場，失敗 3（重試上限每頁 1 次，實際重試數未逐頁記錄）",
    "attempted": null,
    "succeeded": null,
    "quarantined": 0,
    "access_blocks": 0,
    "deferred": 0,
    "status": "COMPLETED_LEGACY",
    "heartbeat_at": null,
    "valid_after": null,
    "discovery_http_attempts": null,
    "discovery_http_failures": null,
    "download_http_attempts": null,
    "download_http_failures": null
  },
  {
    "id": 2,
    "started_at": 1798085547312,
    "finished_at": 1798085905130,
    "processed": 15,
    "failures": 3,
    "retries": null,
    "total_after": 505,
    "note": "本輪處理 15 場，失敗 3（重試上限每頁 1 次，實際重試數未逐頁記錄）",
    "attempted": null,
    "succeeded": null,
    "quarantined": 0,
    "access_blocks": 0,
    "deferred": 0,
    "status": "COMPLETED_LEGACY",
    "heartbeat_at": null,
    "valid_after": null,
    "discovery_http_attempts": null,
    "discovery_http_failures": null,
    "download_http_attempts": null,
    "download_http_failures": null
  },
  {
    "id": 3,
    "started_at": 1798086447386,
    "finished_at": 1798086456900,
    "processed": 0,
    "failures": 0,
    "retries": 0,
    "total_after": 505,
    "note": "嘗試 0 場，成功 0，失敗 0，新隔離 0，熔斷延後 2；有效 503/1000（原始 505，不完整 2 唔計）",
    "attempted": 0,
    "succeeded": 0,
    "quarantined": 0,
    "access_blocks": 1,
    "deferred": 2,
    "status": "COMPLETED_WITH_ACCESS_BLOCK",
    "heartbeat_at": 1798086456900,
    "valid_after": 503,
    "discovery_http_attempts": null,
    "discovery_http_failures": null,
    "download_http_attempts": null,
    "download_http_failures": null
  },
  {
    "id": 4,
    "started_at": 1798090947679,
    "finished_at": 1798090982208,
    "processed": 1,
    "failures": 0,
    "retries": 0,
    "total_after": 505,
    "note": "探索 HTTP 9 次失敗 0；場次下載嘗試 1 場（HTTP 4 次失敗 1），成功 1，失敗 0，新隔離 0，熔斷延後 17；有效 504/1000（原始 505，不完整 1 唔計）",
    "attempted": 1,
    "succeeded": 1,
    "quarantined": 0,
    "access_blocks": 1,
    "deferred": 17,
    "status": "COMPLETED_WITH_ACCESS_BLOCK",
    "heartbeat_at": 1798090982208,
    "valid_after": 504,
    "discovery_http_attempts": 9,
    "discovery_http_failures": 0,
    "download_http_attempts": 4,
    "download_http_failures": 1
  }
]
```

### research_backfill_queue（2 行）

逐場失敗隔離佇列（退避重試→隔離待修復），系統生成；隔離/不完整場次唔計有效 1,000。

- 主鍵：race_id
- 外部匯入：唔接受，系統生成

| 欄位 | 類型 | DB 必填 | 匯入要求 | 單位 | 意義 | 缺失處理 |
|---|---|---|---|---|---|---|
| race_id | TEXT | 是 | not-importable |  | Race ID |  |
| date | TEXT | 是 | not-importable | YYYY-MM-DD | 賽事日期 |  |
| course | TEXT | 是 | not-importable |  | 馬場 ST/HV |  |
| race_no | INTEGER | 是 | not-importable | 場 | 場次 |  |
| status | TEXT | 是 | not-importable |  | RETRY_WAIT / QUARANTINED_PENDING_REPAIR / DONE |  |
| attempts | INTEGER | 是 | not-importable |  | 已失敗次數（一般上限 4、疑似無此場上限 2） |  |
| first_failure_at | INTEGER | 否（可 NULL） | not-importable | Unix epoch 毫秒 | 首次失敗時間 |  |
| last_failure_at | INTEGER | 否（可 NULL） | not-importable | Unix epoch 毫秒 | 最後失敗時間 |  |
| next_retry_at | INTEGER | 否（可 NULL） | not-importable | Unix epoch 毫秒 | 下次重試時間（退避 15/30/60 分鐘） |  |
| last_page | TEXT | 是 | not-importable |  | 最後失敗頁：RESULTS/SECTIONAL/PROBE_RESULTS |  |
| last_error_type | TEXT | 是 | not-importable |  | 錯誤類型（ACCESS_BLOCK_403 等） |  |
| last_http_status | INTEGER | 否（可 NULL） | not-importable |  | 最後 HTTP 狀態碼 |  |
| last_response_ms | INTEGER | 否（可 NULL） | not-importable | 毫秒（ms） | 最後回應時間 |  |
| final_outcome | TEXT | 是 | not-importable |  | 最終結果 |  |
| note | TEXT | 是 | not-importable |  | 備註 |  |
| updated_at | INTEGER | 是 | not-importable | Unix epoch 毫秒 | 更新時間 |  |

真實樣本（2 筆，全表只有咁多）：

```json
[
  {
    "race_id": "2026-04-15_HV_1",
    "date": "2026-04-15",
    "course": "HV",
    "race_no": 1,
    "status": "RETRY_WAIT",
    "attempts": 0,
    "first_failure_at": 1798090978442,
    "last_failure_at": 1798090978442,
    "next_retry_at": 1798090978442,
    "last_page": "SECTIONAL",
    "last_error_type": "ACCESS_BLOCK_403",
    "last_http_status": 403,
    "last_response_ms": 884,
    "final_outcome": "",
    "note": "退避後重試（第 0 次失敗）",
    "updated_at": 1798090978442
  },
  {
    "race_id": "2026-07-01_ST_7",
    "date": "2026-07-01",
    "course": "ST",
    "race_no": 7,
    "status": "QUARANTINED_PENDING_REPAIR",
    "attempts": 0,
    "first_failure_at": null,
    "last_failure_at": null,
    "next_retry_at": null,
    "last_page": "SECTIONAL",
    "last_error_type": "SECTIONAL_MISSING_SAVED_DATA",
    "last_http_status": null,
    "last_response_ms": null,
    "final_outcome": "",
    "note": "資料質素核查：分段覆蓋不足（0% < 80%），缺 14 匹分段；維持 PAUSED_ACCESS_BLOCK 期間唔抓取，owner 恢復後先有限重試；唔計有效/Core/嚴格訓練",
    "updated_at": 1798095516718
  }
]
```

### research_backfill_attempts（6 行）

逐場逐頁 HTTP 嘗試記錄（append-only），系統生成。

- 主鍵：id（自增）
- 外部匯入：唔接受，系統生成

| 欄位 | 類型 | DB 必填 | 匯入要求 | 單位 | 意義 | 缺失處理 |
|---|---|---|---|---|---|---|
| id | INTEGER | 是 | not-importable |  | 記錄編號 |  |
| batch_id | INTEGER | 否（可 NULL） | not-importable |  | 所屬批次 |  |
| race_id | TEXT | 是 | not-importable |  | Race ID |  |
| date | TEXT | 是 | not-importable | YYYY-MM-DD | 賽事日期 |  |
| course | TEXT | 是 | not-importable |  | 馬場 ST/HV |  |
| race_no | INTEGER | 是 | not-importable | 場 | 場次 |  |
| page | TEXT | 是 | not-importable |  | PROBE_RESULTS（探索）/RESULTS/SECTIONAL（下載） |  |
| attempt_no | INTEGER | 是 | not-importable |  | 該頁嘗試序號 |  |
| http_status | INTEGER | 否（可 NULL） | not-importable |  | HTTP 狀態碼，網絡錯誤時 NULL |  |
| response_ms | INTEGER | 否（可 NULL） | not-importable | 毫秒（ms） | 回應時間 |  |
| error_type | TEXT | 是 | not-importable |  | 錯誤類型，成功時空字串 |  |
| outcome | TEXT | 是 | not-importable |  | SUCCESS/FAILURE/DEFERRED 等 |  |
| detail | TEXT | 是 | not-importable |  | 詳情 |  |
| started_at | INTEGER | 是 | not-importable | Unix epoch 毫秒 | 開始時間 |  |
| finished_at | INTEGER | 是 | not-importable | Unix epoch 毫秒 | 完成時間 |  |

真實樣本（5 筆）：

```json
[
  {
    "id": 1,
    "batch_id": 3,
    "race_id": "2026-04-17_HV_1",
    "date": "2026-04-17",
    "course": "HV",
    "race_no": 1,
    "page": "PROBE_RESULTS",
    "attempt_no": 1,
    "http_status": 403,
    "response_ms": 1204,
    "error_type": "ACCESS_BLOCK_403",
    "outcome": "ACCESS_BLOCK",
    "detail": "存取限制：停止本輪抓取並熔斷冷卻，唔即時重試",
    "started_at": 1798086455073,
    "finished_at": 1798086456278
  },
  {
    "id": 2,
    "batch_id": 4,
    "race_id": "2026-09-09_HV_5",
    "date": "2026-09-09",
    "course": "HV",
    "race_no": 5,
    "page": "RESULTS",
    "attempt_no": 1,
    "http_status": 200,
    "response_ms": 3532,
    "error_type": "",
    "outcome": "SUCCESS",
    "detail": "賽果頁解析成功",
    "started_at": 1798090970406,
    "finished_at": 1798090973942
  },
  {
    "id": 3,
    "batch_id": 4,
    "race_id": "2026-09-09_HV_5",
    "date": "2026-09-09",
    "course": "HV",
    "race_no": 5,
    "page": "SECTIONAL",
    "attempt_no": 1,
    "http_status": 200,
    "response_ms": 1787,
    "error_type": "",
    "outcome": "SUCCESS",
    "detail": "分段頁解析成功",
    "started_at": 1798090973965,
    "finished_at": 1798090975753
  },
  {
    "id": 4,
    "batch_id": 4,
    "race_id": "2026-04-15_HV_1",
    "date": "2026-04-15",
    "course": "HV",
    "race_no": 1,
    "page": "RESULTS",
    "attempt_no": 1,
    "http_status": 200,
    "response_ms": 3391,
    "error_type": "",
    "outcome": "SUCCESS",
    "detail": "賽果頁解析成功",
    "started_at": 1798090955320,
    "finished_at": 1798090977507
  },
  {
    "id": 5,
    "batch_id": 4,
    "race_id": "2026-04-15_HV_1",
    "date": "2026-04-15",
    "course": "HV",
    "race_no": 1,
    "page": "SECTIONAL",
    "attempt_no": 1,
    "http_status": 403,
    "response_ms": 884,
    "error_type": "ACCESS_BLOCK_403",
    "outcome": "ACCESS_BLOCK",
    "detail": "存取限制：停止本輪抓取並熔斷冷卻，唔即時重試",
    "started_at": 1798090977530,
    "finished_at": 1798090978415
  }
]
```

### research_backfill_probe_cache（13 行）

賽日探索探測快取（探過嘅日期/馬場唔重複下載），系統生成。

- 主鍵：(date, course) 複合鍵
- 外部匯入：唔接受，系統生成

| 欄位 | 類型 | DB 必填 | 匯入要求 | 單位 | 意義 | 缺失處理 |
|---|---|---|---|---|---|---|
| date | TEXT | 是 | not-importable | YYYY-MM-DD | 探測日期 |  |
| course | TEXT | 是 | not-importable |  | 馬場 ST/HV |  |
| result | TEXT | 是 | not-importable |  | 探測結果（有賽事/無賽事） |  |
| http_status | INTEGER | 否（可 NULL） | not-importable |  | HTTP 狀態碼 |  |
| response_ms | INTEGER | 否（可 NULL） | not-importable | 毫秒（ms） | 回應時間 |  |
| error_type | TEXT | 是 | not-importable |  | 錯誤類型 |  |
| checked_at | INTEGER | 是 | not-importable | Unix epoch 毫秒 | 探測時間 |  |

真實樣本（5 筆）：

```json
[
  {
    "date": "2026-04-18",
    "course": "ST",
    "result": "NO_MEETING",
    "http_status": 200,
    "response_ms": 2731,
    "error_type": "",
    "checked_at": 1798086451023
  },
  {
    "date": "2026-04-18",
    "course": "HV",
    "result": "NO_MEETING",
    "http_status": 200,
    "response_ms": 2016,
    "error_type": "",
    "checked_at": 1798086453090
  },
  {
    "date": "2026-04-17",
    "course": "ST",
    "result": "NO_MEETING",
    "http_status": 200,
    "response_ms": 1918,
    "error_type": "",
    "checked_at": 1798086455039
  },
  {
    "date": "2026-04-17",
    "course": "HV",
    "result": "ACCESS_BLOCK",
    "http_status": 403,
    "response_ms": 1204,
    "error_type": "ACCESS_BLOCK_403",
    "checked_at": 1798086456302
  },
  {
    "date": "2026-04-16",
    "course": "ST",
    "result": "NO_MEETING",
    "http_status": 200,
    "response_ms": 2860,
    "error_type": "",
    "checked_at": 1798090951208
  }
]
```

### research_backfill_reliability（1 行）

Worker 可靠性單例狀態（租約鎖/心跳/游標/403 熔斷與 PAUSED_ACCESS_BLOCK），系統生成。樣本中 lock_token 已遮蔽。

- 主鍵：id（固定 1）
- 外部匯入：唔接受，系統生成

| 欄位 | 類型 | DB 必填 | 匯入要求 | 單位 | 意義 | 缺失處理 |
|---|---|---|---|---|---|---|
| id | INTEGER | 是 | not-importable |  | 單例主鍵，固定 1 |  |
| lock_until | INTEGER | 是 | not-importable | Unix epoch 毫秒 | 租約鎖到期時間 |  |
| lock_token | TEXT | 是 | not-importable |  | 租約鎖權杖（匯出樣本遮蔽） |  |
| heartbeat_at | INTEGER | 否（可 NULL） | not-importable | Unix epoch 毫秒 | 心跳時間 |  |
| cursor_date | TEXT | 是 | not-importable | YYYY-MM-DD | 探索游標日期 |  |
| circuit_state | TEXT | 是 | not-importable |  | CLOSED/OPEN/HALF_OPEN/PAUSED_ACCESS_BLOCK |  |
| circuit_until | INTEGER | 是 | not-importable | Unix epoch 毫秒 | 熔斷冷卻至 |  |
| consecutive_access_blocks | INTEGER | 是 | not-importable |  | 連續存取限制次數 |  |
| last_access_block_at | INTEGER | 否（可 NULL） | not-importable | Unix epoch 毫秒 | 最後存取限制時間 |  |
| degraded | INTEGER | 是 | not-importable |  | 降頻模式 0/1 |  |
| reliability_since | INTEGER | 否（可 NULL） | not-importable | Unix epoch 毫秒 | 可靠性模組啟用時間 |  |
| updated_at | INTEGER | 是 | not-importable | Unix epoch 毫秒 | 更新時間 |  |
| note | TEXT | 是 | not-importable |  | 狀態備註 |  |
| paused_at | INTEGER | 否（可 NULL） | not-importable | Unix epoch 毫秒 | PAUSED_ACCESS_BLOCK 暫停時間 |  |
| pause_reason | TEXT | 是 | not-importable |  | 暫停原因 |  |

真實樣本（1 筆，全表只有咁多）：

```json
[
  {
    "id": 1,
    "lock_until": 0,
    "lock_token": "",
    "heartbeat_at": 1798090981445,
    "cursor_date": "2026-04-13",
    "circuit_state": "PAUSED_ACCESS_BLOCK",
    "circuit_until": 0,
    "consecutive_access_blocks": 2,
    "last_access_block_at": 1798090982208,
    "degraded": 1,
    "reliability_since": 1798086447386,
    "updated_at": 1798090982208,
    "note": "冷卻後半開探測再次遇 HTTP 403（探索 HTTP 失敗 0、下載 HTTP 失敗 1），按 owner 指示暫停歷史回填並報告；唔自動恢復，正式同步/T-5/收市/結算優先",
    "paused_at": 1798090982208,
    "pause_reason": "冷卻後半開探測再次遇 HTTP 403（探索 HTTP 失敗 0、下載 HTTP 失敗 1），按 owner 指示暫停歷史回填並報告；唔自動恢復，正式同步/T-5/收市/結算優先"
  }
]
```

### research_model_runs（5 行）

V1.3.1–V1.4 研究模型運行/合成驗收證據（隔離，唔入正式運行），系統生成。

- 主鍵：id（自增）；run_key 唯一
- 外部匯入：唔接受，系統生成

| 欄位 | 類型 | DB 必填 | 匯入要求 | 單位 | 意義 | 缺失處理 |
|---|---|---|---|---|---|---|
| id | INTEGER | 是 | not-importable |  | 記錄編號 |  |
| run_key | TEXT | 是 | not-importable |  | 運行唯一鍵（冪等） |  |
| kind | TEXT | 是 | not-importable |  | 運行類型（合成驗收/訓練等） |  |
| status | TEXT | 是 | not-importable |  | 運行狀態 |  |
| feature_version | TEXT | 是 | not-importable |  | 特徵版本 |  |
| seed | INTEGER | 否（可 NULL） | not-importable |  | 隨機種子 |  |
| params_json | TEXT | 是 | not-importable |  | 參數 JSON |  |
| evidence_json | TEXT | 是 | not-importable |  | 驗收證據 JSON |  |
| created_at | INTEGER | 是 | not-importable | Unix epoch 毫秒 | 建立時間 |  |

真實樣本（5 筆）：

```json
[
  {
    "id": 1,
    "run_key": "synthetic-1798084312012",
    "kind": "SYNTHETIC_ACCEPTANCE",
    "status": "PASS",
    "feature_version": "feat-v1.3.2-core1",
    "seed": 20261224,
    "params_json": "{\"days\":30,\"racesPerDay\":10,\"epochs\":250,\"lr\":0.5,\"l2\":0.05}",
    "evidence_json": "{\"kind\":\"SYNTHETIC_ACCEPTANCE\",\"seed\":20261224,\"featureVersion\":\"feat-v1.3.2-core1\",\"leakage\":{\"pass\":true,\"note\":\"改當場分段/走位/賽果後賽前特徵不變\"},\"weightClassification\":{\"diff\":7,\"classification\":\"ALLOWANCE_EXPLAINED\",\"allowanceImplied\":7,\"note\":\"差額 7 磅與見習騎師減磅級別吻合：PDF 為宣佈負磅、保存值為減磅後實際負磅，定義不同，唔係配對錯誤；四欄分開儲存，超磅另計\"},\"walkForward\":{\"split\":\"賽日劃分：訓練 180 場 / 校準 40 場 / OOS 80 場（完整賽日邊界，參數只用訓練+校準）\",\"commonSampleRaces\":80,\"exclusions\":\"合成數據無排除；真實回測另列完整樣本同排除原因\",\"models\":{\"M01\":{\"status\":\"PASS_SYNTHETIC\",\"dim\":15,\"temp…[截斷，原長 7411 字元]",
    "created_at": 1798084312963
  },
  {
    "id": 2,
    "run_key": "data-quality-2026-12-24-v1",
    "kind": "DATA_QUALITY_AUDIT",
    "status": "APPLIED",
    "feature_version": "research-data-quality-2026-12-24",
    "seed": null,
    "params_json": "{\"scope\":\"research tables only\",\"externalRequests\":0,\"externalImport\":false,\"circuitState\":\"PAUSED_ACCESS_BLOCK\"}",
    "evidence_json": "{\"before\":{\"counts\":{\"rawRaces\":505,\"validRaces\":504,\"incompleteRaces\":1,\"legacyTrainableRaces\":457,\"coreTrainableRaces\":398,\"strictCoreTrainableRaces\":382,\"extendedStrictTrainableRaces\":0,\"runners\":6327,\"sectionals\":22695},\"definitions\":{\"valid\":\"≥5 出賽記錄 + 有冠軍 + 分段覆蓋 ≥80%；只代表賽果/分段完整，唔代表路程或防洩漏欄位齊全\",\"legacyTrainable\":\"舊口徑：≥8 出賽、全有名次、≥8 匹有分段；未排除 distance≤0，唔再作實際可訓練數\",\"coreTrainable\":\"有效場 + distance>0 + surface 已知 + track 已知或 NOT_APPLICABLE + ≥8 出賽、全有名次、≥8 匹有分段\",\"strictCoreTrainable\":\"Core 可訓練 + 賽事…[截斷，原長 29585 字元]",
    "created_at": 1798095516718
  },
  {
    "id": 3,
    "run_key": "pilot-457-da80443c1c12",
    "kind": "V14_PILOT_457",
    "status": "COMPLETED_SHADOW_ACCEPTED",
    "feature_version": "feat-v1.4-pilot457-1",
    "seed": 20261224,
    "params_json": "{\"snapshotChecksum\":\"da80443c1c124ba5dc014700f2ca129716877afbd2f1a766995b43bfa47f2072\",\"featureMatrixChecksum\":\"8d4921a230a1a693e79ee7f3e1c1daa47bf480b112dff8e580bd78752f3c0fae\",\"splits\":{\"races\":457,\"raceDays\":56,\"trainingRaces\":253,\"trainingDays\":33,\"validationRaces\":96,\"validationDays\":11,\"oosRaces\":108,\"oosDays\":12},\"walkForward\":\"Date-based Walk-forward\",\"pointInTimeVerified\":false,\"treeChecksumMatch\":true}",
    "evidence_json": "{\"kind\":\"V14_PILOT_457\",\"runKey\":\"pilot-457-da80443c1c12\",\"generatedAt\":1798098040765,\"generatedAtIso\":\"2026-12-24T07:40:40.765Z\",\"approval\":\"Owner 2026-12-24 正式批准 V1.4 Pilot 例外（457 場）；1,000 場門檻繼續適用於 V1.4 Full。\",\"walkForward\":\"Date-based Walk-forward\",\"pointInTimeVerified\":false,\"snapshot\":{\"checksum\":\"da80443c1c124ba5dc014700f2ca129716877afbd2f1a766995b43bfa47f2072\",\"featureMatrixChecksum\":\"8d4921a230a1a693e79ee7f3e1c1daa47bf480b112dff8e580bd78752f3c0fae\",\"featureVersion\":\"feat-v1.4-pilot457-1\"…[截斷，原長 4135693 字元]",
    "created_at": 1798098040765
  },
  {
    "id": 4,
    "run_key": "v141-da80443c1c12-d1",
    "kind": "V141_DIAGNOSTICS",
    "status": "COMPLETED",
    "feature_version": "feat-v1.4-pilot457-1",
    "seed": 20261224,
    "params_json": "{\"version\":\"v1.4.1-diagnostics-1\",\"pilotChecksum\":\"da80443c1c124ba5dc014700f2ca129716877afbd2f1a766995b43bfa47f2072\",\"treeChecksumMatch\":true,\"oosUsedForSelection\":false}",
    "evidence_json": "{\"kind\":\"V141_DIAGNOSTICS\",\"version\":\"v1.4.1-diagnostics-1\",\"runKey\":\"v141-da80443c1c12-d1\",\"generatedAt\":1798099082350,\"generatedAtIso\":\"2026-12-24T07:58:02.350Z\",\"approval\":\"Owner 2026-12-24 批准 V1.4.1 獨立研究實驗；不改動原有 Pilot、Production 及 Shadow。\",\"pilot\":{\"runKey\":\"pilot-457-da80443c1c12\",\"checksum\":\"da80443c1c124ba5dc014700f2ca129716877afbd2f1a766995b43bfa47f2072\",\"featureVersion\":\"feat-v1.4-pilot457-1\",\"sampleRaces\":457,\"oosCommonLogLoss\":{\"M00\":2.1578057186606996,\"M01\":2.414254116219151,\"M02\":2.…[截斷，原長 126477 字元]",
    "created_at": 1798099082350
  },
  {
    "id": 5,
    "run_key": "v142-da80443c1c12-d1",
    "kind": "V142_DESIGN",
    "status": "COMPLETED",
    "feature_version": "feat-v1.4-pilot457-1",
    "seed": 20261224,
    "params_json": "{\"version\":\"v1.4.2-design-1\",\"pilotChecksum\":\"da80443c1c124ba5dc014700f2ca129716877afbd2f1a766995b43bfa47f2072\",\"retraining\":false,\"sdvDataUsed\":false,\"syntheticOnly\":true}",
    "evidence_json": "{\"kind\":\"V142_DESIGN\",\"version\":\"v1.4.2-design-1\",\"generatedAt\":1798101139939,\"generatedAtIso\":\"2026-12-24T08:32:19.939Z\",\"approval\":\"Owner 2026-12-24：接受 V1.4.1 診斷，保留所有模型/特徵/歷史版本；V1.4.1 補充驗收 + V1.4.2 前置設計 + 26 號賽日保護；V1.5 及新模型架構暫不開發，等待 26 號實戰及 SDV 研究結果。\",\"pilot\":{\"checksum\":\"da80443c1c124ba5dc014700f2ca129716877afbd2f1a766995b43bfa47f2072\",\"featureVersion\":\"feat-v1.4-pilot457-1\",\"sampleRaces\":457},\"supplementaryAcceptance\":{\"ablationBootstrap\":{\"status\":\"NOT_COMPLETED_NO_PER_RACE_PREDICTIONS\",\"ro…[截斷，原長 29488 字元]",
    "created_at": 1798101139939
  }
]
```

### research_model_artifacts（9 行）

研究模型 artifact（版本+checksum；歷史訓練受 1,000 場驗收+擁有人確認閘控），系統生成。

- 主鍵：id（自增）
- 外部匯入：唔接受，系統生成

| 欄位 | 類型 | DB 必填 | 匯入要求 | 單位 | 意義 | 缺失處理 |
|---|---|---|---|---|---|---|
| id | INTEGER | 是 | not-importable |  | 記錄編號 |  |
| model_id | TEXT | 是 | not-importable |  | 模型 ID（M00–M05 等） |  |
| model_version | TEXT | 是 | not-importable |  | 模型版本 |  |
| feature_version | TEXT | 是 | not-importable |  | 特徵版本 |  |
| training_kind | TEXT | 是 | not-importable |  | 訓練類型（SYNTHETIC/HISTORICAL 等） |  |
| status | TEXT | 是 | not-importable |  | 狀態（ACCEPTED 等） |  |
| seed | INTEGER | 否（可 NULL） | not-importable |  | 隨機種子 |  |
| params_json | TEXT | 是 | not-importable |  | 參數 JSON |  |
| artifact_json | TEXT | 是 | not-importable |  | 模型 artifact JSON（樹結構等） |  |
| checksum | TEXT | 是 | not-importable |  | artifact checksum |  |
| created_at | INTEGER | 是 | not-importable | Unix epoch 毫秒 | 建立時間 |  |

真實樣本（5 筆）：

```json
[
  {
    "id": 1,
    "model_id": "M01",
    "model_version": "synthetic-1798084312012",
    "feature_version": "feat-v1.3.2-core1",
    "training_kind": "SYNTHETIC",
    "status": "SYNTHETIC_ONLY_NOT_LIVE",
    "seed": 20261224,
    "params_json": "{\"epochs\":250,\"lr\":0.5,\"l2\":0.05,\"temperature\":0.6}",
    "artifact_json": "{\"beta\":[1.0436590369325254,0.09428712888785075,0.08493552263017268,-0.07262838260528362,0.14223237130222205,0.010786057900124444,-0.05830634746580664,0.0952047644785488,0.004687009371090108,0.07160629154340183,-0.30852613562054737,0.10978714137550481,0.04121400573867861,0.3042248745294286,0.1302295242150873],\"temperature\":0.6,\"dim\":15}",
    "checksum": "3224517d4059a2f7b3ba6736fad25df64227ed09769bf265453f11f88b220cdf",
    "created_at": 1798084312980
  },
  {
    "id": 2,
    "model_id": "M02",
    "model_version": "synthetic-1798084312012",
    "feature_version": "feat-v1.3.2-core1",
    "training_kind": "SYNTHETIC",
    "status": "SYNTHETIC_ONLY_NOT_LIVE",
    "seed": 20261224,
    "params_json": "{\"epochs\":250,\"lr\":0.5,\"l2\":0.05,\"temperature\":0.7}",
    "artifact_json": "{\"beta\":[0.8513872344427104,0.09031991630218211,0.08527798210043275,-0.07496080533970381,0.1344116224636587,0.013715556315330621,-0.0656081357129691,0.09561664355345309,0.0018645864061984068,0.06434946490096555,-0.30946811345799147,0.11318341504543487,0.041106388964463336,0.29990883683075453,0.1300765860485797,0.4824078010643897,0.010132479048835396,-0.009665375503232999,0.16934717203316377,-0.11915494006929504,-0.0795400184244697,0.18305020169123132,0.17396782481620857,0.12039155028887968],\"tem…[截斷，原長 523 字元]",
    "checksum": "3259441217f3bdc3f6e0c64218727e1daff5e284a02270b5676674ed1d2394de",
    "created_at": 1798084312993
  },
  {
    "id": 3,
    "model_id": "M03",
    "model_version": "synthetic-1798084312012",
    "feature_version": "feat-v1.3.2-core1",
    "training_kind": "SYNTHETIC",
    "status": "SYNTHETIC_ONLY_NOT_LIVE",
    "seed": 20261224,
    "params_json": "{\"epochs\":250,\"lr\":0.5,\"l2\":0.05,\"temperature\":0.7}",
    "artifact_json": "{\"beta\":[0.7772886065637833,0.09034011164507029,0.08300682387374936,-0.06857064301072138,0.130127170861284,0.012776416265659429,-0.060082591527181824,0.09784924701266026,0.00508258497298173,0.06844958300105293,-0.30709303068681304,0.1184960258845256,0.04016740525782321,0.292615387740739,0.13392351433266927,0.4381326562026805,0.011207818270563979,-0.005486049575368639,0.17138334790836932,-0.11573387411008233,-0.07983602060628817,0.18206581982925452,0.17610584837333537,0.11766452090659338,0.400350…[截斷，原長 623 字元]",
    "checksum": "1f50955318bc75f64c816e3e6e64c8997ea607c29bd91a3be0cfbb2429ac1f59",
    "created_at": 1798084313006
  },
  {
    "id": 4,
    "model_id": "M00",
    "model_version": "pilot-457-da80443c-m00",
    "feature_version": "feat-v1.4-pilot457-1",
    "training_kind": "PILOT_457",
    "status": "PILOT_BENCHMARK",
    "seed": 20261224,
    "params_json": "{\"definition\":\"WIN odds inverse-normalised; historical closing vs forward T-5 separate\",\"snapshotChecksum\":\"da80443c1c124ba5dc014700f2ca129716877afbd2f1a766995b43bfa47f2072\"}",
    "artifact_json": "{\"kind\":\"market\",\"snapshotChecksum\":\"da80443c1c124ba5dc014700f2ca129716877afbd2f1a766995b43bfa47f2072\"}",
    "checksum": "d6ab52237e56a4eca1a1dddd9377a7a790ac4729ef16c8f5bff112fa5fb4bc2e",
    "created_at": 1798098040765
  },
  {
    "id": 5,
    "model_id": "M01",
    "model_version": "pilot-457-da80443c-m01",
    "feature_version": "feat-v1.4-pilot457-1",
    "training_kind": "PILOT_457",
    "status": "PILOT_SHADOW_ACCEPTED",
    "seed": 20261224,
    "params_json": "{\"algorithm\":\"Conditional Logit (Plackett-Luce strength, full-batch gradient descent, dead-heat fractional labels)\",\"epochs\":250,\"learningRate\":0.5,\"l2\":0.05,\"seed\":20261224,\"temperatureGrid\":\"0.6–2.0 step 0.1, Validation Log Loss only\",\"oosUsedForTuning\":false,\"snapshotChecksum\":\"da80443c1c124ba5dc014700f2ca129716877afbd2f1a766995b43bfa47f2072\"}",
    "artifact_json": "{\"beta\":[0.0850852074813117,0.24973418831574665,0.6163904556354822,0.23801002436172095,0.10241519385891037,0.2109086133891632,-0.6339806963747111,0.021108645653617895,0.08653250649929783,-0.051520508279378215,0.022559351348792885,-0.3112073819623574,-0.17439691085396286,0.11542138404570998,0.39408616762010723],\"temperature\":1.1,\"dim\":15,\"featureNames\":[\"form\",\"last_run\",\"jockey_win\",\"trainer_win\",\"combo_place\",\"course_place\",\"draw\",\"weight_rel\",\"body_wt_rel\",\"days_log\",\"experience\",\"dist_up\",\"di…[截斷，原長 621 字元]",
    "checksum": "2ff21fdd23d477d6da2fa8c68826c781e808b695b4a4eda2cd47989adf0d2049",
    "created_at": 1798098040765
  }
]
```

### research_shadow_state（1 行）

Model Shadow 單例狀態（預設停用；啟用需合成驗收+數據閘+已驗收 artifact），系統生成。

- 主鍵：id（固定 1）
- 外部匯入：唔接受，系統生成

| 欄位 | 類型 | DB 必填 | 匯入要求 | 單位 | 意義 | 缺失處理 |
|---|---|---|---|---|---|---|
| id | INTEGER | 是 | not-importable |  | 單例主鍵，固定 1 |  |
| enabled | INTEGER | 是 | not-importable |  | 啟用 0/1 |  |
| activated_at | INTEGER | 否（可 NULL） | not-importable | Unix epoch 毫秒 | 啟用時間 |  |
| data_gate_confirmed_at | INTEGER | 否（可 NULL） | not-importable | Unix epoch 毫秒 | 數據閘確認時間 |  |
| synthetic_acceptance_at | INTEGER | 否（可 NULL） | not-importable | Unix epoch 毫秒 | 合成驗收時間 |  |
| updated_at | INTEGER | 是 | not-importable | Unix epoch 毫秒 | 更新時間 |  |
| note | TEXT | 是 | not-importable |  | 備註 |  |

真實樣本（1 筆，全表只有咁多）：

```json
[
  {
    "id": 1,
    "enabled": 1,
    "activated_at": 1798098069814,
    "data_gate_confirmed_at": null,
    "synthetic_acceptance_at": 1798084313019,
    "updated_at": 1798098069814,
    "note": "V1.4 Pilot M00–M03 前瞻研究已啟用（驗收通過，runKey pilot-457-da80443c1c12）；只讀鎖定 T-5 快照，獨立研究表，唔影響正式 T-5／本金；M04/M05 離線 only 唔入 LIVE；事後重播永久 REPLAY"
  }
]
```

### research_shadow_predictions（144 行）

Model Shadow 預測（只讀正式鎖定快照、獨立表、冪等鍵），系統生成，唔影響正式推薦/帳本。

- 主鍵：id（自增）；(race_id, snapshot_id, model_id, mode) 冪等
- 外部匯入：唔接受，系統生成

| 欄位 | 類型 | DB 必填 | 匯入要求 | 單位 | 意義 | 缺失處理 |
|---|---|---|---|---|---|---|
| id | INTEGER | 是 | not-importable |  | 記錄編號 |  |
| race_id | TEXT | 是 | not-importable |  | Race ID |  |
| snapshot_id | TEXT | 是 | not-importable |  | 正式 T-5 快照 ID |  |
| model_id | TEXT | 是 | not-importable |  | 模型 ID |  |
| mode | TEXT | 是 | not-importable |  | LIVE/REPLAY（永遠分開） |  |
| eligibility | TEXT | 是 | not-importable |  | 資格判定（ELIGIBLE/MISSED 等） |  |
| feature_version | TEXT | 是 | not-importable |  | 特徵版本 |  |
| model_version | TEXT | 是 | not-importable |  | 模型版本 |  |
| decision_locked_at | INTEGER | 否（可 NULL） | not-importable | Unix epoch 毫秒 | 正式決策鎖定時間 |  |
| infer_started_at | INTEGER | 否（可 NULL） | not-importable | Unix epoch 毫秒 | 推理開始時間 |  |
| infer_completed_at | INTEGER | 否（可 NULL） | not-importable | Unix epoch 毫秒 | 推理完成時間 |  |
| post_time_at | INTEGER | 否（可 NULL） | not-importable | Unix epoch 毫秒 | 開跑時間 |  |
| payload_json | TEXT | 是 | not-importable |  | 預測內容 JSON |  |
| created_at | INTEGER | 是 | not-importable | Unix epoch 毫秒 | 建立時間 |  |

真實樣本（5 筆）：

```json
[
  {
    "id": 1,
    "race_id": "SYNTHETIC_PERF",
    "snapshot_id": "synthetic-1798084312012",
    "model_id": "M03",
    "mode": "SYNTHETIC",
    "eligibility": "INELIGIBLE",
    "feature_version": "feat-v1.3.2-core1",
    "model_version": "synthetic",
    "decision_locked_at": null,
    "infer_started_at": null,
    "infer_completed_at": null,
    "post_time_at": null,
    "payload_json": "{\"note\":\"效能演練寫入（研究表）\"}",
    "created_at": 1798084312927
  },
  {
    "id": 2,
    "race_id": "PILOT_ACCEPTANCE",
    "snapshot_id": "pilot-457-da80443c1c12",
    "model_id": "M03",
    "mode": "SYNTHETIC",
    "eligibility": "INELIGIBLE",
    "feature_version": "feat-v1.4-pilot457-1",
    "model_version": "pilot-acceptance",
    "decision_locked_at": null,
    "infer_started_at": null,
    "infer_completed_at": null,
    "post_time_at": null,
    "payload_json": "{\"note\":\"Pilot Shadow 寫入驗收（研究表，冪等 unique key）\",\"perfSummary\":{\"M00\":{\"p50Ms\":0.009,\"p95Ms\":0.034,\"maxMs\":0.034},\"M01\":{\"p50Ms\":4.064,\"p95Ms\":7.509,\"maxMs\":7.509},\"M02\":{\"p50Ms\":3.768,\"p95Ms\":8.718,\"maxMs\":8.718},\"M03\":{\"p50Ms\":3.758,\"p95Ms\":5.698,\"maxMs\":5.698}}}",
    "created_at": 1798098069146
  },
  {
    "id": 3,
    "race_id": "2026-12-26_ST_1",
    "snapshot_id": "prediction-10",
    "model_id": "CL_V355_CHALLENGER",
    "mode": "LIVE",
    "eligibility": "ELIGIBLE",
    "feature_version": "production-features-15",
    "model_version": "cl-v355-2026-12-24",
    "decision_locked_at": 1798259155115,
    "infer_started_at": 1798259187341,
    "infer_completed_at": 1798259187387,
    "post_time_at": 1798259400000,
    "payload_json": "{\"role\":\"CHALLENGER\",\"modelVersion\":\"cl-v355-2026-12-24\",\"temperature\":1,\"fusion\":{\"a\":0,\"b\":1},\"horses\":[{\"horseNo\":1,\"pureWinProb\":0.08658409145972681,\"purePlaceProb\":0.2568118036117764,\"blendedWinProb\":0.08346235359313149,\"blendedPlaceProb\":0.26029784359119545,\"rank\":4},{\"horseNo\":2,\"pureWinProb\":0.11875037376740115,\"purePlaceProb\":0.33796449873006834,\"blendedWinProb\":0.22720307367019135,\"blendedPlaceProb\":0.5744012286258018,\"rank\":1},{\"horseNo\":3,\"pureWinProb\":0.06856943970242528,\"purePlaceP…[截斷，原長 9180 字元]",
    "created_at": 1798259187389
  },
  {
    "id": 4,
    "race_id": "2026-12-26_ST_1",
    "snapshot_id": "prediction-10",
    "model_id": "PILOT_T5_SNAPSHOT",
    "mode": "LIVE",
    "eligibility": "SNAPSHOT",
    "feature_version": "feat-v1.4-pilot457-1",
    "model_version": "pilot-457-da80443c1c12",
    "decision_locked_at": 1798259155115,
    "infer_started_at": 1798259187484,
    "infer_completed_at": 1798259188232,
    "post_time_at": 1798259400000,
    "payload_json": "{\"kind\":\"PILOT_T5_SNAPSHOT\",\"immutable\":true,\"featureVersion\":\"feat-v1.4-pilot457-1\",\"featureNames\":[\"form\",\"last_run\",\"jockey_win\",\"trainer_win\",\"combo_place\",\"course_place\",\"draw\",\"weight_rel\",\"body_wt_rel\",\"days_log\",\"experience\",\"dist_up\",\"dist_down\",\"debut_base\",\"last_odds\",\"speed_figure\",\"speed_missing\",\"last400_ability\",\"last400_missing\",\"recent_form\",\"debut_core\",\"distance_suitability\",\"course_suitability\",\"weight_change_actual\",\"rest_days_log\",\"lead_tendency\",\"closer\",\"pace_benefit\",\"dr…[截斷，原長 22449 字元]",
    "created_at": 1798259188233
  },
  {
    "id": 5,
    "race_id": "2026-12-26_ST_1",
    "snapshot_id": "prediction-10",
    "model_id": "M00",
    "mode": "LIVE",
    "eligibility": "ELIGIBLE",
    "feature_version": "feat-v1.4-pilot457-1",
    "model_version": "pilot-457-da80443c-m00",
    "decision_locked_at": 1798259155115,
    "infer_started_at": 1798259187484,
    "infer_completed_at": 1798259188352,
    "post_time_at": 1798259400000,
    "payload_json": "{\"role\":\"V14_PILOT_FORWARD\",\"modelId\":\"M00\",\"modelVersion\":\"pilot-457-da80443c-m00\",\"featureVersion\":\"feat-v1.4-pilot457-1\",\"oddsBasis\":\"T5_MARKET (locked snapshot, not closing)\",\"horses\":[{\"horseNo\":1,\"brand\":\"L091\",\"name\":\"疾風財子\",\"winProb\":0.08346235359313148,\"rank\":5},{\"horseNo\":2,\"brand\":\"K279\",\"name\":\"萬里雲\",\"winProb\":0.2272030736701913,\"rank\":1},{\"horseNo\":3,\"brand\":\"G192\",\"name\":\"大才\",\"winProb\":0.1258355484942598,\"rank\":2},{\"horseNo\":4,\"brand\":\"L181\",\"name\":\"電子騰飛\",\"winProb\":0.0408965532606344…[截斷，原長 8000 字元]",
    "created_at": 1798259188377
  }
]
```

## CSV／JSON 匯入範本

- CSV 範本檔：import-template-research_races.csv / import-template-research_runners.csv / import-template-research_sectionals.csv（表頭 + 5 筆真實樣本行；正式匯入前移除樣本行）。
- JSON 範本：import-templates.json（欄位、必填/可選/系統欄位分類 + 真實樣本物件）。
- system 欄位由本系統重算，外部唔需要提供；required 欄位唔可 NULL/空字串。匯入功能未開發，本範本只作格式契約。

## 外部研究資料匯入驗收條件

1. 範圍：只接受 research_races/research_runners/research_sectionals 三張核心表；其餘研究表係系統生成，唔接受外部匯入。任何外部資料唔可直接寫入正式資料庫（races/entries/predictions/bets/ledger 等 Production 表一律禁止）。
2. 暫存隔離：匯入功能未開發；日後如獲批准，必須先入獨立 staging 區完成全部驗收，經擁有人確認先可合併入研究庫，合併前備份、合併可回滾。
3. 來源與授權：每批提供來源名稱、取得方式、授權/條款依據、擷取時間、檔案 SHA-256 checksum 同行數；無來源或授權不明即拒收。
4. 格式：CSV（UTF-8、表頭用本字典 snake_case 欄位名）或 JSON（陣列，每物件一行為一記錄，欄位同名）；數值欄位唔可帶單位文字，時間戳用 epoch 毫秒，日期用 YYYY-MM-DD。
5. 主鍵與冪等：race_id/runner id/sectional id 必須跟本字典格式；批內同鍵重複即拒收該批；同現有研究庫同鍵要逐欄比對，衝突列入報告由擁有人裁決，唔靜默覆寫。
6. 外鍵完整性：每行 runner/sectional 嘅 race_id 必須喺同批或現有研究庫存在；sectional 嘅 (race_id, horse_no) 必須有對應 runner；孤兒行拒收。
7. 必填欄位：標示 required 嘅欄位唔可 NULL/空字串；system 欄位（DERIVED、missing_*、captured_at）由本系統重算，外部提供值唔採納。
8. 有效場門檻：逐場核對 ≥5 出賽記錄、有冠軍、分段覆蓋 ≥80%；唔達標場次標不完整、唔計有效場數，唔阻塞其他場次。
9. 數值合理性：distance>0；placing 1..出賽數且冠軍唯一；segment_time_sec >0 且 ≤60；重量/體重為正數磅；win_odds>1；異常值逐行列出拒收或隔離，唔自動修正。
10. 缺失誠實：rating/gear 只接受賽前來源並附 gear_status；KNOWN_NONE 必須有賽前記錄證明；缺失用 NULL/空字串，禁止 0 填補同賽後倒填。
11. 防洩漏：每行附 source/available_at/availability_confidence/feature_cutoff；賽後欄位 available_at 唔可早於賽事公布；UNCONFIRMED 標明並排除嚴格回測。
12. 重量定義分開：declared/allowance/overweight/actual 四個定義唔可混用或互相推算冒充；無已驗證來源就 NULL。
13. 抽樣核對：合併前隨機抽樣同官方賽果/分段頁逐欄核對（名次、完成時間、分段、負磅），不一致率同樣本數寫入驗收報告；核對唔可引發密集抓取，遵守網站存取限制。
14. 覆蓋率報告：逐欄 present/total/coverage% 同缺失清單（逐場逐欄）隨批提交；同匯出時現有研究庫基線比較，覆蓋倒退要解釋。
15. 擁有人閘：驗收報告（行數、拒收、衝突、覆蓋、抽樣結果）經擁有人確認先合併；合併後重算有效場數同 Tier 分布並記錄 audit；未達 1,000 場維持未完成，唔因匯入自動開歷史訓練閘。

## 已有賽事清單（有效 504 / 原始 505 場）

完整逐場清單見 research-races.csv 同 JSON raceList；下表同 CSV 一致。

| race_id | 日期 | 馬場 | 場次 | 路程 | 出賽 | 分段覆蓋% | 有效 | Core | 嚴格Core | 缺評分 | 缺配備 | 缺分段 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-04-19_ST_1 | 2026-04-19 | ST | 1 | 1800 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-04-19_ST_2 | 2026-04-19 | ST | 2 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-04-19_ST_3 | 2026-04-19 | ST | 3 | 1000 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-04-19_ST_4 | 2026-04-19 | ST | 4 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-04-19_ST_5 | 2026-04-19 | ST | 5 | 1600 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-04-19_ST_6 | 2026-04-19 | ST | 6 | 1650 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-04-22_HV_1 | 2026-04-22 | HV | 1 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-04-22_HV_2 | 2026-04-22 | HV | 2 | 1650 | 12 | 91.7 | 是 | 否 | 否 | 12 | 12 | 1 |
| 2026-04-22_HV_3 | 2026-04-22 | HV | 3 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-04-22_HV_4 | 2026-04-22 | HV | 4 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-04-22_HV_5 | 2026-04-22 | HV | 5 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-04-22_HV_6 | 2026-04-22 | HV | 6 | 1000 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-04-22_HV_7 | 2026-04-22 | HV | 7 | 1000 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-04-22_HV_8 | 2026-04-22 | HV | 8 | 1800 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-04-22_HV_9 | 2026-04-22 | HV | 9 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-04-26_ST_1 | 2026-04-26 | ST | 1 | 1200 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-04-26_ST_2 | 2026-04-26 | ST | 2 | 1600 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-04-26_ST_3 | 2026-04-26 | ST | 3 | 1200 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-04-26_ST_4 | 2026-04-26 | ST | 4 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-04-26_ST_5 | 2026-04-26 | ST | 5 | 1200 | 8 | 100 | 是 | 是 | 是 | 8 | 8 | 0 |
| 2026-04-26_ST_6 | 2026-04-26 | ST | 6 | 1200 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-04-29_HV_1 | 2026-04-29 | HV | 1 | 1800 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-04-29_HV_2 | 2026-04-29 | HV | 2 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-04-29_HV_3 | 2026-04-29 | HV | 3 | 2200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-04-29_HV_4 | 2026-04-29 | HV | 4 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-04-29_HV_5 | 2026-04-29 | HV | 5 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-04-29_HV_6 | 2026-04-29 | HV | 6 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-04-29_HV_7 | 2026-04-29 | HV | 7 | 1000 | 10 | 100 | 是 | 是 | 是 | 10 | 10 | 0 |
| 2026-04-29_HV_8 | 2026-04-29 | HV | 8 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-04-29_HV_9 | 2026-04-29 | HV | 9 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-05-03_ST_1 | 2026-05-03 | ST | 1 | 1200 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-05-03_ST_2 | 2026-05-03 | ST | 2 | 1200 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-05-03_ST_3 | 2026-05-03 | ST | 3 | 1400 | 14 | 92.9 | 是 | 否 | 否 | 14 | 14 | 1 |
| 2026-05-03_ST_4 | 2026-05-03 | ST | 4 | 1200 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-05-03_ST_5 | 2026-05-03 | ST | 5 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-05-03_ST_6 | 2026-05-03 | ST | 6 | 2400 | 7 | 100 | 是 | 否 | 否 | 7 | 7 | 0 |
| 2026-05-06_ST_1 | 2026-05-06 | ST | 1 | 1650 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-05-06_ST_2 | 2026-05-06 | ST | 2 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-05-06_ST_3 | 2026-05-06 | ST | 3 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-05-06_ST_4 | 2026-05-06 | ST | 4 | 1800 | 11 | 100 | 是 | 是 | 是 | 11 | 11 | 0 |
| 2026-05-06_ST_5 | 2026-05-06 | ST | 5 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-05-06_ST_6 | 2026-05-06 | ST | 6 | 1650 | 13 | 100 | 是 | 是 | 是 | 13 | 13 | 0 |
| 2026-05-06_ST_7 | 2026-05-06 | ST | 7 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-05-06_ST_8 | 2026-05-06 | ST | 8 | 1650 | 14 | 92.9 | 是 | 否 | 否 | 14 | 14 | 1 |
| 2026-05-06_ST_9 | 2026-05-06 | ST | 9 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-05-09_ST_1 | 2026-05-09 | ST | 1 | 1000 | 10 | 100 | 是 | 是 | 是 | 10 | 10 | 0 |
| 2026-05-09_ST_2 | 2026-05-09 | ST | 2 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-05-09_ST_3 | 2026-05-09 | ST | 3 | 1400 | 14 | 100 | 是 | 否 | 否 | 14 | 14 | 0 |
| 2026-05-09_ST_4 | 2026-05-09 | ST | 4 | 1000 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-05-09_ST_5 | 2026-05-09 | ST | 5 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-05-09_ST_6 | 2026-05-09 | ST | 6 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-05-13_HV_1 | 2026-05-13 | HV | 1 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-05-13_HV_2 | 2026-05-13 | HV | 2 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-05-13_HV_3 | 2026-05-13 | HV | 3 | 1650 | 9 | 100 | 是 | 是 | 是 | 9 | 9 | 0 |
| 2026-05-13_HV_4 | 2026-05-13 | HV | 4 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-05-13_HV_5 | 2026-05-13 | HV | 5 | 1800 | 10 | 90 | 是 | 否 | 否 | 10 | 10 | 1 |
| 2026-05-13_HV_6 | 2026-05-13 | HV | 6 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-05-13_HV_7 | 2026-05-13 | HV | 7 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-05-13_HV_8 | 2026-05-13 | HV | 8 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-05-13_HV_9 | 2026-05-13 | HV | 9 | 1650 | 11 | 100 | 是 | 是 | 是 | 11 | 11 | 0 |
| 2026-05-17_ST_1 | 2026-05-17 | ST | 1 | 1800 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-05-17_ST_2 | 2026-05-17 | ST | 2 | 1000 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-05-17_ST_3 | 2026-05-17 | ST | 3 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-05-17_ST_4 | 2026-05-17 | ST | 4 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-05-17_ST_5 | 2026-05-17 | ST | 5 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-05-17_ST_6 | 2026-05-17 | ST | 6 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-05-20_HV_1 | 2026-05-20 | HV | 1 | 1000 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-05-20_HV_2 | 2026-05-20 | HV | 2 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-05-20_HV_3 | 2026-05-20 | HV | 3 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-05-20_HV_4 | 2026-05-20 | HV | 4 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-05-20_HV_5 | 2026-05-20 | HV | 5 | 1000 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-05-20_HV_6 | 2026-05-20 | HV | 6 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-05-20_HV_7 | 2026-05-20 | HV | 7 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-05-20_HV_8 | 2026-05-20 | HV | 8 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-05-20_HV_9 | 2026-05-20 | HV | 9 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-05-24_ST_1 | 2026-05-24 | ST | 1 | 1600 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-05-24_ST_2 | 2026-05-24 | ST | 2 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-05-24_ST_3 | 2026-05-24 | ST | 3 | 1200 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-05-24_ST_4 | 2026-05-24 | ST | 4 | 1200 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-05-24_ST_5 | 2026-05-24 | ST | 5 | 1600 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-05-24_ST_6 | 2026-05-24 | ST | 6 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-05-27_HV_1 | 2026-05-27 | HV | 1 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-05-27_HV_2 | 2026-05-27 | HV | 2 | 2200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-05-27_HV_3 | 2026-05-27 | HV | 3 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-05-27_HV_4 | 2026-05-27 | HV | 4 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-05-27_HV_5 | 2026-05-27 | HV | 5 | 1650 | 10 | 100 | 是 | 是 | 是 | 10 | 10 | 0 |
| 2026-05-27_HV_6 | 2026-05-27 | HV | 6 | 1200 | 12 | 100 | 是 | 否 | 否 | 12 | 12 | 0 |
| 2026-05-27_HV_7 | 2026-05-27 | HV | 7 | 1200 | 12 | 91.7 | 是 | 否 | 否 | 12 | 12 | 1 |
| 2026-05-27_HV_8 | 2026-05-27 | HV | 8 | 1000 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-05-27_HV_9 | 2026-05-27 | HV | 9 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-05-31_ST_1 | 2026-05-31 | ST | 1 | 1200 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-05-31_ST_2 | 2026-05-31 | ST | 2 | 1000 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-05-31_ST_3 | 2026-05-31 | ST | 3 | 1200 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-05-31_ST_4 | 2026-05-31 | ST | 4 | 1200 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-05-31_ST_5 | 2026-05-31 | ST | 5 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-05-31_ST_6 | 2026-05-31 | ST | 6 | 2000 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-06-03_HV_1 | 2026-06-03 | HV | 1 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-06-03_HV_2 | 2026-06-03 | HV | 2 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-06-03_HV_3 | 2026-06-03 | HV | 3 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-06-03_HV_4 | 2026-06-03 | HV | 4 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-06-03_HV_5 | 2026-06-03 | HV | 5 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-06-03_HV_6 | 2026-06-03 | HV | 6 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-06-03_HV_7 | 2026-06-03 | HV | 7 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-06-03_HV_8 | 2026-06-03 | HV | 8 | 1800 | 11 | 100 | 是 | 是 | 是 | 11 | 11 | 0 |
| 2026-06-03_HV_9 | 2026-06-03 | HV | 9 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-06-07_ST_1 | 2026-06-07 | ST | 1 | 1800 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-06-07_ST_2 | 2026-06-07 | ST | 2 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-06-07_ST_3 | 2026-06-07 | ST | 3 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-06-07_ST_4 | 2026-06-07 | ST | 4 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-06-07_ST_5 | 2026-06-07 | ST | 5 | 1800 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-06-07_ST_6 | 2026-06-07 | ST | 6 | 1600 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-06-10_HV_1 | 2026-06-10 | HV | 1 | 1800 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-06-10_HV_2 | 2026-06-10 | HV | 2 | 1650 | 12 | 83.3 | 是 | 否 | 否 | 12 | 12 | 2 |
| 2026-06-10_HV_3 | 2026-06-10 | HV | 3 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-06-10_HV_4 | 2026-06-10 | HV | 4 | 1000 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-06-10_HV_5 | 2026-06-10 | HV | 5 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-06-10_HV_6 | 2026-06-10 | HV | 6 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-06-10_HV_7 | 2026-06-10 | HV | 7 | 1800 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-06-10_HV_8 | 2026-06-10 | HV | 8 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-06-10_HV_9 | 2026-06-10 | HV | 9 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-06-13_ST_1 | 2026-06-13 | ST | 1 | 1000 | 7 | 100 | 是 | 否 | 否 | 7 | 7 | 0 |
| 2026-06-13_ST_2 | 2026-06-13 | ST | 2 | 1200 | 12 | 91.7 | 是 | 否 | 否 | 12 | 12 | 1 |
| 2026-06-13_ST_3 | 2026-06-13 | ST | 3 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-06-13_ST_4 | 2026-06-13 | ST | 4 | 1800 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-06-13_ST_6 | 2026-06-13 | ST | 6 | 1400 | 14 | 100 | 是 | 否 | 否 | 14 | 14 | 0 |
| 2026-06-21_ST_1 | 2026-06-21 | ST | 1 | 1000 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-06-21_ST_10 | 2026-06-21 | ST | 10 | 1200 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-06-21_ST_11 | 2026-06-21 | ST | 11 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-06-21_ST_2 | 2026-06-21 | ST | 2 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-06-21_ST_3 | 2026-06-21 | ST | 3 | 1200 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-06-21_ST_4 | 2026-06-21 | ST | 4 | 1200 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-06-21_ST_5 | 2026-06-21 | ST | 5 | 1600 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-06-21_ST_6 | 2026-06-21 | ST | 6 | 1400 | 14 | 92.9 | 是 | 否 | 否 | 14 | 14 | 1 |
| 2026-06-21_ST_7 | 2026-06-21 | ST | 7 | 1400 | 10 | 100 | 是 | 是 | 是 | 10 | 10 | 0 |
| 2026-06-21_ST_8 | 2026-06-21 | ST | 8 | 2000 | 13 | 100 | 是 | 是 | 是 | 13 | 13 | 0 |
| 2026-06-21_ST_9 | 2026-06-21 | ST | 9 | 1800 | 12 | 91.7 | 是 | 否 | 否 | 12 | 12 | 1 |
| 2026-06-24_HV_1 | 2026-06-24 | HV | 1 | 2200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-06-24_HV_2 | 2026-06-24 | HV | 2 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-06-24_HV_3 | 2026-06-24 | HV | 3 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-06-27_ST_1 | 2026-06-27 | ST | 1 | 1200 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-06-27_ST_10 | 2026-06-27 | ST | 10 | 1200 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-06-27_ST_11 | 2026-06-27 | ST | 11 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-06-27_ST_2 | 2026-06-27 | ST | 2 | 1200 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-06-27_ST_3 | 2026-06-27 | ST | 3 | 1200 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-06-27_ST_4 | 2026-06-27 | ST | 4 | 2000 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-06-27_ST_5 | 2026-06-27 | ST | 5 | 1650 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-06-27_ST_6 | 2026-06-27 | ST | 6 | 1200 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-06-27_ST_7 | 2026-06-27 | ST | 7 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-06-27_ST_8 | 2026-06-27 | ST | 8 | 1000 | 11 | 100 | 是 | 是 | 是 | 11 | 11 | 0 |
| 2026-06-27_ST_9 | 2026-06-27 | ST | 9 | 1650 | 14 | 100 | 是 | 否 | 否 | 14 | 14 | 0 |
| 2026-07-01_ST_1 | 2026-07-01 | ST | 1 | 1600 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-07-01_ST_10 | 2026-07-01 | ST | 10 | 1600 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-07-01_ST_11 | 2026-07-01 | ST | 11 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-07-01_ST_2 | 2026-07-01 | ST | 2 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-07-01_ST_3 | 2026-07-01 | ST | 3 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-07-01_ST_4 | 2026-07-01 | ST | 4 | 1000 | 14 | 92.9 | 是 | 否 | 否 | 14 | 14 | 1 |
| 2026-07-01_ST_5 | 2026-07-01 | ST | 5 | 1400 | 10 | 100 | 是 | 是 | 是 | 10 | 10 | 0 |
| 2026-07-01_ST_6 | 2026-07-01 | ST | 6 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-07-01_ST_7 | 2026-07-01 | ST | 7 | 1000 | 14 | 0 | 否（分段覆蓋不足（0% < 80%）） | 否 | 否 | 14 | 14 | 14 |
| 2026-07-01_ST_8 | 2026-07-01 | ST | 8 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-07-01_ST_9 | 2026-07-01 | ST | 9 | 1600 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-07-04_ST_1 | 2026-07-04 | ST | 1 | 1200 | 10 | 100 | 是 | 是 | 是 | 10 | 10 | 0 |
| 2026-07-04_ST_10 | 2026-07-04 | ST | 10 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-07-04_ST_11 | 2026-07-04 | ST | 11 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-07-04_ST_2 | 2026-07-04 | ST | 2 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-07-04_ST_3 | 2026-07-04 | ST | 3 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-07-04_ST_4 | 2026-07-04 | ST | 4 | 1200 | 7 | 100 | 是 | 否 | 否 | 7 | 7 | 0 |
| 2026-07-04_ST_5 | 2026-07-04 | ST | 5 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-07-04_ST_6 | 2026-07-04 | ST | 6 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-07-04_ST_7 | 2026-07-04 | ST | 7 | 1200 | 12 | 91.7 | 是 | 否 | 否 | 12 | 12 | 1 |
| 2026-07-04_ST_8 | 2026-07-04 | ST | 8 | 1800 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-07-04_ST_9 | 2026-07-04 | ST | 9 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-07-08_HV_1 | 2026-07-08 | HV | 1 | 1000 | 12 | 91.7 | 是 | 否 | 否 | 12 | 12 | 1 |
| 2026-07-08_HV_2 | 2026-07-08 | HV | 2 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-07-08_HV_3 | 2026-07-08 | HV | 3 | 1000 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-07-08_HV_4 | 2026-07-08 | HV | 4 | 1650 | 8 | 100 | 是 | 是 | 是 | 8 | 8 | 0 |
| 2026-07-08_HV_5 | 2026-07-08 | HV | 5 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-07-08_HV_6 | 2026-07-08 | HV | 6 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-07-08_HV_7 | 2026-07-08 | HV | 7 | 1000 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-07-08_HV_8 | 2026-07-08 | HV | 8 | 1800 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-07-08_HV_9 | 2026-07-08 | HV | 9 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-07-12_ST_1 | 2026-07-12 | ST | 1 | 1800 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-07-12_ST_10 | 2026-07-12 | ST | 10 | 1600 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-07-12_ST_11 | 2026-07-12 | ST | 11 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-07-12_ST_2 | 2026-07-12 | ST | 2 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-07-12_ST_3 | 2026-07-12 | ST | 3 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-07-12_ST_4 | 2026-07-12 | ST | 4 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-07-12_ST_5 | 2026-07-12 | ST | 5 | 1200 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-07-12_ST_6 | 2026-07-12 | ST | 6 | 1200 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-07-12_ST_7 | 2026-07-12 | ST | 7 | 1600 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-07-12_ST_8 | 2026-07-12 | ST | 8 | 1600 | 13 | 92.3 | 是 | 否 | 否 | 13 | 13 | 1 |
| 2026-07-12_ST_9 | 2026-07-12 | ST | 9 | 1200 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-07-15_HV_1 | 2026-07-15 | HV | 1 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-07-15_HV_2 | 2026-07-15 | HV | 2 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-07-15_HV_3 | 2026-07-15 | HV | 3 | 1800 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-07-15_HV_4 | 2026-07-15 | HV | 4 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-07-15_HV_5 | 2026-07-15 | HV | 5 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-07-15_HV_6 | 2026-07-15 | HV | 6 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-07-15_HV_7 | 2026-07-15 | HV | 7 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-07-15_HV_8 | 2026-07-15 | HV | 8 | 1200 | 11 | 100 | 是 | 是 | 是 | 11 | 11 | 0 |
| 2026-07-15_HV_9 | 2026-07-15 | HV | 9 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-09-06_ST_1 | 2026-09-06 | ST | 1 | 1200 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-09-06_ST_10 | 2026-09-06 | ST | 10 | 1200 | 13 | 100 | 是 | 是 | 是 | 13 | 13 | 0 |
| 2026-09-06_ST_2 | 2026-09-06 | ST | 2 | 1000 | 11 | 100 | 是 | 是 | 是 | 11 | 11 | 0 |
| 2026-09-06_ST_3 | 2026-09-06 | ST | 3 | 1200 | 6 | 100 | 是 | 否 | 否 | 6 | 6 | 0 |
| 2026-09-06_ST_4 | 2026-09-06 | ST | 4 | 1600 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-09-06_ST_5 | 2026-09-06 | ST | 5 | 1200 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-09-06_ST_6 | 2026-09-06 | ST | 6 | 1200 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-09-06_ST_7 | 2026-09-06 | ST | 7 | 1400 | 9 | 88.9 | 是 | 否 | 否 | 9 | 9 | 1 |
| 2026-09-06_ST_8 | 2026-09-06 | ST | 8 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-09-06_ST_9 | 2026-09-06 | ST | 9 | 1400 | 11 | 100 | 是 | 是 | 是 | 11 | 11 | 0 |
| 2026-09-09_HV_1 | 2026-09-09 | HV | 1 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-09-09_HV_2 | 2026-09-09 | HV | 2 | 1650 | 10 | 100 | 是 | 是 | 是 | 10 | 10 | 0 |
| 2026-09-09_HV_3 | 2026-09-09 | HV | 3 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-09-09_HV_4 | 2026-09-09 | HV | 4 | 1650 | 11 | 100 | 是 | 是 | 是 | 11 | 11 | 0 |
| 2026-09-09_HV_5 | 2026-09-09 | HV | 5 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-09-09_HV_6 | 2026-09-09 | HV | 6 | 1000 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-09-09_HV_7 | 2026-09-09 | HV | 7 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-09-09_HV_8 | 2026-09-09 | HV | 8 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-09-13_ST_1 | 2026-09-13 | ST | 1 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-09-13_ST_10 | 2026-09-13 | ST | 10 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-09-13_ST_2 | 2026-09-13 | ST | 2 | 1000 | 13 | 100 | 是 | 是 | 是 | 13 | 13 | 0 |
| 2026-09-13_ST_3 | 2026-09-13 | ST | 3 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-09-13_ST_4 | 2026-09-13 | ST | 4 | 1200 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-09-13_ST_5 | 2026-09-13 | ST | 5 | 1200 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-09-13_ST_6 | 2026-09-13 | ST | 6 | 1600 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-09-13_ST_7 | 2026-09-13 | ST | 7 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-09-13_ST_8 | 2026-09-13 | ST | 8 | 1000 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-09-13_ST_9 | 2026-09-13 | ST | 9 | 1200 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-09-16_HV_1 | 2026-09-16 | HV | 1 | 1000 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-09-16_HV_2 | 2026-09-16 | HV | 2 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-09-16_HV_3 | 2026-09-16 | HV | 3 | 1800 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-09-16_HV_4 | 2026-09-16 | HV | 4 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-09-16_HV_5 | 2026-09-16 | HV | 5 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-09-16_HV_6 | 2026-09-16 | HV | 6 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-09-16_HV_7 | 2026-09-16 | HV | 7 | 1000 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-09-16_HV_8 | 2026-09-16 | HV | 8 | 1650 | 12 | 91.7 | 是 | 否 | 否 | 12 | 12 | 1 |
| 2026-09-23_HV_1 | 2026-09-23 | HV | 1 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-09-23_HV_2 | 2026-09-23 | HV | 2 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-09-23_HV_3 | 2026-09-23 | HV | 3 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-09-23_HV_4 | 2026-09-23 | HV | 4 | 1200 | 12 | 83.3 | 是 | 否 | 否 | 12 | 12 | 2 |
| 2026-09-23_HV_5 | 2026-09-23 | HV | 5 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-09-23_HV_6 | 2026-09-23 | HV | 6 | 1000 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-09-23_HV_7 | 2026-09-23 | HV | 7 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-09-23_HV_8 | 2026-09-23 | HV | 8 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-09-23_HV_9 | 2026-09-23 | HV | 9 | 1800 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-09-27_ST_1 | 2026-09-27 | ST | 1 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-09-27_ST_10 | 2026-09-27 | ST | 10 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-09-27_ST_11 | 2026-09-27 | ST | 11 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-09-27_ST_2 | 2026-09-27 | ST | 2 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-09-27_ST_3 | 2026-09-27 | ST | 3 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-09-27_ST_4 | 2026-09-27 | ST | 4 | 1000 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-09-27_ST_5 | 2026-09-27 | ST | 5 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-09-27_ST_6 | 2026-09-27 | ST | 6 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-09-27_ST_7 | 2026-09-27 | ST | 7 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-09-27_ST_8 | 2026-09-27 | ST | 8 | 1400 | 9 | 100 | 是 | 是 | 是 | 9 | 9 | 0 |
| 2026-09-27_ST_9 | 2026-09-27 | ST | 9 | 1600 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-10-01_ST_1 | 2026-10-01 | ST | 1 | 1200 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-10-01_ST_10 | 2026-10-01 | ST | 10 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-10-01_ST_11 | 2026-10-01 | ST | 11 | 1200 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-10-01_ST_2 | 2026-10-01 | ST | 2 | 1600 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-10-01_ST_3 | 2026-10-01 | ST | 3 | 1000 | 8 | 100 | 是 | 是 | 是 | 8 | 8 | 0 |
| 2026-10-01_ST_4 | 2026-10-01 | ST | 4 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-10-01_ST_5 | 2026-10-01 | ST | 5 | 1000 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-10-01_ST_6 | 2026-10-01 | ST | 6 | 1800 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-10-01_ST_7 | 2026-10-01 | ST | 7 | 1200 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-10-01_ST_8 | 2026-10-01 | ST | 8 | 1200 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-10-01_ST_9 | 2026-10-01 | ST | 9 | 1400 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-10-04_ST_1 | 2026-10-04 | ST | 1 | 1650 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-10-04_ST_10 | 2026-10-04 | ST | 10 | 1000 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-10-04_ST_11 | 2026-10-04 | ST | 11 | 1200 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-10-04_ST_2 | 2026-10-04 | ST | 2 | 1200 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-10-04_ST_3 | 2026-10-04 | ST | 3 | 1650 | 8 | 100 | 是 | 是 | 是 | 8 | 8 | 0 |
| 2026-10-04_ST_4 | 2026-10-04 | ST | 4 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-10-04_ST_5 | 2026-10-04 | ST | 5 | 1650 | 13 | 100 | 是 | 是 | 是 | 13 | 13 | 0 |
| 2026-10-04_ST_6 | 2026-10-04 | ST | 6 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-10-04_ST_7 | 2026-10-04 | ST | 7 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-10-04_ST_8 | 2026-10-04 | ST | 8 | 1800 | 11 | 100 | 是 | 是 | 是 | 11 | 11 | 0 |
| 2026-10-04_ST_9 | 2026-10-04 | ST | 9 | 1650 | 12 | 91.7 | 是 | 否 | 否 | 12 | 12 | 1 |
| 2026-10-07_HV_1 | 2026-10-07 | HV | 1 | 1800 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-10-07_HV_2 | 2026-10-07 | HV | 2 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-10-07_HV_3 | 2026-10-07 | HV | 3 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-10-07_HV_4 | 2026-10-07 | HV | 4 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-10-07_HV_5 | 2026-10-07 | HV | 5 | 1000 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-10-07_HV_6 | 2026-10-07 | HV | 6 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-10-07_HV_7 | 2026-10-07 | HV | 7 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-10-07_HV_8 | 2026-10-07 | HV | 8 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-10-07_HV_9 | 2026-10-07 | HV | 9 | 1200 | 12 | 91.7 | 是 | 否 | 否 | 12 | 12 | 1 |
| 2026-10-11_ST_1 | 2026-10-11 | ST | 1 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-10-11_ST_10 | 2026-10-11 | ST | 10 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-10-11_ST_11 | 2026-10-11 | ST | 11 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-10-11_ST_2 | 2026-10-11 | ST | 2 | 1000 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-10-11_ST_3 | 2026-10-11 | ST | 3 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-10-11_ST_4 | 2026-10-11 | ST | 4 | 1200 | 10 | 80 | 是 | 否 | 否 | 10 | 10 | 2 |
| 2026-10-11_ST_5 | 2026-10-11 | ST | 5 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-10-11_ST_6 | 2026-10-11 | ST | 6 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-10-11_ST_7 | 2026-10-11 | ST | 7 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-10-11_ST_8 | 2026-10-11 | ST | 8 | 1600 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-10-11_ST_9 | 2026-10-11 | ST | 9 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-10-14_HV_1 | 2026-10-14 | HV | 1 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-10-14_HV_2 | 2026-10-14 | HV | 2 | 1650 | 10 | 100 | 是 | 是 | 是 | 10 | 10 | 0 |
| 2026-10-14_HV_3 | 2026-10-14 | HV | 3 | 1650 | 10 | 100 | 是 | 是 | 是 | 10 | 10 | 0 |
| 2026-10-14_HV_4 | 2026-10-14 | HV | 4 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-10-14_HV_5 | 2026-10-14 | HV | 5 | 1200 | 12 | 83.3 | 是 | 否 | 否 | 12 | 12 | 2 |
| 2026-10-14_HV_6 | 2026-10-14 | HV | 6 | 1800 | 9 | 100 | 是 | 是 | 是 | 9 | 9 | 0 |
| 2026-10-14_HV_7 | 2026-10-14 | HV | 7 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-10-14_HV_8 | 2026-10-14 | HV | 8 | 1800 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-10-14_HV_9 | 2026-10-14 | HV | 9 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-10-19_ST_1 | 2026-10-19 | ST | 1 | 1800 | 13 | 100 | 是 | 是 | 是 | 13 | 13 | 0 |
| 2026-10-19_ST_10 | 2026-10-19 | ST | 10 | 1600 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-10-19_ST_11 | 2026-10-19 | ST | 11 | 1400 | 14 | 92.9 | 是 | 否 | 否 | 14 | 14 | 1 |
| 2026-10-19_ST_2 | 2026-10-19 | ST | 2 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-10-19_ST_3 | 2026-10-19 | ST | 3 | 1800 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-10-19_ST_4 | 2026-10-19 | ST | 4 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-10-19_ST_5 | 2026-10-19 | ST | 5 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-10-19_ST_6 | 2026-10-19 | ST | 6 | 1000 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-10-19_ST_7 | 2026-10-19 | ST | 7 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-10-19_ST_8 | 2026-10-19 | ST | 8 | 1600 | 12 | 91.7 | 是 | 否 | 否 | 12 | 12 | 1 |
| 2026-10-19_ST_9 | 2026-10-19 | ST | 9 | 1200 | 12 | 91.7 | 是 | 否 | 否 | 12 | 12 | 1 |
| 2026-10-21_HV_1 | 2026-10-21 | HV | 1 | 1650 | 11 | 90.9 | 是 | 否 | 否 | 11 | 11 | 1 |
| 2026-10-21_HV_2 | 2026-10-21 | HV | 2 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-10-21_HV_3 | 2026-10-21 | HV | 3 | 1650 | 10 | 100 | 是 | 是 | 是 | 10 | 10 | 0 |
| 2026-10-21_HV_4 | 2026-10-21 | HV | 4 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-10-21_HV_5 | 2026-10-21 | HV | 5 | 1000 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-10-21_HV_6 | 2026-10-21 | HV | 6 | 1000 | 10 | 100 | 是 | 是 | 是 | 10 | 10 | 0 |
| 2026-10-21_HV_7 | 2026-10-21 | HV | 7 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-10-21_HV_8 | 2026-10-21 | HV | 8 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-10-21_HV_9 | 2026-10-21 | HV | 9 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-10-25_ST_1 | 2026-10-25 | ST | 1 | 1200 | 11 | 90.9 | 是 | 否 | 否 | 11 | 11 | 1 |
| 2026-10-25_ST_10 | 2026-10-25 | ST | 10 | 1200 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-10-25_ST_11 | 2026-10-25 | ST | 11 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-10-25_ST_2 | 2026-10-25 | ST | 2 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-10-25_ST_3 | 2026-10-25 | ST | 3 | 1600 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-10-25_ST_4 | 2026-10-25 | ST | 4 | 2000 | 11 | 90.9 | 是 | 否 | 否 | 11 | 11 | 1 |
| 2026-10-25_ST_5 | 2026-10-25 | ST | 5 | 1200 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-10-25_ST_6 | 2026-10-25 | ST | 6 | 1000 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-10-25_ST_7 | 2026-10-25 | ST | 7 | 1200 | 9 | 100 | 是 | 是 | 是 | 9 | 9 | 0 |
| 2026-10-25_ST_8 | 2026-10-25 | ST | 8 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-10-25_ST_9 | 2026-10-25 | ST | 9 | 1600 | 13 | 100 | 是 | 是 | 是 | 13 | 13 | 0 |
| 2026-10-28_ST_1 | 2026-10-28 | ST | 1 | 1650 | 11 | 100 | 是 | 是 | 是 | 11 | 11 | 0 |
| 2026-10-28_ST_2 | 2026-10-28 | ST | 2 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-10-28_ST_3 | 2026-10-28 | ST | 3 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-10-28_ST_4 | 2026-10-28 | ST | 4 | 1800 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-10-28_ST_5 | 2026-10-28 | ST | 5 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-10-28_ST_6 | 2026-10-28 | ST | 6 | 1650 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-10-28_ST_7 | 2026-10-28 | ST | 7 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-10-28_ST_8 | 2026-10-28 | ST | 8 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-10-28_ST_9 | 2026-10-28 | ST | 9 | 1650 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-11-01_HV_1 | 2026-11-01 | HV | 1 | 1200 | 12 | 91.7 | 是 | 否 | 否 | 12 | 12 | 1 |
| 2026-11-01_HV_10 | 2026-11-01 | HV | 10 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-01_HV_2 | 2026-11-01 | HV | 2 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-01_HV_3 | 2026-11-01 | HV | 3 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-01_HV_4 | 2026-11-01 | HV | 4 | 1000 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-01_HV_5 | 2026-11-01 | HV | 5 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-01_HV_6 | 2026-11-01 | HV | 6 | 1800 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-01_HV_7 | 2026-11-01 | HV | 7 | 1200 | 10 | 100 | 是 | 是 | 是 | 10 | 10 | 0 |
| 2026-11-01_HV_8 | 2026-11-01 | HV | 8 | 1000 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-01_HV_9 | 2026-11-01 | HV | 9 | 1650 | 12 | 91.7 | 是 | 否 | 否 | 12 | 12 | 1 |
| 2026-11-04_HV_1 | 2026-11-04 | HV | 1 | 1000 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-04_HV_2 | 2026-11-04 | HV | 2 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-04_HV_3 | 2026-11-04 | HV | 3 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-04_HV_4 | 2026-11-04 | HV | 4 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-04_HV_5 | 2026-11-04 | HV | 5 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-04_HV_6 | 2026-11-04 | HV | 6 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-04_HV_7 | 2026-11-04 | HV | 7 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-04_HV_8 | 2026-11-04 | HV | 8 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-04_HV_9 | 2026-11-04 | HV | 9 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-08_ST_1 | 2026-11-08 | ST | 1 | 1800 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-11-08_ST_10 | 2026-11-08 | ST | 10 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-08_ST_11 | 2026-11-08 | ST | 11 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-11-08_ST_2 | 2026-11-08 | ST | 2 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-08_ST_3 | 2026-11-08 | ST | 3 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-08_ST_4 | 2026-11-08 | ST | 4 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-08_ST_5 | 2026-11-08 | ST | 5 | 1600 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-11-08_ST_6 | 2026-11-08 | ST | 6 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-11-08_ST_7 | 2026-11-08 | ST | 7 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-11-08_ST_8 | 2026-11-08 | ST | 8 | 1800 | 13 | 100 | 是 | 是 | 是 | 13 | 13 | 0 |
| 2026-11-08_ST_9 | 2026-11-08 | ST | 9 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-11-11_HV_1 | 2026-11-11 | HV | 1 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-11_HV_2 | 2026-11-11 | HV | 2 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-11_HV_3 | 2026-11-11 | HV | 3 | 1200 | 12 | 91.7 | 是 | 否 | 否 | 12 | 12 | 1 |
| 2026-11-11_HV_4 | 2026-11-11 | HV | 4 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-11_HV_5 | 2026-11-11 | HV | 5 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-11_HV_6 | 2026-11-11 | HV | 6 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-11_HV_7 | 2026-11-11 | HV | 7 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-11_HV_8 | 2026-11-11 | HV | 8 | 1800 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-11_HV_9 | 2026-11-11 | HV | 9 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-14_ST_1 | 2026-11-14 | ST | 1 | 1200 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-11-14_ST_10 | 2026-11-14 | ST | 10 | 1650 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-11-14_ST_11 | 2026-11-14 | ST | 11 | 1600 | 13 | 100 | 是 | 是 | 是 | 13 | 13 | 0 |
| 2026-11-14_ST_2 | 2026-11-14 | ST | 2 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-11-14_ST_3 | 2026-11-14 | ST | 3 | 1650 | 14 | 92.9 | 是 | 否 | 否 | 14 | 14 | 1 |
| 2026-11-14_ST_4 | 2026-11-14 | ST | 4 | 2000 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-11-14_ST_5 | 2026-11-14 | ST | 5 | 1000 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-11-14_ST_7 | 2026-11-14 | ST | 7 | 1200 | 14 | 92.9 | 是 | 否 | 否 | 14 | 14 | 1 |
| 2026-11-14_ST_8 | 2026-11-14 | ST | 8 | 1200 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-11-14_ST_9 | 2026-11-14 | ST | 9 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-11-18_HV_1 | 2026-11-18 | HV | 1 | 2200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-18_HV_2 | 2026-11-18 | HV | 2 | 1000 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-18_HV_3 | 2026-11-18 | HV | 3 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-18_HV_4 | 2026-11-18 | HV | 4 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-18_HV_5 | 2026-11-18 | HV | 5 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-18_HV_6 | 2026-11-18 | HV | 6 | 1000 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-18_HV_7 | 2026-11-18 | HV | 7 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-18_HV_8 | 2026-11-18 | HV | 8 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-18_HV_9 | 2026-11-18 | HV | 9 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-22_ST_1 | 2026-11-22 | ST | 1 | 1200 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-11-22_ST_10 | 2026-11-22 | ST | 10 | 1400 | 14 | 100 | 是 | 否 | 否 | 14 | 14 | 0 |
| 2026-11-22_ST_11 | 2026-11-22 | ST | 11 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-11-22_ST_2 | 2026-11-22 | ST | 2 | 1000 | 14 | 92.9 | 是 | 否 | 否 | 14 | 14 | 1 |
| 2026-11-22_ST_3 | 2026-11-22 | ST | 3 | 1200 | 14 | 85.7 | 是 | 否 | 否 | 14 | 14 | 2 |
| 2026-11-22_ST_4 | 2026-11-22 | ST | 4 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-11-22_ST_5 | 2026-11-22 | ST | 5 | 1200 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-11-22_ST_6 | 2026-11-22 | ST | 6 | 2000 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-22_ST_7 | 2026-11-22 | ST | 7 | 1200 | 6 | 100 | 是 | 否 | 否 | 6 | 6 | 0 |
| 2026-11-22_ST_8 | 2026-11-22 | ST | 8 | 1600 | 9 | 100 | 是 | 是 | 是 | 9 | 9 | 0 |
| 2026-11-22_ST_9 | 2026-11-22 | ST | 9 | 2000 | 10 | 90 | 是 | 否 | 否 | 10 | 10 | 1 |
| 2026-11-25_HV_1 | 2026-11-25 | HV | 1 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-25_HV_2 | 2026-11-25 | HV | 2 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-25_HV_3 | 2026-11-25 | HV | 3 | 1800 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-25_HV_4 | 2026-11-25 | HV | 4 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-25_HV_5 | 2026-11-25 | HV | 5 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-25_HV_6 | 2026-11-25 | HV | 6 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-25_HV_7 | 2026-11-25 | HV | 7 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-25_HV_8 | 2026-11-25 | HV | 8 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-25_HV_9 | 2026-11-25 | HV | 9 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-29_ST_1 | 2026-11-29 | ST | 1 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-11-29_ST_10 | 2026-11-29 | ST | 10 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-11-29_ST_11 | 2026-11-29 | ST | 11 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-29_ST_2 | 2026-11-29 | ST | 2 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-29_ST_3 | 2026-11-29 | ST | 3 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-29_ST_4 | 2026-11-29 | ST | 4 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-11-29_ST_5 | 2026-11-29 | ST | 5 | 1000 | 10 | 100 | 是 | 是 | 是 | 10 | 10 | 0 |
| 2026-11-29_ST_6 | 2026-11-29 | ST | 6 | 1600 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-11-29_ST_7 | 2026-11-29 | ST | 7 | 1600 | 13 | 100 | 是 | 是 | 是 | 13 | 13 | 0 |
| 2026-11-29_ST_8 | 2026-11-29 | ST | 8 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-11-29_ST_9 | 2026-11-29 | ST | 9 | 1600 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-12-02_HV_1 | 2026-12-02 | HV | 1 | 1000 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-12-02_HV_2 | 2026-12-02 | HV | 2 | 1800 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-12-02_HV_3 | 2026-12-02 | HV | 3 | 1200 | 12 | 91.7 | 是 | 否 | 否 | 12 | 12 | 1 |
| 2026-12-02_HV_4 | 2026-12-02 | HV | 4 | 2200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-12-02_HV_5 | 2026-12-02 | HV | 5 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-12-02_HV_6 | 2026-12-02 | HV | 6 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-12-02_HV_7 | 2026-12-02 | HV | 7 | 1000 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-12-02_HV_8 | 2026-12-02 | HV | 8 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-12-02_HV_9 | 2026-12-02 | HV | 9 | 1800 | 12 | 91.7 | 是 | 否 | 否 | 12 | 12 | 1 |
| 2026-12-06_ST_1 | 2026-12-06 | ST | 1 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-12-06_ST_10 | 2026-12-06 | ST | 10 | 1650 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-12-06_ST_11 | 2026-12-06 | ST | 11 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-12-06_ST_2 | 2026-12-06 | ST | 2 | 1650 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-12-06_ST_3 | 2026-12-06 | ST | 3 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-12-06_ST_4 | 2026-12-06 | ST | 4 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-12-06_ST_5 | 2026-12-06 | ST | 5 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-12-06_ST_6 | 2026-12-06 | ST | 6 | 1000 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-12-06_ST_7 | 2026-12-06 | ST | 7 | 1650 | 14 | 100 | 是 | 否 | 否 | 14 | 14 | 0 |
| 2026-12-06_ST_8 | 2026-12-06 | ST | 8 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-12-06_ST_9 | 2026-12-06 | ST | 9 | 1200 | 11 | 100 | 是 | 是 | 是 | 11 | 11 | 0 |
| 2026-12-09_HV_1 | 2026-12-09 | HV | 1 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-12-09_HV_2 | 2026-12-09 | HV | 2 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-12-09_HV_3 | 2026-12-09 | HV | 3 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-12-09_HV_4 | 2026-12-09 | HV | 4 | 1000 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-12-09_HV_5 | 2026-12-09 | HV | 5 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-12-09_HV_6 | 2026-12-09 | HV | 6 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-12-09_HV_7 | 2026-12-09 | HV | 7 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-12-09_HV_8 | 2026-12-09 | HV | 8 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-12-09_HV_9 | 2026-12-09 | HV | 9 | 1800 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-12-13_ST_1 | 2026-12-13 | ST | 1 | 1200 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-12-13_ST_10 | 2026-12-13 | ST | 10 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-12-13_ST_2 | 2026-12-13 | ST | 2 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-12-13_ST_3 | 2026-12-13 | ST | 3 | 1800 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-12-13_ST_4 | 2026-12-13 | ST | 4 | 2400 | 11 | 100 | 是 | 是 | 是 | 11 | 11 | 0 |
| 2026-12-13_ST_5 | 2026-12-13 | ST | 5 | 1200 | 9 | 100 | 是 | 是 | 是 | 9 | 9 | 0 |
| 2026-12-13_ST_6 | 2026-12-13 | ST | 6 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-12-13_ST_7 | 2026-12-13 | ST | 7 | 1600 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-12-13_ST_8 | 2026-12-13 | ST | 8 | 2000 | 13 | 100 | 是 | 是 | 是 | 13 | 13 | 0 |
| 2026-12-13_ST_9 | 2026-12-13 | ST | 9 | 1200 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-12-16_HV_1 | 2026-12-16 | HV | 1 | 2200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-12-16_HV_2 | 2026-12-16 | HV | 2 | 1000 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-12-16_HV_3 | 2026-12-16 | HV | 3 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-12-16_HV_4 | 2026-12-16 | HV | 4 | 1800 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-12-16_HV_5 | 2026-12-16 | HV | 5 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-12-16_HV_6 | 2026-12-16 | HV | 6 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-12-16_HV_7 | 2026-12-16 | HV | 7 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-12-16_HV_8 | 2026-12-16 | HV | 8 | 1650 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-12-16_HV_9 | 2026-12-16 | HV | 9 | 1000 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-12-20_ST_1 | 2026-12-20 | ST | 1 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-12-20_ST_10 | 2026-12-20 | ST | 10 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-12-20_ST_11 | 2026-12-20 | ST | 11 | 1600 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-12-20_ST_2 | 2026-12-20 | ST | 2 | 1600 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-12-20_ST_3 | 2026-12-20 | ST | 3 | 1000 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-12-20_ST_4 | 2026-12-20 | ST | 4 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-12-20_ST_5 | 2026-12-20 | ST | 5 | 1200 | 12 | 100 | 是 | 是 | 是 | 12 | 12 | 0 |
| 2026-12-20_ST_6 | 2026-12-20 | ST | 6 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-12-20_ST_7 | 2026-12-20 | ST | 7 | 1600 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-12-20_ST_8 | 2026-12-20 | ST | 8 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-12-20_ST_9 | 2026-12-20 | ST | 9 | 1400 | 14 | 100 | 是 | 是 | 是 | 14 | 14 | 0 |
| 2026-12-23_HV_1 | 2026-12-23 | HV | 1 | 1650 | 12 | 100 | 是 | 是 | 是 | 0 | 0 | 0 |
| 2026-12-23_HV_2 | 2026-12-23 | HV | 2 | 1650 | 12 | 100 | 是 | 是 | 是 | 0 | 0 | 0 |
| 2026-12-23_HV_3 | 2026-12-23 | HV | 3 | 2200 | 12 | 100 | 是 | 是 | 是 | 0 | 0 | 0 |
| 2026-12-23_HV_4 | 2026-12-23 | HV | 4 | 1200 | 12 | 100 | 是 | 是 | 是 | 0 | 0 | 0 |
| 2026-12-23_HV_5 | 2026-12-23 | HV | 5 | 1650 | 12 | 100 | 是 | 是 | 是 | 0 | 0 | 0 |
| 2026-12-23_HV_6 | 2026-12-23 | HV | 6 | 1200 | 12 | 100 | 是 | 是 | 是 | 0 | 0 | 0 |
| 2026-12-23_HV_7 | 2026-12-23 | HV | 7 | 1200 | 12 | 100 | 是 | 是 | 是 | 0 | 0 | 0 |
| 2026-12-23_HV_8 | 2026-12-23 | HV | 8 | 1200 | 12 | 100 | 是 | 是 | 是 | 0 | 0 | 0 |
| 2026-12-23_HV_9 | 2026-12-23 | HV | 9 | 1650 | 12 | 100 | 是 | 是 | 是 | 0 | 0 | 0 |

## 缺失資料清單（欄位層面）

| 表 | 欄位 | 缺失 | 總數 | 缺失% |
|---|---|---|---|---|
| research_races | race_id | 0 | 505 | 0 |
| research_races | date | 0 | 505 | 0 |
| research_races | course | 0 | 505 | 0 |
| research_races | race_no | 0 | 505 | 0 |
| research_races | distance | 0 | 505 | 0 |
| research_races | race_class | 0 | 505 | 0 |
| research_races | rating_range | 0 | 505 | 0 |
| research_races | going | 0 | 505 | 0 |
| research_races | surface | 0 | 505 | 0 |
| research_races | track | 0 | 505 | 0 |
| research_races | missing_status | 1 | 505 | 0.2 |
| research_races | source | 0 | 505 | 0 |
| research_races | captured_at | 0 | 505 | 0 |
| research_races | applicable_at | 496 | 505 | 98.2 |
| research_races | available_at | 505 | 505 | 100 |
| research_races | effective_at | 505 | 505 | 100 |
| research_races | feature_cutoff | 0 | 505 | 0 |
| research_races | data_as_of | 505 | 505 | 100 |
| research_races | published_at | 505 | 505 | 100 |
| research_races | availability_confidence | 36 | 505 | 7.1 |
| research_runners | id | 0 | 6327 | 0 |
| research_runners | race_id | 0 | 6327 | 0 |
| research_runners | horse_no | 0 | 6327 | 0 |
| research_runners | brand | 0 | 6327 | 0 |
| research_runners | name | 0 | 6327 | 0 |
| research_runners | placing | 47 | 6327 | 0.7 |
| research_runners | draw | 41 | 6327 | 0.6 |
| research_runners | jockey | 0 | 6327 | 0 |
| research_runners | trainer | 0 | 6327 | 0 |
| research_runners | carried_weight | 0 | 6327 | 0 |
| research_runners | body_wt | 41 | 6327 | 0.6 |
| research_runners | margin_text | 0 | 6327 | 0 |
| research_runners | running_positions | 0 | 6327 | 0 |
| research_runners | finish_time_text | 0 | 6327 | 0 |
| research_runners | finish_time_sec | 47 | 6327 | 0.7 |
| research_runners | win_odds | 41 | 6327 | 0.6 |
| research_runners | rating | 6219 | 6327 | 98.3 |
| research_runners | gear | 6219 | 6327 | 98.3 |
| research_runners | last400_sec | 70 | 6327 | 1.1 |
| research_runners | early_position | 67 | 6327 | 1.1 |
| research_runners | derived_note | 0 | 6327 | 0 |
| research_runners | missing_fields | 0 | 6327 | 0 |
| research_runners | gear_status | 0 | 6327 | 0 |
| research_runners | declared_weight | 6327 | 6327 | 100 |
| research_runners | allowance | 6327 | 6327 | 100 |
| research_runners | overweight | 6327 | 6327 | 100 |
| research_runners | actual_weight | 5953 | 6327 | 94.1 |
| research_runners | source | 0 | 6327 | 0 |
| research_runners | captured_at | 0 | 6327 | 0 |
| research_runners | applicable_at | 6219 | 6327 | 98.3 |
| research_runners | available_at | 6327 | 6327 | 100 |
| research_runners | effective_at | 6327 | 6327 | 100 |
| research_runners | feature_cutoff | 0 | 6327 | 0 |
| research_runners | data_as_of | 6327 | 6327 | 100 |
| research_runners | published_at | 6327 | 6327 | 100 |
| research_runners | availability_confidence | 6327 | 6327 | 100 |
| research_sectionals | id | 0 | 22695 | 0 |
| research_sectionals | race_id | 0 | 22695 | 0 |
| research_sectionals | horse_no | 0 | 22695 | 0 |
| research_sectionals | segment_index | 0 | 22695 | 0 |
| research_sectionals | position | 3 | 22695 | 0 |
| research_sectionals | margin_text | 3 | 22695 | 0 |
| research_sectionals | segment_time_sec | 3 | 22695 | 0 |
| research_sectionals | sub_splits | 0 | 22695 | 0 |
| research_sectionals | raw_cell | 0 | 22695 | 0 |
| research_sectionals | missing_status | 0 | 22695 | 0 |
| research_sectionals | source | 0 | 22695 | 0 |
| research_sectionals | captured_at | 0 | 22695 | 0 |
| research_sectionals | applicable_at | 22287 | 22695 | 98.2 |
| research_sectionals | available_at | 22695 | 22695 | 100 |
| research_sectionals | effective_at | 22695 | 22695 | 100 |
| research_sectionals | feature_cutoff | 0 | 22695 | 0 |
| research_sectionals | data_as_of | 22695 | 22695 | 100 |
| research_sectionals | published_at | 22695 | 22695 | 100 |
| research_sectionals | availability_confidence | 1731 | 22695 | 7.6 |

逐場缺失 1030 項、回填佇列未完成 2 場，詳見 research-missing-data.csv 同 JSON missingSummary。
