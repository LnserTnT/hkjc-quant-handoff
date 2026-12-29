# HKJC 連贏／位置Q 大量 EV≥+15% 異常：論文診斷與可編程修正方案

> 閱讀日期：2026-12-19。來源以賽馬投注／統計學學術論文及 HKJC 官方規則為主，全部經 web index 核實（`index`，非即時賠率核實）。文中嚴格區分【論文直接證據】（原文直接支持）與【應用推論】（把論文原理落實到本模型的工程判斷，參數未經本模型數據驗證）。**不聲稱任何策略已證明盈利。**

術語速釋（只釋一次）：EV＝期望值，即每注 $1 平均預期回報減本金；校準（calibration）＝模型說 10% 的事，長期是否真的約 10% 發生；收縮（shrinkage）＝把極端估計拉回市場／先驗，減少過度自信；log loss／Brier＝量度機會率預測好壞的分數，越低越好；Harville＝由獨贏機會率推算名次配搭機會率的公式；Plackett-Luce＝Harville 背後的排序模型，即逐個名次按實力比例抽出；Kelly＝按優勢比例決定注碼以最大化長期增長的公式；贏家詛咒／optimizer's curse＝在大量噪音估計中挑最高者，挑中的往往是高估得最厲害者。

## Summary（結論先行）

**最可能成因排序【應用推論，基於下述守恆數學＋論文證據】：**

1. **公式／單位／歸一化錯誤（必須先排除）**——尤其是修正版 Harville 的 σ、τ 陣列未重新歸一化、位置Q 三個派彩組合重複計算、或派彩「每 $10」當作倍數。理由：達標數量（每場 65–123 個，約佔全部配搭一半或以上）已超出任何論文報告的錯價頻率一個數量級；HZR 式跨彩池錯價在論文中是每日 2–4 次、每場 ≤3 注（見 §2）。
2. **基本面挑戰者未校準＋Benter 合併收縮不足（尤其若用線性平均代替 logit 合併）**，長尾冷門被系統性高估，再經配搭的乘法效應放大。Benter 本人證明：未合併的基本面模型在「模型高於市場」的一半樣本中系統性高估，實際頻率總是向市場靠攏【論文直接證據】。
3. **早期彩池未成熟**：開賠初期流動性低、賠率噪音大，且 pari-mutuel（彩池制，即派彩由最終彩池分配、投注時未鎖定）下快照 EV 不是可實現 EV；臨場資金（尤其知情資金）會改寫賠率。
4. **跨彩池不一致的方向被誤讀**：獨贏池推算的配搭機會率與連贏／位置Q 池本身的隱含機會率可以系統性不同；若 EV 主要來自這一層差距而非模型優勢，屬技術性訊號，論文中只支持少量機會。
5. **多重比較／贏家詛咒**：是放大器而非主因——它解釋「挑出的最高 EV 必然高估」，但不能單獨解釋「一半配搭同時達標」；後者指向系統性偏差或算術錯誤。

**立即應採取的 5 步【應用推論】：**
(1) 暫停按原規則正式入帳，改為影子記錄（只記錄、不計入正式帳）直至守恆檢查通過；
(2) 跑 §3 的守恆與加權 EV 檢查（五分鐘可分辨算術錯誤 vs 模型分歧）；
(3) 合併改回 Benter logit 形式並大幅收縮（未驗證挑戰者 α 上限 0.15–0.25）；
(4) 加上冷門門檻、每場每池保留上限與異常熔斷；
(5) 預先註冊影子驗證方案（§4），在累積足夠樣本前不以盈虧判斷模型。

**未驗證前應否照原規則入帳？不應。**【應用推論】原規則在異常未診斷下入帳，記錄的將是模型錯誤而非策略表現，污染第一批數據且無法事後分辨；影子記錄可保留全部資訊而不污染正式帳。

---

## Findings

### 1. 診斷：為何大量配搭同時 EV≥+15% 在統計上不合理

#### 1.0 一條守恆恆等式（先做這個檢查）【應用推論，純數學】

設連贏池某配搭的彩池份額（即該配搭投注額佔全池比例）為 s，派彩率 82.5%（HKJC 官方：獨贏／位置／連贏／位置Q 均派彩 82.5%【論文直接證據／官方規則】，HKJC, "Betting Info / Local Pools", https://special.hkjc.com/e-win/en-US/betting-info/racing/beginners-guide/local-pools/ ）。每 $1 派彩倍數 D = 0.825 / s。模型配搭機會率 p 若正確歸一化（所有配搭 Σ p = 1），則以彩池份額加權的平均 EV 恆等於：

Σ s·EV = Σ s·(p·0.825/s − 1) = 0.825 − 1 = **−17.5%**。

EV ≥ +15% 等價於 p/s ≥ 1.15/0.825 = **1.394**，即模型機會率比彩池份額高至少 39.4%。位置Q 同理：三個派彩組合（HKJC 官方：位置Q 為頭三名任意兩匹【官方規則，同上】），淨池分三份，D = 0.275/s，Σ p = 3，加權平均 EV 同樣恆等於 −17.5%，達標等價於 p/(3s) ≥ 1.394。

含義：**按「個數」計一半配搭達標在數學上並非不可能，但代價是模型必須把極低機會率派給熱門配搭**（令非達標配搭的加權 EV 極負，拉回 −17.5%）。這等於宣稱市場對熱門配搭的定價錯得離譜、且錯的方向與所有文獻相反（文獻中熱門通常被低估或接近公平，見 §2.4）。因此先計算三個數即可分辨病因：

| 檢查量 | 正常值 | 若異常，指向 |
|---|---|---|
| Σ p（連贏）／Σ p（位置Q） | 1.000／3.000 | 偏離 → Harville 歸一化或重複計算錯誤（成因 c/g） |
| Σ s·EV（每池） | ≈ −17.5%（容許派彩四捨五入 ±2 個百分點） | 偏離 → 單位／派彩公式錯誤（成因 g） |
| 達標配搭的 Σ p 與 Σ s | Σ p 不應接近 1 而 Σ s 很小 | 若 Σ p_達標 > 0.7 且 Σ s_達標 < 0.3 → 模型與市場極端對立，多屬未校準（成因 a/b） |

以 14 匹馬計，每池配搭 C(14,2)=91 個，兩池共 182 個；每場達標 65–123 個即約 36%–68%。對照論文基準：Hausch, Ziemba & Rubinstein (1981) 的 place/show 錯價「通常每日出現 2–4 次」（Thaler & Ziemba 1988 綜述轉述【論文直接證據】，見 §2.3），Benter (1994) 估計即使無限資金，最大期望利潤亦只約佔每場總投注額 0.25%–0.5%【論文直接證據】。一個未經 500–1,000 場驗證的模型宣稱每場數十個 ≥15% 優勢，與文獻量級不符，應先假設模型／算術有誤，而非市場失效。

#### 1.1 (a) 基本面過度自信／未校準／長尾高估

【論文直接證據】Benter (1994), "Computer Based Horse Race Handicapping and Wagering Systems: A Report", in *Efficiency of Racetrack Betting Markets*（香港 1986–1993 年 3,198 場）：基本面模型單獨看校準表（Table 2）似乎良好，但按「市場高於模型／模型高於市場」分半後（Tables 3–4），每一機會率區間的實際勝率都顯著偏向市場一邊；他明言 Table 4（正是模型會下注的那一半）顯示的偏差若不修正，「無法準確估計任何一注的優勢」。https://gwern.net/doc/statistics/decision/1994-benter.pdf

【應用推論】配搭把單匹高估乘法放大：兩匹各被高估 20%（相對），配搭約高估 44%，輕易跨過 39.4% 達標線。分辨方法：按模型機會率分桶畫校準圖，並特別畫「模型 > 市場」子集；若冷門桶（p<0.03）實際勝率系統性低於模型，即成因 (a) 成立。無歷史數據時，先看達標配搭的腿部機會率分佈——若大量達標配搭含市場機會率 <3% 的冷門，高度可疑。

#### 1.2 (b) Benter 合併權重／公式誤用

【論文直接證據】Benter (1994) 正確形式是第二階段 logit 合併（見 §2.1 公式），權重 α（基本面）、β（市場）以最大似然在**樣本外**基本面估計上擬合；論文沒有給出可搬用的通用 α、β 數值。合併後 Tables 6–7 的條件偏差消失。

【應用推論】線性平均 p = w·q + (1−w)·f 對冷門的相對放大遠大於 logit（幾何）合併：例 f=4%、q=1%、市場權重 70%：線性得 1.9%（市場的 1.9 倍），logit 合併約 1.5%。配搭再平方，差距變成 3.6 倍 vs 2.3 倍。分辨方法：同一批賠率分別用現行合併與 logit 合併（α=0.2、β=0.9）重算達標數；若達標數驟降八成以上，主因是 (b)。

#### 1.3 (c) Harville／Plackett-Luce 修正參數誤用、總和不守恆

【論文直接證據】Benter (1994)：原版 Harville「顯著有偏，不應直接用於投注」——低機會率馬跑第二、三名比預測多，高機會率馬比預測少，第三名更甚。修正方法是建立**重新歸一化**的陣列 σ_i = π_i^γ / Σ_j π_j^γ、τ_i = π_i^δ / Σ_j π_j^δ，再以 P(i,j,k 順序) = π_i·σ_j·τ_k / [(1−σ_i)(1−τ_i−τ_j)] 計算；γ=0.81、δ=0.65 是他在 1986–93 年香港數據的最大似然估計，並明言「不應視為通用常數」，其他馬場得出顯著不同的值（引 Lo, Bacon-Shone & Busche）。

【應用推論】三個常見實作錯誤都會製造大量假 EV：(i) σ、τ 未除以總和歸一化——π=1% 時 π^0.81≈2.4%、π^0.65≈5.0%，冷門被放大 2.4–5 倍；(ii) γ 同時套用到第一名；(iii) 位置Q 機會率以「連贏機會率＋其他」拼湊而重複計算，令 Σ p > 3。分辨方法即 §1.0 的總和檢查，逐場斷言 Σ p_連贏=1、Σ p_位置Q=3、Σ P(頭三順序)=1（容差 0.1%）。

#### 1.4 (d) 跨彩池不一致的方向

【論文直接證據】Bacon-Shone, Lo & Busche (1992) 及後續綜述指出：連贏／三重彩池本身的隱含排序機會率，預測準確度**高於**由獨贏池經 Harville 推算者，即「聰明錢」部分在 exotic 池中（綜述見 Hausch, Lo & Ziemba 編《Efficiency of Racetrack Betting Markets》exotic 章，https://www.sciencedirect.com/topics/economics-econometrics-and-finance/betting-markets ）。Snowberg & Wolfers (2010) 亦用 exacta／quinella／trifecta 複合注定價分辨理論，顯示 exotic 池定價有其系統性結構（見 §2.4）。

【應用推論】把每個達標配搭的 EV 分解為兩層：p_模型配搭 / s_池 = [p_模型配搭 / p_獨贏池推算配搭] × [p_獨贏池推算配搭 / s_池]。第一層是模型優勢，第二層是跨池不一致。若 EV 主要來自第二層，訊號性質是 HZR 式技術性錯價，文獻支持的頻率是每場個位數；若每場數十個配搭的第二層都 >1.39，則更可能是獨贏池機會率本身未正確扣抽水／歸一化（見 1.6），而非真錯價。

#### 1.5 (e) 早期賠率未成熟

【論文直接證據】Benter (1994) 強調準確估計**最終**賠率至關重要：「若最終賠率與計算機會率及注碼時所用者差異很大，盈利能力將大受損害」，並需以最終賠率做合併模型估計與模擬。Asch 等人的研究（綜述同上 ScienceDirect 章）發現臨場（late betting）資金含更多資訊，臨場賠率下跌的熱門在位置池有較好回報。

【應用推論】開賠後早期彩池份額噪音大（小額投注即可大幅移動冷門配搭賠率），且派彩未鎖定，快照 EV 系統性高估可實現 EV。分辨方法：記錄同一配搭在 T−60、T−30、T−10、最終派彩的 EV 衰減曲線；若達標數隨臨近開跑急跌、且最終派彩下 EV 中位數轉負，主因含 (e)。正式入帳窗口 10–60 分鐘跨度太大，應收窄並要求穩定性（§3）。

#### 1.6 (f) 多重比較／贏家詛咒

【論文直接證據】Smith & Winkler (2006), "The Optimizer's Curse: Skepticism and Postdecision Surprise in Decision Analysis", *Management Science* 52(3):311–322：即使每個估計本身無偏，在眾多選項中挑估計值最高者，其真值平均低於估計值；選項越多、噪音越大，失望越大；解法是 Bayesian 收縮——把估計與先驗混合後再排序。https://direct.gwern.net/doc/statistics/decision/2006-smith.pdf

【應用推論】每場掃描約 182 個配搭、11 場約 2,000 個，再以 EV 排序取最高者入帳，必然挑中高估最嚴重者；1/4 Kelly 若以高估的 EV 計算，注碼亦同步高估。但贏家詛咒解釋的是「入帳那幾注的 EV 高估」，不解釋「一半配搭同時達標」——後者必須另有系統性成因（a/b/c/g）。兩者疊加時，表面 EV 分佈整體右移，挑選再取其右尾。

#### 1.7 (g) 單位／公式錯誤檢查清單【應用推論，逐項斷言測試】

1. 派彩單位：HKJC 派彩以每 $10 公佈，倍數 D = 派彩/10；EV = p·D − 1。若誤用 EV = p·派彩 − 1，EV 放大約 10 倍，幾乎全場達標——與現況量級最接近，必查。
2. 獨贏隱含機會率：q_i = 0.825 / D_i 後再歸一化 Σq=1；若用 1/D_i 不扣抽水又不歸一化，Σq≈1.212，推算配搭機會率整體高估約兩成，配搭層面更甚。Benter (1994) Table 8 明確定義 p = (1−take)/div。
3. 位置Q：Σ p 應為 3；D = 0.275/s。若把位置Q 當連贏處理（D=0.825/s 或 Σ p 歸一化為 1 後再乘三份派彩），EV 系統性錯 3 倍方向。
4. σ、τ 歸一化（見 1.3）；γ 只用於第二名、δ 只用於第三名，第一名用 π 本身。
5. 死熱／退出馬匹後機會率與配搭集合是否重算；同一配搭在兩池是否重複入帳而注碼未合併計算相關性。
6. Kelly 公式分母：單注 K = 優勢/(D−1)（Benter 式 5）；若誤用 K = EV/D 或以派彩（含本金）代淨賠率，注碼系統性偏大。

### 2. 論文證據

#### 2.1 Benter (1994) 合併模型

【論文直接證據】William Benter (1994), "Computer Based Horse Race Handicapping and Wagering Systems: A Report", in Hausch, Lo & Ziemba (eds.), *Efficiency of Racetrack Betting Markets*, Academic Press. https://gwern.net/doc/statistics/decision/1994-benter.pdf

- 合併公式：c_i = exp(α·ln f_i + β·ln π_i) / Σ_j exp(α·ln f_j + β·ln π_j)，f 為樣本外基本面機會率、π 為市場隱含機會率；用 log 因「擬合較好」。α、β 以最大似然估計，粗略代表兩者相對正確程度；**論文未公布可直接搬用的 α、β 數值**，任何聲稱「Benter 權重 = 某固定數」的說法無原文依據。
- 校準方法：機會率分桶 vs 實際頻率（Tables 1–7），並按模型與市場誰高分半檢驗條件偏差；合併後偏差消失才可用於估計優勢。
- 模型價值量度：pseudo-R² 增量 ΔR² = R²_合併 − R²_市場；其模型 ΔR²=0.0178（3,198 場）；另一 9 因子模型在 2,313 場 ΔR²=0.0090，而報紙貼士模型 ΔR²≈0.0002，合併輸出幾乎等於市場、永不顯示優勢注——即第二階段本身就是「挑戰者是否真有增量資訊」的檢驗。
- 數據量：模型開發與測試「最低需要 500–1,000 場」；其表格用 3,198 場。
- Kelly：全 Kelly 不智——優勢高估超過一倍即令增長率轉負，「高估一倍在實務上很容易」；建議分數 Kelly（如 1/2 或 1/3）。多注／多池同時下注的正確解是最大化期望 log 財富的聯合優化，單注公式只是近似。
- Exotic 乘法效應：兩匹單獨 EV<0 的馬，配搭可成 +16% 連贏優勢（其算例）；但這是個別配搭現象，不是全場現象。

#### 2.2 Bolton & Chapman／Chapman 冷門門檻

【論文直接證據】Ruth N. Bolton & Randall G. Chapman (1986), "Searching for Positive Returns at the Track: A Multinomial Logit Model for Handicapping Horse Races", *Management Science* 32(8):1040–1060. https://dl.acm.org/doi/10.5555/2772602.2772613 ——200 場、holdout 驗證；只有「不張揚的注碼＋剔除冷門」的策略顯示正回報希望；綜述轉述其剔除門檻為模型機會率 <0.07（logit 對極端冷門估計差）。https://www.sciencedirect.com/topics/engineering/positive-expectation

【論文直接證據】Randall G. Chapman (1994，後收錄 2008), "Still Searching for Positive Returns at the Track: Empirical Results from 2,000 Hong Kong Races", in *Efficiency of Racetrack Betting Markets*, ch.18. https://econpapers.repec.org/bookchap/wsiwschap/9789812819192_5f0018.htm ——2,000 場香港、20 變量純基本面 logit，holdout 單注策略；**剔除估計勝率 <0.04 的極端冷門後**，期望回報逾 20%（原文摘要語；屬歷史樣本結果，非未來保證）。

【應用推論】兩篇一致訊息：低機會率區間是 logit 模型最不可靠、亦最容易製造假 EV 之處，門檻應設在「腿部」層面（每匹馬），而非只看配搭 EV。

#### 2.3 Hausch, Ziemba & Rubinstein (HZR) 跨池錯價與門檻

【論文直接證據】Donald B. Hausch, William T. Ziemba & Mark Rubinstein (1981), "Efficiency of the Market for Racetrack Betting", *Management Science* 27(12):1435–1452. https://EconPapers.repec.org/article/inmormnsc/v_3a27_3ay_3a1981_3ai_3a12_3ap_3a1435-1452.htm ——以獨贏池投注額＋Harville 推算 place/show 理論機會率，與該池實際投注額比較找錯價；log 效用（Kelly）非線性優化；「輔助計算一般把每場候選注減至三注或以下」；Santa Anita 與 Exhibition Park 數據顯示正利潤。後續綜述記載其期望回報門檻（cutoff）按馬場規模與對獨贏賠率準確度的信心調整：小場 1.20、大場 Santa Anita 1.16、Aqueduct 1.14（即 EV 門檻 +14% 至 +20%），且機會「通常每日 2–4 次」、每注回報約 11% 量級。https://www.sciencedirect.com/topics/economics-econometrics-and-finance/betting-markets ；Thaler & Ziemba (1988), "Anomalies: Parimutuel Betting Markets", *Journal of Economic Perspectives* 2(2):161–174. https://www.researchgate.net/publication/4719450_Parimutuel_Betting_Markets_Racetracks_and_Lotteries

【論文直接證據】Victor S. Y. Lo, John Bacon-Shone & Kelly Busche (1995), "The Application of Ranking Probability Models to Racetrack Betting", *Management Science* 41(6):1048–1059. https://econpapers.repec.org/article/inmormnsc/v_3a41_3ay_3a1995_3ai_3a6_3ap_3a1048-1059.htm ——以 Lo & Bacon-Shone discount 模型（第二、三名 log-odds 按 λ_k<1 收縮）取代 Harville 並結合 HZR 系統，在美國與香港數據（用**最終**投注數據）改善利潤並降低風險；日本數據差異不大。

【應用推論】HZR 的 +14%–20% 門檻與本模型 +15% 表面相近，但 HZR 門檻是配合「每場 ≤3 注、每日數次」的稀疏訊號與最終賠率使用；把同一門檻用在每場掃描 182 個配搭、早期賠率、未校準模型上，性質完全不同。門檻數值本身不能移植，稀疏性才是重點。

#### 2.4 香港市場效率與 favorite-longshot bias

【論文直接證據】Kelly Busche & Christopher D. Hall (1988), "An Exception to the Risk Preference Anomaly", *Journal of Business* 61:33–46——2,653 場香港賽事未見 favorite-longshot bias（熱門被低估、冷門被高估的現象）；Busche (1994) 以再 2,690 場香港＋1,738 場日本確認（以上經 Snowberg & Wolfers 2010 引述核實）。Victor S. Y. Lo & John Bacon-Shone (2008), "Probability and Statistical Models for Racing", *Journal of Quantitative Analysis in Sports*——全球數據顯示 bias 並非普遍存在，可能與彩池規模有關；美國數據多數找到 bias，香港是例外。

【論文直接證據】Erik Snowberg & Justin Wolfers (2010), "Explaining the Favorite-Longshot Bias: Is It Risk-Love or Misperceptions?", *Journal of Political Economy* 118(4). https://www.ifo.de/DocDL/cesifo1_wp3029.pdf ——美國 1992–2001 年約 640 萬匹出賽；以 exacta／quinella／trifecta 複合注定價分辨「愛風險」vs「機會率誤判」，證據支持誤判（prospect theory 式小機會率高估）；同時指出 bias **不足以產生盈利機會**（熱門回報約 −5.5%、100/1 以上冷門約 −61%、隨機約 −23%）。

【應用推論】對香港模型的含義有兩面：(i) 不能假設「冷門被市場高估所以模型偏向冷門就自動有優勢」——香港歷史上市場校準相對好，Benter Table 1 亦顯示公眾估計與實際頻率吻合；(ii) 若模型達標配搭大量由冷門組成，其實是模型在重演「高估小機會率」的誤判，而非利用它。

#### 2.5 Sung & Johnson、Lessmann 等兩階段／集成模型

【論文直接證據】Ming-Chien Sung & Johnnie E. V. Johnson (2007), "Comparing the Effectiveness of One- and Two-Step Conditional Logit Models for Predicting Outcomes in a Speculative Market", *Journal of Prediction Markets* 1:43–59. https://www.ubplj.org/index.php/jpm/article/download/419/450/1317 ——英國馬場；兩步法（先基本面、後合併市場）利潤顯著高於一步法；兩者所用變量本應已被市場賠率反映，仍能產生正回報（歷史樣本）。

【論文直接證據】Stefan Lessmann, Ming-Chien Sung & Johnnie E. V. Johnson (2009), "Identifying Winners of Competitive Events: A SVM-Based Classification Model for Horserace Prediction", *European Journal of Operational Research* 196(2):569–577. https://econpapers.repec.org/article/eeeejores/v_3a196_3ay_3a2009_3ai_3a2_3ap_3a569-577.htm ；以及 Lessmann, Sung, Johnson, Ma & Tai 的 forecast combination 研究（4,276 場香港、55,690 匹）：**平均式集成（average pooling）在競賽型事件中無效**，第二階段 conditional-logit stacking（把各模型預測作輸入再擬合）才有效。https://pdfs.semanticscholar.org/fb94/a4999cf9735cbcbe0505b69fcd65ed2961b4.pdf

【應用推論】文獻一致支持「第二階段必須是擬合出來的 logit 合併」，不支持手定線性權重；集成平均在賽馬這類相對機會率問題上已被證偽為較差做法。

#### 2.6 Shrinkage、校準、Kelly 修正、selective betting

【論文直接證據】
- 校準：Chuan Guo, Geoff Pleiss, Yu Sun & Kilian Q. Weinberger (2017), "On Calibration of Modern Neural Networks", *ICML 2017*. https://arxiv.org/abs/1706.04599 ——現代模型常過度自信；temperature scaling（單一參數除以 logit，Platt scaling 的單參數版）在驗證集擬合後通常最有效。Platt scaling（兩參數 sigmoid）與 isotonic regression（單調階梯函數）同屬「在未訓練數據上擬合單調映射」；isotonic 參數多、小樣本易過擬合。
- Kelly 與估計誤差：Rose D. Baker & Ian G. McHale (2013), "Optimal Betting Under Parameter Uncertainty: Improving the Kelly Criterion", *Decision Analysis* 10(3):189–199. https://ideas.repec.org/a/inm/ordeca/v10y2013i3p189-199.html ——Kelly 忽略機會率估計不確定性；注碼應按不確定性收縮，收縮版在模擬與網球數據樣本外優於 raw Kelly；收縮幅度取決於估計誤差大小，無通用分數。
- 挑選偏差：Smith & Winkler (2006)（見 1.6）——Bayesian 收縮後再排序。
- 評分規則：log loss 與 Brier 均為 strictly proper scoring rules（誠實報告真機會率才得最佳期望分），適合比較模型與市場（Gneiting & Raftery 2007 綜述，*JASA* 102:359–378）。

【應用推論】Selective betting（只在訊號夠強時下注）的嚴謹形式不是「EV 門檻越高越好」，而是「以收縮後機會率計的保守 EV 過門檻＋機會率下限＋數量上限」三者並用；單提高門檻只會更集中挑中高估尾部（贏家詛咒加劇）。

### 3. 修正方案（可直接編程的合理性檢查）

以下每項標明依據：【論文】＝有直接文獻支持的方向／量級；【工程推論】＝本報告為落實而定的數值，須以影子數據再校準。保守組適用於未驗證期，中性組適用於影子驗證顯示校準良好之後。

#### 3.1 合併與收縮【論文方向＋工程數值】

```
# q_i: 市場獨贏隱含機會率 = (0.825/D_i) 後歸一化
# f_i: 基本面挑戰者機會率（樣本外）
c_i ∝ exp(alpha*ln(f_i) + beta*ln(q_i))   # Benter logit 合併，禁止線性平均
```
- 未驗證期：保守 α≤0.15、β=0.90；中性 α≤0.25、β=0.90。【工程推論；論文只支持 α、β 須以樣本外數據 MLE 擬合，未擬合前 α 應趨近 0——Benter 貼士模型例顯示無增量資訊時合併應幾乎等於市場】
- 有 ≥500 場影子數據後，以 MLE 擬合 α、β，並以 α 的 95% 信賴下限（或 α×n/(n+500) 收縮）入帳。【工程推論】
- 溫度校準（可選）：c_i ∝ exp(ln c_i / T)，T≥1 在影子數據以 log loss 擬合；保守 T=1.15 起步。【論文：Guo et al. 2017 方向；數值工程推論】

#### 3.2 保守 EV（代替單純提高門檻）【工程推論，原理據 Baker & McHale 2013／Smith & Winkler 2006】

```
p_cons = p_model * h          # h: 保守 0.75 / 中性 0.85（機會率 haircut）
EV_cons = p_cons * D - 1
入帳條件: EV_cons >= 0.15（保守）/ >= 0.10（中性）
# 等價於 raw EV 門檻約 +53% / +29%，但以 p_cons 計 Kelly 注碼
```
理由：門檻與注碼同時按同一收縮機會率計算，避免「門檻嚴、注碼卻按高估 EV 放大」。

#### 3.3 守恆與熔斷（硬性斷言，失敗即全場不入帳）【工程推論，量級據 HZR 稀疏性】

| 檢查 | 保守 | 中性 |
|---|---|---|
| Σc_i、Σ p_連贏、Σ p_位置Q 偏離 | >0.1% 熔斷 | 同左 |
| 每池 Σ s·EV 偏離 −17.5% | >2 個百分點熔斷 | >3 個百分點熔斷 |
| 每場每池達標數（EV_cons 計） | >8 熔斷該池；保留上限 5 注 | >15 熔斷；保留上限 10 注 |
| 達標佔全部配搭比例 | >10% 熔斷 | >18% 熔斷 |
| 單日達標總數 | >60 全日暫停並標示模型異常 | >100 同左 |

現況（每場 65–123）會在兩組參數下全部熔斷——這正是設計目的：異常時自動停，而不是照常入帳。

#### 3.4 冷門與賠率上限【論文門檻＋工程數值】

| 條件 | 保守 | 中性 | 依據 |
|---|---|---|---|
| 每匹腿部合併勝率 c_i | ≥0.04 | ≥0.025 | 【論文】Chapman 0.04／Bolton & Chapman 0.07（獨贏）；配搭腿部放寬屬工程推論 |
| 至少一匹 c_i | ≥0.08 | ≥0.06 | 【工程推論】避免雙冷門配搭 |
| 配搭機會率下限（連贏／位置Q） | ≥0.008／≥0.025 | ≥0.004／≥0.015 | 【工程推論】 |
| 派彩倍數上限 D（連贏／位置Q） | ≤80／≤35 | ≤120／≤50 | 【工程推論】對應上行機會率下限與 EV 門檻 |

#### 3.5 跨彩池一致性【論文方向＋工程數值】

分解 EV 兩層（見 1.4），要求：
- 模型層比率 p_模型配搭 / p_獨贏推算配搭 ∈ [1/1.6, 1.6]（保守）／[1/2, 2]（中性）；
- 跨池層比率 p_獨贏推算配搭 / (連贏:s；位置Q:3s) ∈ [0.80, 1.25]（保守）／[0.70, 1.43]（中性）；
- 若 EV 主要來自跨池層（該層貢獻 > 總 log 比率 70%），該注改列「技術性訊號」影子記錄，不入正式帳，直至該訊號單獨驗證。【工程推論；論文支持 exotic 池資訊含量不低於獨贏池推算，故跨池差距不能自動當作錯價】

#### 3.6 賠率穩定性與入帳窗口【論文方向＋工程數值】

- 正式快照收窄至開跑前 15–5 分鐘（原 10–60 分鐘太寬）；T−60 至 T−15 只作影子記錄。【工程推論；論文支持以接近最終賠率計算，Benter 1994】
- 要求兩個相隔 ≥5 分鐘快照的派彩倍數變動 |ΔD|/D ≤10%（保守）／20%（中性），且該池總投注額在兩快照間有增長（流動性證據）；不穩定者只影子記錄。
- 入帳後以最終派彩重算 EV 並記錄衰減，作 §4 校準材料。

#### 3.7 注碼【論文方向＋工程數值】

- Kelly 以 p_cons 計，保守 1/8 Kelly、中性 1/4 Kelly；每注上限保守 $30／中性 $50，每場兩池合計上限保守 $50（本金 5%）／中性 $100（10%）。【論文：Benter 分數 Kelly＋Baker & McHale 收縮；數值工程推論】
- 同場多注高度相關（共享腿部／互斥結果），禁止逐注獨立 Kelly 後相加；以每場上限封頂，或做聯合 log 效用優化。【論文：Benter 多注 Kelly 需聯合求解】

### 4. 驗證設計（不污染第一批記錄）

【應用推論，方法依據 §2.6 及 Benter holdout 原則】

1. **雙軌記錄**：影子軌記錄全部達標配搭（原規則 EV≥15% 者全記，含賠率快照時間、兩層分解、最終派彩、結果）；正式軌只記通過 §3 全部檢查者。兩軌欄位相同、不可事後改寫；第一批正式帳在熔斷解除前保持空白，異常期數據只進影子軌。
2. **預先註冊**：在收集前寫定並凍結：合併公式、α 上限、門檻、熔斷參數、主要指標（下項）、樣本量目標、停止／晉級規則。任何改參數＝新版本，舊版本影子數據不可用來為新版本背書（避免事後調參與多重檢驗）。
3. **主要指標（先校準、後盈虧）**：
   - 獨贏層：合併模型 vs 市場的 log loss／Brier 差（配對、按日 cluster bootstrap 信賴區間）；Benter ΔR²。
   - 配搭層：按 EV_cons 區間（<0、0–10%、10–25%、>25%）比較預測命中數 Σ p 與實際命中數（observed/expected 比，Poisson 區間）；校準圖按機會率分桶，特別看冷門桶與「模型>市場」子集。
   - 盈虧只作次要指標：連贏派彩倍數約 20 時，單注回報標準差約 4.5 倍注額，要分辨 +10% ROI 需約 (1.96×4.5/0.10)² ≈ 7,800 注；位置Q 倍數約 8 時約需 3,000 注。數百注的盈虧幾乎不含資訊，不可以此調參。
4. **樣本量**：影子累積 ≥500 場才可初步擬合 α、β 與溫度 T（Benter 最低開發量級）；≥1,000–2,000 場才討論 Δlog loss 是否顯著（對照 Benter 2,313–3,198 場、Chapman 2,000 場、Lessmann 4,276 場的量級）；配搭校準以「期望命中數 ≥100」為每區間最低要求（此時 O/E 比 1 個標準誤約 ±10%）。
5. **晉級條件（預註冊示例）**：守恆檢查連續 20 個賽日無熔斷；合併模型 log loss 不劣於市場（區間上限 < +0.002/場）；EV_cons≥15% 區間 O/E 比信賴區間包含 1 且下限 >0.8；達標頻率落入 §3.3 上限內。未達標則維持影子，不以「最近贏錢」破例。
6. **時間切分**：所有擬合只用過去數據、評估只用其後數據（walk-forward）；禁止用同一批影子數據既擬合 α 又宣稱驗證成功。

### 5. 結論

- 異常的量級（每場數十至逾百個 ≥+15% EV）與文獻中真錯價的稀疏性（每日數次、每場 ≤3 注）相差一個數量級以上；守恆恆等式顯示，若算術無誤，模型等於宣稱市場對熱門配搭極端定價錯誤，方向與香港市場效率文獻相反。因此**先假設模型／算術有誤**，按 §1.0 三個檢查數定位，再談策略。
- 最可能排序：(1) 歸一化／單位／位置Q 重複計算錯誤；(2) 未校準挑戰者＋合併收縮不足（尤其線性平均）經配搭乘法放大；(3) 早期賠率噪音；(4) 跨池不一致誤讀；(5) 贏家詛咒放大入帳注的 EV 高估。
- 立即五步見 Summary。**未驗證前不應照原規則入帳**；影子記錄保留全部學習價值而不污染正式帳。
- 本報告所有「保守／中性」參數均為工程推論，未經本模型數據驗證；論文證據只支持方向與量級（稀疏性、收縮、冷門門檻、logit 合併、最終賠率），不支持任何盈利宣稱。

## Could not verify / Open questions

- 未能取得本模型實際代碼與當日賠率快照，無法直接判定 (a)–(g) 中哪一項為實因；§1.0 檢查需由模型方以當日數據執行。
- Benter (1994) 未公布 α、β 數值，文獻亦無可移植的通用權重；α 上限屬工程推論。
- γ=0.81、δ=0.65 為 1986–93 年香港估計，原文警告非通用常數；現今沙田數據的 MLE 值未核實。
- HZR 門檻 1.14–1.20 經二手綜述轉述，未逐頁核對原刊表格；量級與稀疏性結論另有 Thaler & Ziemba (1988) 佐證。
- Busche & Hall (1988) 原文未直接取得，經 Snowberg & Wolfers (2010) 引述核實其樣本與結論。
- HKJC 派彩四捨五入、最低派彩與死熱規則對 §1.0 恆等式的細微影響未逐條核對，故容差設 ±2–3 個百分點。

## Sources（全部 index 核實，2026-12-19）

- Benter, W. (1994). Computer Based Horse Race Handicapping and Wagering Systems: A Report. In *Efficiency of Racetrack Betting Markets*. https://gwern.net/doc/statistics/decision/1994-benter.pdf
- Bolton, R. N. & Chapman, R. G. (1986). Searching for Positive Returns at the Track. *Management Science* 32(8). https://dl.acm.org/doi/10.5555/2772602.2772613 ；門檻轉述 https://www.sciencedirect.com/topics/engineering/positive-expectation
- Chapman, R. G. (1994/2008). Still Searching for Positive Returns at the Track: 2,000 Hong Kong Races. https://econpapers.repec.org/bookchap/wsiwschap/9789812819192_5f0018.htm
- Hausch, D. B., Ziemba, W. T. & Rubinstein, M. (1981). Efficiency of the Market for Racetrack Betting. *Management Science* 27(12). https://EconPapers.repec.org/article/inmormnsc/v_3a27_3ay_3a1981_3ai_3a12_3ap_3a1435-1452.htm
- Thaler, R. H. & Ziemba, W. T. (1988). Anomalies: Parimutuel Betting Markets. *JEP* 2(2). https://www.researchgate.net/publication/4719450_Parimutuel_Betting_Markets_Racetracks_and_Lotteries
- Lo, V. S. Y., Bacon-Shone, J. & Busche, K. (1995). The Application of Ranking Probability Models to Racetrack Betting. *Management Science* 41(6). https://econpapers.repec.org/article/inmormnsc/v_3a41_3ay_3a1995_3ai_3a6_3ap_3a1048-1059.htm
- Lo, V. S. Y. & Bacon-Shone, J. (1992). An Approximation to Ordering Probabilities of Multi-Entry Competitions. HKU Research Report 16. https://hub.hku.hk/bitstream/10722/60982/5/Content_16.pdf
- Snowberg, E. & Wolfers, J. (2010). Explaining the Favorite-Longshot Bias. *JPE* 118(4). https://www.ifo.de/DocDL/cesifo1_wp3029.pdf
- Sung, M.-C. & Johnson, J. E. V. (2007). Comparing One- and Two-Step Conditional Logit Models. *Journal of Prediction Markets* 1. https://www.ubplj.org/index.php/jpm/article/download/419/450/1317
- Lessmann, S., Sung, M.-C. & Johnson, J. E. V. (2009). Identifying Winners of Competitive Events. *EJOR* 196(2). https://econpapers.repec.org/article/eeeejores/v_3a196_3ay_3a2009_3ai_3a2_3ap_3a569-577.htm
- Lessmann, S. et al. Combining Forecasts to Predict the Outcome of Horseraces（香港 4,276 場）. https://pdfs.semanticscholar.org/fb94/a4999cf9735cbcbe0505b69fcd65ed2961b4.pdf
- Baker, R. D. & McHale, I. G. (2013). Optimal Betting Under Parameter Uncertainty. *Decision Analysis* 10(3). https://ideas.repec.org/a/inm/ordeca/v10y2013i3p189-199.html
- Smith, J. E. & Winkler, R. L. (2006). The Optimizer's Curse. *Management Science* 52(3). https://direct.gwern.net/doc/statistics/decision/2006-smith.pdf
- Guo, C. et al. (2017). On Calibration of Modern Neural Networks. *ICML 2017*. https://arxiv.org/abs/1706.04599
- Betting Markets 綜述章（HZR 門檻、exotic 池資訊、臨場資金）. https://www.sciencedirect.com/topics/economics-econometrics-and-finance/betting-markets
- HKJC 官方彩池派彩率與資格. https://special.hkjc.com/e-win/en-US/betting-info/racing/beginners-guide/local-pools/
