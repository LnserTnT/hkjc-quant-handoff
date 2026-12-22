# 測試證據 2026-12-22

- 測試程式：server/src/oddsGuard.test.ts（賽馬空間內部，守衛版本 odds-guard-2026-12-22-v1）
- 執行指令：bun test server/src/oddsGuard.test.ts
- 原始輸出摘要：10 pass / 0 fail / 84 expect() calls
- 覆蓋：odds>=999、odds<=0、NULL/空/非數字 => odds_value=NULL、EV=NULL、T-5 入帳資格 false；有效賠率正常；配搭 999 被剔除
- 正式環境部署識別：守衛 odds-guard-2026-12-22-v1；交接 repo commit b6591b8（handoff 2026-12-22-002）；匯出層 exportHandoff 2026-12-22 19:06 HKT 正式實測
- 守衛實際執行結果：清洗後價值組 119→0；真賠率開出後價值組 25（首選 PLA 4.30 EV +61.4%）；快照 864 行 ok432/missing313/missing_placeholder119；修正紀錄 119 行逐行 ID；帳本 $1,134/56/0 不變
- 無敏感憑證或私人環境資訊提交
