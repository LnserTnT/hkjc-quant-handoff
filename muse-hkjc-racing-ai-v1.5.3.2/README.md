# Muse「HKJC Racing AI V1.5.3.2」參考資料

## 來源

- 空間：Muse「HKJC Racing AI V1.5.3.2」
- 連結：https://muse.ai/connection-space/muse1hu0zx35e4p0yu2hhvaazjd55u78swwd0dqelag8jvdzu2m553zxq0z3mlh/840cb177-447e-4818-9540-d2ef69838151
- 分享者：Leung Wai Yan（以唯讀方式分享）
- 擷取時間：2026-12-30 17:23–17:29（香港時間 HKT）

詳細筆記及各分頁擷取內容見 [notes.md](notes.md)。以下 CSV 的列數均不含標題列。

## 從空間下載的原始檔案

| 檔案 | 列數 | 說明 |
|---|---:|---|
| [data/research-races.csv](data/research-races.csv) | 505 | 505 場賽事的清單及資料覆蓋資料（2026-04-19 至 2026-12-23） |
| [data/research-missing-data.csv](data/research-missing-data.csv) | 1,107 | 按賽事及欄位記錄的缺漏資料 |
| [data/data-dictionary/research-data-dictionary.md](data/data-dictionary/research-data-dictionary.md) | — | 資料字典（Markdown） |
| [data/data-dictionary/research-data-dictionary.json](data/data-dictionary/research-data-dictionary.json) | — | 資料字典（JSON），定義 14 個資料表 |
| [data/data-dictionary/import-templates.json](data/data-dictionary/import-templates.json) | — | 賽事、出賽馬匹及分段時間三個資料表的匯入範本 |
| [data/data-dictionary/import-template-research_races.csv](data/data-dictionary/import-template-research_races.csv) | 5 | 賽事匯入範本樣本 |
| [data/data-dictionary/import-template-research_runners.csv](data/data-dictionary/import-template-research_runners.csv) | 5 | 出賽馬匹匯入範本樣本 |
| [data/data-dictionary/import-template-research_sectionals.csv](data/data-dictionary/import-template-research_sectionals.csv) | 5 | 分段時間匯入範本樣本 |
| [data/data-dictionary/research-races.csv](data/data-dictionary/research-races.csv) | 505 | 與 `data/research-races.csv` 內容相同 |
| [data/data-dictionary/research-missing-data.csv](data/data-dictionary/research-missing-data.csv) | 1,107 | 與 `data/research-missing-data.csv` 內容相同 |

上表 `data/data-dictionary/` 內的 8 個檔案，解壓自原始下載的 [data/research-data-dictionary-20261230-1725.zip](data/research-data-dictionary-20261230-1725.zip)，內容與壓縮檔內的原始檔案一致。

## 從畫面轉錄的表格

以下檔案是從畫面文字轉錄成 CSV，並非空間直接匯出的原始檔案。

| 檔案 | 列數 | 說明 |
|---|---:|---|
| [data/screen_simulated_bets.csv](data/screen_simulated_bets.csv) | 73 | 2026-12-23、26、29 三個賽日的全部模擬投注 |
| [data/screen_bankroll_ledger_partial.csv](data/screen_bankroll_ledger_partial.csv) | 40 | 資金帳本最近 40 筆（畫面顯示共 84 筆），非完整帳本 |
| [data/screen_preview_2027-01-01_win.csv](data/screen_preview_2027-01-01_win.csv) | 141 | 2027-01-01 沙田 11 場的非正式獨贏預覽 |
| [data/screen_dual_ledger_standard.csv](data/screen_dual_ledger_standard.csv) | 30 | V1.5.3.2 STANDARD 雙帳本排行榜（重播） |
| [data/screen_dual_ledger_unlimited.csv](data/screen_dual_ledger_unlimited.csv) | 31 | V1.5.3.2 UNLIMITED 雙帳本排行榜（重播） |
| [data/screen_unified_leaderboard.csv](data/screen_unified_leaderboard.csv) | 29 | 統一排行榜，混合 LIVE 及 REPLAY 帳戶 |
| [data/screen_walkforward_by_pool.csv](data/screen_walkforward_by_pool.csv) | 24 | 按彩池及模型劃分的 Walk-forward 指標（欄位保留畫面文字） |
| [data/screen_walkforward_calibration.csv](data/screen_walkforward_calibration.csv) | 216 | Walk-forward 校準分帶 |
| [data/screen_model_versions.csv](data/screen_model_versions.csv) | 10 | 模型版本及驗證指標 |
| [data/screen_race_day_summaries.csv](data/screen_race_day_summaries.csv) | 21 | 2026-12-23、26、29 賽日摘要 |

## 未收錄的資料

以下資料只限空間擁有者下載，因此未收錄：

- 完整出賽馬匹資料（6,327 列），僅有上述 5 列匯入範本樣本。
- 完整分段時間資料（22,695 列），僅有上述 5 列匯入範本樣本。
- 原始賠率快照。

筆記中部分參照仍保留本機路徑。

## 畫面截圖

- [Pilot 樣本外測試](screens/01-pilot-oos.webp)
- [Walk-forward 回測](screens/02-walkforward-backtest.png)
- [模型設計](screens/03-model-design.png)
- [投注規則](screens/04-betting-rules.webp)
- [V1.5.3.2 結算修正](screens/05-v1532-settlement.png)

## 值得參考的重點

- **正式模型**：`cl-v267-2026-12-23` 使用條件 logit（15 個特徵）、Plackett–Luce 及溫度校準。融合權重為 a=0、b=1，因此投注所用的機率完全是正規化後的獨贏市場機率。
- **注碼及風險**：四分之一 Kelly（0.25），每注上限為本金的 1%、每場 3%、每日 10%；只接受 EV 介乎 +2% 至 +60% 的投注。
- **主要特徵權重**：收縮後的騎師勝率 +0.577、上一場收市賠率 +0.449、檔位 −0.247。
- **樣本外表現**：研究模型在樣本外全部輸給收市市場。Pilot 測試中，市場 Log Loss 為 2.1578，各研究模型為 2.4101–2.4390（越低越好）。
- **模擬投注**：只有 3 個賽日、73 注，樣本太小，結果不足以證明投注優勢。

V1.5.3.2 修正了雙帳本重播派彩少記 100 倍的問題，擷取時尚未啟用 LIVE。
