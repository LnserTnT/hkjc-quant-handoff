#!/usr/bin/env python3
"""Sequential season pipeline: wait for any running collector, then for each season
collect (resumable) -> finalize. Stops if a collector exits non-zero (e.g. repeated 403/429).
Usage: python3 scripts/run_pipeline.py --seasons 2025-26,2024-25,...
"""
import argparse, subprocess, sys, time, datetime as dt
from pathlib import Path

BASE = Path("/workspace/hkjc-historical")
HK = dt.timezone(dt.timedelta(hours=8))

def log(msg):
    print(f"[{dt.datetime.now(HK).isoformat(timespec='seconds')}] {msg}", flush=True)

def collector_running():
    out = subprocess.run(["pgrep", "-f", "scripts/collect_season.py"], capture_output=True, text=True).stdout.strip()
    return bool(out)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seasons", required=True)
    a = ap.parse_args()
    seasons = [s.strip() for s in a.seasons.split(",") if s.strip()]
    while collector_running():
        time.sleep(20)
    log("no collector running; starting pipeline " + ",".join(seasons))
    for s in seasons:
        y2 = int(s.split("-")[0]) + 1
        max_date = f"{y2}-08-31"
        logf = BASE / "audit" / f"collect_{s}.log"
        log(f"collect {s}")
        with logf.open("a") as f:
            rc = subprocess.run([sys.executable, str(BASE / "scripts" / "collect_season.py"), "--season", s, "--max-date", max_date], stdout=f, stderr=subprocess.STDOUT).returncode
        log(f"collect {s} exit {rc}")
        if rc != 0:
            log("collector failed/stopped; pipeline halts")
            sys.exit(rc)
        fr = subprocess.run([sys.executable, str(BASE / "scripts" / "finalize_season.py"), "--season", s], capture_output=True, text=True)
        (BASE / "audit" / f"finalize_{s}.log").write_text(fr.stdout + "\n" + fr.stderr)
        log(f"finalize {s} exit {fr.returncode}")
        if fr.returncode != 0:
            # retry collection once for missing pages, then re-finalize
            with logf.open("a") as f:
                subprocess.run([sys.executable, str(BASE / "scripts" / "collect_season.py"), "--season", s, "--max-date", max_date], stdout=f, stderr=subprocess.STDOUT)
            fr = subprocess.run([sys.executable, str(BASE / "scripts" / "finalize_season.py"), "--season", s], capture_output=True, text=True)
            (BASE / "audit" / f"finalize_{s}.log").write_text(fr.stdout + "\n" + fr.stderr)
            log(f"finalize retry {s} exit {fr.returncode}")
            if fr.returncode != 0:
                log(f"season {s} incomplete; pipeline halts")
                sys.exit(fr.returncode)
    log("pipeline finished")

if __name__ == "__main__":
    main()
