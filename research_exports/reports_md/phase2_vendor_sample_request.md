# Renavon／HKJC Guru 樣本索取 — 聯絡核實與電郵草稿

- 版本：v0.1，2026-12-21
- 狀態：**草稿，未寄出。寄出前需用戶批准。** A 決定暫時唔購買，只索取免費／最小成本試用樣本核實。
- 供應商聲稱（未獨立核實）：獨贏／位置賠率變動由 2021-12-08 起、其他池由 2024-10-01 起、每行一次變動含 snapshot_timestamp、訂閱包滾動 24 個月、深歷史 archive 一次性購買、賠率表約 12.99 億行（見 `../phase1/sources/academic-thirdparty.md` 第 3.2 節）。

## 1. 聯絡方式核實（2026-12-21 查閱）

| 項目 | 證據 |
|---|---|
| 公司 | Data Guru, LLC（Renavon 條款頁自述） |
| 一般聯絡電郵 | `contact@renavon.com`（條款頁 Contact Us 及 Pricing 頁，https://renavon.com/terms ） |
| 授權洽談電郵 | `guy@renavon.com`（條款頁 Resale and Redistribution 一節，https://renavon.com/terms ） |
| 賠率數據頁 | https://renavon.com/data/hong-kong-horse-racing-odds |
| 條款頁 | https://renavon.com/terms |
| 免費樣本 | 供應商聲稱每個數據集有免費樣本／樣本預覽（Pricing 頁）；實際樣本內容同覆蓋未下載核實 |

條款頁要點（供應商自述，購買時以正式條款為準）：

- 數據由公開香港來源收集（包括 HKJC 網站）；供應商聲稱唔再分發專有或授權第三方 feed，對底層公開資訊唔主張權利，收費係收集／清洗／託管。
- 訂閱期間（一次性匯出則永久，限該次購買數據）授權商業使用，包括內部分析、模型訓練、研究、衍生產品。
- 標準訂閱唔包括轉售／再分發原始數據；需另行書面商業授權。
- 數據「AS IS」提供，用戶自行評估適用性同合規（包括博彩相關法規）。
- 供應商明言與 HKJC 無隸屬／背書關係。

注意：供應商授權唔等於 HKJC 授權。佢自述由 HKJC 網站收集，授權鏈（HKJC 版權頁要求書面許可）要喺購買前問清楚，唔可以假設買咗就冇法律風險。

## 2. 索取樣本電郵草稿（未寄出）

> 收件：contact@renavon.com（授權問題可 cc guy@renavon.com）
> 主旨：Sample request — HKJC odds movements archive (2021-12 onwards) for private research evaluation
>
> Hello Renavon team,
>
> I am evaluating your HKJC odds movements dataset for a private quantitative research project on Hong Kong racing market calibration. The work is paper-trading research only — no real-money betting, no redistribution of raw data.
>
> Before considering the archive purchase, I would like to verify the data with a free or minimal-cost sample, and confirm the following:
>
> 1. Does the dataset contain genuine per-change odds records (one row per odds change), rather than periodic snapshots?
> 2. Does each row carry the original timestamp, and what exactly does `snapshot_timestamp` represent (HKJC publication time, your poll time, or delivery time)? In which timezone is it stored?
> 3. What is the coverage by year for 2022, 2023, 2024 and 2025 (meetings and races covered vs total held)?
> 4. What is the update density in the final 30 minutes before each race, by year?
> 5. For a typical race, are there records close enough to T-30, T-10 and T-5 minutes before the scheduled off to reconstruct odds at those points? How close, typically?
> 6. Which race days and which runners are missing, and what proportion do they represent? (Your site mentions 18 race days with no odds — could you share that list?)
> 7. Does the dataset include win-pool investment amounts (pool totals or per-runner amounts), or odds only? If pool data exists, from what date?
> 8. May the data be used for private research, model training and paper-trading backtests under the standard terms?
> 9. May purchased raw data be retained long-term after the subscription ends?
> 10. After purchase, may we continue using data already saved, including derived model parameters trained on it?
>
> For the sample itself, a small extract would be ideal: for example, all WIN and PLACE odds movements for two or three complete race meetings (one from 2022, one from 2024, one from 2025), with the full column set, so we can check timestamp density, runner completeness and odds conventions against official results.
>
> Two further questions:
>
> - What is the odds convention (decimal including stake, or dividend per HK$10)?
> - Your terms state the data is collected from publicly published sources including the HKJC website. Can you clarify the licensing basis for collecting and reselling this data, given HKJC's copyright notice requires prior written permission for reuse?
>
> Thank you for your time.
>
> ［姓名／聯絡方式待用戶填寫］

草稿涵蓋 A 十條問題，另加賠率口徑同授權鏈兩問。**未寄出**；寄出前需用戶批准、填寫身份資料。

## 3. 樣本到手後核實清單（預先定，唔好到時先諗）

- 逐場同官方賽果對照：場次、馬匹、最終賠率 vs 官方派彩關係。
- 時間戳密度：最後 30 分鐘每場記錄數、T-30／T-10／T-5 最近記錄距離分佈。
- 覆蓋率：逐年賽日／場次／馬匹缺失比例，同供應商聲稱對照。
- 格式：欄位字典、組合編碼、賠率口徑、時區。
- 儲存成本：全表約 12.99 億行（供應商聲稱），只買 WIN／PLACE 子集嘅行數同容量要供應商確認，唔好買全池。
- 授權書面確認：研究／模型訓練／紙上回測、長期保存、訂閱完結後繼續使用、衍生參數權利。

## 4. 未核實事項

- 供應商覆蓋、密度、缺口清單全部未下載核實。
- 免費樣本實際內容（是否只含近期賽事、欄位是否齊全）。
- 價格（archive US$499 等）為調查當日頁面標示，可能變動。
- 授權鏈法律效力——供應商回覆唔代替法律意見。
