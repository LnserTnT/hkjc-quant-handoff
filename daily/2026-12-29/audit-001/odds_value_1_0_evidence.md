# oddsValue = 1.0 evidence packet (A audit item 6) — BLOCKED on semantics

## The two rows A flagged (capture 2026-12-28)
`odds_value_1_0_rows_2026-12-28.csv` carries both rows verbatim from
`daily/2026-12-28/odds_snapshots.csv`:

- id 122931, 2026-12-29_HV_R5, horse 6 凝聚美麗, WIN, oddsRaw=1.0, oddsValue=1, oddsStatus=ok,
  oddsTimestamp 2026-12-28T04:00:57.684Z, scheduledOff 2026-12-29T20:40+08:00,
  timeToOffSeconds=117542, source hkjc_graphql_pmPools:scheduled
- id 122978, 2026-12-29_HV_R7, horse 5 細水長流, PLA, oddsRaw=1.0, oddsValue=1, oddsStatus=ok,
  same batch, timeToOffSeconds=121442

Batch context: that 216-row preview batch contains ok=2 (exactly these two 1.0 rows),
missing=96, missing_placeholder=118 (999). So the only "ok" prices in a not-yet-open
preview batch are 1.0.

## Wider distribution (all captures to watermark 123040)
767 rows have oddsValue=1.0, all oddsStatus=ok. By capture date see
`odds_value_1_0_summary_by_capture_date.csv`. Notable: 683 of the 2026-12-26-captured
rows are >3600s before scheduled off (mostly S1 simulcast preview), but 2 rows on
2026-12-23 and 2 on 2026-12-26 fall inside 0–300s, and 5 are post-scheduled.
No bet in the ledger was entered at odds 1.0 (checked ids 57–128; minimum entered
odds is above 1.0), so no paper entry used a 1.0 price.

## What we cannot verify
The space stores only the normalised snapshot row (oddsRaw/oddsValue/status/source).
The raw HKJC GraphQL response body is not retained, so we cannot show whether HKJC
sent 1.0 as a placeholder for "pool not open / no price", a minimum display value,
or a genuine price. We will not guess.

## For A to try
- Query method used by the space: HKJC GraphQL pmPools endpoint, scheduled refresh,
  source tag `hkjc_graphql_pmPools:scheduled` (manual: `:manual`).
- Reproduce: capture a preview meeting before pools open (e.g. next HV/ST meeting
  the day before, noon refresh) and inspect whether isolated 1.0 values appear for
  single horses while the rest of the pool is missing/999.
- Needed: raw response capture permission/storage in the space (new field or side
  table), or HKJC documentation of pmPools odds semantics for unopened pools.
- Proposed guard (NOT enabled, needs user approval as it changes EV inputs):
  treat oddsValue<=1.0 as missing_placeholder-equivalent (oddsValue=null, EV=null),
  same pattern as odds-guard-2026-12-22-v1 for >=999. A genuine decimal price of
  exactly 1.0 returns stake only and can never have positive EV, so excluding it
  cannot remove a value candidate; it only stops 1.0 polluting market normalisation.
