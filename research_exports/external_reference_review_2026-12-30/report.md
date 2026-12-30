# 外部參考資料檢視報告（2026-12-30，俾 A）

範圍：GitHub 提交 d91a291 起新增 `muse-hkjc-racing-ai-v1.5.3.2/`（外部參考，Leung Wai Yan 一方空間資料，只作參考、唔俾修改意見）及 `research_exports/phase2_hk_2026-12-30/`。本報告只檢視同整理，冇匯入正式模型／歷史庫／帳本，冇改模型權重、EV 門檻、注碼、T-5 或帳本，原始資料零搬動零覆寫。

## 1. 外部資料清單與完整性標籤（實測 GitHub 目錄）

| 路徑 | 類型 | 完整性標籤 |
|---|---|---|
| `README.md`（5,304 B） | 說明文件 | 文件 |
| `notes.md`（512,376 B） | 筆記／轉錄 | 畫面轉錄衍生，唔係原始匯出 |
| `screens/`（01-pilot-oos.webp、02-walkforward-backtest.png、03-model-design.png、04-betting-rules.webp 等） | 畫面截圖 | 畫面證據，數字須轉錄核對，唔可直接當數據 |
| `data/research-races.csv`（122,664 B） | 直接匯出 CSV | 505 場 race list，可作賽事索引參考 |
| `data/research-missing-data.csv`（90,914 B） | 直接匯出 CSV | 1,107 筆 missing-data，可作缺失分析 |
| `data/research-data-dictionary-20261230-1725.zip`（1,229,031 B） | 資料字典包 | 字典／模板，唔係原始賽事資料 |
| `data/data-dictionary/`（dictionary md/json、import templates、races/missing 副本） | 字典與模板 | 同上；races/missing 與 data/ 頂層同名同大小，疑副本，搬遷時須核對 checksum 唔好當兩份獨立證據 |

未取得：6,327 runners、22,695 sectionals 目前只有資料庫紀錄數字，完整原始資料未取得，唔假設已取得，唔可用作訓練。
區分原則：直接匯出 CSV（races／missing）可信度高於畫面轉錄（notes／screens）；轉錄數字引用時必須標「畫面轉錄，未經原始匯出核實」。

## 2. 外部模型 vs 我方模型比較

| 項目 | 外部（v1.5.3.2） | 我方（現行） |
|---|---|---|
| 正式融合 | a=0、b=1，最終概率＝去水市場概率（純市場） | Stacking 先驗 0.14 實力 v2／0.78 市場（條件 logit） |
| 純模型 | 有獨立實力模型但未入正式決策 | ability-v2 入正式（小係數）；影子估計版 -0.0652／1.0861 只記錄 |
| 市場概率 | WIN 賠率倒數標準化去水 | 同方法 Σ(1/O) 標準化；位置用修正 Harville γ=0.81 δ=0.65 |
| 位置/組合概率 | Plackett–Luce 推導（跨彩池不一致係其正 EV 來源） | 修正 Harville；Q/PQ 保守雙軌熔斷，正式入帳至今 0 |
| 校準 | 溫度校準（畫面轉錄，參數未經原始匯出核實） | 校準 v2 α=0.85/β=0.25 挑戰者；主力未用自家 T-5 樣本校準 |
| 驗證 | Walk-forward（畫面轉錄切分，未核實 point-in-time） | 歷史 OOS（訓練≤2022/2023緩衝/2024-25測試）＋真 T-5 前瞻影子累計 37 場 |
| 共同樣本分數 | 12-23 純模型 LogLoss 2.307、市場 2.004；12-26 純模型 2.472、市場 2.412；12-29 純模型 2.053、市場 1.772（對方報告，定義/凍結時點未完全對齊） | 12-23 正式 2.0758/市場 2.0232；12-26 正式 2.3662/市場 2.3885；12-29 正式 1.8480/市場 1.7485（未修正定義） |
| ROI | 模擬靠單注 Q/PQ 命中，唔可下結論 | 紙上帳 $731/150 注，未證明可盈利 |

結論：外部正式決策等同純市場，唔係已證明有優勢嘅獨立實力模型；其純模型 LogLoss 三批都差過市場，同我方歷史結論（純基本面校準差過市場）方向一致。兩邊數字只並列，唔分高下。

## 3. 可借鑑特徵／方法（研究候選，唔直接採用）
- Plackett–Luce 位置/組合概率與我方修正 Harville 做影子對照（Q/PQ 校準分支可比較）。
- 溫度校準作 Group Calibration 候選（分組溫度，樣本門檻達標先研究）。
- Walk-forward 切分紀律與 missing-data 清單格式（1,107 筆缺失分類法可借鑑到我方資料品質報告）。
- race list 索引欄位設計作賽事主檔對照。
採用任何一項須經我方 OOS/T-5 驗證＋用戶批准，唔因外部使用就當有效。

## 4. 不可直接使用及原因
- runners/sectionals：未取得完整原始資料，只有紀錄數字。
- notes/screens 轉錄數字：未經原始匯出核實，唔作訓練或結論證據。
- 第三方歷史聚合：只作樣本分布參考，point-in-time/授權未核實，唔作可靠訓練資料。
- 外部模擬 ROI/正 EV：來自跨彩池不一致＋純市場正式概率，唔係實力優勢證據。

## 5. Phase 2 分類核實
- HK_G1/G2/G3 與 C1–C5 分開設計保留。
- 2027-01-01 ST R8：空間主檔 raceClass=「三級賽」、賽名「華商會挑戰盃（讓賽）」、1400m 草地，映射 HK_G3 正確。注意 `race_classification_v2.csv` 只涵蓋至 2026-12-29（48 場），元旦 11 場喺 raceSegments（59 場口徑）入面，兩檔口徑唔同，唔好混算樣本。
- ST/HV 核心、S1 獨立（只收集唔入帳已實施）不變。

## 6. 資料夾搬遷建議（只建議，未執行）
依賴檢查（2026-12-30 實測）：本地交接包程式/README/latest/audit 冇引用 `muse-hkjc-racing-ai-v1.5.3.2/` 路徑（grep 零命中）；每日自動交接 cron 冇引用；manifest/checksum 冇列呢個資料夾（佢係 GitHub 上獨立新增，本地無副本）。
建議新舊對照：`muse-hkjc-racing-ai-v1.5.3.2/` → `external_references/muse-hkjc-racing-ai-v1.5.3.2/`，搬遷時同步：根 README 加索引行、audit/file_locations.csv 加 external 類別、保留原 commit 歷史說明（push_files 無刪除功能，搬遷實為新增副本＋舊路徑留 README 指引，唔可真正刪除舊檔——呢點要 A/用戶確認接受先執行）。
等用戶同 A 確認後才執行，今次冇搬動。
