# Space change plan — items 1, 2, 4, 5 (BLOCKED tonight, race meeting in progress)

Why blocked: 2026-12-29 HV meeting runs 18:40–~22:50 with live T-5 entry and
settlement every 3 minutes. Changing the entry/record path mid-meeting risks the
formal record. Historical linkage (item 3) is done in this package; the forward
fix below is specified ready to implement after the meeting, with user approval.

## Changes (recording only; no model/threshold/stake/rule change)
1. paper_bets gains `odds_snapshot_id` (non-null for every new formal entry):
   the snapshot row written by the same refresh tick that entered the bet.
   Entry fails closed (no bet, anomaly logged) if the snapshot row cannot be
   identified — never enter with a blank link.
2. `prediction_id`: every refresh tick that can enter first writes a prediction
   record (race, model version, per-runner formal/market/shadow probabilities,
   timestamp); bets carry its id. This also fixes the current gap where 52/72
   audited bets entered one tick earlier than the frozen shadow record, so their
   decision probabilities are not the frozen ones.
4. Race record gains `actualOffTime` (null until a source exists; exported as
   "unknown", never backfilled from scheduled time), `race_status`
   (scheduled/running/finished/abandoned) and per-pool status
   (not_open/open/closed/settled). Snapshots after scheduled off are flagged
   post_scheduled and excluded from T-5 eligibility regardless of bucket.
5. T-5 eligibility computed only as 0 <= timeToOffSeconds <= 300 (scheduled-off
   based, labelled); snapshotBucket kept as a display/history label only.
   Negative test: a snapshot at timeToOffSeconds=301 or -1 with bucket T-5 must
   not enter; bucket audit in this package shows 828 rows labelled T-5 outside
   the strict window and 2,658 post-scheduled rows labelled other.

## Tests required before delivery
- Unit: entry writes non-null odds_snapshot_id + prediction_id; fail-closed path;
  bucket/seconds negative tests above; stale-tick entry blocked or flagged.
- Sandbox meeting replay: entries, freeze, settlement counts unchanged vs before
  for identical inputs; ledger balance and bet count unchanged by the edit itself.
- Export: exportHandoff carries the new fields; ledger schema v3 published;
  old bets export link_status from bet_snapshot_prediction_links.csv, never
  rewritten in place.
