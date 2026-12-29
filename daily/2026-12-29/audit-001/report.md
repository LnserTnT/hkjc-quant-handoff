# A GitHub audit improvements — handoff 2026-12-29-audit-001

Scope honoured: data recording, validation and handoff only. Formal model
stack-prior-0.14-0.78-2026-12-20-main, weights, EV>=+8%, fixed $10, strict T-5,
ledger and entry logic unchanged. Shadow remains record-only. Original snapshots
and ledger not rewritten; all linkage is in additive files in this folder.
Tonight's HV meeting is in progress, so no space code was changed and
refreshracing was not called. This package is local, pending user push approval
(做法一); tonight's scheduled daily package (2026-12-29-001) is separate and
latest/manifest.json was not overwritten by this audit package.

## Per item

1. odds_snapshot_id on every formal bet — BLOCKED (forward fix) / PASS (historical).
   Space entry path not changed mid-meeting; spec + fail-closed rule in
   space_change_plan_items_1_2_4_5.md. Historical bets linked in item 3.
2. prediction_id — BLOCKED (forward) / PASS (historical, with caveat).
   72/72 bets link to a shadow prediction record; 20 same tick as freeze,
   52 entered one tick earlier than the freeze, so their decision probabilities
   are not the frozen record's. Forward per-tick prediction records specified.
3. Verify 12-23/26/27 candidates and ledger, backfill determinable links — PASS.
   72/72 bets (26+38+8) resolved deterministically: unique latest snapshot batch
   at/before enteredAt, same race/horse/pool, odds exactly equal,
   0<=timeToOffSeconds<=300, entered-minus-snapshot <=0.538s. Unresolved: 0.
   File: bet_snapshot_prediction_links.csv. Value candidates in those packages
   are exactly these entered bets (odds_snapshot_id was blank; now supplied here,
   originals untouched).
4. actualOffTime + race/pool status — PARTIAL/BLOCKED.
   actualOffTime=unknown for all 28 races (not captured; result pages carry no
   post time). race_status_actual_off_unknown.csv records scheduled off, batch
   counts and post-scheduled rows (HV 1,272; ST 1,210; S1 176 rows with
   timeToOffSeconds<0), all flagged never-valid T-5 prices. Forward fields
   specified in the plan.
5. T-5 eligibility by strict seconds, not bucket — PASS (audit) / BLOCKED (space).
   All 72 linked bets satisfy 0<=timeToOffSeconds<=300. Bucket audit
   (t5_bucket_vs_strict_seconds.csv, 123,040 rows): 828 rows labelled T-5 are
   outside the strict window; 1,682 strict rows; 2,658 post-scheduled rows.
   Space-side enforcement specified with negative tests.
6. 12-28 two oddsValue=1.0 rows — BLOCKED on semantics, evidence supplied.
   odds_value_1_0_evidence.md + verbatim rows + distribution (767 rows total,
   all status ok; the 12-28 batch's only ok rows are the two 1.0s; no bet ever
   entered at 1.0, min entered odds 1.4). Raw GraphQL body is not retained, so
   placeholder-vs-genuine cannot be proven here; query method and a proposed
   <=1.0 guard (needs user approval, not enabled) are in the evidence packet.
7. validate_schemas.py manifest-driven, all dates and parts — PASS.
   Rewritten; driven by latest/manifest.json plus this package's manifest
   override. Output: schema_validation_output.txt.
8. Manifest/checksum distinguish GitHub vs local files — PASS.
   audit/file_locations.csv classifies every manifest file plus local-only
   extras (full odds files where parts are on GitHub, feature_store_v2.csv.gz,
   watermark.json). Note: latest/manifest.json still lists the full odds files;
   their location is now explicitly local_only_full_file_parts_on_github.
9. Part rows/fields/ID continuity/duplicates/SHA-256 — PASS.
   Parts merge exactly: 12-23 25,344; 12-26 74,488; 12-27 21,540 rows, ids
   unique and contiguous, headers match odds schema, 999 guard holds in every
   file, manifest SHA-256/physical lines match (validator output). All full-file
   snapshot ids 1–123,040, gaps 0, duplicates 0. Ledger headers/ids OK all dates;
   corrections 120 unique ids.
10. ST/HV/S1 classification — PASS. venue_classification.csv; links, race status
    and coverage files carry venue_class; S1 is a separate evaluation sample,
    never merged with local HK.
11. T-60/T-30/T-10/T-5 coverage, missing rate, poll interval per race — PASS.
    coverage_by_race_T60_T30_T10_T5.csv (28 races, strict +-180s windows around
    each mark, useful-hours poll intervals). Covered: T-60 25/28, T-30 23/28,
    T-10 28/28, T-5 28/28; missing rate 0.0 wherever covered; median poll
    interval 164–180s per race.
12. Unified dead-heat/withdrawal/place-dividend scoring definition — PASS
    (definition frozen in scoring_definition_unified.md). Space implementation
    remains deferred by user decision 2026-12-25; past scores labelled
    uncorrected, not rewritten.
13. Shadow record-only — PASS. No entry logic touched; shadow linkage is
    read-only audit data.

## Tests actually run
- build_audit_package.py: links=72 resolved=72 unresolved=0;
  prediction same-tick=20 earlier-tick=52; races=28; odds_1_0_total=767;
  all_snapshots=123040.
- audit/validate_schemas.py (new): see schema_validation_output.txt.
  First run failed only on the validator's own changed hash vs the previous
  manifest, which this package's manifest supersedes.
- No space refresh, no entry, no settlement, no ledger change was performed.

## Files in this package (daily/2026-12-29/audit-001/)
report.md, manifest.json, build_audit_package.py,
bet_snapshot_prediction_links.csv, race_status_actual_off_unknown.csv,
t5_bucket_vs_strict_seconds.csv, odds_value_1_0_evidence.md,
odds_value_1_0_rows_2026-12-28.csv, odds_value_1_0_summary_by_capture_date.csv,
venue_classification.csv, coverage_by_race_T60_T30_T10_T5.csv,
scoring_definition_unified.md, space_change_plan_items_1_2_4_5.md,
schema_validation_output.txt, validate_schemas_before_2026-12-29.py.bak
Plus outside this folder: audit/validate_schemas.py (rewritten),
audit/file_locations.csv (generated by validator).
schema_validation_output.txt is excluded from manifest hashes because it is
regenerated evidence; everything else is hashed in manifest.json.
