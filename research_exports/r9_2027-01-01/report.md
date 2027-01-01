# R9 研究報告（2027-01-01）

接 R8 `3efc888`，原版保留。優先隔離查核派彩歸屬。獨立離線研究：正式模型、門檻、注碼、T-5、熔斷、帳本零改動，無實投。全程只限確認本地 ST/HV；S1 只收集分列、不入樣本；其他海外及不明分列排除（見 §2 S2 核對）。四池同等重視，缺第二名不計 Q；派彩不全不報 ROI（組合每場獨立模擬 HK$0–120，固定 $120 只作成本對照）；歷史 `win_odds` 疑似終盤、非 T-5。只用已獲准資料（本地 sqlite + feature_store，原始受限資料不推送）；只查 A 指定 2019-06-02 一頁官方來源，無批量抓取。重算：`build_r9.py`。

## 1. WIN 多行 139 場：全部係完全重複行，唔係並頭、唔係海外組合混入

A 觀察成立，而且原因可以定性。2019–2026 樣本 WIN 多行 139 場／85 日、每一天均含 R1、同時 Q 多行；全期（2016–2026，9,090 場）同類 172 場／105 日（`duplicate_races_by_year.csv`、`duplicate_days.csv`）：

- **實證**：172 場嘅額外行全部係**完全重複行**（date／venue／race_no／pool／combination／dividend_hkd 六欄全等），WIN distinct combination 永遠只有 1（全期 WIN distinct>1 場數 = 0）；重複唔止四池，孖寶、三重彩、單T 等全日所有彩池一齊重複，共 1,789 行額外重複。倍數：×2 有 157 場、×3 有 13 場、×4 有 2 場。
- **實證**：105 日全部係當日**頭 k 場（R1…Rk 連續）**被重複，k=1 有 76 日、k=2 有 18 日、k=3–8 共 11 日；重複副本嘅 rowid 喺原行之後約 108 行（中位數，全日行數中位數 101），即副本係**成日賽事 block 之後再附加**，唔係逐行相鄰重複。
- **實證**：派彩表 venue 只有沙田／跑馬地，無海外場次行；2019-06-02 S2 兩場 WIN（5 派 317.5、14 派 188.5）喺庫內當日完全不存在（`official_2019-06-02_s2_exclusion_check.csv`），即海外派彩**冇混入**，被重複嘅係本地頭 k 場本身。
- **推測（同實證吻合、未有 parser 原始碼證實）**：來源頁（resultsall）同頁含本地場次加海外 S1／S2 場次，parser 按場次標題迭代時，海外標題嘅 race_no（1…k）撞返本地同號場次，查表攞返本地 R1…Rk 嘅派彩表再附加一次；k 等於當日海外場數（2019-06-02 有 S2 兩場，本地 R1、R2 各重複一次），多個海外賽事／標題時倍數升至 ×3／×4。R8「多行主要係並頭」講法**撤回**：並頭冠軍全期 19 場 WIN 全部只得一行（第二個冠軍組合被截斷，見 §3），多行同並頭無關。

表鍵／join 檢查：派彩表無主鍵、無唯一約束（`dividends` 六欄全 NOT NULL、無 status 欄，R8 已報），重複行入庫時無守衛攔截。R7 `per_race_pool_status` 嘅 `div_rows_*` 係按 (date, venue, race_no, pool) count，忠實反映庫內行數，唔係 join 放大；`div_present_*`（>0）唔受重複影響。

## 2. 2019-06-02 官方頁比對：本地 11 場四池完整組合隔離保存

來源：https://racing.hkjc.com/en-us/local/information/archive/resultsall?racedate=2019/06/02 （2027-01-01 查閱）。同頁沙田 11 場及海外 S2 兩場。A 數字核對一致：R1 WIN 6 派 17.5、PLACE 6/2/9 派 10.1/39.5/58.5、Q 2-6 派 140.5、QP 2-6/6-9/2-9 派 48.5/84.5/479；R2 WIN 4 派 16、PLACE 4/10/2 派 12/24/20、Q 4-10 派 102.5、QP 4-10/2-4/2-10 派 37/29/87.5；S2 R1 WIN 5 派 317.5、R2 WIN 14 派 188.5（僅作排除核對）。11 場四池完整 88 行（每場 WIN 1 + PLACE 3 + Q 1 + QP 3，每 $10）隔離保存喺 `official_2019-06-02_four_pools_vs_sqlite.csv`，逐行同庫比對：

| 場次 | 官方四池行 | 庫內狀態 |
|---|---|---|
| R1、R2 | 各 8 | 每池第一行各存 2 份（完全重複），PLACE／QP 續行各 4 行缺失 |
| R3–R11 | 各 8 | 每池第一行存 1 份，PLACE／QP 續行各 4 行缺失 |

即當日 88 行官方派彩，庫內只保存 44 行第一組合（其中 8 行重複多一份），44 行續行（pool 欄空白嘅延續行）全部被 parser 丟棄。當日 11 場無並頭、無退款（名次 1–4 全部單一、QP 全部有派彩），所以續行缺失同退款／並頭無關，純係延續行截斷，同 R8 結論一致。分清：以上係實證；「海外標題撞號」機制係推測（§1）。

## 3. 逐年四池衝突／缺漏／可唯一歸屬（全期 9,090 場）

`pool_attribution_by_year.csv`（逐年逐池：present／missing／exact_dup_only／genuine_multi／truncated_vs_expected／complete_distinct／first_inconsistent）。全期匯總：

| 池 | 有行 | 缺行 | 完全重複多行 | 真多組合 | 對預期組合截斷 | distinct 齊全 | 第一組合同名次衝突 |
|---|---|---|---|---|---|---|---|
| WIN | 9,090 | 0 | 172 | 0 | 19（並頭第二冠軍缺） | 9,071 | 1 |
| PLACE | 9,090 | 0 | 172 | 467 | 8,623 | 467 | 1 |
| Q | 9,090 | 0 | 172 | 1 | 30（並列第二多組合缺） | 9,060 | 3 |
| QP | 9,021 | 69 | 171 | 464 | 8,557 | 533 | 3 |

- 預期組合數按名次／field 推算（WIN = 冠軍數；Q = 單冠軍時亞軍數、並頭冠軍 1；PLACE field≥7 三派彩、<7 兩派彩；QP field≥7 三組合、<7 零），屬代理口徑，逐年明細見 CSV。
- **可唯一歸屬**：去重後每場每池第一組合可唯一歸屬，且同名次一致率 WIN／PLACE 9,089/9,090、Q 9,087/9,090、QP 9,018/9,021。衝突只有 3 場（`first_combo_conflicts.csv`）：2017-06-21 HV R3（四池第一組合含非三甲馬）、2025-02-12 ST R8、2026-01-11 ST R11（Q／QP 組合含非亞軍馬）；原因未能由已獲准資料確認（可能名次修訂／DQ 後派彩同名次表唔同步），**隔離標記、唔估**，唔影響命中計算（命中用名次、唔用派彩組合）。
- **截斷**：PLACE／QP 絕大多數只存第一組合（完整 distinct 只集中 2017、2019、2023、2026 個別賽日格式），WIN 並頭第二冠軍、Q 並列第二第二組合系統性缺失（`dead_heat_dividend_rows.csv`）。QP 缺行 69 場全期（2019–2026 樣本 52 場 field<7，R7／R8 口徑不變）。
- 結論：派彩表只可作「池有行／無行」存在證據同第一組合歸屬，行數唔可作並頭／開池／退款證據，逐配搭派彩不全、唔報 ROI（維持 R7／R8）。

## 4. 波及範圍：名次、賠率、訓練、選樣均不受影響，唔使另版重算

- **去重唔改存在性**：刪除 1,789 行完全重複後，四池 (date, venue, race_no, pool) 存在集合完全不變（`impact_summary.json`：presence_unchanged_by_dedup = true），R7 分母（QP 6,631、共同 6,617）、R8 命中同 bootstrap 全部不變。
- **名次／賠率**：runners 表 started 行 (date, venue, race_no, horse_no) 重複鍵 0；feature_store 110,986 行重複鍵 0。訓練標籤（place_num／win）同 win_odds 嚟自 runners，唔經派彩表；並頭兩匹冠軍喺 runners 都有名次，WIN 派彩截斷唔影響標籤。
- **選樣**：2019–2026 6,683 場按 runners field／venue 篩選，派彩重複唔入選樣條件；海外場次喺 runners 同 dividends 均無行，S1 只收集分列、S2 等海外排除口徑不變。
- **隔離**：`div_rows_*` 行數本身隔離停用（唔作任何推論依據）；3 場第一組合衝突隔離標記。受影響先另版重算——今次無受影響項目，R3–R8 數字維持。

## 5. 缺口

- parser 原始碼同來源頁原始 HTML 無保存，「海外標題撞號」機制係推測，未能逐日核實 k 同海外場數對應（只核實 2019-06-02 一頁）。
- 3 場第一組合衝突原因未確認，隔離中。
- PLACE／QP 續行、並頭多組合、退款行系統性缺失，逐配搭官方派彩仍缺；真 T-5 價格只有前瞻快照。

檔案：report.md、build_r9.py、duplicate_races_by_year.csv、duplicate_days.csv、pool_attribution_by_year.csv、first_combo_conflicts.csv、dead_heat_dividend_rows.csv、official_2019-06-02_four_pools_vs_sqlite.csv、official_2019-06-02_s2_exclusion_check.csv、impact_summary.json、summary.json、checksums.sha256。
