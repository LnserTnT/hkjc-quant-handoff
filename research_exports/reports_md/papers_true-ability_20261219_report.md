# 香港賽馬「真正實力」基本面模型：學術論文研究與新方向

> 用繁體中文（香港用語）。結論先行。**不聲稱任何策略已證明盈利**；論文中的回報多為樣本外模擬／紙上回測，未計足流動性、賠率變動、執行延誤與模型衰減，不能當作保證。
> 標記：【論文直接證據】= 論文原文／摘要／表格直接支持；【應用推論】= 將證據套用到現行 HKJC 空間（四隻組合、排除實驗室、保守 EV、紙上帳 $1,000）的建議，需自行驗證。
> 閱讀日期：2026-12-19（index 檢索；Sung & Johnson 2007、Lessmann 等簡報為全文 PDF 核對，其餘多為摘要／二手轉引 Benter 表格，已註明）。

## 結論先行

1. **用戶方向一半正確、一半要修正。**【論文直接證據】純基本面模型（fundamental model，即只用馬匹／騎練／賽事條件、不用賠率的模型）可以做到接近市場、甚至在 Benter 全模型下略高於市場的單獨準確度；但**合併模型（基本面＋市場） consistently 比任何一邊單獨更準**，而且純基本面模型有系統性過度自信（overconfidence，即高估自己睇好嗰啲馬）。完全丟棄賠率，預期損失的是「校準」（calibration，即預測 20% 嘅馬係咪真係約 20% 勝出）同臨場資訊，唔係完全冇預測力。
2. **賠率唔應該主導「實力敘事」，但應該保留作校準同對照。**【應用推論】最符合證據又符合用戶意願的架構是 **(A)+(C) 混合：真正實力模型做主展示同四隻組合來源，市場只作對照、差距拆解同 EV 計算；同時影子運行 (B) 小權重校準版作驗證**。即係唔好再用 α=0.15/β=0.90 呢類主觀保守權重直接決定排序，而係公開三個數：實力概率、市場概率、差距。EV 入帳仍要用校準後概率，唔可以用未校準實力概率直接入帳，否則會重演 Benter 所示「專揀自己高估嗰啲馬」嘅偏差。
3. **權重唔應該主觀設定。**【論文直接證據】Benter／Sung & Johnson 兩階段法（two-step，即先用基本面出概率、再用第二階段 logit 將基本面概率同市場概率合併）嘅權重係用另一批賽事以最大似然（maximum likelihood，即揀令已發生結果最可能嘅參數）估計，唔係拍腦袋。Sung & Johnson 估到市場係數約 0.78、基本面約 0.14（見下）——呢個比例本身就係證據：市場資訊量大，但基本面仍有增量。用戶若要封頂市場權重，必須承認嗰個係**價值取向／展示取向**，唔係準確度最優，並用樣本外 log loss（對數損失，即對贏家畀低概率罰得好重嘅評分）量化代價。
4. **因素優先序（證據強→弱）：** 近績速度／時間評分、評分與負磅相對同場、檔位×場地×距離、距離適性／增程、騎師（控制馬質素後）、步速形勢與跑法、場地狀況×個別馬往績；中等等級：練馬師、排位間隔、年齡曲線、體重變化；弱／易過擬合（overfitting，即記住歷史噪音、未來唔 work）：天氣本身（非經場地）、配備變化單獨訊號、血統標籤、騎練配搭小樣本、晨操主觀評語。詳見第 3 節表。
5. **更有力方法唔係取代實力模型，而係令實力模型更誠實：** 排序／條件 logit（conditional logit，即將一場馬當作多選一、概率加總為 1 嘅模型）加 rank-ordered explosion（用第 2、3 名資訊增加樣本）、貝葉斯分層收縮（hierarchical shrinkage，即小樣本馬／騎師自動向平均拉近，避免極端估計）、動態能力（狀態隨時間變）、修正 Harville 折扣。機器學習（ML）有論文支持可改善第一階段，但增量細、過擬合風險高；鑑於用戶足球曾拒絕 ML，賽馬只建議作**影子挑戰者**，唔好做主模型，理由見第 4 節。
6. **第一步唔係改權重，係建影子版同驗證管線。**【應用推論】先用至少 500–1,000 場、最好 2,000+ 場歷史（論文常用 555–4,276 場做一段）做 walk-forward（逐段向前驗證，即用過去訓練、未來測試、再滾動）比較：純實力 vs 市場 vs 合併 vs 小權重封頂，睇 log loss／Brier（概率誤差平方）／校準／四隻命中／排除誤殺。未有呢個之前，任何「賠率影響太大」都係感覺，唔係量度。

---

## 1. 不用賠率／低賠率權重的基本面模型：能做到多準？

### 1.1 核心數字（pseudo-R²）

術語：**pseudo-R²（偽 R²）**一句解釋：0 = 同亂估一樣，1 = 完美預測；賽馬通常 0.08–0.16，唔好同股票／考試分數比。

| 研究 | 樣本 | 純基本面 | 市場單獨 | 合併 | 增量 |
|---|---|---|---|---|---|
| Benter (1994) 全模型 | 香港 1986-09 至 1993-06，3,198 場、32,877 匹次 | 0.1245 | 0.1218 | 0.1396 | 合併比市場 +0.0178 |
| Benter (1994) 簡化 9 因素模型 | 2,313 場 | 0.1016 | 0.1237 | 0.1327 | +0.0090 |
| Benter 對照：約 48 位報紙貼士員共識 | 2,313 場 | 0.1014 | 0.1237 | 0.1239 | +0.0002（幾乎零增量） |
| Sung & Johnson (2007) 基本面（Bolton & Chapman 變量） | 英國 Wolverhampton，訓練 555 場、爆炸至第 3 名 | 0.0829（爆炸後口徑） | — | 第二階段 0.1293（爆炸深度 2） | 基本面係數仍顯著 |
| Lessmann 等 (2012/2013) 香港 stacking | 香港 4,276 場、55,690 匹次，65/35 分割 | 基準條件 logit+市場 R² 0.1532 | （含市場） | stacking 0.1543 | +0.0011，細但顯著 |

【論文直接證據】Benter 數字來自二手整理轉引 Benter (1994) 表格（原書 *Efficiency of Racetrack Betting Markets* 章節不易公開取得全文），兩個獨立二手來源數字一致；Sung & Johnson 與 Lessmann 數字來自全文 PDF 核對。

來源：
- Benter, W. (1994). *Computer Based Horse Race Handicapping and Wagering Systems: A Report*. In Hausch, Lo & Ziemba (eds.), *Efficiency of Racetrack Betting Markets*, Academic Press, pp.183–198. 二手轉引表格：https://www.boltsupdaily.com/ai-horse-racing-predictions/ 及 https://oddspapi.io/blog/combine-betting-model-market-odds/ （非學術網站，僅作表格轉引，結論以 Sung & Johnson 全文交叉核實）
- Sung, M. & Johnson, J.E.V. (2007). *Comparing the Effectiveness of One- and Two-Step Conditional Logit Models for Predicting Outcomes in a Speculative Market*. *Journal of Prediction Markets*, 1, 43–59. https://www.ubplj.org/index.php/jpm/article/download/419/450/1317
- Lessmann, S., Sung, M., Johnson, J.E.V. & Ma, T. (2012). *A New Methodology for Generating and Combining Statistical Forecasting Models to Enhance Competitive Event Prediction*. *European Journal of Operational Research*, 218(1). https://eprints.soton.ac.uk/201409/ ；會議簡報（香港 4,276 場數字）：https://pdfs.semanticscholar.org/fb94/a4999cf9735cbcbe0505b69fcd65ed2961b4.pdf

**點讀呢啲數字：**
- 【論文直接證據】簡化基本面模型（0.1016）比市場（0.1237）低約 0.022，即相對低約 18%；全模型（0.1245）先追平／略超市場。含意：**「不用賠率」唔係免費，成本取決於基本面模型有幾完整**。現行空間若基本面只係少數手工因素，丟棄賠率嘅損失會接近簡化模型嗰一格，唔係全模型嗰一格。
- 【論文直接證據】貼士員共識單獨同基本面模型差唔多（0.1014 vs 0.1016），但合併後增量近零（+0.0002 vs +0.0090）。含意：**單獨準確度唔等於有獨立資訊**；市場已經包含貼士員知道嘅嘢。評估實力模型要睇「合併增量」同「與市場差距是否預測到結果」，唔好只睇命中率。
- 【論文直接證據】Sung & Johnson 第二階段（爆炸深度 2）：ln(市場概率) 係數 0.7798（t=17.19）、ln(基本面概率) 係數 0.1386（t=3.11），兩者皆 5% 顯著；合併模型 log-likelihood 比純市場好，LR=10，1% 顯著。作者明言市場概率「dominant influence」（主導影響）。呢個同現行 α=0.15/β=0.90 嘅比例方向一致——唔係用戶模型獨有問題，而係數據本身如此。
- 【論文直接證據】Sung & Johnson 樣本外（565 場）Kelly 模擬回報：兩階段 +17.53%、一階段 +0.96%。**警告**：呢個係特定英國場地、特定時期、Kelly 注碼模擬，唔係盈利證明；同一論文基本面變量係故意用已公開嘅 Bolton & Chapman 清單，作者都承認市場理應已反映大部分。

### 1.2 純基本面最大問題：過度自信與校準偏差

【論文直接證據】Benter 發現基本面概率「consistently diverges from observed win percentage」（系統性偏離實際勝率），尤其喺模型評分高過市場嗰批馬（即會落注嗰批）高估最明顯；第二階段合併後校準大幅改善（例如合併概率 5–10% 組平均 7.2%、實際勝率 6.9%；15–20% 組 17.3% vs 17.4%）。Sung & Johnson (2007) 亦複述此點作為兩階段理由。

【應用推論】對現行空間嘅含意好直接：
- 四隻組合若純用實力排序，排序可能合理；但 **EV 計算同排除門檻（勝出<4%、入位<10%）唔可以用未校準實力概率**，因為 4% 門檻附近嘅馬正係高估／低估最敏感區。
- 「排除實驗室」要分開驗證：用實力概率排除 vs 用合併概率排除，誤殺率（被排除但入位／勝出）可能差好遠。

### 1.3 變量清單與效果（邊啲真係有用）

**Bolton & Chapman (1986)**【論文直接證據】*Searching for Positive Returns at the Track: A Multinomial Logit Model for Handicapping Horse Races*, *Management Science*, 32(8), 1040–1060。200 場美國賽事，多項 logit + rank-ordered explosion。變量包括：近 4 場平均速度評分（AVESPRAT）、上仗速度評分、生涯勝率、每場獎金、檔位（POSTPOS）、負磅（WEIGHT）、新距離（NEWDIST）、騎師勝率／勝場數。發現：速度評分解釋力最大；每場獎金重要過生涯勝率；**負磅喺其他變量存在時唔算重要**；檔位同新距離有非平凡效果；騎師變量整體重要性低過馬匹屬性（可能因共線性，即騎師好馬多、兩者難以分開）。調整 R² 約 0.09；擴展版（Benter、Chapman 1994）超過 0.12。
來源：https://www.researchgate.net/publication/292145708_Searching_for_Positive_Returns_at_the_Track ；綜述轉引：https://www.academia.edu/8442778/Issues_in_sports_forecasting

**Sung & Johnson (2007) 用同一清單喺英國複製**【論文直接證據】10 個基本面變量中 7 個 5% 顯著：上仗速度評分、近 4 場平均速度評分、檔位、每場獎金（邊際）、新距離（負）、負磅（負）、騎師勝場／勝率。加入市場概率後（一步法）：負磅、上仗速度、騎師變量變得不顯著（作者解讀：已被賠率充分反映）；**檔位、近 4 場平均速度、新距離仍然顯著**（市場未完全反映）。呢個係「邊啲因素值得重點分析」最直接嘅證據之一：唔係所有因素都要重點，而係市場未食晒嗰啲。

**Benter 變量工程**【論文直接證據／二手】Benter 全模型變量包括名次、落敗馬位、標準化時間、負磅、對手強弱、檔位、騎師能力、距離偏好等；後期版本據報用數十個變量。Chapman (1994) 香港版同 Benter 一樣發現合併最準（Silverman 論文綜述）。Gu, Huang & Benter (2003) 被 Sung & Johnson 列為一步法代表，公開全文難取得，唔好過度引用其細節。
來源：Silverman (2013) 博士論文綜述 https://escholarship.org/content/qt9tm6w0rp/qt9tm6w0rp.pdf

**Lessmann 等**【論文直接證據】香港 4,276 場用 Bolton & Chapman 類變量（馬／騎師往績 + 賽事條件），stacking（堆疊，即用第二層模型學習點合併多個基本模型）R² 0.1543 vs 基準 0.1532，增量細。含意：ML／集成唔會魔法般大幅超越條件 logit+市場。

### 1.4 賠率包含咩基本面冇嘅資訊？

【論文直接證據】
- **集體判斷與私人資訊**：Ottaviani & Sørensen 理論模型指出，知情投注者有誘因等到最後先落注，令臨場賠率包含私人訊號；日本 2004–2023 大數據研究（Hanyu 等，arXiv 2025/2026，未經同行評審定版）發現最後 5 分鐘賠率下跌嘅馬，喺相同最終賠率下回報較高，支持「賠率路徑有資訊」。來源：https://arxiv.org/html/2509.14645v2 ；理論：https://www.economics.ku.dk/research/workingpapers/centerpapers/fru-wp/archive/2004_12.pdf
- **市場校準本身**：Busche & Hall (1988) 香港數據發現唔同美國咁有明顯熱門—冷門偏差（favourite-longshot bias，即冷門被過度追捧、熱門被低估）；Busche & Walls 指出用準確投注額而非四捨五入賠率後，香港／日本偏差消失。含意：香港市場相對有效，賠率係強基準，唔好假設市場好蠢。來源：https://www.academia.edu/179200904/Broken_odds_and_the_favourite_longshot_bias_in_parimutuel_betting_a_direct_test ；Lo & Bacon-Shone (2008) 全球比較：https://www.academia.edu/2145669/Probability_and_statistical_models_for_racing
- 【應用推論】基本面數據通常冇：當日馬匹狀態／情緒、馬房信心、晨操後最新狀況、騎練臨場部署、公眾對新聞嘅即時反應。呢啲唔係「賠率應該主導」嘅理由，而係「完全唔睇賠率會盲咗一隻眼」嘅理由。

### 1.5 有冇論文支持「賠率只作小權重校準」？

【論文直接證據】**冇論文支持主觀封頂小權重會提高準確度**；所有兩階段論文都係用數據估權重，而且估出嚟市場權重大。支持嘅係另一回事：**第一階段完全唔用賠率**（避免賠率掩蓋基本面變量、減少共線性），第二階段先合併。Lessmann 等 (2007) 明言：「market odds are an extremely powerful predictor and may thus mask the influence of other potentially informative variables. Therefore, a first stage model is developed to process fundamental variables… Subsequently, this score is combined with market odds in a second stage.」
來源：Lessmann, Sung & Johnson (2007), *Adapting Least-Square Support Vector Regression Models to Forecast the Outcome of Horseraces*, *Journal of Prediction Markets*, 1(3), 169–187. https://www.ubplj.org/index.php/jpm/article/download/427/459

【應用推論】用戶想要嘅「賠率唔佔大部分」可以喺**展示層同排序層**實現（實力分做主），但喺**概率校準層**要誠實：若封頂，必須報告封頂令 log loss 變差幾多，等用戶知代價再拍板。

### 1.6 權重應如何由數據決定？

【論文直接證據＋應用推論】
1. 分三段時間：訓練基本面 → 估合併權重（α, β）→ 樣本外測試，三段唔可以重疊，否則過擬合（Sung & Johnson 將訓練再分 555+555）。
2. 用條件 logit 最大似然估 α（基本面）、β（市場），報告標準誤同信賴區間；若 α 唔顯著，代表實力模型冇增量資訊，要改模型而唔係改權重。
3. 同時報告封頂版本（例如 β≤0.5）嘅樣本外 log loss 差，作為「用戶偏好成本」。
4. 權重唔好逐場手調；可按場地／班次分組估，但每組要有足夠場數（建議每組 ≥500 場先分）。

---

## 2. 真正實力估計方法

術語速覽：**rating／評分** = 官方讓磅分，1 分約等於 1 磅；**speed figure／速度指數** = 將完成時間按場地／距離／場地狀況標準化後嘅分數；**latent ability／潛在能力** = 睇唔到、要由多次表現推斷嘅真實力；**shrinkage／收縮** = 證據少時自動保守。

### 2.1 評分／讓磅（HKJC rating）
【應用推論，制度事實需以 HKJC 官方為準】香港大部分賽事係讓磅賽，評分決定負磅同班次（Class 5 約 0–40、Class 4 40–60、Class 3 60–80、Class 2 80–100、Class 1 90+，新馬常由 52 分起）。評分本身已經係一個「官方實力估計」，包含評磅員對往績嘅判斷。用評分做實力模型輸入係合理，但要注意：評分同負磅高度相關（高分孭重磅），模型要分開「能力」同「負磅懲罰」，否則會重複計算。二手制度說明：https://paulickreport.com/horseplayers/hong-kong-racing-study-guide-the-horse-class-system-explained ；https://www.singaporepools.com.sg/ms/hrim/en/hong-kong-racing.html

### 2.2 速度指數與分段時間
【論文直接證據】速度評分係 Bolton & Chapman 同 Sung & Johnson 最強變量之一；近 4 場平均速度喺加入賠率後仍顯著。Silverman (2012) 香港研究直接模型化「running speed」（跑速），將賽事按馬場／跑道／班次／距離分成 73 個 profile（組合），用貝葉斯分層跨組借力。來源：Silverman, N. (2012). *A Hierarchical Bayesian Analysis of Horse Racing*. *Journal of Prediction Markets*, 6(3), 1–13. https://econpapers.repec.org/article/bucjpredm/v_3a6_3ay_3a2012_3ai_3a3_3ap_3a1-13.htm ；全文：https://www.ubplj.org/index.php/jpm/article/download/590/628/1832

【應用推論】香港有官方分段時間（sectional times，即每 400 米一段時間同位置），適合做：標準化末段速度、早段步速、位置損失。但分段時間要先按當日場地快慢校正（track variant，即當日跑道比標準快／慢幾多），否則跨日比較會誤導。沙田 1200 米分段研究顯示頭四名多數係慢—中—快或中—慢—快配速，屬描述性證據，唔係預測模型。來源：https://ojs.ub.uni-konstanz.de/cpa/article/view/6629/5988

### 2.3 Bradley-Terry／Plackett-Luce／Elo／Glicko
【論文直接證據】Bradley-Terry（兩者對決，勝率 ∝ 實力比）推廣到多人排名就係 Plackett-Luce；條件 logit 本質上同 Plackett-Luce 同族。Elo 係在線更新版（贏強手加多分、輸弱手扣多分），Glicko 加入不確定性（新馬／久休馬評分郁得快啲）。Weng & Lin (2011) 統一呢啲評級系統嘅貝葉斯近似。來源：Weng, R. & Lin, C.-J. (2011). *A Bayesian Approximation Method for Online Ranking*. *JMLR*, 12, 267–300. http://jmlr.org/papers/volume12/weng11a/weng11a.pdf ；Powell (2023) 多人 Elo／Plackett-Luce：https://eprints.whiterose.ac.uk/200471/1/Generalizing_Elo_deGruyter.pdf

【應用推論】對香港：唔好直接用原始 Elo 當概率，要將 Elo 分差映射到條件 logit 概率並校準；Glicko 式不確定性好適合新馬、進口馬、休賽復出（證據少 → 概率向平均收縮、四隻組合要標示不確定性）。

### 2.4 貝葉斯分層模型（馬 + 騎師同時估計）
【論文直接證據】Nakakita & Nakatsuma (2023) 用日本 1800 米、2016–2018、4,063 匹馬、143 位騎師，貝葉斯分層同時估馬匹能力、騎師技巧、年齡、場地條件，發現馬同騎師個別效應差異大。來源：*Hierarchical Bayesian Analysis of Racehorse Running Ability and Jockey Skills*, *International Journal of Computer Science in Sport*, 22(2), 2023. https://www.researchgate.net/publication/373249705_Hierarchical_Bayesian_analysis_of_racehorse_running_ability_and_jockey_skills
Silverman & Suchard (2013) 香港 3,681 場，正則化條件 logit + frailty（用派彩資訊修正），模擬 ROI 宣稱高——**要高度懷疑**：frailty 用咗市場資訊、注碼規則同樣本期影響大，唔可以當盈利證據。來源：https://EconPapers.repec.org/RePEc:buc:jpredm:v:7:y:2013:i:1:p:43-52

【應用推論】分層模型係「真正實力」最貼題嘅方法：每匹馬有能力參數、每位騎師／練馬師有參數、場地／距離／場地狀況有調整，全部一齊估，自動處理小樣本。代價係實施同解釋成本高，要先有乾淨歷史數據。

### 2.5 狀態空間／動態模型
【論文直接證據】Duffield 等 (2024) 將 Elo／Glicko／TrueSkill 統一為狀態空間模型（能力隨時間演變、結果係觀測），主張動態能力比靜態更現實。來源：*A State-Space Perspective on Modelling and Inference for Online Skill Rating*, *JRSS-C*, 2024. https://aisberg.unibg.it/bitstream/10446/305495/1/JRSSC_qlae035.pdf

【應用推論】香港馬匹狀態變化快（進步、傷患、轉倉、休賽），動態模型（能力每場後更新、久休不確定性增大）比「近 6 場平均」更 principled；但參數（衰減速度）要用數據估，唔好手設。

### 2.6 新馬、進口馬、休賽、年齡
- 【論文直接證據】年齡：日本大樣本顯示平均速度升至 4 歲上半年、之後大致平穩，表現高峰約 4–5 歲（有倖存者偏差：差馬退役）。來源：https://pmc.ncbi.nlm.nih.gov/articles/PMC4496421/
- 【應用推論】新馬／進口馬：用先驗（prior，即未跑先嘅假設分佈）——官方評分、血統距離傾向、試閘／晨操只作弱先驗，概率大幅收縮；四隻組合若包含新馬，要標「低證據」。
- 休賽復出：不確定性增大 + 練馬師復出模式（見 3.5），唔好用休賽前最佳表現直接推。
- 負磅／距離換算：唔好用民間「1 磅 = X 馬位」固定換算；用數據估負磅係數（Bolton & Chapman 發現控制其他變量後負磅弱；Oki 等日本研究發現負磅對時間顯著 p<0.01，兩者唔矛盾：對時間顯著 ≠ 對勝率增量大）。

---

## 3. 因素重點分析（證據強弱表）

評級：★★★ 強（多論文／大樣本顯著）｜★★ 中（顯著但效果細／條件性）｜★ 弱（民間智慧、證據薄／易過擬合）

| 因素 | 證據 | 效果／香港適用 | 數據需求 | 過擬合風險 |
|---|---|---|---|---|
| 近績速度／時間評分、落敗馬位 | ★★★ Bolton & Chapman；Sung & Johnson 近4場平均加入賠率後仍顯著 | 最大單一因素；香港有分段時間更佳 | 往績時間、標準時間、當日場地校正 | 中（揀窗口易過擬合） |
| 評分相對同場、班次升降 | ★★ 制度＋模型常用；評分含官方判斷 | 香港讓磅制核心；升班／落班要同負磅一齊睇 | 評分歷史 | 中（同負磅共線） |
| 檔位 draw × 馬場×距離×跑道 | ★★★ Sung & Johnson 加入賠率後仍顯著；Bolton & Chapman 非平凡 | 跑馬地短途、沙田1000米直路等方向可能相反，必須分格估，唔好用全港平均 | 檔位、跑道A/B/C、距離 | 高（分格太細） |
| 距離適性／增程縮程 newdis | ★★★ Sung & Johnson 新距離負效應、加入賠率後仍顯著 | 增程尤其要罰；血統只作輔助 | 往績距離、血統 | 中 |
| 騎師能力（控制馬質素） | ★★ Oki等(1995)日本時間效應p<0.01；Nakakita(2023)分層估計；但Bolton&Chapman騎師弱過馬 | 香港騎師池細、頂級騎師揀馬效應強，唔可以用勝率直接當能力 | 騎師×馬匹配對歷史 | 高（揀馬偏差） |
| 步速形勢／跑法位置 | ★★ 分段／位置描述性證據強，預測論文少；澳洲非學術大樣本顯示慢步速利前領 | 跑馬地短直路更重要；要預測全場早段速度，唔係只睇個別馬 | 分段位置、早段速度 | 高（部署可變） |
| 場地狀況 going × 個別馬 | ★★ 場地影響時間顯著（多研究）；個別馬偏好證據較弱、樣本細 | 香港多好地、黏地場次少，偏好估計噪音大；要用收縮 | going紀錄、馬匹不同going往績 | 高 |
| 天氣本身（溫度／濕度／雨） | ★ Benter據報查過香港天氣冇發現效應（二手報導） | 應經going／場地快慢入模型，唔好直接加溫度 | 天氣歷史 | 高 |
| 欄位／跑道 A/B/C、沙田vs跑馬地 | ★★ 幾何差異真實；量化偏差多為非學術統計 | 跑馬地窄彎短直路、沙田長直路；跑道外移改變寬度同彎位 | 跑道紀錄 | 中高 |
| 練馬師／馬房狀態 | ★★ 其他馬種練馬師方差約11–17%（trotter研究，唔可以直接搬香港）；香港模型常用練馬師勝率 | 轉倉、休賽復出模式可能有訊號但樣本細 | 練馬師歷史、轉倉紀錄 | 高 |
| 負磅變化 | ★★ 對時間顯著；對勝率控制後弱 | 香港1分=1磅，負磅同評分一齊睇 | 負磅歷史 | 中 |
| 配備變化（眼罩等） | ★ 非學術聚合：戴眼罩馬勝率較低（選擇偏差：有問題先加配備）；首次眼罩證據互相矛盾 | 只作弱訊號／不確定性標示，唔好加分 | 配備紀錄 | 高 |
| 體重／體重變化 | ★★ 韓國155,656紀錄：變化>±10kg時間變差、>±20kg慢約0.3秒；最佳約±0.5% | 香港有公開體重，值得入模型但要分「絕對體重」同「變化」 | 體重歷史 | 中 |
| 排位間隔 days since last run | ★★ Benter變量之一；獸醫文獻顯示長間隔同傷患風險相關（唔係表現直接證據） | 太密／太疏都可能差，要非線性 | 上仗日期 | 中 |
| 血統（父系距離／場地） | ★★ 遺傳力：評分約0.29（草地）/0.18（泥地）；父系1200 vs1800排名相關僅0.35 | 只適合新馬／未跑過該距離／going時作先驗 | 血統、父系子嗣統計 | 高 |
| 性別／年齡 | ★★ 年齡曲線有大樣本；性別效應條件性 | 4–5歲高峰；雌馬讓磅要計 | 年齡性別 | 低中 |
| 同場對手強弱 class | ★★★ 條件logit本身就係相對同場；評分差係核心 | 唔好用絕對分數跨場比 | 全場名單 | 低 |
| 晨操／試閘 | ★ 公開量化論文少 | 可作新馬弱先驗，唔好主觀加分 | 試閘時間／名次 | 高 |
| 騎練配搭 | ★ 小樣本民間智慧 | 除非大樣本分層收縮，否則唔好入 | 配搭歷史 | 極高 |
| 見習騎師減磅 | ★★ 減磅真實存在，但騎功差異抵銷幾多要估 | 將「減磅磅數」同「騎師能力」分開估 | 減磅紀錄 | 中 |

主要來源（逐項）：
- 檔位／新距離／速度：Sung & Johnson (2007) 全文（上）；Bolton & Chapman (1986)（上）
- 騎師：Oki et al. (1995), *Influence of Jockeys on Racing Time in Thoroughbred Horses*, *J. Animal Breeding & Genetics*. https://onlinelibrary.wiley.com/doi/10.1111/j.1439-0388.1995.tb00555.x ；Nakakita & Nakatsuma (2023)（上）
- 場地／距離／負磅對時間：*Use of Statistical Models to Evaluate Racing Performance in Thoroughbreds* (1996), *JAVMA*. https://pubmed.ncbi.nlm.nih.gov/8944806/ ；紐西蘭200,601匹次分段速度研究（2026，MDPI）：https://www.mdpi.com/2076-2615/16/10/1433
- 年齡：https://pmc.ncbi.nlm.nih.gov/articles/PMC4496421/
- 體重：韓國研究摘要 https://agris.fao.org/search/en/providers/122646/records/64724dd208fd68d54600c58e
- 血統：Moritsu et al. (1998) https://www.jstage.jst.go.jp/article/jes/9/3/9_3_89/_pdf ；父系距離 https://www.jstage.jst.go.jp/article/jes1994/5/2/5_2_53/_article/-char/en
- 練馬師方差（非香港、非純種）：https://pmc.ncbi.nlm.nih.gov/articles/PMC11863800/
- 步速（非學術，僅作形勢參考）：https://www.racing.com/news/2019/10/10/osullivan-the-influence-of-early-pace
- 配備（非學術聚合）：https://www.geegeez.co.uk/tag/do-blinkers-help-horses-win/ ；https://www.drf.com/news/byron-king-blinkers-doesnt-mean-head-windows
- 天氣無效應：Benter軼事二手報導 https://www.straitstimes.com/asia/the-gambler-who-cracked-the-horse-racing-code-in-hong-kong （證據等級低，只作「唔好優先做天氣」參考）

【應用推論】重點分析次序建議：先做速度評分工程 + 檔位分格 + 距離適性 + 騎師分層估計 + 步速形勢；going 用「個別馬偏好收縮估計」而非標籤；天氣、配備、血統、騎練配搭放最後，並要求樣本外增量證明先保留。

---

## 4. 更有力的方法

| 方法 | 論文證據 | 與實力模型關係 | 風險 |
|---|---|---|---|
| 條件logit + explosion至第2/3名 | ★★★ Bolton&Chapman；Sung&Johnson標準誤減28%/19% | 主幹：實力模型本身 | 第3名後誘因扭曲，唔好爆太深 |
| Rank-ordered logit／Plackett-Luce全排名 | ★★ 理論成熟 | 互補：用全名次估能力 | 尾段名次噪音（騎師收韁） |
| 修正Harville折扣（p^λ，λ2約0.8、λ3約0.65） | ★★★ Harville(1973)系統偏差；Lo,Bacon-Shone&Busche(1995)香港／美國改善 | 驗證／轉換工具：勝出概率→連贏／位置Q | λ要香港數據重估 |
| 貝葉斯分層 + 動態能力 | ★★ Silverman香港；Nakakita日本；Duffield綜述 | 升級版實力模型 | 實施成本、解釋 |
| 隨機森林／SVM／LS-SVR第一階段 | ★★ Lessmann等(2010)隨機森林宣稱勝傳統；Edelman(2007)SVM澳洲小樣本 | 挑戰者：捕捉非線性互動 | 過擬合、校準差、黑箱 |
| 梯度提升／神經網絡 | ★ 香港專門同行評審證據薄；多為學生／非學術項目 | 影子挑戰者 | 數據洩漏、過擬合極高 |
| Stacking集成 | ★★ Lessmann香港增量+0.0011 R² | 合併工具，唔係實力本身 | 複雜度換細增量 |
| Monte Carlo步速模擬全場 | ★ 概念合理、直接論文證據少 | 互補：將步速形勢轉概率 | 假設多、難驗證 |
| 賠率走勢／市場微結構 | ★★ 日本臨場路徑有資訊（預印本）；Ottaviani理論 | 對照／校準，唔係實力 | 需要逐分鐘賠率歷史，香港公開程度低 |
| 跨彩池不一致（獨贏vs連贏隱含概率） | ★★ Bacon-Shone等發現連贏市場排序概率更準（綜述） | 驗證工具：檢查實力排序係咪同其他彩池矛盾 | 需要彩池數據 |

來源：
- Harville, D.A. (1973). *Assigning Probabilities to the Outcomes of Multi-Entry Competitions*. *JASA*, 68, 312–316；Lo, Bacon-Shone & Busche (1995). *The Application of Ranking Probability Models to Racetrack Betting*. *Management Science*, 41(6), 1048–1059. https://ideas.repec.org/a/inm/ormnsc/v41y1995i6p1048-1059.html ；Lo & Bacon-Shone approximation: https://hub.hku.hk/bitstream/10722/60982/5/Content_16.pdf
- Lessmann, Sung & Johnson (2010). *Alternative Methods of Predicting Competitive Events*. *International Journal of Forecasting*, 26(3), 518–536. https://ideas.repec.org/a/eee/intfor/v26yi3p518-536.html
- Edelman, D. (2007). *Adapting Support Vector Machine Methods for Horserace Odds Prediction*. *Annals of Operations Research*, 151, 325–336. DOI:10.1007/s10479-006-0131-7（摘要見搜尋結果）
- Lessmann et al. (2012) stacking（上）

**關於 ML 嘅誠實建議**【應用推論】：論文顯示 ML 第一階段可以捕捉條件 logit 漏咗嘅非線性，但香港 stacking 增量只有約 0.001 R²，唔係革命。用戶足球已拒絕 ML，賽馬唔應該假設接受；合理定位係：主模型保持可解釋條件 logit／分層模型，ML 只做影子挑戰者，每季用樣本外 log loss 決生死，贏唔到就刪。咁既保留可能性，又唔綁架方向。

---

## 5. 建議架構：三個選項

### (A) 雙模型並行（推薦主方案）
- **做法**：真正實力模型（不用賠率）做主展示、四隻組合、排除候選；市場概率只作對照欄、差距欄、EV 分母。EV 入帳用「校準概率」（見 B 影子版或簡單校準），並標明邊個概率入帳。
- **準確度預期**：排序準確度接近基本面模型（pseudo-R² 視完整度 0.10–0.125）；概率校準差過合併模型。
- **對四隻／排除／EV**：四隻更反映實力敘事；排除門檻要用實力概率重新校準（唔好沿用合併概率嘅 4%/10%）；EV 若用實力概率會系統性高估，必須熔斷更嚴。
- **數據／難度**：中。需要歷史往績建實力模型；唔需要臨場賠率歷史做訓練。
- **風險**：用戶睇到「實力第一但市場冷門」會誤以為價值，其實多數係模型盲點；要用差距分級提醒。

### (B) 實力為主、賠率小權重校準（封頂）
- **做法**：第二階段合併，但 β 封頂（例如 ≤0.5）或 α:β 比例下限；權重先由數據估，再封頂，並公開封頂成本。
- **準確度預期**：介乎 A 同現行合併之間；封頂越低，log loss 越差，要量度。
- **對四隻／排除／EV**：四隻仍受市場拉動但較少；EV 較 A 誠實。
- **數據／難度**：中高。需要賠率歷史估權重。
- **風險**：封頂係價值取向，唔好包裝成「更準」；若封頂後校準仍差，EV 入帳要再保守。

### (C) 維持合併但公開拆解（最低改動）
- **做法**：保留 α/β 合併做入帳概率，但每匹馬公開實力分、市場分、差距、邊個因素拉動實力分。
- **準確度預期**：最高（合併模型）。
- **對四隻／排除／EV**：四隻仍市場主導，同用戶意願衝突最大；但透明度改善。
- **數據／難度**：低中。
- **風險**：用戶感覺問題未解決；實力分若只係展示、唔影響決策，會變裝飾。

**推薦**【應用推論】：**A 做主展示 + C 嘅拆解 + B 做影子校準入帳**。即三個概率並列：實力概率（排序／四隻）、市場概率（對照）、校準概率（EV／排除／紙上帳）。邊個概率做邊個決定，寫死規則，唔好逐場揀。

### 驗證設計（通用）
- 樣本：至少 500–1,000 場先有初步結論，2,000+ 場先分場地／班次；論文一段常用 555–1,110 場訓練、565 場測試，香港 stacking 用 4,276 場。
- 切分：按時間 walk-forward，禁止隨機打亂（會洩漏未來馬匹狀態）。
- 指標：log loss（主）、Brier、校準圖（預測組 vs 實際勝率）、pseudo-R²、四隻命中（勝出／入位喺四隻內）、排除誤殺率、EV 入帳回報（只作參考，唔作主指標）。
- 對照：市場單獨、現行 α=0.15/β=0.90、純實力、封頂版、數據估權重版，五者同場比較。
- 停止規則：若純實力 log loss 比市場差超過預設門檻且校準差，唔好用佢做 EV 入帳，只做排序展示。

---

## 6. 數據可行性（香港）

【論文直接證據】研究者取得香港數據嘅例子：Benter 用 1986–1993 全部香港賽事；Lessmann 用 4,276 場香港賽事；Silverman 用香港賽事速度／3,681 場；Lo 等用香港連贏數據。證明數據存在，但多數論文冇公開原始數據下載。

【應用推論／公開情況，需自行核實條款】HKJC 官方網站有賽果、往績、分段時間頁面（例如分段時間存檔頁），但批量歷史下載、賠率走勢、going 歷史、晨操／試閘結構化數據嘅公開程度有限；坊間有商業數據商宣稱提供 1979 年起賽果、2008 年起逐匹分段時間等（供應商宣稱，未獨立核實，唔好當事實引用）。來源示例：HKJC 分段時間頁 https://racing.hkjc.com/en-us/local/information/archive/displaysectionaltime?racedate=23/03/2019&All=True ；商業宣稱（僅作可行性線索）：https://horseracedatabase.com/hong-kong-horse-racing-datasets/

**降級設計原則**：冇分段時間 → 用完成時間＋落敗馬位做速度評分；冇 going 歷史 → 只用當日 going 標籤＋收縮偏好，唔好估個別馬軟地專長；冇賠率歷史 → 唔好估合併權重，改用前瞻影子記錄逐場儲賠率；冇晨操結構化 → 唔入模型，只作人工備註。**唔好虛構數據填空。**

---

## 7. 結論、第一步、需拍板清單

**推薦方向**：轉向「真正實力做主敘事、市場做校準同對照」嘅雙概率架構（A+C+B影子），唔係完全丟棄賠率，亦唔係維持市場主導排序。理由：論文一致顯示基本面有獨立資訊但校準弱、市場資訊量大但未食晒檔位／距離／平均速度等訊號；用戶意願同證據嘅交集就係分開兩個概率嘅職責。

**第一步（兩星期內可做）**：
1. 定義實力模型 v0 變量清單（速度評分、評分差、檔位分格、距離適性、騎師收縮估計、負磅、排位間隔、年齡），凍結，唔好逐場加因素。
2. 儲起每場三個概率（實力／市場／合併）同結果，開始影子記錄；同時搵歷史數據做回測。
3. 用 log loss／校準／四隻命中／排除誤殺做第一份比較報告，再決定封頂與否。

**需要用戶拍板**：
1. 四隻組合用純實力排序，定實力為主但市場差距過大時降級？
2. EV 入帳用校準概率（較準但市場權重大）定封頂概率（較符合意願但較唔準）？接受幾多 log loss 代價？
3. 排除門檻用邊個概率？誤殺容忍度幾多？
4. ML 只做影子挑戰者，接受與否？
5. 歷史數據取得方式：官方逐頁整理、商業數據、定只做前瞻影子？預算／時間？
6. 新馬／低證據馬喺四隻組合點標示／限制？

## 未能核實／限制
- Benter (1994) 原書全文未能公開取得，數字靠兩個二手來源轉引表格 + Sung & Johnson 全文交叉核實；Chapman (1994)、Gu et al. (2003) 全文未取得，細節從略。
- 香港檔位／跑道／going 分格效果未有高質素同行評審論文直接量化，多靠一般賽馬文獻 + 非學術統計推論，必須用香港歷史數據自行估計。
- 商業數據商嘅覆蓋宣稱未獨立核實；HKJC 數據使用條款未查。
- 所有回報數字均為論文模擬，唔構成盈利證明。

## 來源（主要）
- Bolton & Chapman (1986), *Management Science* — https://www.researchgate.net/publication/292145708_Searching_for_Positive_Returns_at_the_Track
- Benter (1994), in *Efficiency of Racetrack Betting Markets* — 二手表格 https://www.boltsupdaily.com/ai-horse-racing-predictions/
- Sung & Johnson (2007), *J. Prediction Markets* — https://www.ubplj.org/index.php/jpm/article/download/419/450/1317
- Lessmann, Sung & Johnson (2007), *J. Prediction Markets* — https://www.ubplj.org/index.php/jpm/article/download/427/459
- Lessmann, Sung & Johnson (2010), *Int. J. Forecasting* — https://ideas.repec.org/a/eee/intfor/v26yi3p518-536.html
- Lessmann et al. (2012), *EJOR* — https://eprints.soton.ac.uk/201409/
- Silverman (2012), *J. Prediction Markets* — https://econpapers.repec.org/article/bucjpredm/v_3a6_3ay_3a2012_3ai_3a3_3ap_3a1-13.htm
- Silverman & Suchard (2013), *J. Prediction Markets* — https://EconPapers.repec.org/RePEc:buc:jpredm:v:7:y:2013:i:1:p:43-52
- Lo, Bacon-Shone & Busche (1995), *Management Science* — https://ideas.repec.org/a/inm/ormnsc/v41y1995i6p1048-1059.html
- Nakakita & Nakatsuma (2023), *Int. J. Computer Science in Sport* — https://www.researchgate.net/publication/373249705_Hierarchical_Bayesian_analysis_of_racehorse_running_ability_and_jockey_skills
- Oki et al. (1995), *J. Animal Breeding & Genetics* — https://onlinelibrary.wiley.com/doi/10.1111/j.1439-0388.1995.tb00555.x
- Weng & Lin (2011), *JMLR* — http://jmlr.org/papers/volume12/weng11a/weng11a.pdf
- Duffield et al. (2024), *JRSS-C* — https://aisberg.unibg.it/bitstream/10446/305495/1/JRSSC_qlae035.pdf
