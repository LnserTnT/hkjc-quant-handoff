# 重算方法（R1）

輸入：賽馬空間 getdashboard 唯讀 JSON（2026-12-30 擷取）＋ daily/*/shadow_records.csv（12-23/26/27/29）。
腳本：build_r1.py（輸入路徑 /tmp/dashboard_r1.json，擷取後改名）。

- 影子校準：positiveEv.shadowEvBins／shadowStats 聚合；預計命中＝Σ expectedHits，O/E＝實際／預計。
- LogLoss：每場 -ln(p_winner)，場平均；Brier：每馬匹行 (p-y)^2 平均，y 只計 winnerNo（並頭未修正定義）。
- A–H/真Top4：comboResearch.races[].strategies 逐場原值匯出，唔重算選馬。
- 逐配搭派彩：單一命中配搭時等於池彙總回報；多配搭命中拆唔到，標 NOT_COMPUTABLE，唔估算。
- I–M：shadow_records formalProb 全場排名，頭三／頭四配搭每注 $10，退出配搭唔計成本；
  命中派彩可確定先入下界，彙總派彩上限入上界；exact 子集只計派彩全確定場次。
- 最大回撤：累積盈虧（下界序列）峰谷差，持續期以場數計。
- 校驗：checksums.sha256 覆蓋本目錄全部檔案（除自身）。
