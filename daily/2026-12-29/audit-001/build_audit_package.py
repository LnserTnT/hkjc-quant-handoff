#!/usr/bin/env python3
"""A audit improvements 2026-12-29. Read-only w.r.t. original snapshots/ledger.
Writes only into daily/2026-12-29/audit-001/. No model/rule/ledger change."""
import csv, json, collections, pathlib, datetime, hashlib, statistics

ROOT = pathlib.Path(__file__).resolve().parents[3]
OUT = pathlib.Path(__file__).resolve().parent
VM = {'跑馬地': 'HV', '沙田': 'ST', 'S1': 'S1'}
VENUE_CLASS = {'ST': ('local_hk', 'Sha Tin local meeting'), 'HV': ('local_hk', 'Happy Valley local meeting'),
               'S1': ('simulcast_overseas', 'Overseas simulcast (S1), separate evaluation sample')}

def rows(rel):
    with open(ROOT / rel, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))

def write_csv(name, fieldnames, data):
    with open(OUT / name, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=fieldnames); w.writeheader(); w.writerows(data)
    return len(data)

def ts(s):
    return datetime.datetime.fromisoformat(s.replace('Z', '+00:00'))

# ---------- load all snapshots (incl. 12-25 handoff-002) ----------
snap_files = sorted(ROOT.glob('daily/*/odds_snapshots.csv')) + [ROOT / 'daily/2026-12-25/handoff-002/odds_snapshots.csv']
all_snaps, seen = [], set()
for p in snap_files:
    for s in rows(p.relative_to(ROOT)):
        if int(s['id']) not in seen:
            seen.add(int(s['id'])); all_snaps.append(s)
all_snaps.sort(key=lambda s: int(s['id']))

# ---------- items 1-3,5: bet -> snapshot + prediction links (23/26/27) ----------
links, unresolved = [], 0
for d in ['2026-12-23', '2026-12-26', '2026-12-27']:
    bets = rows(f'daily/{d}/ledger_delta.csv')
    shadow = rows(f'daily/{d}/shadow_records.csv')
    pred_by_race_horse = {(s['raceNo'], s['horseNo']): s for s in shadow}
    idx = collections.defaultdict(list)
    for s in all_snaps:
        if s['meetingDate'] == d:
            idx[(s['venueCode'], s['raceNo'], s['horseNo'], s['pool'])].append(s)
    for b in bets:
        v = VM[b['venueName']]
        cands = idx.get((v, b['raceNo'], b['horseNo'], b['pool']), [])
        exact = [s for s in cands if s['oddsValue'] and abs(float(s['oddsValue']) - float(b['odds'])) < 1e-9
                 and s['oddsTimestamp'] <= b['enteredAt'] and 0 <= int(s['timeToOffSeconds']) <= 300]
        # deterministic rule: latest batch at/before enteredAt; must be unique and odds-equal
        nearest = [s for s in cands if s['oddsTimestamp'] <= b['enteredAt']]
        status, snap, gap = 'unresolved', None, ''
        if exact and nearest:
            lt = max(s['oddsTimestamp'] for s in exact)
            latest_exact = [s for s in exact if s['oddsTimestamp'] == lt]
            nt = max(s['oddsTimestamp'] for s in nearest)
            if len(latest_exact) == 1 and lt == nt:
                snap = latest_exact[0]; status = 'resolved_deterministic'
                gap = round((ts(b['enteredAt']) - ts(lt)).total_seconds(), 3)
        if snap is None:
            unresolved += 1
        pred = pred_by_race_horse.get((b['raceNo'], b['horseNo']))
        pred_status, pred_gap = 'unresolved_no_shadow_record', ''
        if pred:
            pred_gap = round((ts(pred['recordedAt']) - ts(b['enteredAt'])).total_seconds(), 3)
            pred_status = 'same_tick_as_freeze' if abs(pred_gap) <= 5 else 'bet_entered_earlier_tick_than_freeze'
        links.append({
            'bet_id': b['id'], 'meetingDate': d, 'venueCode': v, 'venue_class': VENUE_CLASS[v][0],
            'raceNo': b['raceNo'], 'horseNo': b['horseNo'], 'horseName': b['horseName'], 'pool': b['pool'],
            'stake': b['stake'], 'bet_odds': b['odds'], 'enteredAt': b['enteredAt'],
            'odds_snapshot_id': snap['id'] if snap else '',
            'snapshot_odds_value': snap['oddsValue'] if snap else '',
            'snapshot_timestamp': snap['oddsTimestamp'] if snap else '',
            'snapshot_timeToOffSeconds': snap['timeToOffSeconds'] if snap else '',
            'snapshot_bucket': snap['snapshotBucket'] if snap else '',
            'entered_minus_snapshot_seconds': gap,
            't5_eligible_0_300s': 'true' if snap and 0 <= int(snap['timeToOffSeconds']) <= 300 else 'false',
            'link_status': status,
            'link_method': 'unique latest snapshot batch <=enteredAt, same race/horse/pool, odds exactly equal, 0<=timeToOffSeconds<=300',
            'prediction_id': f"shadow_record_{pred['record_id']}" if pred else '',
            'prediction_recordedAt': pred['recordedAt'] if pred else '',
            'prediction_minus_entered_seconds': pred_gap,
            'prediction_link_status': pred_status,
            'modelVersion': b['modelVersion'], 'bet_status': b['status'],
            'actualOffTime': 'unknown', 'actual_off_time_source': 'not_captured_in_export',
        })
write_csv('bet_snapshot_prediction_links.csv', list(links[0].keys()), links)

# ---------- item 4: race / pool status, actualOffTime unknown ----------
race_rows = []
races = collections.defaultdict(list)
for s in all_snaps:
    races[(s['meetingDate'], s['venueCode'], s['raceNo'])].append(s)
for (d, v, rn), ss in sorted(races.items()):
    if d not in ('2026-12-23', '2026-12-26', '2026-12-27'):
        continue
    neg = [s for s in ss if int(s['timeToOffSeconds']) < 0]
    race_rows.append({
        'meetingDate': d, 'venueCode': v, 'venue_class': VENUE_CLASS[v][0], 'raceNo': rn,
        'scheduledOffTime': ss[0]['scheduledOffTime'], 'actualOffTime': 'unknown',
        'actual_off_time_source': 'not_captured_in_export; HKJC result pages checked in phase1 carry no post time',
        'snapshot_rows': len(ss), 'batches': len(set(s['oddsTimestamp'] for s in ss)),
        'rows_after_scheduled_off': len(neg),
        'min_timeToOffSeconds': min(int(s['timeToOffSeconds']) for s in ss),
        'post_scheduled_rows_t5_eligible': 'false',
        'pool_status_at_export': 'settled_bets_present' if d != '2026-12-27' or True else '',
        'note': 'Snapshots with timeToOffSeconds<0 are post-scheduled captures, never valid T-5 prices; actual off unknown so eligibility uses scheduled-off seconds only and is labelled as such.',
    })
write_csv('race_status_actual_off_unknown.csv', list(race_rows[0].keys()), race_rows)

# ---------- item 5: bucket vs strict seconds ----------
bucket_stats = collections.Counter()
for s in all_snaps:
    t = int(s['timeToOffSeconds'])
    strict = 'T-5_strict' if 0 <= t <= 300 else 'post_scheduled' if t < 0 else 'outside_T5'
    bucket_stats[(s['snapshotBucket'], strict)] += 1
write_csv('t5_bucket_vs_strict_seconds.csv', ['snapshotBucket', 'strict_class_0_300s', 'rows'],
          [{'snapshotBucket': k[0], 'strict_class_0_300s': k[1], 'rows': v} for k, v in sorted(bucket_stats.items())])

# ---------- item 6: oddsValue=1.0 evidence ----------
one_rows = [s for s in all_snaps if s['oddsValue'] and float(s['oddsValue']) == 1.0]
write_csv('odds_value_1_0_rows_2026-12-28.csv', list(one_rows[0].keys()),
          [s for s in one_rows if s['oddsTimestamp'].startswith('2026-12-28')])
summary = []
for d in sorted(set(s['oddsTimestamp'][:10] for s in one_rows)):
    sub = [s for s in one_rows if s['oddsTimestamp'].startswith(d)]
    summary.append({'capture_date': d, 'rows_odds_1_0': len(sub),
                    'venues': ';'.join(sorted(set(s['venueCode'] for s in sub))),
                    'pools': ';'.join(sorted(set(s['pool'] for s in sub))),
                    'min_timeToOffSeconds': min(int(s['timeToOffSeconds']) for s in sub),
                    'batches': len(set(s['oddsTimestamp'] for s in sub))})
write_csv('odds_value_1_0_summary_by_capture_date.csv', list(summary[0].keys()), summary)

# ---------- item 10: venue classification ----------
write_csv('venue_classification.csv', ['venueCode', 'venue_class', 'description', 'evaluation_sample'],
          [{'venueCode': k, 'venue_class': v[0], 'description': v[1],
            'evaluation_sample': 'local_hk_main' if v[0] == 'local_hk' else 'simulcast_separate_never_merged'}
           for k, v in sorted(VENUE_CLASS.items())])

# ---------- item 11: coverage per race at marks (strict windows +-180s) ----------
cov = []
for (d, v, rn), ss in sorted(races.items()):
    if d not in ('2026-12-23', '2026-12-26', '2026-12-27'):
        continue
    batches = sorted(set(s['oddsTimestamp'] for s in ss))
    off = ts(ss[0]['scheduledOffTime'])
    useful = [b for b in batches if -7200 <= (off - ts(b)).total_seconds() <= 10800]
    intervals = [(ts(useful[i + 1]) - ts(useful[i])).total_seconds() for i in range(len(useful) - 1)]
    row = {'meetingDate': d, 'venueCode': v, 'venue_class': VENUE_CLASS[v][0], 'raceNo': rn,
           'batches_total': len(batches),
           'poll_interval_median_seconds': statistics.median(intervals) if intervals else '',
           'poll_interval_min_seconds': min(intervals) if intervals else '',
           'poll_interval_max_seconds': max(intervals) if intervals else ''}
    for mark in (3600, 1800, 600, 300):
        win = [s for s in ss if abs(int(s['timeToOffSeconds']) - mark) <= 180]
        ok = [s for s in win if s['oddsStatus'] == 'ok']
        label = f'T-{mark // 60}'
        row[f'{label}_batches'] = len(set(s['oddsTimestamp'] for s in win))
        row[f'{label}_rows'] = len(win)
        row[f'{label}_ok_rows'] = len(ok)
        row[f'{label}_missing_rate'] = round(1 - len(ok) / len(win), 4) if win else ''
        row[f'{label}_covered'] = 'true' if win else 'false'
    cov.append(row)
write_csv('coverage_by_race_T60_T30_T10_T5.csv', list(cov[0].keys()), cov)

print(json.dumps({'links': len(links), 'unresolved': unresolved,
                  'resolved': sum(1 for x in links if x['link_status'] == 'resolved_deterministic'),
                  'prediction_same_tick': sum(1 for x in links if x['prediction_link_status'] == 'same_tick_as_freeze'),
                  'prediction_earlier_tick': sum(1 for x in links if x['prediction_link_status'] == 'bet_entered_earlier_tick_than_freeze'),
                  'races': len(race_rows), 'odds_1_0_total': len(one_rows),
                  'all_snapshots': len(all_snaps)}, ensure_ascii=False))
