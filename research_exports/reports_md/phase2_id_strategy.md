# ID 策略 — 馬匹／騎師／練馬師（第二階段）

- 版本：0.2（2026-12-21）
- 原則：主鍵用官方穩定 ID；名稱只作顯示同對照證據，**永遠唔用名稱直接 join**。對照唔確定就標 `match_status=unverified`，唔好靜默合併。

## 1. 馬匹

| 欄位 | 說明 |
|---|---|
| `horse_brand_no` | 品牌編號（如 T153、K542），賽果頁／分段頁／往績頁一致出現，現樣本主鍵 |
| `horse_id_official` | 完整官方 ID，形式 `HK_YYYY_品牌編號`（馬匹頁 URL 參數 `HorseId`；退役馬 `otherhorse?horseid=`） |
| `horse_name` | 馬名原文（逐場保留，唔覆寫） |

已知事實與未核實項（來源：`../phase1/sources/official-hkjc.md`）：

- 品牌編號跨頁一致；樣本 300 匹、304 次出賽，品牌編號無一對多馬名。
- `HK_YYYY_` 年份部分含意（進口／登記年份等）**未核實**，不可自行解釋或用作特徵。
- 舊年代品牌編號格式不同（如 CH242、CE143、CC104，見 2003–2007 賽果頁搜尋結果）；2016–2025 範圍內格式是否完全一致**未逐年核實**，建庫時要做格式檢查（regex + 異常清單）。
- 賽果頁只俾品牌編號，唔直接俾完整 HorseId；補完整 ID 要查馬匹頁，屬額外擷取，授權閘門適用。

對照表設計 `horse_id_map`：

`horse_brand_no | horse_id_official | horse_name | name_valid_from | name_valid_to | source_url | captured_at_utc | match_status(verified/unverified/conflict)`

- 改名：同一品牌編號多個馬名 → 多行，逐場 runners 保留當場馬名原文，維度表用有效期對照。
- 同名唔同馬：品牌編號唔同就係唔同馬，名稱相同唔合併。
- 衝突（一品牌編號對多 HorseId 或反之）：標 conflict，人工審核，唔自動揀。

## 2. 騎師／練馬師

現況限制（必須明示）：

- 賽果頁只有姓名縮寫（如 `N Rawiller`、`J Size`），**冇官方代碼**。
- 現樣本 jockeys 54／trainers 33 以姓名縮寫為鍵，只係樣本內維度表；同名、改名、縮寫變化（加減中間名首字母、譯名變化）風險**未驗證**，唔可作正式主鍵。
- 官方檔案頁 URL 含短代碼：騎師 `jockeyprofile?jockeyid=XXX`（例子 FEL、PMF、CCY），練馬師 `trainerprofile?trainerid=XXX`（例子 LFC、SWY、NPC）；代碼終身穩定性、改碼／重用規則**未核實**。
- 官方騎練檔案只見現季／上季統計證據；2016–2025 逐季檔案可否查**未核實**。歷史逐場表現由賽果逐場重建，唔用現季勝率倒推。

目標設計：

`jockey_id`／`trainer_id`（官方短代碼）作主鍵；對照表 `jockey_id_map`／`trainer_id_map`：

`official_code | name_variant_raw | name_normalised | valid_from | valid_to | source_url | captured_at_utc | match_status | match_evidence`

- runners 同時保留 `actual_jockey_name` 原文 + `actual_jockey_id`（對照後填，唔確定 NULL）。
- declared／actual 分開對照，唔好用 actual 嘅對照結果填 declared。
- 見習騎師減磅身份隨時間變化，屬屬性唔係 ID；如需記錄，另加 `apprentice_allowance_lb_at_race`（賽果頁無此欄，未核實前 NULL）。

## 3. 點驗證官方代碼（未做，待授權同 A 批准後執行）

1. 由官方騎練名單／檔案頁索引取得現行代碼↔全名對照（少量頁面，先查條款）。
2. 用樣本 54+33 個縮寫逐一試配：全名首字母+姓氏規則只作候選生成，**唔作證據**；證據要嚟自官方頁（檔案頁顯示全名、逐場記錄含馬匹／賽事可同賽果對照）。
3. 退役／離港騎練現行名單可能冇，要用歷史賽果事件報告、往績頁騎練欄等交叉證據；搵唔到就保持 unverified，唔好估。
4. 驗證代碼穩定性：抽查同一人跨季檔案 URL 代碼是否不變；查官方有冇改碼說明。未核實前，跨年聚合要附 match_status 過濾選項。
5. 完成後報告：配對率、衝突清單、unverified 清單，先俾 A 審核先入正式庫。

## 4. 賽事 ID（附帶）

- 主鍵複合鍵 `YYYY-MM-DD_ST|HV_Rn`；官方 Race Index 跨季唯一性未核實，只作對照欄保留。
- 加 `season_id`（香港賽馬年度）；季界日期須按官方季曆核實後先衍生，唔好假設。
