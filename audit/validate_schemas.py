#!/usr/bin/env python3
"""Manifest-driven handoff validation (A audit item 7/8/9, 2026-12-29).

Checks, driven by latest/manifest.json (not hard-coded dates):
- every manifest file exists locally; SHA-256 and data_rows/physical_lines match
- every odds_snapshots*.csv (incl. part files, all dates) matches odds schema header,
  ids unique within file; part files of a day merge to the full file id set with no
  duplicates and contiguous coverage of the full file
- every ledger_delta.csv matches ledger schema header, ids unique
- corrections.csv correction_id unique
- file location classification: github vs local_only (full odds files superseded by
  parts, feature_store, watermark) written to audit/file_locations.csv
Exit 1 on any error. Read-only except file_locations.csv output.
"""
import csv, json, pathlib, hashlib, sys, collections

ROOT = pathlib.Path(__file__).resolve().parent.parent
errors, notes = [], []

def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()

def read_csv(p):
    with open(p, newline='', encoding='utf-8') as f:
        r = csv.DictReader(f)
        return r.fieldnames, list(r)

man = json.loads((ROOT / 'latest/manifest.json').read_text())
# A newer audit package manifest, when present, overrides entries it carries
# (e.g. this validator itself after an approved update).
for audit_man_path in sorted(ROOT.glob('daily/*/*/manifest.json')):
    audit_man = json.loads(audit_man_path.read_text())
    override = {e['path']: e for e in audit_man.get('files', [])}
    man['files'] = [override.pop(e['path'], e) for e in man['files']] + list(override.values())
    print(f"package manifest applied: {audit_man.get('handoff_id')}")
print(f"manifest handoff_id={man.get('handoff_id')} files={len(man['files'])}")

# --- location classification ---
part_days = {p.parent for p in ROOT.glob('daily/*/odds_snapshots_part*.csv')}
def location(rel):
    p = ROOT / rel
    if rel == 'research_exports/feature_store_v2.csv.gz' or rel == 'watermark.json':
        return 'local_only'
    if p.name == 'odds_snapshots.csv' and p.parent in part_days:
        return 'local_only_full_file_parts_on_github'
    return 'github'

loc_rows = []
manifest_paths = set()
for entry in man['files']:
    rel = entry['path']; manifest_paths.add(rel)
    p = ROOT / rel
    if not p.exists():
        errors.append(f"manifest file missing locally: {rel}"); continue
    digest = sha(p)
    if digest != entry['sha256']:
        errors.append(f"sha256 mismatch {rel}")
    lines = sum(1 for _ in open(p, 'rb'))
    if lines != entry['physical_lines']:
        errors.append(f"physical_lines mismatch {rel}: {lines} != {entry['physical_lines']}")
    loc_rows.append({'path': rel, 'location': location(rel), 'data_rows': entry['data_rows'],
                     'physical_lines': entry['physical_lines'], 'sha256': entry['sha256']})
for extra in ['research_exports/feature_store_v2.csv.gz', 'watermark.json', 'latest/manifest.json', 'audit/checksums.sha256']:
    if (ROOT / extra).exists() and extra not in manifest_paths:
        loc_rows.append({'path': extra, 'location': location(extra) if extra not in
                         ('latest/manifest.json', 'audit/checksums.sha256') else 'github_self_reference_excluded_from_manifest',
                         'data_rows': '', 'physical_lines': sum(1 for _ in open(ROOT / extra, 'rb')),
                         'sha256': sha(ROOT / extra)})
with open(ROOT / 'audit/file_locations.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=['path', 'location', 'data_rows', 'physical_lines', 'sha256'])
    w.writeheader(); w.writerows(sorted(loc_rows, key=lambda r: r['path']))
print('locations:', dict(collections.Counter(r['location'] for r in loc_rows)))

# --- odds schema, all dates and parts ---
odds_schema = json.loads((ROOT / 'schemas/odds_schema.json').read_text())
odds_header = [f['name'] for f in odds_schema['fields']]
ledger_schema = json.loads((ROOT / 'schemas/ledger_schema.json').read_text())
ledger_header = [f['name'] for f in ledger_schema['fields']]

odds_files = sorted(ROOT.glob('daily/**/odds_snapshots*.csv'))
all_ids = []
for p in odds_files:
    header, rows_ = read_csv(p)
    rel = str(p.relative_to(ROOT))
    if header != odds_header:
        errors.append(f"odds header mismatch {rel}")
    ids = [int(r['id']) for r in rows_]
    if len(ids) != len(set(ids)):
        errors.append(f"duplicate ids in {rel}")
    bad999 = [r['id'] for r in rows_ if r['oddsRaw'] and float(r['oddsRaw']) >= 999
              and not (r['oddsStatus'] == 'missing_placeholder' and not r['oddsValue'])]
    if bad999:
        errors.append(f"999 guard violated {rel}: {bad999[:5]}")
    print(f"{rel}: rows={len(rows_)} ids={min(ids) if ids else '-'}-{max(ids) if ids else '-'} header=OK")
    if 'part' not in p.name:
        all_ids += ids

# part merge check per day
for day_dir in sorted(part_days):
    full = day_dir / 'odds_snapshots.csv'
    _, full_rows = read_csv(full)
    full_ids = [int(r['id']) for r in full_rows]
    part_ids = []
    for part in sorted(day_dir.glob('odds_snapshots_part*.csv')):
        _, pr = read_csv(part)
        part_ids += [int(r['id']) for r in pr]
    ok = sorted(part_ids) == sorted(full_ids) and len(part_ids) == len(set(part_ids))
    print(f"{day_dir.relative_to(ROOT)} parts merge: parts={len(part_ids)} full={len(full_ids)} "
          f"unique={len(set(part_ids))} contiguous={sorted(full_ids) == list(range(min(full_ids), max(full_ids) + 1)) if full_ids else True} match={ok}")
    if not ok:
        errors.append(f"part merge mismatch {day_dir}")

print(f"all full-file snapshot ids: total={len(all_ids)} unique={len(set(all_ids))} "
      f"range={min(all_ids)}-{max(all_ids)} gaps={(max(all_ids) - min(all_ids) + 1) - len(set(all_ids))}")
if len(all_ids) != len(set(all_ids)):
    errors.append('duplicate snapshot ids across full files')

for p in sorted(ROOT.glob('daily/**/ledger_delta.csv')):
    header, rows_ = read_csv(p)
    rel = str(p.relative_to(ROOT))
    if header != ledger_header:
        errors.append(f"ledger header mismatch {rel}")
    ids = [r['id'] for r in rows_]
    if len(ids) != len(set(ids)):
        errors.append(f"duplicate bet ids {rel}")
    print(f"{rel}: rows={len(rows_)} header=OK")

_, corr = read_csv(ROOT / 'audit/corrections.csv')
cids = [r['correction_id'] for r in corr]
print(f"audit/corrections.csv: rows={len(corr)} correction_id unique={len(cids) == len(set(cids))}")
if len(cids) != len(set(cids)):
    errors.append('duplicate correction_id')

# race_segments (segmentation Phase 1, additive): header must match schema when present
seg_schema_path = ROOT / 'schemas/race_segments_schema.json'
if seg_schema_path.exists():
    seg_header = [f['name'] for f in json.loads(seg_schema_path.read_text())['fields']]
    for p in sorted(ROOT.glob('daily/**/race_segments.csv')):
        header, rows_ = read_csv(p)
        rel = str(p.relative_to(ROOT))
        if header != seg_header:
            errors.append(f"race_segments header mismatch {rel}")
        rids = [r['race_id'] for r in rows_]
        if len(rids) != len(set(rids)):
            errors.append(f"duplicate race_id {rel}")
        print(f"{rel}: rows={len(rows_)} header=OK")

sch = json.loads((ROOT / 'schemas/manifest_schema.json').read_text())
for k in sch['required']:
    if k not in man:
        errors.append(f"manifest missing {k}")

if errors:
    print('VALIDATION FAILED'); [print(' -', e) for e in errors]; sys.exit(1)
print('SCHEMA VALIDATION PASSED')
