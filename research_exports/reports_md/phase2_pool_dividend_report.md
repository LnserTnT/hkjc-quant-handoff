# 多投注池分類及派彩單位核實報告（第二階段）

- 版本：0.2（2026-12-21）
- 樣本：phase1 dividends.csv 415 行、24 個池標籤原文。原則：保留原始派彩表同原文池名，分類只加欄，唔刪行。第一個模型只研究 WIN。

## 1. 派彩單位核實結論

**現行官方投注說明證實：各彩池投注單位為十元（HK$10）。**

證據（官方，2026-12-21 查閱）：

- HKJC《說明：彩金計算》PDF：https://www.hkjc.com/chinese/betting/template_betting_rule_files/pdf_ch/horserace_illustration_chi.pdf
  - 單場池：獨贏、位置、連贏、位置Q、二重彩、三重彩、單T、四重彩、四連環均標「(投注單位十元)」。
  - 多場池：孖寶、三寶、孖T、三T、六環彩均標「(投注單位十元)」。
  - 合併池：獨贏及組合獨贏（3 PICK 1 屬此類）標「(投注單位十元)」。
- HKJC 投注指南：https://is.hkjc.com/AOSBS/help/ch/HR_Guide.html （彩金百分比、領取資格、靈活玩最低金額；指南聲明以《賽馬博彩規例》為準）。

含意：賽果頁派彩數值（如 WIN 51.00）應理解為**每 HK$10 投注單位嘅派彩（包本金）**，即十進制賠率約 5.1，同 Win Odds 大致對應（樣本抽查：5.1→51.00、26→261.00，見 quality_report.md）。

**未核實／限制（重要）：**

1. 上述說明係現行版本，**2016–2025 期間投注單位同規則有冇變化未逐年核實**。歷史 ROI 計算要標假設 `settlement_unit_hkd=10 (assumed, historical change unverified)`，或先查歷年規例版本。
2. 賽果頁本身只寫 Dividend (HK$)，冇逐行標單位；單位證據嚟自投注說明，唔係派彩頁。
3. 靈活玩（Flexi）每注可低至 $1/$2（視乎池同總額，見投注指南），係投注方式，唔改變派彩公布單位（仍以 $10 單位公布、按比例派）。靈活玩推出日期同歷史適用範圍**未核實**，回測注碼可執行性要另查。
4. 最低派彩、四捨五入（0.5 元）、平頭馬分池、無人投注 fallback、退款規則喺說明 PDF 有載，正式結算邏輯要逐池按規例實作，唔好只用派彩表數值反推。
5. 回扣（落敗注項達 $10,000+）唔適用紙上小額回測，唔計入。

## 2. 樣本池標籤分類（24 個原文標籤）

新增欄：`pool_code`（標準代碼）、`pool_scope`（single_race/multi_race/composite）、`leg_number`、`leg_race_reference`、`settlement_unit_hkd`、`dividend_status`。

| 原文標籤（樣本行數） | pool_code | pool_scope | 說明 |
|---|---|---|---|
| WIN (24) | WIN | single_race | 獨贏，**第一優先** |
| PLACE (72) | PLA | single_race | 位置（每場多行，逐匹） |
| QUINELLA (24) | QIN | single_race | 連贏 |
| QUINELLA PLACE (72) | QPL | single_race | 位置Q（每場多行） |
| FORECAST (12) | FCT | single_race | 二重彩；樣本只 2022 年場次有，**年份覆蓋差異原因未核實**（可能池名/提供情況變化，唔好假設） |
| TIERCE (24) | TCE | single_race | 三重彩 |
| TRIO (24) | TRI | single_race | 單T |
| FIRST 4 (25) | F4 | single_race | 四連環（25 行 >24 場，平頭多行） |
| QUARTET (25) | QTT | single_race | 四重彩 |
| 3 PICK 1 \| (COMPOSITE WIN) (54) | CWIN | composite | 組合獨贏；組合以 A1/A2/A3 標示，**同馬號對照未核實**，NOT WIN 多屬此池 |
| 1ST/2ND/3RD/4TH/5TH/7TH/8TH/10TH DOUBLE (共44) | DBL | multi_race | 孖寶；序號=當日第幾組孖寶，leg_number=1..2，組合以 `/` 分隔兩關 |
| TREBLE (6)、1ST TREBLE (2) | TBL | multi_race | 三寶；三關，組合兩條 `/` |
| 1ST/2ND/3RD DOUBLE TRIO (共6) | DT | multi_race | 孖T；兩關各頭三名 |
| SIX UP (5) | SIXUP | multi_race | 六環彩；六關，另有六寶獎/安慰獎分項**樣本未區分，未核實** |

注意：

- 多場池行嘅 `race_id` 現時係派彩公布嗰場（通常最後一關），**唔係成個池嘅賽事**；v0.2 用 `leg_race_reference` 列各關 race_id，未填前多場池行不可按 race_id 直接 join 單場特徵。
- `leg_number` 語義要分清：池標籤序號（第幾組）vs 關次（第幾關）；建議 `pool_sequence_no` 存標籤序號，`leg_number` 只用喺逐關拆行時。現樣本一行一個組合，leg_number 暫 NULL。
- 安慰獎（孖寶/三寶/三T）喺說明 PDF 係獨立派彩分項；樣本標籤未見 CONSOLATION 字樣，係合併公布定樣本場次冇，**未核實**。
- TRIPLE TRIO（三T）樣本 24 場未出現，唔代表唔存在；全量建庫時池標籤清單會擴大，對照表要版本化。

## 3. dividend_status 定義

| 值 | 定義 | 樣本證據 |
|---|---|---|
| paid | 有數值派彩 | 379 行 |
| not_win | 原文 NOT WIN，數值空 | 36 行（8.7%） |
| refund | 退款（退出/無效等） | 樣本未見原文標示，定義待核實 |
| jackpot_carryover | 多寶撥入下期 | 樣本未見，待核實 |
| unknown | 其他原文 | 保留原文人工審核 |

## 4. WIN 優先結算規格（Track B 用）

- 每注 $10 單位：贏回 `dividend_hkd`（包本金），淨盈虧 = dividend_hkd − 10；輸 −10；退出退款按規例（獨贏退出退款，見說明 PDF），回測須處理 withdrawn。
- 平頭馬：派彩表逐組合列數值，直接用公布數值，唔自行分池。
- 用派彩結算只證明「按最終派彩嘅歷史假設回報」，**唔證明 T-5 價格可執行正 EV**（A 第二階段決定 Track B 限制）。
- 歷史單位假設未核實前，所有 ROI 輸出標 `unit_assumption=HK$10_unverified_historical`。
