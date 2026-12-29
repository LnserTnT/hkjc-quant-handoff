# Unified out-of-sample scoring definition (A audit item 12)

Status: definition written and frozen here; space implementation of dead-heat and
withdrawal handling remains DEFERRED by explicit user decision 2026-12-25
("暫唔修，記錄住先") — scores to date carry the uncorrected definition and are
labelled as such. This document is the single definition to implement when the
user approves the fix; it does not change any past score.

## Sample
- One frozen prediction record per race (shadow_records record_id), frozen in the
  strict window 0 <= timeToOffSeconds <= 300 against scheduled off; actualOffTime
  is unknown (not captured), so eligibility is scheduled-off based and labelled.
- Venue classes never merged: ST/HV = local_hk main sample; S1 = simulcast
  separate sample (see venue_classification.csv).

## Dead heat
- All dead-heat winners for first are winners. Log loss uses fractional outcome:
  y_i = 1/k for each of k dead-heat winners, 0 otherwise; log loss per race =
  -sum(y_i * ln p_i). Brier per race = sum((p_i - y_i)^2).
- Current space stores only the first winnerNo (2026-12-23 R8 dead heat affected);
  that series stays separate and labelled uncorrected.

## Withdrawals / scratches
- Scratched before freeze: excluded from frozen rows; probabilities renormalised
  over remaining runners.
- Scratched after freeze: retained in frozen rows with y=0 for scoring (prediction
  was made on that field), but any paper bet on it is void/refunded under operator
  rules. Current space: quinella pairs void, WIN/PLA void path missing (deferred
  fix); frozen rows currently retain the runner without renormalisation.
- Abandoned race: excluded from scoring, bets refunded, counted separately.

## Place dividends / paid places
- Paid places follow HKJC rules for field size at off (e.g. 3 places for 7+ runners,
  2 for 5–6, none for <5; simulcast S1 follows its pool rules and stays separate).
- Place probability via corrected Harville (gamma=0.81, delta=0.65, historical
  estimate, not yet locally recalibrated); place probabilities must sum to the
  number of paid places — checked before any EV use.
- Settlement always by official dividend per $10 including stake; dead-heat place
  dividends as paid by HKJC, never recomputed.

## Metrics
- Log loss: per race, mean over races; lower is better.
- Brier: report both per-race mean and per-runner-row; conversion uses actual
  frozen row total, never declared entries.
- Calibration bands and denominators stated beside every score.
- Shadow model (shadow-estimated-2026-12-23) recorded only; never decides entry.
