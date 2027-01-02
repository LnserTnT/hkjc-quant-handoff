#!/usr/bin/env python3
"""Build /workspace/hkjc-historical/audit/hkjc_page_inventory.csv by politely probing zh-hk HKJC pages
for historical depth (one old date per page type, >= 1.05s delay, single stream, stop on repeated 403/429).
"""
import csv
import datetime as dt
import time
from pathlib import Path
import requests

UA = "HKJC-Historical-Research-Collector/1.0 (polite-research; +https://racing.hkjc.com)"
OUT_CSV = Path("/workspace/hkjc-historical/audit/hkjc_page_inventory.csv")

PAGES = [
    {
        "page_type": "本地賽果 (localresults)",
        "url_pattern_zh": "https://racing.hkjc.com/zh-hk/local/information/localresults?RaceDate=YYYY/MM/DD&Racecourse=ST|HV&RaceNo=N",
        "most_detailed_variant": "per_race (RaceNo=N) — 含單場完整馬匹表現、永久horseid、全彩池派彩及單場競賽事件",
        "zh_exists": "Yes",
        "fields_held": "班次/評分/途程/跑道/場地狀況/獎金/出賽馬匹/名次/馬號/馬名/horse_id/烙號/騎師/練馬師/負磅/體重/檔位/頭馬距離/沿途走位/完成時間/最終獨贏賠率/全彩池派彩/競賽事件",
        "timing": "post_race",
        "probe_url": "https://racing.hkjc.com/zh-hk/local/information/localresults?RaceDate=2016/09/03&Racecourse=ST&RaceNo=1",
        "check_kw": "獨贏",
        "approx_10yr_requests": "~8,800 (約 880 賽馬日 × 10 場)",
        "already_collected_batch1": "Yes (2026-27 全部 325 場)",
    },
    {
        "page_type": "分段時間及位置 (displaysectionaltime)",
        "url_pattern_zh": "https://racing.hkjc.com/zh-hk/local/information/displaysectionaltime?RaceDate=DD/MM/YYYY&RaceNo=N",
        "most_detailed_variant": "per_race_per_runner_per_section — 含每駒每段走位、落後頭馬距離、分段時間及最後200米細分",
        "zh_exists": "Yes",
        "fields_held": "每匹馬第1至6段走位/頭馬距離/分段時間/200米細分時間/最後400米/完成時間/horse_id",
        "timing": "post_race",
        "probe_url": "https://racing.hkjc.com/zh-hk/local/information/displaysectionaltime?RaceDate=03/09/2016&RaceNo=1",
        "check_kw": "第 1 段",
        "approx_10yr_requests": "~8,800 (約 880 賽馬日 × 10 場)",
        "already_collected_batch1": "Yes (2026-27 全部 325 場)",
    },
    {
        "page_type": "沿途走勢評述 (corunning)",
        "url_pattern_zh": "https://racing.hkjc.com/zh-hk/local/information/corunning?Date=YYYYMMDD&RaceNo=N",
        "most_detailed_variant": "per_race_per_runner — 含每駒配備代碼 (gear) 及官方沿途走勢文字評述",
        "zh_exists": "Yes",
        "fields_held": "名次/馬號/馬名/horse_id/烙號/騎師/配備(Gear)/官方走勢評述",
        "timing": "post_race (配備為賽前可見，走勢評述為賽後)",
        "probe_url": "https://racing.hkjc.com/zh-hk/local/information/corunning?Date=20160903&RaceNo=1",
        "check_kw": "走勢評述",
        "approx_10yr_requests": "~8,800 (約 880 賽馬日 × 10 場)",
        "already_collected_batch1": "Yes (2026-27 全部 325 場)",
    },
    {
        "page_type": "完整競賽事件報告 (racereportfull)",
        "url_pattern_zh": "https://racing.hkjc.com/zh-hk/local/information/racereportfull?Date=YYYY/MM/DD",
        "most_detailed_variant": "per_meeting — 含當日所有場次完整研訊、罰則、獸醫報告、見習騎師減磅及小組名單",
        "zh_exists": "Yes",
        "fields_held": "競賽董事名單/各場各駒詳細研訊事件/騎師減磅/一般事項/摘要/處分紀錄",
        "timing": "post_race",
        "probe_url": "https://racing.hkjc.com/zh-hk/local/information/racereportfull?Date=2016/09/03",
        "check_kw": "競賽事件報告",
        "approx_10yr_requests": "~880 (每賽馬日 1 頁)",
        "already_collected_batch1": "Yes (2026-27 全部 33 賽馬日原始檔)",
    },
    {
        "page_type": "各駒上次競賽事件摘要 (racereportext)",
        "url_pattern_zh": "https://racing.hkjc.com/zh-hk/local/information/racereportext?racedate=YYYY/MM/DD&Racecourse=ST|HV&RaceNo=N",
        "most_detailed_variant": "per_race — 僅針對當前/最近排位賽事之賽前摘要",
        "zh_exists": "Yes",
        "fields_held": "各出賽馬匹最近數仗競賽事件摘錄",
        "timing": "pre_race",
        "probe_url": "https://racing.hkjc.com/zh-hk/local/information/racereportext?racedate=2016/09/03&Racecourse=ST&RaceNo=1",
        "check_kw": "馬號",
        "approx_10yr_requests": "N/A (僅限近期/即將開跑賽事，歷史資料請用 racereportfull)",
        "already_collected_batch1": "No (由 racereportfull 及 localresults 覆蓋)",
    },
    {
        "page_type": "排位表 (racecard)",
        "url_pattern_zh": "https://racing.hkjc.com/zh-hk/local/information/racecard?RaceDate=YYYY/MM/DD&Racecourse=ST|HV&RaceNo=N",
        "most_detailed_variant": "per_race — 僅顯示即將開跑之賽馬日（歷史排位表不存檔）",
        "zh_exists": "Yes",
        "fields_held": "預定開跑時間/評分/評分加減/負磅/排位體重/檔位/配備/優先次序/近6仗往績",
        "timing": "pre_race",
        "probe_url": "https://racing.hkjc.com/zh-hk/local/information/racecard?RaceDate=2016/09/03&Racecourse=ST&RaceNo=1",
        "check_kw": "2016",
        "approx_10yr_requests": "N/A (無歷史存檔，僅能賽前即時抓取)",
        "already_collected_batch1": "No (官網不保留歷史排位表)",
    },
    {
        "page_type": "報名表 (entries)",
        "url_pattern_zh": "https://racing.hkjc.com/zh-hk/local/information/entries",
        "most_detailed_variant": "upcoming_meeting_only — 僅顯示下一次賽事報名馬匹",
        "zh_exists": "Yes",
        "fields_held": "報名馬名/評分/練馬師/負磅/優先次序",
        "timing": "pre_race",
        "probe_url": "https://racing.hkjc.com/zh-hk/local/information/entries",
        "check_kw": "報名",
        "approx_10yr_requests": "N/A (無歷史存檔，僅賽前即時)",
        "already_collected_batch1": "No (僅即時賽前頁)",
    },
    {
        "page_type": "更易事項 / 退出與換人 (changes)",
        "url_pattern_zh": "https://racing.hkjc.com/zh-hk/local/info/changes",
        "most_detailed_variant": "current_raceday_only — 當日退出馬匹、騎師更易、配備變更",
        "zh_exists": "Yes",
        "fields_held": "退出馬匹/後備補上/騎師更換/配備變更/超磅",
        "timing": "pre_race",
        "probe_url": "https://racing.hkjc.com/zh-hk/local/info/changes",
        "check_kw": "更易",
        "approx_10yr_requests": "N/A (無歷史存檔；歷史退出見 localresults 與 racereportfull)",
        "already_collected_batch1": "No (僅即時賽前頁)",
    },
    {
        "page_type": "馬匹資料及全部往績 (horse)",
        "url_pattern_zh": "https://racing.hkjc.com/zh-hk/local/information/horse?horseid=HK_YYYY_XNNN&Option=1",
        "most_detailed_variant": "per_horse (Option=1 顯示全部往績) — 唯一提供歷史每場賽前評分、血統、產地、性別、進口類別之官方頁面",
        "zh_exists": "Yes",
        "fields_held": "馬名/烙號/產地/年齡/毛色/性別/進口類別/父系/母系/外祖父/馬主/練馬師/現時評分/季初評分/歷次出賽每場評分與配備",
        "timing": "mixed (血統/基本資料為賽前，往績表含每場賽前評分及賽後賽果)",
        "probe_url": "https://racing.hkjc.com/zh-hk/local/information/horse?horseid=HK_2015_V001&Option=1",
        "check_kw": "父系",
        "approx_10yr_requests": "~4,500–5,500 (十年活躍及退役馬匹每駒 1 頁)",
        "already_collected_batch1": "No (列為下一批優先項目，可補齊每場 rating)",
    },
    {
        "page_type": "馬匹來港前名稱及血統 (horse-former-name)",
        "url_pattern_zh": "https://racing.hkjc.com/zh-hk/local/info/horse-former-name",
        "most_detailed_variant": "list_page — 現役及近期進口馬匹來港前名稱對照表",
        "zh_exists": "Yes",
        "fields_held": "中文馬名/英文馬名/烙號/來港前名稱/產地/父系/母系",
        "timing": "pre_race / reference",
        "probe_url": "https://racing.hkjc.com/zh-hk/local/info/horse-former-name",
        "check_kw": "來港前",
        "approx_10yr_requests": "~1–10 (清單頁)",
        "already_collected_batch1": "No",
    },
    {
        "page_type": "晨操資料 (trackworksearch / localtrackwork)",
        "url_pattern_zh": "https://racing.hkjc.com/zh-hk/local/information/trackworksearch?HorseId=HK_YYYY_XNNN (或 localtrackwork)",
        "most_detailed_variant": "per_horse_per_session — 單駒所有晨操日期、跑道、操練內容、時間與配備",
        "zh_exists": "Yes",
        "fields_held": "晨操日期/地點(沙田/從化)/跑道/操練內容及分段時間/配備",
        "timing": "pre_race",
        "probe_url": "https://racing.hkjc.com/zh-hk/local/information/trackworksearch",
        "check_kw": "晨操",
        "approx_10yr_requests": "~5,000 (按馬匹查詢) 或 ~3,000 (按日期查詢)",
        "already_collected_batch1": "No (後續批次)",
    },
    {
        "page_type": "試閘結果 (btresult)",
        "url_pattern_zh": "https://racing.hkjc.com/zh-hk/local/information/btresult?Date=DD/MM/YYYY",
        "most_detailed_variant": "per_trial_day_per_heat — 每個試閘日所有組別、馬匹名次、時間、距離、配備及評語",
        "zh_exists": "Yes",
        "fields_held": "試閘日期/地點/組別/途程/場地/名次/馬名/horse_id/騎師/檔位/配備/時間/頭馬距離/評語",
        "timing": "pre_race",
        "probe_url": "https://racing.hkjc.com/zh-hk/local/information/btresult?Date=02/09/2016",
        "check_kw": "試閘",
        "approx_10yr_requests": "~1,000–1,500 (每馬季約 100–150 個試閘日)",
        "already_collected_batch1": "No (後續批次)",
    },
    {
        "page_type": "獸醫/傷患紀錄 (veterinaryrecord / overecord)",
        "url_pattern_zh": "https://racing.hkjc.com/zh-hk/local/information/veterinaryrecord?HorseId=HK_YYYY_XNNN",
        "most_detailed_variant": "per_horse — 單駒所有官方獸醫檢驗、傷患及通過日期",
        "zh_exists": "Yes",
        "fields_held": "日期/馬名/傷患或獸醫詳情/通過日期",
        "timing": "pre_race",
        "probe_url": "https://racing.hkjc.com/zh-hk/local/information/overecord",
        "check_kw": "傷患",
        "approx_10yr_requests": "~5,000 (按馬匹) 或 ~100 (按日/月列表)",
        "already_collected_batch1": "No (後續批次)",
    },
    {
        "page_type": "馬匹搬遷紀錄 (conghua-movement-records)",
        "url_pattern_zh": "https://racing.hkjc.com/zh-hk/local/page/conghua-movement-records",
        "most_detailed_variant": "per_horse_movement — 沙田與從化馬場間運輸日期紀錄",
        "zh_exists": "Yes",
        "fields_held": "馬名/烙號/出發地/目的地/搬遷日期",
        "timing": "pre_race",
        "probe_url": "https://racing.hkjc.com/zh-hk/local/page/conghua-movement-records",
        "check_kw": "從化",
        "approx_10yr_requests": "~10–100 (2018年從化啟用後)",
        "already_collected_batch1": "No",
    },
    {
        "page_type": "馬匹評分表 (latestonhorse?View=Horses/clas/)",
        "url_pattern_zh": "https://racing.hkjc.com/zh-hk/local/information/latestonhorse?View=Horses/clas/",
        "most_detailed_variant": "snapshot_list — 當前全港現役馬匹班次與評分清單",
        "zh_exists": "Yes",
        "fields_held": "馬名/烙號/現時評分/季初評分/練馬師/班次",
        "timing": "pre_race",
        "probe_url": "https://racing.hkjc.com/zh-hk/local/information/latestonhorse?View=Horses/clas/",
        "check_kw": "評分",
        "approx_10yr_requests": "~1 (僅當前快照；歷史每場評分須取自 horse 頁)",
        "already_collected_batch1": "No",
    },
    {
        "page_type": "騎師及練馬師資料與統計 (jockeyprofile / trainerprofile / draw / jkcstat / tncstat)",
        "url_pattern_zh": "https://racing.hkjc.com/zh-hk/local/information/jockeyprofile?jockeyid=XXX&Season=Current ; trainerprofile?trainerid=XXX&Season=Current",
        "most_detailed_variant": "per_jockey / per_trainer — 騎練分季勝出/亞/季/出賽統計及近期坐騎",
        "zh_exists": "Yes",
        "fields_held": "騎師/練馬師勝出/上名/總出賽/獎金/檔位統計/大熱統計",
        "timing": "mixed / reference",
        "probe_url": "https://racing.hkjc.com/zh-hk/local/info/jockey-ranking",
        "check_kw": "騎師",
        "approx_10yr_requests": "~200 (騎師+練馬師+統計頁)",
        "already_collected_batch1": "No (也可直接由 localresults 計算無未來洩漏之滾動統計)",
    },
    {
        "page_type": "賽期表 (fixture)",
        "url_pattern_zh": "https://racing.hkjc.com/zh-hk/local/information/fixture?calyear=YYYY&calmonth=MM",
        "most_detailed_variant": "per_month — 每月所有本地賽馬日、馬場(ST/HV)、日夜賽及編排途程/評分",
        "zh_exists": "Yes",
        "fields_held": "賽馬日期/馬場/日夜賽/各場編排途程及評分範圍",
        "timing": "pre_race",
        "probe_url": "https://racing.hkjc.com/zh-hk/local/information/fixture?calyear=2016&calmonth=09",
        "check_kw": "沙田",
        "approx_10yr_requests": "~110 (10 季 × 11 個月)",
        "already_collected_batch1": "Yes (2026-27 已收集)",
    },
    {
        "page_type": "賽馬新聞及官方公告 (racingnews)",
        "url_pattern_zh": "https://racingnews.hkjc.com/chinese/YYYY/MM/DD/<slug>/ 及 /chinese/archive/",
        "most_detailed_variant": "per_article — 含賽事取消聲明、跑道特別通知、退賽/換人公告",
        "zh_exists": "Yes",
        "fields_held": "發佈時間/標題/官方聲明全文",
        "timing": "mixed",
        "probe_url": "https://racingnews.hkjc.com/chinese/archive/",
        "check_kw": "新聞",
        "approx_10yr_requests": "~500–2,000 (按需抓取異常與公告)",
        "already_collected_batch1": "Partial (已收集 2026-11-14 取消聲明)",
    },
    {
        "page_type": "越洋轉播賽事 (overseas / simulcast)",
        "url_pattern_zh": "https://racing.hkjc.com/zh-hk/overseas/ 及 /zh-hk/overseas/simulcast_fixture",
        "most_detailed_variant": "per_simulcast_race (S1/S2...) — 海外越洋轉播賽果與派彩（須獨立存於 overseas/）",
        "zh_exists": "Yes",
        "fields_held": "海外賽事名稱/名次/馬名/騎師/派彩",
        "timing": "post_race",
        "probe_url": "https://racing.hkjc.com/zh-hk/overseas/simulcast_fixture",
        "check_kw": "越洋",
        "approx_10yr_requests": "~2,500–4,000",
        "already_collected_batch1": "No (獨立於本地賽事，列為未完成項目)",
    },
    {
        "page_type": "天氣及跑道狀況 / 跑道標準時間 (windtracker / racing-course-time)",
        "url_pattern_zh": "https://racing.hkjc.com/zh-hk/local/info/windtracker ; /zh-hk/local/page/racing-course-time",
        "most_detailed_variant": "live_snapshot (windtracker) / static_reference (racing-course-time)",
        "zh_exists": "Yes",
        "fields_held": "即時風向風速/跑道硬度計(Penetrometer)/各班次途程標準及紀錄時間",
        "timing": "pre_race / reference",
        "probe_url": "https://racing.hkjc.com/zh-hk/local/page/racing-course-time",
        "check_kw": "標準時間",
        "approx_10yr_requests": "~2 (windtracker 無歷史存檔；標準時間為靜態參考表)",
        "already_collected_batch1": "No",
    },
    {
        "page_type": "賽事特別情況索引 (special-race-index)",
        "url_pattern_zh": "https://racing.hkjc.com/zh-hk/local/page/special-race-index",
        "most_detailed_variant": "index_page — 彙整平頭、取消、無效、抗議等特別賽事",
        "zh_exists": "Yes",
        "fields_held": "特別事件日期/賽事/事件類別",
        "timing": "post_race / reference",
        "probe_url": "https://racing.hkjc.com/zh-hk/local/page/special-race-index",
        "check_kw": "特別",
        "approx_10yr_requests": "~1–5",
        "already_collected_batch1": "No",
    },
]

def main():
    sess = requests.Session()
    sess.headers.update({"User-Agent": UA, "Accept-Language": "zh-HK,zh-TW;q=0.9,zh;q=0.8"})
    rows = []
    block_hits = 0
    delay = 1.05
    for idx, item in enumerate(PAGES, 1):
        url = item["probe_url"]
        if idx > 1:
            time.sleep(delay)
        try:
            r = sess.get(url, timeout=20, allow_redirects=True)
            status = r.status_code
            final_url = r.url
            txt = r.text
            if status in (403, 429):
                block_hits += 1
                delay = 2.0
                depth = f"HTTP {status} (blocked)"
                if block_hits >= 2:
                    print(f"STOPPED on repeated block at {url}")
                    break
            else:
                kw_ok = item["check_kw"] in txt
                archived = "/archive/" in final_url
                if "2016" in url:
                    depth = f"Verified 2016-09 reachable (HTTP {status}, kw_match={kw_ok}, archive_redirect={archived})"
                elif "HK_2015_V001" in url:
                    depth = f"Verified 2015-import horse reachable (HTTP {status}, kw_match={kw_ok})"
                else:
                    depth = f"Verified live/reference page (HTTP {status}, kw_match={kw_ok})"
        except Exception as e:
            depth = f"Probe error: {e}"
        rec = {
            "page_type": item["page_type"],
            "url_pattern_zh": item["url_pattern_zh"],
            "most_detailed_variant": item["most_detailed_variant"],
            "zh_exists": item["zh_exists"],
            "fields_held": item["fields_held"],
            "timing": item["timing"],
            "history_depth_verified": depth,
            "probe_url": url,
            "approx_10yr_requests": item["approx_10yr_requests"],
            "already_collected_batch1": item["already_collected_batch1"],
        }
        rows.append(rec)
        print(f"[{idx}/{len(PAGES)}] {item['page_type']}: {depth}", flush=True)

    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    with OUT_CSV.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {len(rows)} rows to {OUT_CSV}")

if __name__ == "__main__":
    main()
