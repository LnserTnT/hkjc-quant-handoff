#!/usr/bin/env python3
"""Polite, resumable HKJC official historical data collector (zh-hk default).
Collects ONLY from racing.hkjc.com.
Enforces >= 1.0s delay between requests (single stream); backs off to 2.0s on 403/429, stops on repeated blocks.
"""
import argparse
import datetime as dt
import hashlib
import json
import re
import time
from pathlib import Path
import requests
from bs4 import BeautifulSoup

HK_TZ = dt.timezone(dt.timedelta(hours=8))
UA = "HKJC-Historical-Research-Collector/1.0 (polite-research; +https://racing.hkjc.com)"
BASE_DIR = Path("/workspace/hkjc-historical")
MIN_DELAY_SEC = 1.0

def now_hk_iso() -> str:
    return dt.datetime.now(HK_TZ).isoformat(timespec="seconds")

class PoliteFetcher:
    def __init__(self, error_log: Path, min_delay: float = MIN_DELAY_SEC):
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": UA, "Accept-Language": "zh-HK,zh-TW;q=0.9,zh;q=0.8"})
        self.error_log = error_log
        self.min_delay = min_delay
        self.last_req_ts = 0.0
        self.consec_errors = 0
        self.block_hits = 0
        self.req_count = 0

    def _log_error(self, url: str, status, reason: str):
        self.error_log.parent.mkdir(parents=True, exist_ok=True)
        rec = {"url": url, "status": status, "reason": reason, "logged_at": now_hk_iso()}
        with self.error_log.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    def get(self, url: str, timeout: int = 25) -> tuple[int, str, bytes, str]:
        elapsed = time.monotonic() - self.last_req_ts
        if self.last_req_ts > 0 and elapsed < self.min_delay:
            time.sleep(self.min_delay - elapsed)
        self.last_req_ts = time.monotonic()
        self.req_count += 1
        try:
            resp = self.session.get(url, timeout=timeout, allow_redirects=True)
        except requests.RequestException as exc:
            self.consec_errors += 1
            self._log_error(url, None, f"RequestException: {exc}")
            if self.consec_errors >= 3:
                raise SystemExit(f"STOPPED: 3 consecutive connection errors. Last URL: {url} ({exc})")
            time.sleep(5.0)
            return 0, url, b"", now_hk_iso()
        fetched_at = now_hk_iso()
        if resp.status_code in (403, 429):
            self.block_hits += 1
            self._log_error(url, resp.status_code, f"Blocked HTTP {resp.status_code} (hit #{self.block_hits})")
            if self.block_hits == 1:
                self.min_delay = 2.0
                print(f"  BACKOFF: HTTP {resp.status_code} at {url}, increasing delay to 2.0s", flush=True)
                time.sleep(5.0)
                return resp.status_code, resp.url, b"", fetched_at
            raise SystemExit(f"STOPPED: Repeated HTTP {resp.status_code} at {url} ({fetched_at})")
        if resp.status_code >= 500:
            self.consec_errors += 1
            self._log_error(url, resp.status_code, f"Server error HTTP {resp.status_code}")
            if self.consec_errors >= 3:
                raise SystemExit(f"STOPPED: 3 consecutive 5xx errors. Last URL: {url}")
            time.sleep(5.0)
            return resp.status_code, resp.url, resp.content, fetched_at
        self.consec_errors = 0
        return resp.status_code, resp.url, resp.content, fetched_at

def load_manifest(path: Path) -> dict[str, dict]:
    idx = {}
    if not path.exists():
        return idx
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            idx[rec["local_path"]] = rec
    return idx

def append_manifest(path: Path, rec: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

def fetch_if_needed(fetcher: PoliteFetcher, manifest: dict, manifest_path: Path, url: str, out_path: Path, meta: dict) -> bytes:
    rel = str(out_path.relative_to(BASE_DIR))
    if rel in manifest and out_path.exists() and out_path.stat().st_size > 0:
        return out_path.read_bytes()
    status, final_url, content, fetched_at = fetcher.get(url)
    if status != 200 or not content:
        print(f"  WARN: status={status} bytes={len(content)} url={url}", flush=True)
        return b""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(content)
    sha = hashlib.sha256(content).hexdigest()
    rec = {
        **meta,
        "source_url": url,
        "final_url": final_url,
        "fetched_at": fetched_at,
        "http_status": status,
        "bytes": len(content),
        "sha256": sha,
        "local_path": rel,
    }
    append_manifest(manifest_path, rec)
    manifest[rel] = rec
    return content

def season_months(season: str, max_date: dt.date) -> list[tuple[int, int]]:
    y1 = int(season.split("-")[0])
    y2 = y1 + 1
    months = [(y1, m) for m in (9, 10, 11, 12)] + [(y2, m) for m in (1, 2, 3, 4, 5, 6, 7)]
    return [(y, m) for (y, m) in months if dt.date(y, m, 1) <= max_date]

def parse_fixture_meetings(html_bytes: bytes, year: int, month: int) -> list[dict]:
    soup = BeautifulSoup(html_bytes, "lxml")
    meetings = []
    for td in soup.find_all("td"):
        imgs = [img.get("src", "").lower() for img in td.find_all("img")]
        venue = None
        for src in imgs:
            if "/fixture/st" in src:
                venue = "ST"
                break
            if "/fixture/hv" in src:
                venue = "HV"
                break
        if not venue:
            continue
        day_span = td.find("span", class_=re.compile(r"f_fl"))
        if not day_span:
            continue
        dm = re.search(r"\b(\d{1,2})\b", day_span.get_text(strip=True))
        if not dm:
            continue
        day = int(dm.group(1))
        d_str = f"{year:04d}-{month:02d}-{day:02d}"
        meetings.append({"date": d_str, "venue": venue})
    seen = set()
    out = []
    for m in meetings:
        k = (m["date"], m["venue"])
        if k not in seen:
            seen.add(k)
            out.append(m)
    return out

def detect_max_race_no(html_bytes: bytes) -> int:
    text = html_bytes.decode("utf-8", errors="ignore")
    nums = [int(x) for x in re.findall(r"RaceNo=(\d+)", text, flags=re.I)]
    return max(nums) if nums else 1

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--season", required=True, help="e.g. 2026-27")
    ap.add_argument("--max-date", default="2026-12-30", help="YYYY-MM-DD inclusive cutoff")
    ap.add_argument("--stages", default="zh_results,zh_racereportfull,zh_sectional,zh_corunning")
    args = ap.parse_args()

    season = args.season
    max_date = dt.date.fromisoformat(args.max_date)
    stages = [s.strip() for s in args.stages.split(",") if s.strip()]

    raw_season_dir = BASE_DIR / "raw" / season
    manifest_path = raw_season_dir / "raw_manifest.jsonl"
    error_log = BASE_DIR / "audit" / "fetch_errors.jsonl"
    manifest = load_manifest(manifest_path)
    fetcher = PoliteFetcher(error_log=error_log)

    meetings_file = raw_season_dir / "meetings_discovered.json"
    rc_file = raw_season_dir / "race_counts.json"

    if meetings_file.exists():
        meetings = json.loads(meetings_file.read_text(encoding="utf-8"))
    else:
        meetings = []
        for y, m in season_months(season, max_date):
            url = f"https://racing.hkjc.com/zh-hk/local/information/fixture?calyear={y:04d}&calmonth={m:02d}"
            out_p = raw_season_dir / "fixtures" / f"fixture_zh_{y:04d}-{m:02d}.html"
            html = fetch_if_needed(fetcher, manifest, manifest_path, url, out_p, {
                "season": season, "date": f"{y:04d}-{m:02d}", "venue": None, "race_no": None, "page_type": "fixture_zh"
            })
            if html:
                for mtg in parse_fixture_meetings(html, y, m):
                    if dt.date.fromisoformat(mtg["date"]) <= max_date:
                        meetings.append(mtg)
        meetings.sort(key=lambda x: (x["date"], x["venue"]))
        meetings_file.parent.mkdir(parents=True, exist_ok=True)
        meetings_file.write_text(json.dumps(meetings, indent=2, ensure_ascii=False), encoding="utf-8")

    race_counts = json.loads(rc_file.read_text(encoding="utf-8")) if rc_file.exists() else {}
    print(f"[{season}] Meetings={len(meetings)} stages={stages} delay={fetcher.min_delay}s", flush=True)

    for idx, mtg in enumerate(meetings, 1):
        d = mtg["date"]
        v = mtg["venue"]
        key = f"{d}_{v}"
        if key == "2026-09-20_ST":
            continue
        d_slash = d.replace("-", "/")
        y, mo, da = d.split("-")
        d_ddmmyyyy = f"{da}/{mo}/{y}"
        d_yyyymmdd = f"{y}{mo}{da}"
        mdir = raw_season_dir / key

        max_r = race_counts.get(key)
        if max_r is None:
            r1_url = f"https://racing.hkjc.com/zh-hk/local/information/localresults?RaceDate={d_slash}&Racecourse={v}&RaceNo=1"
            r1_path = mdir / "localresults_zh_R01.html"
            r1_html = fetch_if_needed(fetcher, manifest, manifest_path, r1_url, r1_path, {
                "season": season, "date": d, "venue": v, "race_no": 1, "page_type": "localresults_zh"
            })
            if not r1_html:
                continue
            max_r = detect_max_race_no(r1_html)
            race_counts[key] = max_r

        if "zh_results" in stages:
            for rno in range(1, max_r + 1):
                u = f"https://racing.hkjc.com/zh-hk/local/information/localresults?RaceDate={d_slash}&Racecourse={v}&RaceNo={rno}"
                p = mdir / f"localresults_zh_R{rno:02d}.html"
                fetch_if_needed(fetcher, manifest, manifest_path, u, p, {
                    "season": season, "date": d, "venue": v, "race_no": rno, "page_type": "localresults_zh"
                })

        if "zh_racereportfull" in stages:
            u = f"https://racing.hkjc.com/zh-hk/local/information/racereportfull?Date={d_slash}"
            p = mdir / "racereportfull_zh.html"
            fetch_if_needed(fetcher, manifest, manifest_path, u, p, {
                "season": season, "date": d, "venue": v, "race_no": None, "page_type": "racereportfull_zh"
            })

        if "zh_sectional" in stages:
            for rno in range(1, max_r + 1):
                u = f"https://racing.hkjc.com/zh-hk/local/information/displaysectionaltime?RaceDate={d_ddmmyyyy}&RaceNo={rno}"
                p = mdir / f"sectional_zh_R{rno:02d}.html"
                fetch_if_needed(fetcher, manifest, manifest_path, u, p, {
                    "season": season, "date": d, "venue": v, "race_no": rno, "page_type": "sectional_zh"
                })

        if "zh_corunning" in stages:
            for rno in range(1, max_r + 1):
                u = f"https://racing.hkjc.com/zh-hk/local/information/corunning?Date={d_yyyymmdd}&RaceNo={rno}"
                p = mdir / f"corunning_zh_R{rno:02d}.html"
                fetch_if_needed(fetcher, manifest, manifest_path, u, p, {
                    "season": season, "date": d, "venue": v, "race_no": rno, "page_type": "corunning_zh"
                })

        rc_file.write_text(json.dumps(race_counts, indent=2), encoding="utf-8")
        print(f"  [{idx}/{len(meetings)}] {d} {v}: {max_r} races done (HTTP reqs this run: {fetcher.req_count})", flush=True)

    rc_file.write_text(json.dumps(race_counts, indent=2), encoding="utf-8")
    print(f"FINISHED stages={stages} season={season} http_reqs={fetcher.req_count}", flush=True)

if __name__ == "__main__":
    main()
