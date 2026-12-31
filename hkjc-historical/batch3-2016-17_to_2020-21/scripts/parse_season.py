#!/usr/bin/env python3
"""Parse raw HKJC official zh-hk HTML pages into cleaned CSV + JSONL tables, schemas, and audit reports.
Reads ONLY from /workspace/hkjc-historical/raw/<season>/. Zero fabrication or inference.
"""
import argparse
import csv
import datetime as dt
import hashlib
import json
import re
import shutil
from collections import Counter
from pathlib import Path
from bs4 import BeautifulSoup

BASE_DIR = Path("/workspace/hkjc-historical")
HK_TZ = dt.timezone(dt.timedelta(hours=8))

def norm_txt(s) -> str:
    return re.sub(r"\s+", "", str(s or ""))

def clean(s) -> str:
    if s is None:
        return ""
    return re.sub(r"\s+", " ", str(s).replace("\xa0", " ")).strip()

def to_int(s):
    s = clean(s).replace(",", "")
    if not s or s in ("---", "-", "--"):
        return None
    try:
        return int(s)
    except ValueError:
        return None

def to_float(s):
    s = clean(s).replace(",", "").replace("$", "")
    if not s or s in ("---", "-", "--"):
        return None
    try:
        return float(s)
    except ValueError:
        return None

def load_raw_manifest(season: str) -> dict[str, dict]:
    p = BASE_DIR / "raw" / season / "raw_manifest.jsonl"
    idx = {}
    if not p.exists():
        return idx
    with p.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            idx[rec["local_path"]] = rec
    return idx

def parse_surface_and_rail_zh(course_raw: str):
    c = clean(course_raw)
    if not c:
        return None, None
    if "全天候" in c or "AWT" in c.upper():
        return "全天候跑道", c
    if "草地" in c:
        m = re.search(r"草地\s*-\s*(.+)", c)
        rail = clean(m.group(1)).strip('"') if m else None
        return "草地", rail
    return None, c

def parse_zh_localresults(html_path: Path, meta_rec: dict, season: str, date: str, venue: str, race_no: int):
    soup = BeautifulSoup(html_path.read_bytes(), "lxml")
    source_url = meta_rec.get("final_url") or meta_rec.get("source_url")
    fetched_at = meta_rec.get("fetched_at")

    race_tbl = None
    perf_tbl = None
    div_tbl = None
    inc_tbl = None
    for t in soup.find_all("table"):
        rows = t.find_all("tr")
        if not rows:
            continue
        r0_txt = " ".join(clean(c.get_text(" ")) for c in rows[0].find_all(["th", "td"]))
        if re.search(r"^第\s*\d+\s*場\s*\(\d+\)", r0_txt) and race_tbl is None:
            race_tbl = t
        elif "名次" in r0_txt and "馬號" in r0_txt and "騎師" in r0_txt and "練馬師" in r0_txt and perf_tbl is None:
            perf_tbl = t
        elif r0_txt.strip() == "派彩" and div_tbl is None:
            div_tbl = t
        elif "名次" in r0_txt and "馬號" in r0_txt and "競賽事件" in r0_txt and inc_tbl is None:
            inc_tbl = t

    if race_tbl is None and div_tbl is None:
        return None, [], [], [], None

    race_id = f"{date}_{venue}_R{race_no:02d}"
    season_race_index = None
    race_class = None
    distance_m = None
    rating_range = None
    race_name = None
    going = None
    course_raw = None
    surface = None
    rail = None
    prize_hkd = None
    race_times_raw = None
    race_sectionals_raw = None

    if race_tbl is not None:
        for tr in race_tbl.find_all("tr"):
            cells = [clean(c.get_text(" ")) for c in tr.find_all(["th", "td"])]
            if not cells:
                continue
            c0 = cells[0]
            m_idx = re.match(r"^第\s*\d+\s*場\s*\((\d+)\)", c0)
            if m_idx:
                season_race_index = int(m_idx.group(1))
                continue
            if "米" in c0 and " - " in c0 and race_class is None:
                parts = [p.strip() for p in c0.split(" - ")]
                if len(parts) >= 2:
                    race_class = parts[0]
                    dm = re.search(r"(\d{3,4})\s*米", parts[1])
                    if dm:
                        distance_m = int(dm.group(1))
                    if len(parts) >= 3:
                        rating_range = parts[2].strip("()")
            elif c0.startswith("HK$"):
                prize_hkd = to_int(c0.replace("HK$", ""))
            elif c0 and not c0.startswith("時間") and not c0.startswith("分段") and race_name is None and race_class is not None:
                race_name = c0
            for i, val in enumerate(cells):
                if "場地狀況" in val and i + 1 < len(cells):
                    going = cells[i + 1] or None
                elif "賽道" in val and i + 1 < len(cells):
                    course_raw = cells[i + 1] or None
                    surface, rail = parse_surface_and_rail_zh(course_raw)
                elif val.startswith("時間") and i + 1 < len(cells):
                    race_times_raw = " ".join(x for x in cells[i + 1:] if x) or None
                elif val.startswith("分段時間") and i + 1 < len(cells):
                    race_sectionals_raw = " ".join(x for x in cells[i + 1:] if x) or None

    runners = []
    if perf_tbl is not None:
        for tr in perf_tbl.find_all("tr")[1:]:
            tds = tr.find_all(["td", "th"])
            if len(tds) < 12:
                continue
            cells = [clean(c.get_text(" ")) for c in tds]
            pla_raw = cells[0]
            horse_no = to_int(cells[1])
            horse_cell_txt = cells[2]
            a_tag = tds[2].find("a", href=re.compile(r"horseid=", re.I))
            horse_id = None
            if a_tag:
                hm = re.search(r"horseid=([A-Z0-9_]+)", a_tag.get("href", ""), flags=re.I)
                if hm:
                    horse_id = hm.group(1)
            code_m = re.search(r"\(([A-Z]\d+)\)\s*$", horse_cell_txt)
            brand_code = code_m.group(1) if code_m else None
            horse_name_zh = re.sub(r"\s*\([A-Z]\d+\)\s*$", "", horse_cell_txt).strip() or None
            jockey_zh = cells[3] or None
            trainer_zh = cells[4] or None
            actual_wt = to_int(cells[5])
            declared_wt = to_int(cells[6])
            draw = to_int(cells[7])
            lbw = cells[8] if cells[8] not in ("", "---", "-") else None
            running_pos = cells[9] if cells[9] not in ("", "---", "-") else None
            finish_time = cells[10] if cells[10] not in ("", "---", "-") else None
            win_odds_final = to_float(cells[11])

            pm = re.match(r"^(\d+)", pla_raw)
            place_num = int(pm.group(1)) if pm else None
            is_dead_heat = ("平頭" in pla_raw) or ("DH" in pla_raw.upper())
            is_non_finisher = place_num is None

            runners.append({
                "season": season, "race_id": race_id, "date": date, "venue": venue, "race_no": race_no,
                "horse_no": horse_no, "horse_id": horse_id, "brand_code": brand_code,
                "horse_name_zh": horse_name_zh,
                "jockey_zh": jockey_zh, "trainer_zh": trainer_zh,
                "actual_wt_lbs": actual_wt, "declared_horse_wt_lbs": declared_wt, "draw": draw,
                "rating": None, "rating_missing_reason": "not_published_on_hkjc_localresults",
                "gear": None, "gear_missing_reason": "pending_corunning_join",
                "place_raw": pla_raw, "place_num": place_num, "is_dead_heat": is_dead_heat,
                "is_non_finisher": is_non_finisher,
                "lbw_raw": cells[8] or None, "lbw": lbw,
                "running_positions": running_pos, "finish_time": finish_time,
                "final_win_odds": win_odds_final,
                "final_place_odds": None, "final_place_odds_missing_reason": "not_published_on_hkjc_localresults_only_winning_place_dividends_shown",
                "source_url": source_url, "fetched_at": fetched_at,
            })

    dividends = []
    is_cancelled = False
    if div_tbl is not None:
        current_pool = None
        for tr in div_tbl.find_all("tr"):
            cells = [clean(c.get_text(" ")) for c in tr.find_all(["td", "th"])]
            if not cells or cells[0] in ("派彩", "彩池"):
                continue
            if len(cells) >= 3:
                current_pool, combo, div_raw = cells[0], cells[1], cells[2]
            elif len(cells) == 2 and current_pool:
                combo, div_raw = cells[0], cells[1]
            else:
                continue
            if ("退款" in div_raw) or ("REFUND" in div_raw.upper()):
                is_refund = True
                div_hkd = None
                if current_pool in ("獨贏", "WIN"):
                    is_cancelled = True
            else:
                is_refund = False
                div_hkd = to_float(div_raw)
            dividends.append({
                "season": season, "race_id": race_id, "date": date, "venue": venue, "race_no": race_no,
                "pool": current_pool, "combination": combo, "dividend_hkd": div_hkd,
                "dividend_raw": div_raw, "is_refund": is_refund,
                "source_url": source_url, "fetched_at": fetched_at,
            })

    incidents = []
    if inc_tbl is not None:
        for tr in inc_tbl.find_all("tr")[1:]:
            tds = tr.find_all(["td", "th"])
            if len(tds) < 4:
                continue
            cells = [clean(c.get_text(" ")) for c in tds]
            code_m = re.search(r"\(([A-Z]\d+)\)\s*$", cells[2])
            brand_code = code_m.group(1) if code_m else None
            incidents.append({
                "season": season, "race_id": race_id, "date": date, "venue": venue, "race_no": race_no,
                "place_raw": cells[0], "horse_no": to_int(cells[1]), "horse_raw": cells[2],
                "brand_code": brand_code, "incident_report_zh": cells[3],
                "format": "table_runner", "derived": False,
                "source_url": source_url, "fetched_at": fetched_at,
            })

    narrative = None
    if inc_tbl is None:
        ndiv = soup.find("div", class_="race_incident_report")
        if ndiv is not None:
            body = ndiv.find("p", class_="info_p") or ndiv
            lines = [clean(x) for x in body.get_text("\n").split("\n")]
            lines = [x for x in lines if x and x != "競賽事件報告"]
            narrative = "\n".join(lines) or None
        if narrative:
            incidents.append({
                "season": season, "race_id": race_id, "date": date, "venue": venue, "race_no": race_no,
                "place_raw": None, "horse_no": None, "horse_raw": None,
                "brand_code": None, "incident_report_zh": narrative,
                "format": "narrative_race", "derived": False,
                "source_url": source_url, "fetched_at": fetched_at,
            })

    withdrawn_codes = {"WV", "WV-A", "WX", "WX-A", "WXNR"}
    starters = [r for r in runners if (r["place_raw"] or "").upper() not in withdrawn_codes]
    has_qpl = any(d["pool"] in ("位置Q", "QUINELLA PLACE") for d in dividends)

    race_rec = {
        "season": season, "race_id": race_id, "date": date, "venue": venue, "race_no": race_no,
        "season_race_index": season_race_index, "is_cancelled": is_cancelled,
        "race_class_zh": race_class, "rating_range": rating_range,
        "distance_m": distance_m, "surface_zh": surface, "course_raw_zh": course_raw, "rail": rail,
        "going_zh": going,
        "weather": None, "weather_missing_reason": "not_published_on_hkjc_localresults",
        "race_name_zh": race_name, "prize_hkd": prize_hkd,
        "field_size_declared": len(runners), "field_size_started": len(starters),
        "scheduled_post_time_hk": None, "scheduled_post_time_missing_reason": "not_published_on_hkjc_historical_localresults",
        "actual_off_time_hk": None, "actual_off_time_missing_reason": "no_reliable_hkjc_historical_source",
        "pool_turnover_hkd": None, "pool_turnover_missing_reason": "not_published_on_hkjc_historical_localresults",
        "race_times_raw": race_times_raw, "race_sectionals_raw": race_sectionals_raw,
        "has_qpl_dividend": has_qpl,
        "source_url": source_url, "fetched_at": fetched_at,
    }
    return race_rec, runners, dividends, incidents, narrative

def parse_sectional_zh(html_path: Path, meta_rec: dict, season: str, date: str, venue: str, race_no: int):
    if not html_path.exists():
        return []
    soup = BeautifulSoup(html_path.read_bytes(), "lxml")
    source_url = meta_rec.get("final_url") or meta_rec.get("source_url")
    fetched_at = meta_rec.get("fetched_at")
    race_id = f"{date}_{venue}_R{race_no:02d}"
    sec_tbl = None
    for t in soup.find_all("table"):
        if "race_table" in (t.get("class") or []):
            sec_tbl = t
            break
    if sec_tbl is None:
        return []
    out = []
    for tr in sec_tbl.find_all("tr"):
        tds = tr.find_all("td")
        if len(tds) < 10:
            continue
        pla_raw = clean(tds[0].get_text(" "))
        horse_no = to_int(tds[1].get_text(" "))
        horse_txt = clean(tds[2].get_text(" "))
        code_m = re.search(r"\(([A-Z]\d+)\)\s*$", horse_txt)
        brand_code = code_m.group(1) if code_m else None
        a_tag = tds[2].find("a", href=re.compile(r"horseid=", re.I))
        horse_id = None
        if a_tag:
            hm = re.search(r"horseid=([A-Z0-9_]+)", a_tag.get("href", ""), flags=re.I)
            if hm:
                horse_id = hm.group(1)
        sec_times, sec_pos, sec_margins, sec_sub200 = [], [], [], []
        last_400m = None
        penultimate_200m = None
        last_200m = None
        for si in range(3, 9):
            parts = [clean(x) for x in tds[si].get_text("|").split("|") if clean(x)]
            if not parts:
                sec_times.append(None); sec_pos.append(None); sec_margins.append(None); sec_sub200.append(None)
                continue
            pos_v = to_int(parts[0]) if len(parts) >= 1 else None
            mar_v = parts[1] if len(parts) >= 2 else None
            t_v = to_float(parts[2]) if len(parts) >= 3 else None
            sub_v = f"{parts[3]}|{parts[4]}" if len(parts) >= 5 else None
            sec_pos.append(pos_v); sec_margins.append(mar_v); sec_times.append(t_v); sec_sub200.append(sub_v)
            if t_v is not None:
                last_400m = t_v
                if len(parts) >= 5:
                    penultimate_200m = to_float(parts[3])
                    last_200m = to_float(parts[4])
        finish_time = clean(tds[9].get_text(" ")) or None
        out.append({
            "season": season, "race_id": race_id, "date": date, "venue": venue, "race_no": race_no,
            "place_raw": pla_raw, "horse_no": horse_no, "horse_id": horse_id, "brand_code": brand_code,
            "sec1_time": sec_times[0], "sec2_time": sec_times[1], "sec3_time": sec_times[2],
            "sec4_time": sec_times[3], "sec5_time": sec_times[4], "sec6_time": sec_times[5],
            "sec1_pos": sec_pos[0], "sec2_pos": sec_pos[1], "sec3_pos": sec_pos[2],
            "sec4_pos": sec_pos[3], "sec5_pos": sec_pos[4], "sec6_pos": sec_pos[5],
            "sec1_margin": sec_margins[0], "sec2_margin": sec_margins[1], "sec3_margin": sec_margins[2],
            "sec4_margin": sec_margins[3], "sec5_margin": sec_margins[4], "sec6_margin": sec_margins[5],
            "sec1_sub200": sec_sub200[0], "sec2_sub200": sec_sub200[1], "sec3_sub200": sec_sub200[2],
            "sec4_sub200": sec_sub200[3], "sec5_sub200": sec_sub200[4], "sec6_sub200": sec_sub200[5],
            "last_400m_time": last_400m, "penultimate_200m_time": penultimate_200m, "last_200m_time": last_200m,
            "finish_time": finish_time,
            "source_url": source_url, "fetched_at": fetched_at,
        })
    return out

def parse_corunning_zh(html_path: Path, meta_rec: dict, season: str, date: str, venue: str, race_no: int):
    if not html_path.exists():
        return [], {}
    soup = BeautifulSoup(html_path.read_bytes(), "lxml")
    source_url = meta_rec.get("final_url") or meta_rec.get("source_url")
    fetched_at = meta_rec.get("fetched_at")
    race_id = f"{date}_{venue}_R{race_no:02d}"
    cr_tbl = None
    for t in soup.find_all("table"):
        rows = t.find_all("tr")
        if not rows:
            continue
        r0 = " ".join(clean(c.get_text(" ")) for c in rows[0].find_all(["th", "td"]))
        if "配備" in r0 and "走勢評述" in r0:
            cr_tbl = t
            break
    if cr_tbl is None:
        return [], {}
    rows_out = []
    gear_map = {}
    for tr in cr_tbl.find_all("tr")[1:]:
        tds = tr.find_all(["td", "th"])
        if len(tds) < 6:
            continue
        cells = [clean(c.get_text(" ")) for c in tds]
        pla_raw = cells[0]
        horse_no = to_int(cells[1])
        horse_txt = cells[2]
        code_m = re.search(r"\(([A-Z]\d+)\)\s*$", horse_txt)
        brand_code = code_m.group(1) if code_m else None
        a_tag = tds[2].find("a", href=re.compile(r"horseid=", re.I))
        horse_id = None
        if a_tag:
            hm = re.search(r"horseid=([A-Z0-9_]+)", a_tag.get("href", ""), flags=re.I)
            if hm:
                horse_id = hm.group(1)
        horse_name_zh = re.sub(r"\s*\([A-Z]\d+\)\s*$", "", horse_txt).strip() or None
        jockey_zh = cells[3] or None
        gear_raw = cells[4]
        gear = gear_raw if gear_raw not in ("", "--", "---", "-") else None
        comment_zh = cells[5] or None
        rows_out.append({
            "season": season, "race_id": race_id, "date": date, "venue": venue, "race_no": race_no,
            "place_raw": pla_raw, "horse_no": horse_no, "horse_id": horse_id, "brand_code": brand_code,
            "horse_name_zh": horse_name_zh, "jockey_zh": jockey_zh,
            "gear": gear, "comment_on_running_zh": comment_zh,
            "source_url": source_url, "fetched_at": fetched_at,
        })
        k = brand_code or (str(horse_no) if horse_no is not None else None)
        if k:
            gear_map[k] = gear
    return rows_out, gear_map

def write_table(rows: list[dict], csv_path: Path, jsonl_path: Path):
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    jsonl_path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        csv_path.write_text("", encoding="utf-8")
        jsonl_path.write_text("", encoding="utf-8")
        return
    fieldnames = list(rows[0].keys())
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            w.writerow({k: ("" if v is None else v) for k, v in r.items()})
    with jsonl_path.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

def audit_table(rows: list[dict], key_fields: list[str]) -> dict:
    n = len(rows)
    if n == 0:
        return {"rows": 0, "duplicate_keys": 0, "duplicate_rate": 0.0, "missing_rates": {}}
    keys = [tuple(r.get(k) for k in key_fields) for r in rows]
    dup_count = n - len(set(keys))
    missing = {}
    for col in rows[0].keys():
        mc = sum(1 for r in rows if r.get(col) is None or r.get(col) == "")
        missing[col] = {"missing_count": mc, "missing_rate": round(mc / n, 6)}
    return {"rows": n, "key_fields": key_fields, "duplicate_keys": dup_count, "duplicate_rate": round(dup_count / n, 6), "missing_rates": missing}

def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--season", required=True)
    args = ap.parse_args()
    season = args.season

    raw_dir = BASE_DIR / "raw" / season
    manifest = load_raw_manifest(season)
    meetings = json.loads((raw_dir / "meetings_discovered.json").read_text(encoding="utf-8"))
    race_counts = json.loads((raw_dir / "race_counts.json").read_text(encoding="utf-8"))

    all_races, all_runners, all_divs, all_secs, all_incs, all_crs = [], [], [], [], [], []
    narrative_races = []
    all_derived = []
    empty_meetings = []

    for mtg in meetings:
        d, v = mtg["date"], mtg["venue"]
        key = f"{d}_{v}"
        max_r = race_counts.get(key, 0)
        mdir = raw_dir / key
        mtg_races = 0
        for rno in range(1, max_r + 1):
            zh_path = mdir / f"localresults_zh_R{rno:02d}.html"
            if not zh_path.exists():
                continue
            rel_zh = str(zh_path.relative_to(BASE_DIR))
            race_rec, runners, divs, incs, narrative = parse_zh_localresults(zh_path, manifest.get(rel_zh, {}), season, d, v, rno)
            if race_rec is None:
                continue
            mtg_races += 1
            # Sectional ZH
            sec_path = mdir / f"sectional_zh_R{rno:02d}.html"
            if sec_path.exists():
                rel_sec = str(sec_path.relative_to(BASE_DIR))
                all_secs.extend(parse_sectional_zh(sec_path, manifest.get(rel_sec, {}), season, d, v, rno))
            # Corunning ZH (gives Comments on Running + Gear)
            cr_path = mdir / f"corunning_zh_R{rno:02d}.html"
            if cr_path.exists():
                rel_cr = str(cr_path.relative_to(BASE_DIR))
                crs, gear_map = parse_corunning_zh(cr_path, manifest.get(rel_cr, {}), season, d, v, rno)
                all_crs.extend(crs)
                for r in runners:
                    gk = r["brand_code"] or (str(r["horse_no"]) if r["horse_no"] is not None else None)
                    if gk in gear_map:
                        r["gear"] = gear_map[gk]
                        r["gear_missing_reason"] = None if gear_map[gk] is not None else "no_special_gear_worn"
                    else:
                        r["gear_missing_reason"] = "not_in_corunning_table_e.g._withdrawn"
            all_races.append(race_rec)
            all_runners.extend(runners)
            all_divs.extend(divs)
            all_incs.extend(incs)
            if narrative:
                narrative_races.append((race_rec, runners, narrative))
        if mtg_races == 0:
            empty_meetings.append(key)

    # Derived per-horse split of narrative incident reports (clearly marked derived)
    crosscheck = []
    rir_cache = {}
    for race_rec, runners, narrative in narrative_races:
        lines = narrative.split("\n")
        names = [(r.get("horse_name_zh"), r) for r in runners if r.get("horse_name_zh")]
        for name, r in names:
            hit = [ln for ln in lines if f"「{name}」" in ln]
            if hit:
                all_derived.append({
                    "season": season, "race_id": race_rec["race_id"], "date": race_rec["date"],
                    "venue": race_rec["venue"], "race_no": race_rec["race_no"],
                    "horse_no": r.get("horse_no"), "horse_id": r.get("horse_id"), "brand_code": r.get("brand_code"),
                    "horse_name_zh": name, "derived_incident_lines_zh": "\n".join(hit), "n_lines": len(hit),
                    "derived": True,
                    "derivation": "lines of the race narrative containing 「horse name」; a line may mention several horses",
                    "source_url": race_rec["source_url"], "fetched_at": race_rec["fetched_at"],
                })
        # cross-check against meeting racereportfull_zh.html
        key = f"{race_rec['date']}_{race_rec['venue']}"
        if key not in rir_cache:
            rp = raw_dir / key / "racereportfull_zh.html"
            if rp.exists():
                rsoup = BeautifulSoup(rp.read_bytes(), "lxml")
                rir_cache[key] = norm_txt(rsoup.get_text(" "))
            else:
                rir_cache[key] = None
        full = rir_cache[key]
        if full is None:
            status = "racereportfull_missing"
        else:
            probe = norm_txt(lines[0])[:40]
            status = "narrative_found_in_racereportfull" if probe and probe in full else "narrative_not_found_in_racereportfull"
        crosscheck.append({"race_id": race_rec["race_id"], "status": status})

    tables = {
        "races": (all_races, ["race_id"]),
        "runners": (all_runners, ["race_id", "brand_code", "horse_no"]),
        "dividends": (all_divs, ["race_id", "pool", "combination"]),
        "sectionals": (all_secs, ["race_id", "brand_code", "horse_no"]),
        "incidents": (all_incs, ["race_id", "brand_code", "horse_no"]),
        "comments_on_running": (all_crs, ["race_id", "brand_code", "horse_no"]),
    }
    cleaned_dir = BASE_DIR / "cleaned" / season
    y1 = int(season.split("-")[0])
    season_dir = (BASE_DIR / "2016-17_to_2021-22" / season) if y1 <= 2021 else (BASE_DIR / season)
    output_files = []
    for name, (rows, _kf) in tables.items():
        c_csv = cleaned_dir / f"{name}.csv"
        c_jsonl = cleaned_dir / f"{name}.jsonl"
        write_table(rows, c_csv, c_jsonl)
        s_csv = season_dir / f"{name}.csv"
        s_jsonl = season_dir / f"{name}.jsonl"
        season_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(c_csv, s_csv)
        shutil.copy2(c_jsonl, s_jsonl)
        output_files.extend([c_csv, c_jsonl, s_csv, s_jsonl])

    d_csv = cleaned_dir / "incidents_narrative_derived_by_horse.csv"
    d_jsonl = cleaned_dir / "incidents_narrative_derived_by_horse.jsonl"
    write_table(all_derived, d_csv, d_jsonl)
    season_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(d_csv, season_dir / d_csv.name)
    shutil.copy2(d_jsonl, season_dir / d_jsonl.name)
    output_files.extend([d_csv, d_jsonl, season_dir / d_csv.name, season_dir / d_jsonl.name])
    from collections import Counter as _C
    narrative_crosscheck = dict(_C(c["status"] for c in crosscheck))
    (BASE_DIR / "audit" / f"{season}_incident_narrative_crosscheck.json").write_text(
        json.dumps({"season": season, "narrative_races": len(narrative_races), "summary": narrative_crosscheck, "races": crosscheck}, indent=2, ensure_ascii=False), encoding="utf-8")

    dates = sorted({r["date"] for r in all_races})
    meetings_with_races = sorted({(r["date"], r["venue"]) for r in all_races})
    pool_counts = Counter(d["pool"] for d in all_divs)
    audit = {
        "season": season,
        "language": "zh-hk",
        "generated_at": dt.datetime.now(HK_TZ).isoformat(timespec="seconds"),
        "date_coverage": {"first_date": dates[0] if dates else None, "last_date": dates[-1] if dates else None},
        "meetings_discovered_on_fixture": len(meetings),
        "meetings_completed_with_results": len(meetings_with_races),
        "fixture_meetings_without_results": empty_meetings,
        "races_total": len(all_races),
        "races_cancelled": sum(1 for r in all_races if r["is_cancelled"]),
        "races_valid": sum(1 for r in all_races if not r["is_cancelled"]),
        "runners_total": len(all_runners),
        "runners_placed": sum(1 for r in all_runners if r["place_num"] is not None),
        "runners_non_finishers": sum(1 for r in all_runners if r["place_num"] is None),
        "dividends_rows": len(all_divs),
        "pools_present": dict(pool_counts.most_common()),
        "sectionals_rows": len(all_secs),
        "incidents_rows": len(all_incs),
        "incidents_table_runner_rows": sum(1 for r in all_incs if r.get("format") == "table_runner"),
        "incidents_narrative_race_rows": sum(1 for r in all_incs if r.get("format") == "narrative_race"),
        "incidents_narrative_derived_by_horse_rows": len(all_derived),
        "incident_narrative_crosscheck": narrative_crosscheck,
        "comments_on_running_rows": len(all_crs),
        "tables": {name: audit_table(rows, kf) for name, (rows, kf) in tables.items()},
        "sha256_manifest": [
            {"path": str(p.relative_to(BASE_DIR)), "bytes": p.stat().st_size, "sha256": sha256_file(p)}
            for p in output_files
        ],
    }
    audit_path = BASE_DIR / "audit" / f"{season}_audit_report.json"
    audit_path.parent.mkdir(parents=True, exist_ok=True)
    audit_path.write_text(json.dumps(audit, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: v for k, v in audit.items() if k not in ("tables", "sha256_manifest")}, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
