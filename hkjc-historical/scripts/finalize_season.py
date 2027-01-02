#!/usr/bin/env python3
"""Finalize one season: completeness check of raw pages, parse, audit, SHA-256 manifests.
Usage: python3 scripts/finalize_season.py --season 2025-26
Writes audit/<season>_completeness.json and audit/<season>_sha256_manifest.csv (raw + cleaned).
Exit code 2 if any expected raw page is missing (season not complete).
"""
import argparse, csv, hashlib, json, subprocess, sys
from pathlib import Path

BASE = Path("/workspace/hkjc-historical")

def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for c in iter(lambda: f.read(65536), b""):
            h.update(c)
    return h.hexdigest()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--season", required=True)
    a = ap.parse_args()
    s = a.season
    raw = BASE / "raw" / s
    meetings = json.loads((raw / "meetings_discovered.json").read_text())
    rc = json.loads((raw / "race_counts.json").read_text()) if (raw / "race_counts.json").exists() else {}
    manifest = {}
    for line in (raw / "raw_manifest.jsonl").read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            manifest[r["local_path"]] = r

    missing, sha_mismatch, no_result_meetings = [], [], []
    checked = 0
    for m in meetings:
        key = f"{m['date']}_{m['venue']}"
        mdir = raw / key
        r1 = mdir / "localresults_zh_R01.html"
        if not r1.exists():
            missing.append(str(r1.relative_to(BASE)))
            continue
        max_r = rc.get(key)
        if max_r is None:
            missing.append(f"race_counts missing for {key}")
            continue
        expected = [mdir / "racereportfull_zh.html"]
        for n in range(1, max_r + 1):
            expected += [mdir / f"localresults_zh_R{n:02d}.html", mdir / f"sectional_zh_R{n:02d}.html", mdir / f"corunning_zh_R{n:02d}.html"]
        for p in expected:
            checked += 1
            rel = str(p.relative_to(BASE))
            if not p.exists() or p.stat().st_size == 0 or rel not in manifest:
                missing.append(rel)
            elif sha(p) != manifest[rel]["sha256"]:
                sha_mismatch.append(rel)
    fixtures = sorted((raw / "fixtures").glob("fixture_zh_*.html"))

    comp = {
        "season": s,
        "meetings_on_fixture": len(meetings),
        "fixture_month_pages": len(fixtures),
        "expected_pages_checked": checked,
        "missing_pages": missing,
        "sha256_mismatch": sha_mismatch,
        "complete": not missing and not sha_mismatch,
    }
    (BASE / "audit").mkdir(exist_ok=True)
    (BASE / "audit" / f"{s}_completeness.json").write_text(json.dumps(comp, indent=2, ensure_ascii=False))
    print(json.dumps({k: v for k, v in comp.items() if k != "missing_pages"}, ensure_ascii=False))
    if missing:
        print("MISSING:", len(missing), missing[:20])

    pr = subprocess.run([sys.executable, str(BASE / "scripts" / "parse_season.py"), "--season", s], capture_output=True, text=True)
    print(pr.stdout)
    if pr.returncode != 0:
        print(pr.stderr)
        sys.exit(1)

    rows = []
    for p in sorted(raw.rglob("*")):
        if p.is_file():
            rows.append({"path": str(p.relative_to(BASE)), "bytes": p.stat().st_size, "sha256": sha(p)})
    y1 = int(s.split("-")[0])
    sdir = (BASE / "2016-17_to_2021-22" / s) if y1 <= 2021 else (BASE / s)
    for d in [BASE / "cleaned" / s, sdir]:
        for p in sorted(d.glob("*")):
            if p.is_file():
                rows.append({"path": str(p.relative_to(BASE)), "bytes": p.stat().st_size, "sha256": sha(p)})
    with (BASE / "audit" / f"{s}_sha256_manifest.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["path", "bytes", "sha256"])
        w.writeheader()
        w.writerows(rows)
    print("sha256 manifest rows:", len(rows), "season output dir:", sdir.relative_to(BASE))
    if not comp["complete"]:
        sys.exit(2)

if __name__ == "__main__":
    main()
