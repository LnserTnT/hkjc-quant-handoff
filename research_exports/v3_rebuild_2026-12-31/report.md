# v3 重建資料包：正式公式／路徑／資料盤點／逐季樣本外研究（2026-12-31）

唯讀核實自實際程式與檔案，唔憑記憶。正式系統零改動，原始受限資料唔推。

## 一、正式 Stacking（主力模型）

- 版本 `stack-prior-0.14-0.78-2026-12-20-main`，程式：空間原始碼
  `~/workspace/ts-spaces/sai-ma-liang-hua-fen-xi-kong-jian/server/src/actions.ts`
  （常數 L184-187、`logitCombine` L1535、`enrichRace` L1555 起）。
  注意：空間原始碼只喺本地工作區，唔喺交接 GitHub repo 內。
- 市場概率：`P_market,i = (1/O_i) / Σ_j(1/O_j)`，只用通過賠率守衛
  （0<odds<999，`server/src/oddsGuard.ts`）嘅獨贏賠率；部分覆蓋時只喺
  有效子集歸一化、其餘 NULL；全場無有效賠率時主力退回實力概率。
  賠率係含本金十進制，Σ(1/O)≈1.212 反映 17.5% 抽水。
- 主力：`P_i ∝ exp(0.14·ln P_ability-v2,i + 0.78·ln P_market,i)`，同場
  歸一化 ΣP=1。條件 logit 收縮係數，唔係線性權重，冇「剩餘 0.08」。
  0.14/0.78 係 Sung & Johnson 文獻先驗，唔係我方樣本外估計。
  任一馬無有效市場概率時該馬 raw score 退回 abilityProb 再歸一化
  （`logitCombine` fallback，v3 重建須留意呢個非對稱處理）。
- 入位概率：修正 Harville γ=0.81、δ=0.65（`harvillePlaceProbs` L636），
  結果 clamp [0, 0.985]，唔再歸一化。
- 挑戰者/影子（唔決定入帳）：校準 v2 α=0.85/β=0.25；舊 Benter
  0.15/0.90；歷史估計影子 β1=-0.0652/β2=1.0861
  （`server/src/shadowModel.ts`）；α 線性混合網格 0–1 每 0.05。
- 入帳（`server/src/entryPolicy.ts`）：EV=P×odds−1 ≥ +8%、固定 $10、
  嚴格 T-5 (0,5] 分鐘（排定開跑時間計，actualOffTime 未知）、
  只限 ST/HV（S1 只收集，2026-12-30 起）；配搭保守雙軌見 actions.ts
  L200-260（p_cons=0.75p、保守 EV≥+15%、熔斷等）。

## 二、實力 v2（ability-v2-2026-12-19，完全唔用賠率）

程式：`abilityForRunner` actions.ts L1102-1527；`softmaxProbs` L1529；
`drawContribution` L1060；`formPoints` L1052。
`P_ability = softmax(score / T)`，T=1.15。score = 證據收縮 × Σ因子分。
證據收縮 = (0.55+0.45·min(1,近績仗數/4)) × (有評分 1，否則 0.7)。
因子（全部工程假設權重，未經樣本外估計；缺值一律 null→0 分中性，
唔插值唔前填，介面標示）：
1. 評分相對同場：0.16×clamp(評分−同場中位, −25, 25)
2. 近績：shrink=n/(n+2) × [1.8×(加權名次分−0.35)+0.4×(入三甲率−0.3)]；
   名次分 1/0.7/0.5/0.35/0.25/0.1，落敗馬位扣 min(beaten,12)×0.015，
   時間權重最近仗最大
3. 檔位×場地×距離：−perStep×(檔位−中位檔) 封頂；perStep HV
   0.016/0.010/0.006（≤1200/≤1650/>1650）、ST 1000m −0.012（外檔利）、
   ≤1400 0.008、≤1600 0.005、其餘 0.003；全天候減半
4. 負磅相對：−0.025×clamp(負磅−中位, −14, 14)
5. 距離適性：n/(n+3)×0.9×(±100m 表現分−整體)，封頂 ±0.25；首次跑
   該距離範圍 −0.04
6. 騎師：rides/(rides+60)×[2.2×(勝率−0.085)+0.8×(入位率−0.26)]，
   場地/途程分項 ≥15 仗時各半混合；同騎師 +0.03、換騎師 −0.02；
   封頂 ±0.25。未控制馬匹質素，屬近似
7. 練馬師：rides/(rides+80)×[1.6×(勝率−0.085)+0.6×(入位率−0.26)]，
   封頂 ±0.15
8. 場地偏好：n/(n+3)×0.7×(同場地跑道表現分−整體)，封頂 ±0.18
9. 場地狀況：同類（濕慢/好地）≥2 仗，n/(n+3)×0.6×差，封頂 ±0.12
10. 步速：早段平均位置 ≤2.5 為前領；≥3 匹前領 −0.06、獨一前領 +0.05
11. 間隔/年齡/體重：間隔 <10 日 −0.05、36-60 −0.03、61-120 −0.08、
    >120 −0.12；體重變 >35 磅 −0.09、>20 −0.05；3 歲 −0.03、
    7 歲 −0.04、≥8 歲 −0.08；合計 clamp [−0.18, 0.05]
12. 配備：只記錄，0 分
表現分 perfPts 同名次分加落敗馬位扣減；整體分用近 10 仗。
數據來源 HKJC 排位/馬匹往績（近三季）/騎練今季成績，快取分批補齊，
往績只取 raceDate 之前（`x.date < ctx.raceDate`）。時間截點：每次
refresh 用當刻可得排位與快取往績；正式凍結/入帳喺 T-5 窗口最後
tick。注意騎練今季成績係 refresh 當刻值，歷史重建無法還原當時值。

## 三、十年歷史及「Grok 資料」盤點

「Grok 資料」：本地冇以 Grok 命名嘅資料集。據記錄，Grok Bot 係
2026-12-23 定位到以下兩個 GitHub repo 嘅工具，資料本身就係呢兩份：
1. `nicknickng2020/hkjc-racing-db` 整理版 SQLite，本地
   `~/workspace/horse-racing-research/external/hkjc.sqlite`（62MB，
   唔推）：runners 112,906 行、dividends 100,268 行，
   2016-01-01 至 2026-12-20；沙田 5,523 場、跑馬地 3,568 場
   （含未出賽行，分析集 9,090 場/110,986 行）。runners 43 欄含
   班次/途程/going/跑道/名次/騎練/負磅/檔位/落敗距離/走位/
   完成時間/win_odds/配備；dividends 含獨贏 9,279 行/9,090 場、
   位置 10,213/9,090、連贏 9,280/9,090、位置Q 10,146/9,021 等
   ——但屬第三方未核實資料，唔可當官方派彩證據（R3/R4 因此標
   NOT_COMPUTABLE）。win_odds 疑似最終賠率、定義未核實，非 T-5。
   兩 repo 均無 LICENSE，用戶決定只作內部研究、唔推唔分享。
2. `sleepingarhat/tianxi-racing` 原始 clone，本地
   `~/workspace/horse-racing-research/external/tianxi-racing/`（696MB，
   唔推）：按年 data/2016-2025 等，只作對照，未執行其程式碼。
3. 特徵庫：`research_exports/feature_store_v2.csv.gz`（7.6MB，本地
   保留、交接包標 local_only 唔推）110,986 行/9,090 場，11 個
   point-in-time 特徵（expanding、賽日後先更新）+ p_market/
   p_ability/p_stack；建構程式 `research_exports/build_features_oos_v2.py`
   （已推），特徵字典 `feature_dictionary_v2.csv`（已推）。
   ability-recon 係 logistic（標準化用訓練期 mean/sd、L2=1e-3、
   GD 300 步）唔等同即時 v2（無評分/檔位互動/騎練分項等）。
4. 官方 24 場樣本：`~/workspace/horse-racing-research/phase1/sample/`
   八表（races 24/runners 304/dividends 415/sectional 1,092），
   HKJC 官方頁擷取，派彩齊全但只有 24 場。
5. 前瞻 T-5 快照：交接包 daily/ 各日 odds_snapshots（id 1-146,362，
   2026-12-22 起），真 T-5 窗口入帳/凍結記錄 37 場影子三者對照；
   actualOffTime 全 unknown，時間以排定開跑計。
可用 T-5：只有第 5 項（2026-12-23 起香港 29 場 + S1 8 場凍結）。
歷史十年冇 T-5 賠率，win_odds 只可作最終市場基準。

## 四、逐季樣本外研究（隔離環境，`quarterly_oos_meta.py`）

方法：ability-recon 逐季 expanding 重訓（只用該季之前數據，
標準化用訓練期統計），2019Q1 起出 OOS 概率（6,683 場）；Stacking
β 用之前所有 OOS 季條件 logit 估計（最少 4 季歷史），2020Q1 起
逐季預測，唔用未來。共同樣本 5,878 場/71,620 行（2020Q1-2026Q4）。
注意 2024-2026 過往研究用過，唔係完全未見樣本；賠率係最終賠率。

結果（LogLoss 每場，越低越準；Brier 每行；Top1 命中）：
- 純市場：2.0131 / 0.0670 / 30.27%
- ability-recon OOS：2.2381 / 0.0713 / 23.49%
- 先驗 Stacking 0.14/0.78（配 recon）：2.0309 / 0.0674 / 30.50%
- 逐季估計 Stacking：2.0110 / 0.0670 / 30.57%
β 逐季穩定：β1 由 −0.087 漂移至 −0.101、β2 1.09→1.125
（`quarterly_betas.csv`）。估計版只略勝市場 0.0021，屬噪音量級；
先驗版配 recon 差過市場（收縮過度）。β1 負反映 recon 弱 +
最終賠率已吸收基本面，唔可套落即時 v2。

Meta-labeling：估計 Stacking EV≥+8% 候選 0 注（max EV +5.4%，
因概率貼近市場）；改以先驗 Stacking（正式形式）EV≥+8% 為 primary
候選 15,602 注，meta logistic 逐季用之前季候選訓練（特徵
p_primary/p_market/odds/ratio/draw_rel/wt_rel/field_size）。
共同評估期 2020Q2-2026Q4 未過濾 14,688 注勝率 0.93%、
ROI −43.0%（最終賠率計，唔係 T-5 可執行價）；meta_p≥0.02
710 注 ROI −37.6%、≥0.05 32 注 −11.6%、≥0.10 6 注 +31.7%
（樣本極細，探索性門檻，唔證明可盈利）。Meta 過濾方向正確
（勝率隨門檻升）但任何合理門檻下 ROI 仍負。

限制：recon≠即時 v2；最終賠率非 T-5，EV/ROI 系統性偏離可執行
結果；候選由收縮先驗產生、冷門為主；β 估計用嘅 OOS 概率本身
嚟自逐季重訓 recon，同正式 v2 凍結概率分佈唔同。v3 若要用
即時 v2 特徵，須靠前瞻 T-5 凍結樣本累積（現 37 場，未達 200
場首估門檻），歷史資料只可驗證方法、唔可直接俾正式係數。
