# 交接報告 2026-12-27（handoff 2026-12-27-001）

狀態：READY_FOR_REVIEW（每日自動交接，2026-12-27 越洋轉播 S1 賽日增量）
上一 handoff：2026-12-26-001（已推送）；已推送 watermark 起點：快照 101284、投注 120

## 本次增量
- 新增快照：21,540 行（id 101285–122824，全部 2026-12-27 S1 R1–R8；擷取時間 2026-12-26T23:51:55.570Z 至 2026-12-27T07:39:54.790Z）；bucket：other 16,978、T-60 1,828、T-30 1,158、T-10 888、T-5 688
- 賠率狀態：ok 21,540 行、missing 0 行、missing_placeholder 0 行
- 新增投注：8 注（id 121–128，全部 provisional_fixed10_ev8_t5_2026-12-23、每注固定 $10、嚴格 T-5 內入帳；PLA 8 注、WIN 0 注；R2、R4、R5 無入帳；2 贏 6 輸，盈虧 $+143.50）
- 新增異常：0（修正紀錄仍為已知 119 筆，全部 missing_placeholder、修正值 null）
- 紙上帳戶：結餘 $899.50、可用 $899.50、已結算 128 注（17 贏 111 輸）、待結算 0；總盈虧 $-100.50（樣本仍細，未證明可盈利）
- 主力模型：stack-prior-0.14-0.78-2026-12-20-main（文獻先驗，未驗證）；賠率守衛：odds-guard-2026-12-22-v1，版本無變動

## 品質檢查（全部通過）
- snapshot ids unique & contiguous increment vs watermark：PASS（21540 rows id 101285-122824）
- no oddsValue >=999 or <=0：PASS（violations 0）
- oddsRaw>=999 => missing_placeholder & oddsValue null：PASS（0 placeholder rows, violations 0）
- invalid/missing odds carry null oddsValue (never enter EV)：PASS（0 non-ok rows, all oddsValue null: True）
- new bets valid odds (invalid odds not in EV)：PASS（8 bets）
- bets entered before off, strict T-5：PASS（minutesBeforeOff 0.1-4.1）
- bets fixed $10 & EV>=+8%：PASS（min EV 10.5730%）
- modelVersion unchanged：PASS（stack-prior-0.14-0.78-2026-12-20-main）
- guardVersion unchanged：PASS（odds-guard-2026-12-22-v1）
- bankroll reconciles with ledger counts：PASS（756 + (143.5) = 899.5; settled 128; pending 0）
- corrections unchanged 119 resolved：PASS（119）
- next watermarks after successful push：snap 122824 bet 128

## T-5 影子對照（8 場新增，只記錄不改入帳）
- 平均 Log Loss（越低越準）：正式 1.9651、純市場 1.8805、影子估計版 1.8564；8 場樣本仍細，不作結論
- 累計 28 場平均 Log Loss：正式 2.1583、純市場 2.1259、影子估計版 2.1209（仍遠低於預定 200 場首估門檻）
- 定義同之前一樣未修正（並頭只計第一匹 winnerNo、凍結後退出馬留凍結概率當 y=0；用戶 2026-12-25 決定暫唔修、照舊運作），數字只並列唔直接分高下
- 影子 EV>=+8% 假設入帳：0 匹（shadowWouldEnter 全場合計）
- 獨一前領：8 場 frontCount 全部 0，無獨一前領馬
- 逐匹明細見 daily/2026-12-27/shadow_records.csv（119 行）

## 本包內容
- daily/2026-12-27/：daily_report.md、odds_snapshots.csv（完整檔，本地保留，見下分檔說明）、odds_snapshots_part01–04.csv、value_candidates.csv（8 注已入帳候選）、anomalies.csv（零新增，只有表頭）、ledger_delta.csv、model_status.json、shadow_records.csv
- latest/manifest.json、latest/daily_report.md、latest/model_status.json、audit/checksums.sha256、audit/change_log.csv 已更新；原始舊檔不覆寫，audit/corrections.csv 無新增
- 匯出方式：exportHandoff 唯讀分頁（sinceSnapshotId=101284、sinceBetId=120，5 頁攞齊，hasMore 皆 false），未呼叫 refresh，未改模型/T-5/注碼/帳本

## 推送分檔說明（odds_snapshots）
- 完整 odds_snapshots.csv（21,540 行，SHA-256 4e8540efe7e659f2e852c8da669b3e36f6597d862cda057094e06a99757c8463）保留本地不推送，避免超過 GitHub MCP push 單次請求上限（2026-12-23 實測單檔 5.4MB 被拒 HTTP 413）。
- repo 內改放 4 個 part 檔（各含表頭、每檔最多 6,336 行）：
- odds_snapshots_part01.csv（6,336 行，id 101285–107620）
- odds_snapshots_part02.csv（6,336 行，id 107621–113956）
- odds_snapshots_part03.csv（6,336 行，id 113957–120292）
- odds_snapshots_part04.csv（2,532 行，id 120293–122824）
- 合併方式：保留 part01 表頭，依序接上其餘 part 去表頭內容，即還原完整檔（已驗證逐行一致）。
- 因總量大，推送分多次進行，latest/manifest 等索引檔最後一批先推；全部推完先更新 watermark。
