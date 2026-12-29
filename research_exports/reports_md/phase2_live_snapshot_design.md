# 前瞻賠率快照設計（Track C）

- 版本：v0.1，2026-12-21
- 目的：由即日起不可修改地記錄 HKJC 即時賠率，補歷史 T-60／T-30／T-10／T-5 快照缺口（官方無歷史存檔，見 `../phase1/sources/official-hkjc.md`）。
- 現有基礎：賽馬日有用時段每 3 分鐘更新、開跑前 5 分鐘入帳窗口、失敗退避（見 `~/memory/topics/horse-racing.md`）。本設計在現有更新上加 append-only 快照表，唔改入帳邏輯。
- 前置條件：快照記錄屬系統性擷取 HKJC 數據，授權狀態見 `authorization_status.md`；未確認許可前，設計只作規格，唔擴大擷取頻率。

## 1. 快照表結構 `odds_snapshots`

一行 = 一次擷取入面，一個彩池、一個組合（獨贏／位置為一匹馬）嘅賠率。

| 欄位 | 類型 | 定義 |
|---|---|---|
| `snapshot_id` | UUID / 自增 | 主鍵 |
| `race_id` | text | `YYYY-MM-DD_ST\|HV_R{n}`，同歷史庫一致 |
| `meeting_date` | date | 賽日（HKT） |
| `venue_code` | text | ST / HV |
| `race_no` | int | 場次 |
| `horse_id` | text | 官方 Horse ID（`HK_YYYY_XXXX`）；未對照到時用品牌編號並標 `horse_id_status=brand_only`，唔好用馬名做鍵 |
| `horse_no` | int | 馬號（組合識別輔助） |
| `combination` | text | 組合原文（獨贏／位置為馬號；連贏等為 `01-02` 形式），保留原始格式 |
| `pool` | text | WIN / PLACE / QUINELLA / QUINELLA_PLACE / …（pool_code 對照表另建） |
| `odds_value` | decimal | 當時賠率（十進制、包本金口徑須核實後寫入數據字典；原始顯示值另存 `odds_raw`） |
| `odds_raw` | text | 來源原始顯示字串，唔經換算 |
| `odds_timestamp_utc` | timestamptz | 來源公布時間（如來源有提供）；冇就 NULL，唔好用擷取時間冒充 |
| `captured_at_utc` | timestamptz | 我哋實際擷取完成時間（ISO 8601 UTC） |
| `captured_at_hkt` | timestamptz / text | 同一時刻 Asia/Hong_Kong 表示，方便人工檢查 |
| `scheduled_off_time_utc` | timestamptz | 預定開跑時間（擷取當刻版本；改期另行記錄，唔覆寫舊行） |
| `actual_off_time_utc` | timestamptz NULL | 實際開跑時間，可核實先填；事後補填須用獨立 `race_events` 表記錄，唔回寫快照行 |
| `time_to_off_sec` | int | `scheduled_off_time - captured_at` 秒數（負數 = 已過預定開跑） |
| `snapshot_source` | text | 來源標識（如 `hkjc_live_odds`）+ 來源版本 |
| `source_url` | text | 擷取 URL（或 endpoint 標識） |
| `capture_latency_ms` | int | 由發出請求到擷取完成毫秒 |
| `data_status` | text | `ok` / `missing` / `stale` / `partial` / `fetch_failed`（見第 4 節） |
| `model_version` | text | 擷取當刻主力模型版本（如 `stack-prior-0.14-0.78-2026-12-20-main`） |
| `capture_batch_id` | UUID | 同一次更新 tick 嘅所有行共用，方便審計邊次更新入咗邊啲 |
| `raw_payload_hash` | text | 原始回應 SHA-256；原始檔另存，唔入表 |

## 2. Append-only 與冪等

- **只准 INSERT**：快照行一經寫入唔准 UPDATE／DELETE；更正用新行 + `supersedes_snapshot_id` 指向舊行，舊行保留。資料庫層面撤銷應用帳戶嘅 UPDATE／DELETE 權限（或用觸發器阻擋），唔靠程式自律。
- **冪等鍵**：`UNIQUE (race_id, pool, combination, capture_batch_id)`——同一 tick 重跑唔會重複入行。另加內容指紋 `UNIQUE (race_id, pool, combination, captured_at_utc, odds_value)` 防同一時刻重複寫入；衝突時跳過並記錄，唔覆寫。
- **原始回應保留**：每次 tick 嘅原始回應存檔（檔名含 batch_id），hash 入表；解析出錯可以由原始檔重建，唔使重新擷取。
- **時間紀律**：所有時間存 UTC，另提供 HKT 欄位；`captured_at` 用擷取完成時間，唔用排程時間；時鐘來源同漂移檢查寫入運維記錄（未核實項：現有空間 tick 時間精度）。

## 3. 記錄時點設計

現有更新：賽馬日有用時段（首場前 3 小時至尾場後 2 小時／待結算完成）每 3 分鐘一次。快照寫入規則：

- 每個 tick，對所有未開跑場次嘅 WIN／PLACE（第一階段；其他池之後先加）逐匹寫一行，唔只存最後一次。
- **目標時點標記**：每行按 `time_to_off_sec` 標 `target_bucket`：最接近 T-60（±90 秒）、T-30、T-10、T-5 嘅 tick 標為該目標點；其餘標 `interval_3min`。分析時用目標點行，唔使事後估邊行係 T-30。
- **保證窗口內有 tick**：3 分鐘排程對齊要逐場核對 T-5 窗口內至少一 tick（現有系統已做）；T-60／T-30／T-10 同理，排程對齊檢查擴展到四個目標點，缺 tick 嘅場次喺賽後完整性報告列明。
- **開跑後**：過預定開跑時間後唔再寫該場快照（`time_to_off_sec < -120` 停止）；最後一行標 `is_last_pre_off` 候選，但「最終賠率」定義要等官方口徑核實，唔好自行宣稱。
- **非賽馬日**：唔寫快照；中午更新只載入下一賽事排位。

## 4. 缺失／過期標示

| 情況 | 處理 |
|---|---|
| tick 擷取失敗（403／逾時／斷線） | 寫一行 `data_status=fetch_failed` 嘅批次記錄（唔逐匹寫假行），記錯誤類型同 HTTP 狀態；唔用上一個 tick 嘅賠率填充 |
| 某匹馬賠率缺失／停售 | 該行 `odds_value=NULL, data_status=missing`，保留行，唔刪 |
| 賠率同上一個 tick 完全相同且來源時間未更新 | `data_status=stale`（可能係真冇變，亦可能係來源未更新，兩者分唔開時如實標） |
| 部分場次成功、部分失敗 | 成功行 `ok`，失敗場次批次記錄 `partial`，完整性報告逐場列 |
| 連續失敗退避 | 退避期間嘅缺口喺完整性報告以「缺 tick 數」呈現，唔事後補寫 |

原則：缺失就係缺失。唔插值、唔前填（forward-fill）入原始表；分析層如需填充，喺衍生表做並標明方法。

## 5. 儲存量估算（假設明示）

假設：每年約 800 場（估算，見 `build_plan_capacity.md`）、每場平均 12 匹、WIN+PLACE 兩池、每場由 T-75 起每 3 分鐘一 tick 至開跑（約 26 tick）。

- 行數：800 場 × 12 匹 × 2 池 × 26 tick ≈ **50 萬行／年**。
- 每行約 200 bytes（連索引約 300 bytes）→ **約 100–150 MB／年**未壓縮；欄式壓縮（Parquet）約 15–30 MB／年。
- 原始回應存檔：每 tick 一份全日賠率回應，大小未實測（未核實）；以每份 200KB、每賽日約 160 tick、88 賽日估算 ≈ 2.8 GB／年，壓縮後約三至五分一。呢個係粗估，實作前要量度真實回應大小再定保留政策（例如原始檔只保留 2 年、快照表永久）。
- 若日後加連贏／位置Q（每場 66 個組合）：行數約增 5.5 倍，約 275 萬行／年，仍屬可管理規模，但第一階段唔做。

## 6. 未核實／待決定

- HKJC 即時賠率來源嘅公布時間欄位是否存在、賠率口徑（包唔包本金、每 $10 派彩定十進制）——實作前核實並寫入數據字典。
- 實際開跑時間來源（官方賽果頁冇開賽時間）；未核實前 `actual_off_time` 保持 NULL，分析用預定時間並標明。
- 快照記錄嘅授權基礎（見 `authorization_status.md`）：現有系統已每 3 分鐘擷取作即時顯示；系統性長期存檔係唔同用途，許可申請應涵蓋。
