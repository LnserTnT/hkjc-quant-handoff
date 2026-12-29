# 香港賽馬量化分析空間重整：賽馬統計學／計量經濟學文獻研究報告

> 撰寫日期：2026-12-19（香港時間）。適用範圍：香港賽馬會（HKJC）彩池制、沙田／跑馬地。
> 證據原則：優先同行評審論文、學術會議論文、大学／研究機構工作論文；投注貼士網站、博客、商業推銷不作主要證據。HKJC 官方彩池規則只用於核實抽水率與派彩資格，屬制度事實、非學術證據。
> 標記：**【論文直接證據】**＝論文原文／摘要直接支持；**【應用推論】**＝把論文方法套用到本空間的設計建議，未經香港現時數據驗證。所有連結於 2026-12-19 以 web index 讀取（`index`，非即時瀏覽器 live 驗證賠率）。

---

## 結論先行

**最值得採納的 5 個方向（優先次序）：**

1. **先建「市場基準 + 校準」頁，不要先建「揀贏馬」頁。** 市場賠率／彩池份額本身已是最強單一預測器；任何基本面模型必須證明能在市場之上再加資訊。Benter 在香港 3,198 場的 pseudo-R²（擬合優度，一句解釋：模型解釋結果的能力，愈高愈好）：公眾賠率 0.1218、基本面模型 0.1245、兩者合併 0.1396【論文直接證據】。空間的第一個問題應是「模型有無跑贏市場」，不是「模型揀中幾多隻」。
2. **採用 Benter 兩階段合併架構做主模型**：第一階段只用基本面（往績、評分、負磅、檔位等）估計勝率；第二階段用 logit（邏輯模型，把分數轉成加總為 100% 的機會率）合併基本面機會率與市場隱含機會率。Sung & Johnson (2007) 在英國賽場直接比較，兩階段明顯優於一步把賠率與基本面塞進同一模型【論文直接證據】。
3. **把「排除」做成正式、可量度的研究線，但定位為「縮減組合 + 找價值的過濾器」，不是獨立盈利策略。** 文獻中最接近的直接證據是 Bolton & Chapman (1986) 與 Chapman (1994) 都發現：剔除模型機會率極低的冷門馬後，投注回報大幅改善（Chapman：剔除 p<0.04 後期望回報逾 20%，屬 1985–91 香港樣本外結果，條件見 §4、§5）【論文直接證據】。但香港無 lay betting（沽空式投注，即賭一匹馬輸），排除本身不能直接落注賺錢【應用推論，制度事實】。
4. **入位／連贏／三重彩等組合機會率必須用修正版 Harville，不可用原版。** 原版 Harville 系統性高估熱門入二、三名、低估冷門入二、三名；Benter 用香港數據估計修正參數 γ=0.81（第二名）、δ=0.65（第三名）【論文直接證據】。這一點對「排除不會入位」尤其關鍵：用原版 Harville 會過度排除冷門入位機會。
5. **在未取得足夠歷史數據（至少數百至一千場完整往績 + 最終賠率，Benter 指 500–1,000 場為最低）之前，所有「價值／期望值／Kelly 注碼」顯示一律標示「實驗／未驗證」，只做紙上記錄。** 即時排位與即時賠率只能做市場基準與記錄，不能訓練基本面模型，也不能回測【論文直接證據：Benter 數據要求；應用推論：標示規則】。

**一句總括：** 文獻支持「有紀律地量度機會率、與市場比較、只在期望值為正時紙上入帳」；文獻**不支持**任何現成策略在今日香港必然盈利。歷史上在香港錄得樣本外正回報的研究（Chapman 1994、Benter 1994）用的是 1980 年代末至 1990 年代初數據、專業團隊與大量人手年；市場其後有更多電腦團隊參與，邊際優勢會被侵蝕——這正是 Benter 本人在結論中的警告【論文直接證據】。

---

## 1. 經典及現代賽馬勝率模型

### 1.1 共同骨架：每場一組機會率，加總為 100%

賽馬的統計核心是「一場比賽只有一匹贏家」。Conditional logit／multinomial logit（條件邏輯模型，一句解釋：給每匹馬一個實力分數，機會率等於其分數的指數佔全場總和的比例）天然滿足這一點：

`p_i = exp(s_i) / Σ_j exp(s_j)`，其中 `s_i = β·x_i`（x 為馬匹特徵，β 為由歷史數據估計的權重）。

這與 McFadden (1974) 的離散選擇模型同源，Bolton & Chapman 將之引入賽馬，Benter 沿用，Lessmann 等的現代工作亦以它為基準【論文直接證據】。

### 1.2 模型比較表

| 模型 | 作者／年份／出處 | 如何估計勝率 | 入位（place/show）機會率 | 如何結合市場賠率 | 驗證方式 | 已知限制 |
|---|---|---|---|---|---|---|
| Multinomial logit + rank-ordered explosion | Bolton & Chapman (1986), *Management Science* 32:1040–1060 | 基本面變量（馬匹、騎師、賽事特徵）入 logit；200 場估計 | 用名次排序資訊估計參數（explosion），非直接輸出入位率 | 原文以基本面為主，與公眾賠率比較找正期望投注 | Hold-out（留出樣本，一句解釋：用未參與訓練的比賽測試）50 場；剔除冷門的約束策略 | 樣本小（200 場）；冷門機會率估計不可靠，作者自己要加「不買冷門」約束 |
| Rank-ordered / exploded logit | Chapman & Staelin (1982), *J. Marketing Research* 19:288–301 | 把一場名次拆成一連串「在剩餘馬中誰最先」的選擇，似然函數連乘 | 同上，名次愈深資訊愈嘈吵，Bolton & Chapman 只 explode 到第 3 名，標準誤平均降約 28%（1→2）再降約 17%（2→3） | —（估計技術） | Monte Carlo 模擬 + 實證 | 假設各階段同一組參數；深名次（被收韁、無心戀戰）噪音大；Lessmann et al. (2009) 質疑依賴完整名次 |
| 香港 20 變量基本面 logit | Chapman (1994), 載 Hausch, Lo & Ziemba (eds), *Efficiency of Racetrack Betting Markets*, pp.173–181（2008 重印版同頁碼區間） | 20 個變量純基本面 logit，2,000 場香港賽事（1985–91） | 未以入位為主 | 純基本面 vs 公眾賠率找價值 | 5 組 hold-out、每組 400 場；單位注策略樣本外正回報；剔除 p<0.04 後期望回報 >20% | 年代久遠；變量定義未完全公開；回報對剔除門檻敏感，有事後挑門檻之嫌（見 §4.5） |
| 兩階段合併 logit（Benter 模型） | Benter (1994), 同上書 pp.183–198；1993 ORSA/TIMS 會議先發表 | 第一階段基本面 multinomial logit；第二階段 `c_i ∝ exp(α·log f_i + β·log π_i)`，f=基本面機會率（必須用樣本外估計）、π=公眾隱含機會率 | 用修正 Harville（γ=0.81, δ=0.65）由勝率推連贏／三重彩等 | **核心貢獻**：α、β 由歷史數據以最大似然估計，反映兩位「專家」相對可信度；合併後校準偏差消失 | 3,198 場、32,877 匹（1986-09 至 1993-06 皇家香港賽馬會全部賽事）；校準表（預測 vs 實際頻率）；pseudo-R² 增量 Δ=0.0178；五年真實運作、四季盈利、一季虧約起始資本 20% | 作者自報、無獨立審計；需大量數據與人手（約十人年）；優勢隨競爭者增加而消失；最終賠率與落注時賠率差異會侵蝕優勢 |
| 市場基準／技術模型（place/show 錯價） | Hausch, Ziemba & Rubinstein (1981), *Management Science* 27:1435–1452；Hausch & Ziemba (1985) | 不估計基本面；以獨贏彩池份額作勝率 | Harville 公式由勝率推入位率，與位置彩池實際投注額比較找錯價（Dr Z 系統） | 純市場：比較兩個彩池之間的價格不一致 | Santa Anita、Exhibition Park 數據，正利潤；對數效用（Kelly）非線性優化注碼 | 機會稀少、金額受彩池大小限制；今日市場更有效、資訊傳播更快，錯價未必重現；香港位置彩池結構與北美 place/show 不同 |
| 排序機會率模型：Harville / Henery / Stern / Lo–Bacon-Shone | Harville (1973), *JASA* 68:312–316；Henery (1981), *JRSS-B* 43:86–91；Stern (1990), *JASA* 85:558–564；Lo & Bacon-Shone (1994, 2008)；Lo, Bacon-Shone & Busche (1995), *Management Science* 41:1048–1059 | 由勝率（多取自彩池份額）推完整名次分佈 | Harville：`P(i第一,j第二)=p_i·p_j/(1-p_i)`，逐名次遞推；Henery 假設完成時間常態分佈（probit 式，一句解釋：用常態曲線而非邏輯曲線把實力差轉機會率）；Stern 用 gamma 分佈；Lo–Bacon-Shone 用冪次折扣近似 | 輸入勝率可來自市場或模型；Lo et al. (1995) 結合 HZR 系統，美國與香港數據改善利潤、降低風險，日本則差異小 | 香港數據：Harville 有系統偏差，Henery 擬合明顯較佳（Lo & Bacon-Shone 1994）；日本 Stern（形狀參數=4）較佳 | Harville 偏差方向固定（高估熱門二、三名）；Henery/Stern 計算複雜需數值積分；折扣參數因賽場而異，不可照搬 |
| Probit／潛在完成時間模型 | Henery (1981)；Stern (1990)；Lo & Bacon-Shone (2008), *J. Quantitative Analysis in Sports* 4(2) | 每匹馬有潛在完成時間分佈，名次＝時間排序；由勝率反推平均時間再算排序機會率 | 自然產生入位與完整排序機會率，尾部較 Harville 合理 | 同上 | 擬合比較（見上） | 獨立性假設（各馬時間互不影響）不符步速互動現實；Lo & Bacon-Shone (2008) 擴展相關結構仍屬近似 |
| SVM（支援向量機） | Edelman (2007), *Annals of Operations Research* 151:325–336；Lessmann, Sung & Johnson (2007, 2009), *EJOR* 196:569–577 | 第一階段以 SVM 分類／迴歸代替 logit 捕捉非線性；Lessmann (2009) 只用「贏／輸」二分，避免依賴不可靠的次名次 | 需再接排序模型或二分入位分類器 | 兩階段：SVM 基本面分數再與市場賠率合併（Edelman 擴展 Benter 兩階段） | Edelman：澳洲 200 場訓練、100 場樣本外；Lessmann：英國賽場，與 state-of-the-art 比較佔優 | 黑盒、變量貢獻難解釋；樣本小；機會率需額外校準（Platt scaling 等） |
| Random forest（隨機森林） | Lessmann, Sung & Johnson (2010), *Int. J. Forecasting* 26:518–536 | 改編 Breiman 隨機森林至競爭事件，輸出經場內正規化 | 同上需後處理 | 同上兩階段／合併 | 英國賽場實證，確認有效 | 同黑盒與校準問題；場內競爭結構需特別改編，照搬二分分類器會失真 |
| 模型合併／stacking（堆疊） | Lessmann, Sung, Johnson & Ma (2012), *EJOR* 218:163–174 | 571 個基礎模型庫（不同目標變量、方法、參數），以 conditional logit stacking 合併 | 視基礎模型而定 | 市場賠率可作其中一個基礎預測／合併輸入 | **香港 4,276 場、55,690 匹**（1998–2008，相關工作交代期間），65/35 分割；平均合併在競爭事件中表現差，stacking 達統計與經濟準確 | 複雜度高、過擬合風險隨模型庫擴大；變量由專業投注團隊提供，難以複製 |
| 兩階段 vs 一步 | Sung & Johnson (2007), *J. Prediction Markets* 1:43–59 | 一步：基本面+賠率同一 logit；兩步：先基本面、後合併 | — | 直接比較結合方式 | 英國賽場；兩者皆可正回報，兩步利潤「substantially higher」 | 單一英國賽場、賠率為莊家賠率非彩池，遷移香港需重驗 |
| 神經網絡 ANN | Davoodi & Khanteymoori (2010), 會議論文集 pp.155–160 | 每匹馬一個網絡預測完成時間，8 輸入 | 由預測時間排序 | 未結合市場 | Aqueduct 100 場（2010 年 1 月），比較五種訓練算法 | 樣本極小、無嚴謹樣本外經濟驗證；屬探索性，證據等級低於上述期刊論文 |
| 梯度提升（gradient boosting） | 賽馬專門同行評審證據較薄；Frontiers in Artificial Intelligence (2026) 日本 JRA 數據以 HistGradientBoosting 做洩漏意識的時間分割驗證（訓練 2015–22、驗證 2023–24、測試 2025–26，4,556 場測試） | 二分贏／入位分類為主，報告 ROC AUC、Brier、log loss | 有入位（place）二分模型，AUC 約 0.75（測試集） | 未以彩池合併為主 | 時間分割 + 以場為單位 bootstrap 信賴區間，方法學值得借鏡 | 日本賽制、非香港；AUC 高不代表校準好或有盈利價值；二分模型機會率場內加總未必為 1 |
| 層級貝葉斯速度模型 | Silverman (2012), *J. Prediction Markets* 6(3):1–13 | 以 MCMC 估計完成速度，賽事 profile 分層共享資訊；香港 2,973 場、36,006 匹（2005–09，訓練至 2008、測試 2009） | 速度排序推名次；再以 conditional logit 合併公眾賠率 | 合併係數：公眾賠率權重高於模型速度 | 時間分割測試 | 速度模型本身預測贏家能力有限；作者亦指出單揀最高預測速度不足 |

主要連結：Bolton & Chapman https://dl.acm.org/doi/10.5555/2772602.2772613 ；Chapman https://www.worldscientific.com/doi/abs/10.1142/9789812819192_0018 ；Benter 全文 https://gwern.net/doc/statistics/decision/1994-benter.pdf ；Lo et al. (1995) https://ideas.repec.org/a/inm/ormnsc/v41y1995i6p1048-1059.html ；Hausch et al. (1981) https://EconPapers.repec.org/article/inmormnsc/v_3a27_3ay_3a1981_3ai_3a12_3ap_3a1435-1452.htm ；Sung & Johnson (2007) https://ideas.repec.org/a/buc/jpredm/v1y2007i1p43-59.html ；Lessmann et al. (2009) https://ideas.repec.org/a/eee/ejores/v196y2009i2p569-577.html ；Lessmann et al. (2012) https://eprints.soton.ac.uk/201409/ ；Edelman (2007) https://dl.acm.org/doi/10.5555/963600.963614 ；Silverman (2012) https://econpapers.repec.org/article/bucjpredm/v_3a6_3ay_3a2012_3ai_3a3_3ap_3a1-13.htm ；Chapman & Staelin (1982) https://psycnet.apa.org/record/1983-00208-001 ；Lo & Bacon-Shone (2008) https://hub.hku.hk/bitstream/10722/53182/3/content.pdf ；Frontiers (2026) https://www.frontiersin.org/journals/artificial-intelligence/articles/10.3389/frai.2026.1896192/full

### 1.3 樣本外驗證：文獻共識與本空間應採指標【論文直接證據 + 應用推論】

- **Log loss（對數損失，一句解釋：給贏家機會率愈低、罰分愈重，-log p_winnner）**：與 logit 最大似然直接對應，Benter 的 pseudo-R² 本質上就是 log-likelihood 相對隨機猜測的改善。應作主指標，並與「市場基準 log loss」比較差值及信賴區間（以「場」或「賽日」為單位 bootstrap，避免同場馬匹相關令區間過窄）。
- **Brier score（布賴爾分數，一句解釋：預測機會率與實際 0/1 結果的均方誤差，愈低愈好）**：適合入位二分模型；與 log loss 同屬 strictly proper scoring rule（嚴格適當評分規則：一句解釋：只有報出真心相信的機會率，期望分數才最優），Gneiting & Raftery (2007) 為理論依據（經二手引述核實，未直接讀原文，標示為背景）。
- **校準（calibration，一句解釋：預測 10% 的馬，長期是否約 10% 勝出）**：Benter 的校準表（分機會率區間比較預測 vs 實際，附 Z 統計量）是範本；尤其要分「模型高於市場」與「模型低於市場」兩組——基本面模型在前者系統性高估，正是合併的理由。
- **ROI／回報**：只能作次要指標。回報方差極大（冷門一注可扭曲整季），且受注碼策略、最終賠率、彩池衝擊影響。文獻中 Chapman 用單位注、Sung & Johnson 與 Benter 用 Kelly／分數 Kelly；比較模型時應固定注碼規則，否則分不清是模型好還是注碼好。
- **時間分割（walk-forward）優於隨機分割**：隨機分割會讓同一匹馬、同一賽日的資訊同時出現在訓練與測試，洩漏未來。Frontiers (2026) 與 Benter 的 hold-out 做法都強調未見過的比賽；本空間應按日期切分、滾動重訓。

### 1.4 已知限制（跨模型）

1. **IIA 假設**（independence of irrelevant alternatives，一句解釋：兩匹馬相對勝率不受第三匹馬加入影響）：logit／Plackett-Luce 的核心假設，忽略步速互動（多匹放頭馬互相消耗）與跑法相剋。
2. **冷門尾部最不可靠**：Bolton & Chapman 與 Chapman 都要剔除低機會率馬才有好回報；低 p 區間樣本雖多、勝出事件少，相對誤差大。
3. **市場已包含大量資訊**：Figlewski (1979) 發現專業評馬人預測的資訊大部分已被賠率吸收；Benter 的 tipster 對照組 pseudo-R² 與基本面相若，但合併後對市場幾乎無增量（0.1239 vs 市場 0.1237），基本面則有（0.1327）——「單獨準」不等於「有增量價值」。
4. **非平穩性**：馬匹 population、練馬師、規則、彩池結構、競爭者都會變；舊參數（如 Harville 折扣、FLB 強度）不可假設不變。

---

## 2. 哪些變量有證據？香港特別之處

### 2.1 證據分級表

| 變量 | 文獻證據 | 說明 |
|---|---|---|
| 往績：最近名次、落敗距離、標準化時間／速度 | **強**。Benter 因子分類核心；Chapman 20 變量中 13 個屬馬匹往績（歷史+近期）、3 個屬相對今場條件的往績；Bolton & Chapman 平均速度評分（AVESPRAT）解釋最多變異 | 必須按距離、場地、班次、負磅、對手強度調整，原始名次不可直接比較 |
| 評分／班次、負磅 | **強（但方向需小心）**。Chapman 有 2 個負磅變量顯著；獸醫／運動科學大樣本研究顯示評分愈高速度愈快、負磅愈重速度愈慢（控制評分後） | 香港評分制下負磅與評分高度相關：重磅馬往往是高評分馬，原始相關可呈「重磅勝率更高」，必須在模型內同時控制，否則符號會反轉 |
| 檔位（draw） | **中強，情境依賴**。Benter 列「今場檔位利弊」及「往績檔位補償」；*Efficiency* 文集有 post-position bias 專章（Betton, Exhibition Park） | 香港沙田／跑馬地彎道、直路、欄位（A/B/C/C+3）令檔位效應隨場地×距離×欄位×出賽匹數改變；本次未找到香港檔位效應的同行評審量化論文（見「未能核實」），空間內檔位統計只能標實驗，須以自有歷史數據估計、不可引用商業網站數字作證據 |
| 距離適性、場地／跑道適性、場地狀況（going）偏好 | **中強**。Benter 以「距離偏好」為例展示精細因子工程（殘差回歸 + 以標準誤標準化）；因子分類含距離、草地／泥地、濕／乾地、個別賽場偏好 | 香港只有沙田（草地+全天候）與跑馬地（草地），「賽場偏好」與場地、距離高度重疊；going 變化相對少，濕地樣本小、估計不穩 |
| 騎師 | **中**。Bolton & Chapman 騎師變量重要性低於馬匹屬性（可能因共線性）；Chapman 2 個騎師往績變量；Benter 含「今場騎師能力」與「往績中騎師貢獻調整」 | 香港騎師群小、頂級騎師多騎熱門，原始勝率受坐騎質素污染；須用「相對市場預期」的騎師效應（如騎師出賽馬的實際 vs 市場隱含勝率），並做收縮（shrinkage，一句解釋：樣本少時把估計拉向平均，避免誇大） |
| 練馬師 | **中**（文獻較少單獨量化，多與馬房狀態、部署意圖一併討論）；Benter 指練馬師／騎師意圖屬「內幕資訊」，會反映在賠率而非公開數據 | 香港練馬師出賽頻密、馬房規模差異大；同騎師，需相對市場的收縮估計；「部署」屬不可直接觀測，不可事後用結果標籤訓練（洩漏） |
| 年齡、性別 | **弱至中**。Benter 因子含年齡；Silverman 變量集含基本屬性 | 香港馬匹年齡結構、閹馬比例與海外不同；效應多與評分／班次／出賽次數混雜，宜作控制變量而非主訊號 |
| 休賽日數／距上仗日數、距上次勝出日數 | **中**。Benter「距上仗時間」；Sung、Johnson 等（2016, *EJOR*）以生存分析+conditional logit 發現市場未完全反映「距上次勝出時間」資訊（4,736 場） | 香港賽期密、休賽後復出與季初／季尾效應需分開；長休後試閘表現是重要補充（見晨操） |
| 最近速度／段速（sectional times） | **中強（原理）**。速度評分在 Bolton & Chapman 最重要；Silverman 以速度為被預測量 | 香港段速數據公開程度與歷史完整性是瓶頸；段速受步速、檔位、走位影響，未調整的末段時間會誤導；數據難取得程度：高 |
| 配備（gear）變更 | **弱（學術）**。主要出現於數據集欄位（如香港 Kaggle 數據含 gear 字串），未見同行評審論文證明獨立增量 | 香港配備申報規範、變更頻繁；可記錄作探索變量，但在自有樣本外驗證前標實驗；切忌用「除去眼罩即勝」式事後故事 |
| 晨操／試閘（workouts / barrier trials） | **弱至中**。Benter 列「近期操練數據」為當前狀態因子，但亦指秘密操練屬內幕資訊 | 香港晨操／試閘資訊公開但非結構化、質素參差；人工編碼成本高、主觀性大；初出馬／長休馬尤其依賴此類資訊，模型對這類馬應降低信心或標「不可評級」（Benter 對 unratable 馬直接採用市場機會率） |
| 市場賠率／彩池份額 | **最強單一預測器**。Benter 公眾 pseudo-R² 0.1218；校準表顯示香港公眾估計與實際頻率接近 | 必須用「落注時點可得」的賠率訓練合併模型；用最終賠率回測、卻假設可按最終賠率落注，會高估可實現回報 |
| 賠率變動／臨場資金 | **中（資訊存在、難以盈利利用）**。Asch, Malkiel & Quandt (1982, 1984, 1986) 與 Asch & Quandt (1986)：臨場跌賠的馬勝出較多，反映知情資金；但以此構建策略在獨贏池找不到顯著盈利，位置／show 僅小利 | 香港彩池大、臨場變動含專業團隊資金；記錄賠率時間序列有研究價值，但「跟跌賠」不可預設盈利；需區分開盤、正式記錄時點、封盤三個時點 |
| 出賽次數（生涯／近期） | **中（出乎意料地重要）**。Benter 指「往績場數」是其模型最重要因子之一，無常識解釋、靠大樣本確立 | 提醒：因子重要性須由數據說話；同時警告數據挖掘——無理論支持的因子更需嚴格樣本外驗證 |
| 體重（馬匹體重變化） | **弱至中**。負磅／體重比研究（韓國大樣本）顯示比例過高影響時間 | 香港公布馬匹體重；變化量可能反映狀態，但學術增量證據薄，標探索 |

### 2.2 香港特別重要／數據較難取得【應用推論，基於上表】

- **特別重要**：評分與班次升降（香港分班制令「評分相對同場對手」與「負磅差」是核心）、檔位×場地×距離×欄位交互、沙田全天候 vs 草地適性、騎師相對市場效應（騎師群小）、休賽／試閘（初出及長休馬比例）、臨場賠率（彩池大、專業資金占比高）。
- **較難取得／難結構化**：完整歷史段速與走位、晨操質素編碼、配備變更的因果效應、練馬師部署意圖、歷史賠率時間序列（而非只有最終賠率）、歷史彩池份額（連贏／位置等各池的投注分佈，用於錯價研究）。
- **封閉 population 的優勢**：Benter 指香港屬「封閉馬匹群體」——同一批馬在少數賽場互相競賽，收集全部賽果即自動累積每匹馬完整往績，是最易建模的賽制【論文直接證據】。這是香港做量化研究的結構性優勢，但也意味競爭者同樣容易建模。

---

## 3. 「高勝率」與「盈利」必須分開

### 3.1 彩池抽水：先輸一截【制度事實 + 論文直接證據】

HKJC 官方公布派彩佔彩池比例：獨贏／位置／連贏／位置Q／孖寶 82.5%（即抽水 17.5%）；二重彩（Forecast）80.5%（抽 19.5%）；單T（Trio）77%（抽 23%）；三重彩／四連環／四重彩／三寶 75%（抽 25%）。來源：https://is.hkjc.com/AOSBS/help/en/HR_Guide.html （2026-12-19 index 讀取）。

含義：若模型機會率與市場完全一致，期望回報 = -抽水率。獨贏要盈利，模型估計的真實機會率平均須比市場隱含機會率高出約 1/0.825 ≈ 1.212 倍（即相對高估市場約 21%）才打和；三重彩則需約 1.333 倍。組合彩池抽水更高，但 Benter 指出組合可放大相對優勢（兩匹各有小優勢的馬，連贏優勢約為乘積效應），兩者需一併計算，不可只看抽水或只看命中率【論文直接證據】。

### 3.2 Favorite-longshot bias（熱門—冷門偏差）

一句解釋：市場系統性高估冷門勝率、低估熱門勝率，令買冷門的期望回報比買熱門更差。

- 【論文直接證據】Thaler & Ziemba (1988), *J. Economic Perspectives* 2:161–174 總結：每元期望回報隨勝率上升而單調增加；熱門勝出多於賠率隱含、冷門少於隱含。https://www.aeaweb.org/articles?id=10.1257/jep.2.2.161
- 【論文直接證據】Snowberg & Wolfers (2010), *J. Political Economy* 118:723–746，以北美大規模數據（1992–2001）及連贏／三重彩等複合投注區分理論，證據支持「機會率誤判」（前景理論式）多於「喜好風險」；並指出偏差雖存在，卻**不足以大到可直接盈利利用**（推翻「買熱門穩賺」的通俗說法）。https://ideas.repec.org/a/ucp/jpolec/v118y2010i4p723-746.html
- 【論文直接證據】O'Connor (2007, SSRN 工作論文) 以投注額加權後，冷門組合回報由約 -60% 升至約 -13%，即偏差的經濟規模被等權計算誇大；彩池愈大，偏差愈弱。https://papers.ssrn.com/sol3/papers.cfm?abstract_id=997789
- 【論文直接證據，香港例外】Busche & Hall (1988), *J. Business* 61:337–346 發現香港（及 Busche 1994 的日本）是例外：各熱門位置回報大致拉平、無典型 FLB，甚至呈反向；Bacon-Shone, Lo & Busche (1992, HKU 研究報告) 以 logit 模型重檢美國、香港、日本、中國數據，認為以往方法忽略同場投注份額加總為 1 的相關性，「風險喜好」結論不能強力維持；Schnytzer & Westreich (2013) 引 Luppi & Schnytzer 對 2000–06 年 4,258 場香港賽事的回歸，指香港開盤與封盤皆無統計顯著偏差。https://hub.hku.hk/handle/10722/60988 ；https://ideas.repec.org/a/buc/jgbeco/v7y2013i2p1-18.html
- 【應用推論】因此在香港**不可預設**「買熱門少輸、買冷門必輸」的海外幅度；必須用自有歷史數據按機會率區間做校準表，量度今日香港的偏差形狀。Benter 的香港校準表（1986–93）顯示公眾估計與實際頻率接近，與「香港偏差小」一致。

### 3.3 為何命中率高仍可長期虧損【應用推論，算術】

期望值（expected value, EV，一句解釋：長期平均每注賺蝕）= `p × 派彩 - 1`（每 $1）。命中率只看 p，不看派彩。

例：某策略專買大熱門，命中率 50%，平均派彩 $1.80（每 $10 派 $18）。EV = 0.5×1.8 - 1 = **-10%**。命中一半、長期輸一成。反之命中率 10%、平均派彩 $12，EV = +20%（若機會率估計準確）。所以空間的任何「命中率」顯示旁邊必須同時顯示：平均派彩、EV、樣本數、校準、與市場基準比較。只顯示命中率會系統性誤導使用者追逐熱門。

同理「排除準確率 95%」可以毫無價值：隨機排除一匹馬，它本來就有約 1-1/場均匹數 ≈ 92% 機會不勝出（14 匹場）。排除法必須與這個基率（base rate，一句解釋：不做任何分析時的自然比率）比較，見 §4。

### 3.4 獨贏 vs 位置、熱門 vs 冷門

- 【論文直接證據】Hausch, Ziemba & Rubinstein (1981) 的位置／show 錯價源於「獨贏池隱含的入位率」與「位置池投注分佈」不一致，而非位置本身較易贏。Benter 註腳指出：若公眾在各池投注一致，一匹獨贏正期望的馬，作位置投注期望反而較低（優勢被「稀釋」）；他本人不買 place/show（香港當時無北美式 place，且無即時 show 池資訊）。
- 【應用推論】香港位置池抽水與獨贏同為 17.5%，但派彩結構（前三名分池）令熱門位置派彩極低、冷門位置機會率又最受 Harville 偏差影響。位置策略的驗證必須用修正排序模型 + 實際位置派彩回測，不可用「入位率高」代替 EV。
- 【論文直接證據】市場效率分層：弱式（只用價格／賠率資訊能否盈利）、半強式（公開基本面資訊是否已反映在賠率）。Sung & Johnson 的兩階段結果被解讀為英國市場半強式無效率的證據；但 Busche & Walls (2000) 以逾 10,000 場證明非優化行為隨彩池規模增大而減少——香港大彩池意味偏差更小、優勢更難。https://ideas.repec.org/a/sae/ratsoc/v12y2000i4p477-492.html

### 3.5 判斷工具【應用推論，方法源自文獻】

1. **校準曲線**：分機會率區間（0–1%、1–2.5%、2.5–5%、5–10%、10–15%、15–20%、20–30%、30%+，仿 Benter 分箱）畫預測 vs 實際，附每箱 n 與信賴區間；模型、市場、合併三條線並列。
2. **EV 分箱回測**：按預測 EV 分組，看實際回報是否隨 EV 上升；若高 EV 組實際回報不高於低 EV 組，模型無經濟價值（即使 log loss 較好）。
3. **樣本外 + 時間分割**：所有門檻（EV 門檻、排除門檻）在訓練期定死，測試期只執行。
4. **注碼分離**：先用單位注評估模型，再用分數 Kelly 評估注碼；兩者分開報告。

---

## 4. 反向／排除方向：識別「幾乎一定不會贏／不會入位」的馬

### 4.1 文獻中有無直接對應概念？

- **無**一篇主流賽馬論文以「negative selection（負向選擇）／elimination（排除法）」為題證明獨立盈利策略。本次檢索未找到此類同行評審證據——這本身是重要結論：排除法在學術文獻中是**輔助約束**，不是主策略。
- 最接近的直接證據有三類：
  1. **剔除低機會率馬的投注約束**【論文直接證據】：Bolton & Chapman (1986) 策略含「eliminating long-shot betting」的附帶約束才呈現正期望；其模型對 p<0.07 的馬估計差，剔除後才盈利（小樣本，作者態度保留）。Chapman (1994) 香港 2,000 場：剔除估計勝率 <0.04 的極端冷門，期望回報逾 20%；二手綜述指限制 p>0.05 時平均回報由 17.2% 升至 29.3%。注意：這是「不買冷門」，不是「賭冷門輸」。
  2. **冷門長期跑輸市場隱含機會率**【論文直接證據】：FLB 文獻（§3.2）即「低機會率馬實際勝率 < 市場隱含」；但香港偏差小／無顯著偏差的證據同時存在，幅度不可照搬海外。
  3. **Selective prediction／reject option（選擇性預測／拒答選項）**【論文直接證據，非賽馬】：Geifman & El-Yaniv (2017, 2019) 的 selective classification 以 coverage（覆蓋率：一句解釋：模型願意作答的比例）對 selective risk（作答部分的錯誤率）作權衡，畫 risk–coverage curve。https://storage.googleapis.com/arxiv-dataset/arxiv/arxiv/pdf/1901/1901.09192v2.pdf 。排除法可借用此框架：排除愈多、剩餘組合愈少，但誤排除（贏家被排除）風險愈高。
- Lay betting 文獻【論文直接證據】：英國投注交易所容許 lay（賭馬輸），Brown & Yang (2015, UEA 工作論文，9,560 場英國賽事）研究其價格與腐敗疑慮；Smith (2005) 指交易所價格接近弱／半強式有效。含義：即使有 lay 市場，價格也會調整到接近公平，冷門跑輸不自動等於 lay 有利可圖（lay 冷門要賠付巨額、贏取小額，EV 仍由機會率校準決定）。

### 4.2 (a) 排除準確率應如何定義及量度【應用推論，定義須預先註冊】

設每場排除集合 E（勝出排除與入位排除須分開定義、不可混用），定義：

| 指標 | 公式 | 解讀／陷阱 |
|---|---|---|
| 每場平均排除匹數、排除比例 | mean(|E|)、mean(|E|/N) | 無此數，準確率無意義；排除 1 匹與排除 7 匹不可同等看待 |
| 被排除馬勝出率（誤排除率-勝） | 被排除馬中勝出比例；及「贏家落在 E 的場次比例」 | 後者更重要：只要贏家被排除，該場所有以剩餘馬構建的組合全滅 |
| 被排除馬入位率（誤排除率-位） | 被排除馬入前三比例；及「前三名有任一落在 E 的場次比例」 | 對連贏／三重彩／四重彩，入位誤排除比勝出誤排除更致命 |
| 排除校準 | 被排除馬的平均預測勝率 Σp_E vs 實際勝出頻率 | 若 Σp_E 已預測每場約 0.15 匹被排除馬勝出，實際相符只是校準好、非「識別力強」；價值在於 Σp_E 是否低於市場對同一批馬的 Σp |
| 相對市場的排除價值 | Σp_E(model) vs Σp_E(market)；及被排除馬的市場隱含勝率總和 | 排除法真正主張應是：「這批馬的真實機會比市場認為更低」，須以實際頻率驗證 |
| 覆蓋率（coverage） | 剩餘馬包含贏家／前二／前三／前四的場次比例 | 對應 selective prediction 的 coverage；與組合數縮減一併報告，畫 coverage–cost 曲線 |
| 組合縮減率與成本節省 | 1 - C(N-|E|,k)/C(N,k) 等 | 見 §4.4 表 |
| 單位成本覆蓋效率 | coverage ÷ 組合數（或每 $10 成本的覆蓋機會率） | 防止「買齊所有組合當然中」的假象 |

**基率警告**：14 匹場隨機排除 5 匹，贏家不在排除名單的機會 = 9/14 ≈ 64%；模型排除 5 匹而覆蓋率達 85% 才算有識別力，且須與「按市場賠率排除最冷 5 匹」的簡單基準比較——若模型排除不勝市場冷門排序，排除模型無增量價值。這是排除頁最重要的基準線【應用推論】。

**尾部校準特別要求**：低機會率區間（p<0.02、0.02–0.04）要獨立分箱報告 n、預測、實際、信賴區間。Benter 合併模型在 0–1% 區間預測 0.7%、實際 0.5%（n=1,520）；1–2.5% 區間預測 1.7%、實際 1.8%（n=4,309）【論文直接證據】。沒有數千匹低 p 樣本，尾部結論不可靠。

### 4.3 (b) 單靠排除能否直接盈利？香港無 lay 的限制

**不能直接落注。**【應用推論，制度事實】HKJC 彩池只有「買某結果發生」的方向，無 lay／沽空。知道一匹馬幾乎不會贏，不能直接買「它輸」；只能：
1. 不買它（節省的是本來就不應花的錢，EV 貢獻為零）；
2. 把注碼集中到剩餘馬（價值取決於剩餘馬本身是否正 EV）；
3. 縮減組合數（價值取決於縮減後每組合 EV 與覆蓋率損失）。

算術上，排除一匹真實勝率 1%、市場隱含 3% 的馬，若不能 lay，這個「3 倍高估」無法直接變現；它只會令剩餘馬的相對機會率輕微上升（正規化效應）。排除法的經濟價值是**二階的**：提高剩餘組合的平均 EV 密度、降低成本與方差，而不是創造一階優勢。任何聲稱「排除準確率 X% 所以盈利」的說法，在香港制度下不成立。

### 4.4 (c) 轉化為可驗證策略

**組合縮減算術**（14 匹場，排除 5 匹剩 9 匹）【應用推論，組合數學】：

| 彩池 | 全組合數 | 剩 9 匹組合數 | 縮減 | 覆蓋要求 |
|---|---|---|---|---|
| 連贏 Quinella C(N,2) | 91 | 36 | -60% | 前二皆在剩餘名單 |
| 位置Q Quinella Place C(N,2) 選前三中二 | 91 | 36 | -60% | 前三中至少二在名單（覆蓋較寬鬆） |
| 單T Trio C(N,3) | 364 | 84 | -77% | 前三皆在名單 |
| 三重彩 Tierce P(N,3) | 2,184 | 504 | -77% | 前三順序皆在名單 |
| 四連環 First 4 C(N,4) | 1,001 | 126 | -87% | 前四皆在名單 |
| 四重彩 Quartet P(N,4) | 24,024 | 3,024 | -87% | 前四順序皆在名單 |

可驗證策略設計【應用推論】：
1. **剩餘名單內找價值（主線）**：排除只作第一層過濾，第二層仍按合併模型 EV 選注；回測比較「有排除 vs 無排除、同一 EV 門檻」。
2. **位置池**：排除「不會入位」名單後，只在剩餘馬中按位置 EV（修正 Harville 入位率 × 預期位置派彩）選注；注意位置派彩取決於同入位馬的投注分佈，回測須用實際派彩。
3. **組合覆蓋—成本前沿**：對每個排除門檻畫 (組合成本, 覆蓋率, 實際回報) 三維結果；只買 EV>0 的組合（逐組合以模型機會率 × 預期派彩計算），而非買齊剩餘所有組合——買齊等於按比例買下整個彩池，期望回報必然約等於 -抽水（除非排除名單的真實機會遠低於其彩池份額，且此差距大到克服抽水，須實證）。
4. **膽拖結構**：以高信心馬作膽、剩餘名單作腳，組合數進一步下降；但膽錯全滅，方差上升，須在紙上本金規則內評估最大回撤。

**關鍵判準**：縮減組合本身不創造 EV。若剩餘組合的平均真實機會率與其彩池份額比例不變，買少了只是輸少了（期望虧損按成本比例縮小），ROI 不變。ROI 改善必須來自排除名單「真實機會 < 市場份額」且差距 > 抽水。這句應寫在排除頁頂部。

### 4.5 (d) 避免事後挑選、數據挖掘、過擬合

【論文直接證據】Benter 明言因子工程靠試錯、必須以未見樣本測試防過擬合；Chapman 門檻（0.04/0.05）若在同一數據上挑選再報告回報，有事後挑選風險，讀者無法分辨。
【應用推論】驗證設計：
1. **預先註冊**：排除定義（用哪個模型、哪個門檻、勝出排除還是入位排除、每場最多排除幾匹）在看測試數據前寫死並版本化。
2. **時間分割三段**：訓練（估計模型）／驗證（挑門檻）／測試（只跑一次）；或 walk-forward 滾動。
3. **報告全部試過的門檻**：門檻掃描曲線全圖呈現，不只報最佳點；試驗次數愈多，顯著性門檻愈高（多重檢定／data snooping 問題，White 2000 Reality Check、Hansen 2005 SPA 為學術標準工具，本次經二手來源核實概念）。
4. **雙基準**：隨機排除、市場冷門排除；模型排除須同時勝兩者才算有增量。
5. **前瞻紙上記錄**：回測通過後仍須前瞻記錄一段預定場數（見 §6 門檻），期間不得改門檻；改門檻即重啟計數。
6. **洩漏檢查清單**：變量是否在正式記錄時點可得；往績統計是否只用該場之前的比賽；賠率是否用記錄時點而非封盤後；退賽／後備馬處理是否一致。

---

## 5. 香港賽馬專門研究與 Benter 背景核實

### 5.1 有學術來源的香港研究

| 研究 | 內容 | 證據等級 |
|---|---|---|
| Busche & Hall (1988), *J. Business* 61:337–346「An Exception to the Risk Preference Anomaly」 | 香港市場無典型 FLB／回報拉平，挑戰風險喜好解釋 | 同行評審 |
| Bacon-Shone, Lo & Busche (1992), HKU Research Report No.10「Modelling the Winning Probabilities」 | logit 模型分析勝率與投注份額關係，含香港數據；方法批評前人忽略份額相關性 | 大学研究報告 |
| Chapman (1994) 2,000 場香港、20 變量 | 樣本外正回報、剔除冷門效應（§1、§4） | 學術文集章節 |
| Benter (1994) 3,198 場香港 + 五年運作自報 | 兩階段合併、校準、修正 Harville、分數 Kelly、彩池上限 0.25–0.5% 營業額 | 學術文集章節 + 作者自報運作結果 |
| Lo, Bacon-Shone & Busche (1995), *Management Science* 41:1048–1059 | 排序模型 + HZR 系統，美國與香港改善利潤／降低風險 | 同行評審 |
| Lo & Bacon-Shone (1994, 2008) | 香港數據 Harville 偏差、Henery 較佳；折扣近似 | 同行評審 |
| Busche (1994)「Efficient Market Results in an Asian Setting」；Busche & Walls (2000) | 亞洲市場效率；彩池規模與效率關係（含香港） | 學術文集／同行評審 |
| Lessmann et al. (2012) 香港 4,276 場 stacking；Sung 等香港 4,276 場兩階段／主導預測變量研究 | 模型合併與兩階段在香港數據的現代驗證；41 個變量由專業投注團隊提供 | 同行評審 |
| Silverman (2012) 香港 2,973 場層級貝葉斯 | 速度模型 + 合併賠率 | 同行評審（小型期刊） |
| Schnytzer & Westreich (2013) 引香港 2000–06 數據 | 香港無顯著 FLB | 同行評審 |

綜述來源：Ziemba 等 (2023), *Annual Review of Financial Economics*「Pari-Mutuel Betting Markets: Racetracks and Lotteries Revisited」，回顧 Thaler & Ziemba (1988) 以來發展，指弱式錯價 + 隨機規劃優化令專業團隊如對沖基金運作。https://www.annualreviews.org/content/journals/10.1146/annurev-financial-053122-021925

### 5.2 Benter 說法核實：學術來源 vs 傳聞

- **有學術來源**：1993 年 ORSA/TIMS 會議發表、1994 年收入 Hausch, Lo & Ziemba (eds)；香港數據 1986-09 至 1993-06、3,198 場；兩階段合併公式與 pseudo-R²；修正 Harville 參數；分數 Kelly；平均抽水約 19%（當時）；每年約投注 470 場；五年四季盈利、一季虧約 20% 起始資本；最大期望利潤約營業額 0.25–0.5%；需約十人年開發【論文直接證據，運作結果為作者自報、無獨立審計】。
- **屬傳聞／媒體敘事（本次未以學術來源核實，不應作證據）**：累計盈利金額（如「近十億美元」）、三T巨額獎金未領取的細節、團隊內部分工與後續公司運作、現時是否仍在香港運作、其模型現時參數。空間內如提及，須標「媒體傳聞，未核實」，不可用作策略依據。
- **常見誤讀糾正**：Benter 不是「純基本面打敗市場」——其基本面模型單獨有系統偏差，必須與市場合併；也不是「命中率高」——其優勢來自機會率校準與 EV 篩選 + 組合彩池放大 + 注碼紀律。

---

## 6. 可落地空間重整藍圖【應用推論，規則按任務指定】

### 6.1 建議分頁

| 分頁 | 顯示內容 | 狀態標示 |
|---|---|---|
| 1. 總覽／賽日 | 今日賽事列表、場地、距離、班次、欄位、going、出賽匹數；數據更新時間；模型版本與驗證狀態徽章 | 制度／排位事實 |
| 2. 市場基準 | 每匹馬即時賠率、彩池份額、隱含機會率（正規化）、熱門排序；賠率變動圖（開盤→記錄時點→封盤） | 可即時顯示；隱含機會率為算術轉換 |
| 3. 基本面挑戰者 | 基本面模型機會率、主要因子貢獻、不可評級馬標示；與市場差異 | 未有歷史訓練數據前：**實驗／未驗證**，不可顯示 EV/Kelly |
| 4. 合併模型（主模型） | 合併機會率、校準狀態、EV（以記錄時點賠率估計派彩）、EV 門檻篩選 | 同上；通過 §6.4 門檻後才可標「已回測」 |
| 5. 排除實驗室 | 勝出排除名單、入位排除名單（分開）、每場排除匹數、剩餘組合數與成本、覆蓋率追蹤、與市場冷門排除基準比較 | **實驗**；頂部常駐 §4.4 判準句 |
| 6. 組合構建 | 連贏／位置Q／單T／三重彩／四連環／四重彩逐組合模型機會率（修正 Harville）、預期派彩、逐組合 EV、膽拖成本 | 實驗；派彩為估計，封盤後以實際派彩結算 |
| 7. 紙上本金帳本 | 獨立 $1,000 紙上本金、每注記錄、結算、回撤、ROI、命中率+平均派彩並列 | 只紙上記錄，不真實落注（常駐標示） |
| 8. 驗證中心 | 校準曲線（模型／市場／合併）、log loss、Brier、EV 分箱、排除覆蓋—成本曲線、樣本數與信賴區間、試驗次數登記 | 數據不足時顯示「樣本不足」而非數字結論 |
| 9. 數據與方法 | 數據來源、欄位字典、正式記錄時點定義、模型版本、變更日誌、參考文獻 | — |

### 6.2 模型架構

1. **市場基準模型**：`π_i = 彩池份額` 或由賠率反推並正規化；附 FLB 校準修正（以自有歷史數據估計，未有數據前不修正、只顯示原始）。
2. **基本面挑戰者**：conditional logit 為起點（可解釋、場內加總為 1）；變量按 §2 分級逐步加入；梯度提升／隨機森林只作挑戰者，須以場內 softmax／正規化 + 校準後才可與 logit 比較，且比較指標為樣本外 log loss 與合併增量，不是 AUC。
3. **合併模型**：Benter 兩階段 `c_i ∝ exp(α log f_i + β log π_i)`，α、β 以樣本外基本面估計訓練；報告 Δpseudo-R²／Δlog loss vs 市場。
4. **排序／入位層**：修正 Harville（折扣參數以自有香港歷史數據估計，不可照搬 γ=0.81、δ=0.65 作定值，只作初始參考並標示）。
5. **排除模型**：由合併機會率衍生（勝出排除：c_i < 門檻；入位排除：修正入位率 < 門檻），門檻預先註冊；同時輸出市場冷門排除基準名單作對照。

### 6.3 正式記錄時點與紙上本金規則（按任務指定，寫死不可事後改）

- **正式記錄時點**：每場在預定時點（建議：開跑前固定分鐘數，或賽日開始前一次過——二選一、寫入方法頁）凍結排位、賠率、模型輸出與紙上注單；凍結後賠率變動只作研究記錄，不改注單。結算用實際派彩。
- **紙上本金**：獨立 **$1,000**，與任何真實資金分開；只紙上記錄、**不真實落注**。
- **注碼**：**1/4 Kelly**，每注 **$10–$100、以 $10 遞增**（Kelly 計算值向下取整至 $10 倍數；低於 $10 不入帳、高於 $100 以 $100 封頂並記錄封頂次數）。
- **負期望值不入帳**：EV ≤ 0（以合併模型 + 記錄時點估計派彩計）一律不入帳；EV 門檻如設緩衝（如 >5%）須預先註冊。
- **帳本欄位**：日期、場次、彩池、組合、模型版本、記錄時點賠率、模型機會率、EV、Kelly 原值、實際紙上注碼、實際派彩、盈虧、本金餘額、最大回撤。
- **停止／重置規則**：本金跌至預定水平或完成預定場數後做檢討；重置本金須保留舊帳、標示新一期，不可刪改歷史。

### 6.4 回測與前瞻驗證門檻（建議值，屬設計推論）

| 階段 | 門檻 | 未達標顯示 |
|---|---|---|
| 數據就緒 | ≥500 場完整歷史（排位+往績+最終賠率+賽果）才可訓練基本面；≥1,000 場才作正式回測（Benter 經驗值） | 「未驗證」 |
| 模型增量 | 合併模型樣本外 log loss 優於市場基準，且 bootstrap 信賴區間不含零；校準分箱無系統偏差 | 「實驗」 |
| 經濟價值 | 單位注 EV 分箱呈單調、最高 EV 組實際回報為正且樣本 ≥ 數百注；報告 ROI 信賴區間 | 不顯示「盈利」字眼 |
| 排除法 | 覆蓋率勝市場冷門排除基準（同排除匹數）、誤排除率有信賴區間、門檻預先註冊 | 「實驗」 |
| 前瞻紙上 | 連續預定場數（建議至少一季或 ≥300 場有入帳機會的比賽）不改模型／門檻，完整帳本 | 「前瞻驗證中」 |

### 6.5 需要哪些歷史數據欄位

**賽事層**：日期、場次、馬場（沙田／跑馬地）、草地／全天候、欄位、距離、班次、going、獎金、出賽匹數、退賽／後備紀錄。
**馬匹層（每場每匹）**：馬名／編號（穩定 ID）、年齡、性別、評分（賽前）、負磅、檔位、騎師、練馬師、配備、馬匹體重、距上仗日數、往績連結（可回溯每匹過去每場的日期、場地、距離、班次、負磅、檔位、名次、落敗距離、完成時間、段速、going、對手評分）。
**市場層**：各彩池最終賠率／派彩；理想含記錄時點賠率與賠率時間序列、各池投注額／份額（獨贏、位置、連贏至少）。
**結果層**：完整名次、完成時間、段速、實際派彩（各池）、同名次（dead heat）處理。

**現有即時排位／賠率不足之處**：無往績連結不能建基本面特徵；無歷史最終賠率不能訓練合併權重 α、β；無歷史賽果不能校準與回測；即時賠率只有單一時點、無封盤對照，EV 估計誤差未知；無各池份額不能做錯價／組合派彩估計。因此現階段空間只能做市場基準顯示、排除名單的**前瞻記錄**（累積未來驗證樣本）與紙上帳本框架，不可聲稱任何模型已驗證。

### 6.6 功能標示清單

- **可標「事實／算術」**：排位、賠率、隱含機會率正規化、組合數與成本、抽水率、紙上帳本結算。
- **必須標「實驗／未驗證」**：基本面機會率、合併機會率、EV、Kelly 注碼建議、排除名單的「幾乎不會贏」措辭（應改為「模型機會率低於門檻」）、組合 EV、任何 ROI 投影。
- **禁止顯示**：未經樣本外驗證的「預期盈利」、只顯示命中率不顯示派彩／EV、以傳聞金額宣傳 Benter 成績。

---

## Could not verify / 未能核實

1. **香港檔位效應的同行評審量化估計**：本次檢索只找到商業／數據網站的檔位統計，未找到可引用的學術論文數字，故報告不引用任何具體檔位勝率，空間須以自有數據估計。
2. **配備變更、晨操質素的獨立增量證據**：未找到同行評審量化研究；只作探索變量。
3. **Benter 累計盈利金額、巨額獎金、現時運作狀態**：只有媒體傳聞，未以學術來源核實，不作證據。
4. **Chapman (1994) 20 個變量的完整定義與門檻挑選過程**：原文未公開取得，只核實摘要與二手綜述；門檻事後挑選風險無法排除。
5. **今日（2026）香港 FLB 幅度與市場效率**：最新香港專門學術證據多為 2000 年代數據；今日幅度須以自有歷史數據量度，不可假設不變。
6. **梯度提升在香港賽馬的同行評審增量證據**：找到日本數據的方法學論文，未找到香港彩池合併框架下的嚴謹比較。
7. Gneiting & Raftery (2007)、White (2000)、Hansen (2005) 經二手引述核實概念，未直接讀原文。
8. 本報告所有網頁以 web index 讀取（2026-12-19），未以即時瀏覽器驗證即時賠率；HKJC 抽水率以官方指南頁為準，規則如有修訂以 HKJC《賽馬博彩規例》為準。

---

## Sources / 參考文獻表

（連結為 2026-12-19 index 讀取之可核實版本；`index`）

1. Ali, M. (1977). Probability and utility estimates for racetrack bettors. *Journal of Political Economy*, 85, 803–815.（經 Benter／綜述引述）
2. Asch, P., Malkiel, B. G., & Quandt, R. E. (1982, 1984, 1986). Racetrack betting and informed behaviour / Market efficiency in racetrack betting. *Journal of Financial Economics*; *Journal of Business*.（經 Thaler & Ziemba 1988 綜述核實）
3. Bacon-Shone, J., Lo, V. S. Y., & Busche, K. (1992). Modelling the winning probabilities. HKU Research Report No. 10. https://hub.hku.hk/handle/10722/60988
4. Benter, W. (1994). Computer based horse race handicapping and wagering systems: A report. In Hausch, Lo & Ziemba (eds), *Efficiency of Racetrack Betting Markets*, Academic Press, pp. 183–198. https://gwern.net/doc/statistics/decision/1994-benter.pdf
5. Bolton, R. N., & Chapman, R. G. (1986). Searching for positive returns at the track: A multinomial logit model for handicapping horse races. *Management Science*, 32(8), 1040–1060. https://dl.acm.org/doi/10.5555/2772602.2772613
6. Busche, K. (1994). Efficient market results in an Asian setting. In *Efficiency of Racetrack Betting Markets*, pp. 615–616.
7. Busche, K., & Hall, C. D. (1988). An exception to the risk preference anomaly. *Journal of Business*, 61, 337–346.（經 Annual Reviews 2023 書目核實）
8. Busche, K., & Walls, W. D. (2000). Decision costs and betting market efficiency. *Rationality and Society*, 12(4), 477–492. https://ideas.repec.org/a/sae/ratsoc/v12y2000i4p477-492.html
9. Chapman, R. G. (1994). Still searching for positive returns at the track: Empirical results from 2,000 Hong Kong races. In *Efficiency of Racetrack Betting Markets*, pp. 173–181. https://www.worldscientific.com/doi/abs/10.1142/9789812819192_0018
10. Chapman, R. G., & Staelin, R. (1982). Exploiting rank ordered choice set data within the stochastic utility model. *Journal of Marketing Research*, 19(3), 288–301. https://psycnet.apa.org/record/1983-00208-001
11. Davoodi, E., & Khanteymoori, A. R. (2010). Horse racing prediction using artificial neural networks. *Recent Advances in Neural Networks, Fuzzy Systems & Evolutionary Computing*, pp. 155–160. http://www.wseas.us/e-library/conferences/2010/Iasi/NNECFS/NNECFS-21.pdf
12. Edelman, D. (2007). Adapting support vector machine methods for horserace odds prediction. *Annals of Operations Research*, 151, 325–336. https://dl.acm.org/doi/10.5555/963600.963614
13. Geifman, Y., & El-Yaniv, R. (2019). SelectiveNet: A deep neural network with an integrated reject option. *ICML 2019*, PMLR 80. https://storage.googleapis.com/arxiv-dataset/arxiv/arxiv/pdf/1901/1901.09192v2.pdf
14. Harville, D. A. (1973). Assigning probabilities to the outcomes of multi-entry competitions. *Journal of the American Statistical Association*, 68, 312–316. https://scholion.ai/paper/articles/10.1080%2F01621459.1973.10482425
15. Hausch, D. B., Lo, V. S. Y., & Ziemba, W. T. (eds) (1994). *Efficiency of Racetrack Betting Markets*. Academic Press.（2008 World Scientific 重印）
16. Hausch, D. B., & Ziemba, W. T. (1985). Transactions costs, extent of inefficiencies, entries and multiple wagers in a racetrack betting model. *Management Science*, 31, 381–394.
17. Hausch, D. B., Ziemba, W. T., & Rubinstein, M. (1981). Efficiency of the market for racetrack betting. *Management Science*, 27, 1435–1452. https://EconPapers.repec.org/article/inmormnsc/v_3a27_3ay_3a1981_3ai_3a12_3ap_3a1435-1452.htm
18. Henery, R. J. (1981). Permutation probabilities as models for horse races. *JRSS-B*, 43, 86–91.（經 Lo & Bacon-Shone 2008 核實）
19. Kelly, J. L. (1956). A new interpretation of information rate. *Bell System Technical Journal*, 35, 917–926.（經 Benter 引述）
20. Lessmann, S., Sung, M.-C., & Johnson, J. E. V. (2009). Identifying winners of competitive events: A SVM-based classification model for horserace prediction. *European Journal of Operational Research*, 196, 569–577. https://ideas.repec.org/a/eee/ejores/v196y2009i2p569-577.html
21. Lessmann, S., Sung, M.-C., & Johnson, J. E. V. (2010). Alternative methods of predicting competitive events: An application in horserace betting markets. *International Journal of Forecasting*, 26, 518–536.
22. Lessmann, S., Sung, M.-C., Johnson, J. E. V., & Ma, T. (2012). A new methodology for generating and combining statistical forecasting models to enhance competitive event prediction. *European Journal of Operational Research*, 218, 163–174. https://eprints.soton.ac.uk/201409/
23. Lo, V. S. Y., & Bacon-Shone, J. (2008). Probability and statistical models for racing. *Journal of Quantitative Analysis in Sports*, 4(2). https://hub.hku.hk/bitstream/10722/53182/3/content.pdf
24. Lo, V. S. Y., Bacon-Shone, J., & Busche, K. (1995). The application of ranking probability models to racetrack betting. *Management Science*, 41, 1048–1059. https://ideas.repec.org/a/inm/ormnsc/v41y1995i6p1048-1059.html
25. MacLean, L. C., Thorp, E. O., & Ziemba, W. T. (2010). Long-term capital growth: The good and bad properties of the Kelly and fractional Kelly capital growth criteria. *Quantitative Finance*, 10, 681–687.
26. O'Connor, P. F. (2007). The economic significance of the longshot bias in horse race wagering. SSRN Working Paper. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=997789
27. Schnytzer, A., & Westreich, S. (2013). Information and attitudes to risk at the track. *Journal of Gambling Business and Economics*, 7(2), 1–18. https://ideas.repec.org/a/buc/jgbeco/v7y2013i2p1-18.html
28. Silverman, N. (2012). A hierarchical Bayesian analysis of horse racing. *Journal of Prediction Markets*, 6(3), 1–13. https://econpapers.repec.org/article/bucjpredm/v_3a6_3ay_3a2012_3ai_3a3_3ap_3a1-13.htm
29. Snowberg, E., & Wolfers, J. (2010). Explaining the favorite-longshot bias: Is it risk-love or misperceptions? *Journal of Political Economy*, 118, 723–746. https://ideas.repec.org/a/ucp/jpolec/v118y2010i4p723-746.html
30. Stern, H. (1990). Models for distributions on permutations. *JASA*, 85, 558–564.（經 Lo & Bacon-Shone 2008 核實）
31. Sung, M.-C., & Johnson, J. E. V. (2007). Comparing the effectiveness of one- and two-step conditional logit models for predicting outcomes in a speculative market. *Journal of Prediction Markets*, 1, 43–59. https://ideas.repec.org/a/buc/jpredm/v1y2007i1p43-59.html
32. Thaler, R. H., & Ziemba, W. T. (1988). Anomalies: Parimutuel betting markets: Racetracks and lotteries. *Journal of Economic Perspectives*, 2, 161–174. https://www.aeaweb.org/articles?id=10.1257/jep.2.2.161
33. Ziemba, W. T., et al. (2023). Pari-mutuel betting markets: Racetracks and lotteries revisited. *Annual Review of Financial Economics*, 15. https://www.annualreviews.org/content/journals/10.1146/annurev-financial-053122-021925
34. Leakage-aware pre-event machine learning evaluation for horse-race prediction under temporal validation. *Frontiers in Artificial Intelligence* (2026). https://www.frontiersin.org/journals/artificial-intelligence/articles/10.3389/frai.2026.1896192/full
35. HKJC 官方彩池指南（制度事實：派彩比例、派彩資格）。https://is.hkjc.com/AOSBS/help/en/HR_Guide.html
