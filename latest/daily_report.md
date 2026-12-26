# 交接報告 2026-12-26（handoff 2026-12-26-001）

狀態：READY_FOR_REVIEW（每日自動交接，2026-12-26 沙田賽日增量；同時帶埋未推送嘅 2026-12-25-002 一齊推送）
上一 handoff：2026-12-25-002（已整包未推送，遠端仍為 2026-12-25-001 commit 5ede216，已核實）；已推送 watermark 起點：快照 26502、投注 82

## 本次增量（同帶前數分開計，唔重複）
- 新增快照：74,488 行（id 26797–101284，上一包之後；2026-12-26 沙田 ST 37,768 行 + 2026-12-27 越洋轉播 S1 36,720 行，後者係 12-26 日間擷取）；bucket：other 65,614、T-60 3,460、T-30 2,840、T-10 1,448、T-5 1,126
- 帶前未推送：294 行（id 26503–26796，daily/2026-12-25/handoff-002/，今次一齊推送）；自已推送 watermark 合計 74,782 行
- 賠率狀態（新增部分）：ok 72,415 行、missing 0 行、missing_placeholder 2,073 行（oddsValue=null，守衛正確標記缺失，不入 EV、不入帳；屬已處理佔位，不是未解決異常）
- 新增投注：38 注（id 83–120，全部 provisional_fixed10_ev8_t5_2026-12-23、每注固定 $10、嚴格 T-5 內入帳；PLA 35 注、WIN 3 注；R5 無入帳；5 贏 33 輸，盈虧 $-198.50）
- 新增異常：0（修正紀錄仍為已知 119 筆，全部 missing_placeholder、修正值 null）
- 紙上帳戶：結餘 $756.00、可用 $756.00、已結算 120 注（15 贏 105 輸）、待結算 0；總盈虧 $-244.00（樣本仍細，未證明可盈利）
- 主力模型：stack-prior-0.14-0.78-2026-12-20-main（文獻先驗，未驗證）；賠率守衛：odds-guard-2026-12-22-v1，版本無變動

## 品質檢查（全部通過）
- snapshot ids unique & contiguous increment vs pushed watermark：PASS（74782 rows id 26503-101284）
- no oddsValue >=999 or <=0：PASS（violations 0）
- oddsRaw>=999 => missing_placeholder & oddsValue null：PASS（2181 placeholder rows, violations 0）
- invalid/missing odds carry null oddsValue (never enter EV)：PASS（2365 non-ok rows, all oddsValue null: True）
- new bets valid odds (invalid odds not in EV)：PASS（38 bets）
- bets entered before off, strict T-5：PASS（minutesBeforeOff 2-5）
- bets fixed $10 & EV>=+8%：PASS（min EV 8.0690%）
- modelVersion unchanged：PASS（stack-prior-0.14-0.78-2026-12-20-main）
- guardVersion unchanged：PASS（odds-guard-2026-12-22-v1）
- bankroll reconciles with ledger counts：PASS（954.5 + (-198.5) = 756; settled 120; pending 0）
- corrections unchanged 119 resolved：PASS（119）
- next watermarks after successful push：snap 101284 bet 120

## T-5 影子對照（11 場新增，只記錄不改入帳）
- 平均 Log Loss（越低越準）：正式 2.3662、純市場 2.3885、影子估計版 2.4048；11 場樣本仍細，不作結論
- 定義同 2026-12-23 一樣未修正（並頭只計第一匹 winnerNo、凍結後退出馬留凍結概率當 y=0；用戶 2026-12-25 決定暫唔修、照舊運作），數字只並列唔直接分高下
- 影子 EV>=+8% 假設入帳：0 匹（shadowWouldEnter 全場合計）
- 獨一前領：R3 4 號（頭馬 3 號）、R7 13 號（頭馬 9 號），均未命中；其餘場次 frontCount：R1=0、R2=0、R3=1、R4=0、R5=0、R6=0、R7=1、R8=2、R9=0、R10=0、R11=0
- 逐匹明細見 daily/2026-12-26/shadow_records.csv（147 行）

## 本包內容
- daily/2026-12-26/：daily_report.md、odds_snapshots.csv（完整檔，本地保留，見下分檔說明）、odds_snapshots_part01–12.csv、value_candidates.csv（38 注已入帳候選）、anomalies.csv（零新增，只有表頭）、ledger_delta.csv、model_status.json、shadow_records.csv
- 帶前推送：daily/2026-12-25/handoff-002/ 全部 6 檔
- latest/manifest.json、latest/daily_report.md、latest/model_status.json、audit/checksums.sha256、audit/change_log.csv 已更新；原始舊檔不覆寫，audit/corrections.csv 無新增
- 匯出方式：exportHandoff 唯讀分頁（sinceSnapshotId=26502、sinceBetId=82，15 頁攞齊，hasMore 皆 false），未呼叫 refresh，未改模型/T-5/注碼/帳本

## 推送分檔說明（odds_snapshots）
- 完整 odds_snapshots.csv（74,488 行，SHA-256 df4886b96f30a70216bc11663e68f1d78f38d507e77f9e6c157b2dc848da5c91）超過 GitHub MCP push 單次請求上限（2026-12-23 實測單檔 5.4MB 被拒 HTTP 413），保留本地不推送。
- repo 內改放 12 個 part 檔（各含表頭、每檔最多 6,336 行）：odds_snapshots_part01.csv（6,336 行，id 26797–33132）、odds_snapshots_part02.csv（6,336 行，id 33133–39468）、odds_snapshots_part03.csv（6,336 行，id 39469–45804）、odds_snapshots_part04.csv（6,336 行，id 45805–52140）、odds_snapshots_part05.csv（6,336 行，id 52141–58476）、odds_snapshots_part06.csv（6,336 行，id 58477–64812）、odds_snapshots_part07.csv（6,336 行，id 64813–71148）、odds_snapshots_part08.csv（6,336 行，id 71149–77484）、odds_snapshots_part09.csv（6,336 行，id 77485–83820）、odds_snapshots_part10.csv（6,336 行，id 83821–90156）、odds_snapshots_part11.csv（6,336 行，id 90157–96492）、odds_snapshots_part12.csv（4,792 行，id 96493–101284）
- 合併方式：保留 part01 表頭，依序接上其餘 part 去表頭內容，即還原完整檔（已驗證逐行一致）。
- 因總量大，推送分多次進行（每批約 2 個 part），latest/manifest 等索引檔最後一批先推；全部推完先更新 watermark。
