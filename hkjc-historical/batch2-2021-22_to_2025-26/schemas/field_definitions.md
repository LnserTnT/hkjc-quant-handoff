# HKJC Historical Dataset Field Definitions (v1.0 — zh-hk)

All cleaned tables are parsed strictly from official HKJC `zh-hk` HTML pages stored under `raw/`. Zero fabrication, inference, or filling.

## Table: `races`
| Field | Type | Visibility | Description |
|---|---|---|---|
| `season` | string | `metadata` | Season label e.g. 2026-27 |
| `race_id` | string | `metadata` | Primary key: YYYY-MM-DD_VENUE_RNN |
| `date` | date | `pre_race_visible` | Race date (HK time, YYYY-MM-DD) |
| `venue` | string | `pre_race_visible` | ST (Sha Tin) or HV (Happy Valley) |
| `race_no` | integer | `pre_race_visible` | Race number on the card (1..11) |
| `season_race_index` | integer | `metadata` | HKJC cumulative season race number e.g. (317) |
| `is_cancelled` | boolean | `post_race` | True if WIN pool refunded / race not run |
| `race_class_zh` | string | `pre_race_visible` | Official class in Traditional Chinese (e.g. 第一班..第五班, 一級賽..) |
| `rating_range` | string | `pre_race_visible` | Rating band e.g. 80-60; NULL for Group/conditions races without rating band |
| `distance_m` | integer | `pre_race_visible` | Race distance in metres |
| `surface_zh` | string | `pre_race_visible` | 草地 or 全天候跑道 |
| `course_raw_zh` | string | `pre_race_visible` | Raw official course string e.g. 草地 - "A" 賽道 |
| `rail` | string | `pre_race_visible` | Rail position e.g. A 賽道, B+2 賽道, C+3 賽道 |
| `going_zh` | string | `post_race` | Official going recorded on result page (does not distinguish pre-race vs post-race update) |
| `weather` | string | `pre_race_visible` | NULL — not published on HKJC localresults |
| `weather_missing_reason` | string | `metadata` | Reason weather is NULL |
| `race_name_zh` | string | `pre_race_visible` | Official race name in Traditional Chinese |
| `prize_hkd` | integer | `pre_race_visible` | Total prize money in HK$ |
| `field_size_declared` | integer | `pre_race_visible` | Total rows in result table (including late withdrawals shown on result page) |
| `field_size_started` | integer | `post_race` | Runners excluding WV/WV-A/WX/WX-A/WXNR withdrawn before start |
| `scheduled_post_time_hk` | string | `pre_race_visible` | NULL — not published on HKJC historical localresults |
| `scheduled_post_time_missing_reason` | string | `metadata` | Reason scheduled_post_time_hk is NULL |
| `actual_off_time_hk` | string | `post_race` | NULL — HKJC publishes no reliable historical actual off time |
| `actual_off_time_missing_reason` | string | `metadata` | Reason actual_off_time_hk is NULL |
| `pool_turnover_hkd` | number | `post_race` | NULL — HKJC historical localresults do not publish pool turnover figures |
| `pool_turnover_missing_reason` | string | `metadata` | Reason pool_turnover_hkd is NULL |
| `race_times_raw` | string | `post_race` | Cumulative leader times from race header |
| `race_sectionals_raw` | string | `post_race` | Leader sectional times from race header |
| `has_qpl_dividend` | boolean | `post_race` | True if 位置Q (Quinella Place) appears in Dividend table |
| `source_url` | string | `metadata` | Official HKJC URL fetched |
| `fetched_at` | timestamp | `metadata` | ISO 8601 Hong Kong time (+08:00) |

## Table: `runners`
| Field | Type | Visibility | Description |
|---|---|---|---|
| `season` | string | `metadata` | Season label |
| `race_id` | string | `metadata` | Foreign key to races.race_id |
| `date` | date | `pre_race_visible` | Race date |
| `venue` | string | `pre_race_visible` | ST or HV |
| `race_no` | integer | `pre_race_visible` | Race number |
| `horse_no` | integer | `pre_race_visible` | Saddlecloth number (NULL for some early scratchings) |
| `horse_id` | string | `pre_race_visible` | Permanent HKJC horse ID from href e.g. HK_2023_J037 |
| `brand_code` | string | `pre_race_visible` | HKJC brand number e.g. J037 |
| `horse_name_zh` | string | `pre_race_visible` | Traditional Chinese horse name |
| `jockey_zh` | string | `pre_race_visible` | Traditional Chinese jockey name |
| `trainer_zh` | string | `pre_race_visible` | Traditional Chinese trainer name |
| `actual_wt_lbs` | integer | `pre_race_visible` | Actual weight carried (lbs) |
| `declared_horse_wt_lbs` | integer | `pre_race_visible` | Declared horse body weight (lbs) |
| `draw` | integer | `pre_race_visible` | Barrier draw |
| `rating` | integer | `pre_race_visible` | NULL — not published on HKJC localresults (available on horse profile past-record page) |
| `rating_missing_reason` | string | `metadata` | Reason rating is NULL |
| `gear` | string | `pre_race_visible` | Official gear code joined from corunning_zh (e.g. B/TT, XB); NULL if no special gear worn or withdrawn |
| `gear_missing_reason` | string | `metadata` | Reason gear is NULL |
| `place_raw` | string | `post_race` | Raw official placing text (e.g. 1, 1 平頭馬, WV, PU, FE, UR, DISQ, DNF) |
| `place_num` | integer | `post_race` | Numeric finishing position; NULL for non-finishers/withdrawals |
| `is_dead_heat` | boolean | `post_race` | True if dead heat (平頭 / DH) |
| `is_non_finisher` | boolean | `post_race` | True if place_num is NULL |
| `lbw_raw` | string | `post_race` | Raw Lengths Behind Winner string |
| `lbw` | string | `post_race` | Cleaned LBW (NULL for winner / non-finishers) |
| `running_positions` | string | `post_race` | In-running call positions |
| `finish_time` | string | `post_race` | Official finish time (M:SS.ss) |
| `final_win_odds` | number | `post_race` | Official final WIN odds on result page (POST-RACE; NEVER use as pre-race odds) |
| `final_place_odds` | number | `post_race` | NULL — HKJC localresults does not publish per-runner final place odds (only winning place dividends in dividends table) |
| `final_place_odds_missing_reason` | string | `metadata` | Reason final_place_odds is NULL |
| `source_url` | string | `metadata` | Official HKJC URL fetched |
| `fetched_at` | timestamp | `metadata` | ISO 8601 Hong Kong time (+08:00) |

## Table: `dividends`
| Field | Type | Visibility | Description |
|---|---|---|---|
| `season` | string | `metadata` | Season label |
| `race_id` | string | `metadata` | Foreign key to races.race_id |
| `date` | date | `pre_race_visible` | Race date |
| `venue` | string | `pre_race_visible` | ST or HV |
| `race_no` | integer | `pre_race_visible` | Race number |
| `pool` | string | `post_race` | Official pool name in Traditional Chinese (獨贏, 位置, 連贏, 位置Q, 二重彩, 三重彩, 單T, 四連環, 四重彩, 孖寶, 三寶, 孖T, 三T, 六環彩, 騎師王, 練馬師王) |
| `combination` | string | `post_race` | Official winning combination string |
| `dividend_hkd` | number | `post_race` | Official dividend per HK$10 unit (net of takeout); NULL if refund |
| `dividend_raw` | string | `post_race` | Raw dividend text (e.g. 27.00, 退款) |
| `is_refund` | boolean | `post_race` | True if pool was refunded |
| `source_url` | string | `metadata` | Official HKJC URL fetched |
| `fetched_at` | timestamp | `metadata` | ISO 8601 Hong Kong time (+08:00) |

## Table: `sectionals`
| Field | Type | Visibility | Description |
|---|---|---|---|
| `season` | string | `metadata` | Season label |
| `race_id` | string | `metadata` | Foreign key to races.race_id |
| `date` | date | `pre_race_visible` | Race date |
| `venue` | string | `pre_race_visible` | ST or HV |
| `race_no` | integer | `pre_race_visible` | Race number |
| `place_raw` | string | `post_race` | Finishing order raw text |
| `horse_no` | integer | `pre_race_visible` | Horse number |
| `horse_id` | string | `pre_race_visible` | Permanent HKJC horse ID |
| `brand_code` | string | `pre_race_visible` | HKJC brand code |
| `sec1_time..sec6_time` | number | `post_race` | Per-section time in seconds (NULL if race has fewer than 6 sections) |
| `sec1_pos..sec6_pos` | integer | `post_race` | Running position at each section |
| `sec1_margin..sec6_margin` | string | `post_race` | Margin behind leader at each section |
| `sec1_sub200..sec6_sub200` | string | `post_race` | 200m sub-splits (first200|second200) where HKJC publishes them |
| `last_400m_time` | number | `post_race` | Final 400m sectional time (last populated section) |
| `penultimate_200m_time` | number | `post_race` | Penultimate 200m split of final 400m (if published) |
| `last_200m_time` | number | `post_race` | Final 200m split of final 400m (if published) |
| `finish_time` | string | `post_race` | Official finish time |
| `source_url` | string | `metadata` | Official HKJC displaysectionaltime URL |
| `fetched_at` | timestamp | `metadata` | ISO 8601 Hong Kong time (+08:00) |

## Table: `incidents`
| Field | Type | Visibility | Description |
|---|---|---|---|
| `season` | string | `metadata` | Season label |
| `race_id` | string | `metadata` | Foreign key to races.race_id |
| `date` | date | `pre_race_visible` | Race date |
| `venue` | string | `pre_race_visible` | ST or HV |
| `race_no` | integer | `pre_race_visible` | Race number |
| `place_raw` | string | `post_race` | Raw placing text |
| `horse_no` | integer | `pre_race_visible` | Horse number |
| `horse_raw` | string | `pre_race_visible` | Raw horse name + brand code |
| `brand_code` | string | `pre_race_visible` | HKJC brand code |
| `incident_report_zh` | string | `post_race` | Raw Traditional Chinese stewards/incident report text (no derived 0/1 flags) |
| `source_url` | string | `metadata` | Official HKJC URL |
| `fetched_at` | timestamp | `metadata` | ISO 8601 Hong Kong time (+08:00) |

## Table: `comments_on_running`
| Field | Type | Visibility | Description |
|---|---|---|---|
| `season` | string | `metadata` | Season label |
| `race_id` | string | `metadata` | Foreign key to races.race_id |
| `date` | date | `pre_race_visible` | Race date |
| `venue` | string | `pre_race_visible` | ST or HV |
| `race_no` | integer | `pre_race_visible` | Race number |
| `place_raw` | string | `post_race` | Raw placing text |
| `horse_no` | integer | `pre_race_visible` | Horse number |
| `horse_id` | string | `pre_race_visible` | Permanent HKJC horse ID |
| `brand_code` | string | `pre_race_visible` | HKJC brand code |
| `horse_name_zh` | string | `pre_race_visible` | Traditional Chinese horse name |
| `jockey_zh` | string | `pre_race_visible` | Traditional Chinese jockey name |
| `gear` | string | `pre_race_visible` | Official gear code (NULL if no special gear) |
| `comment_on_running_zh` | string | `post_race` | Raw Traditional Chinese Comments on Running text |
| `source_url` | string | `metadata` | Official HKJC corunning URL |
| `fetched_at` | timestamp | `metadata` | ISO 8601 Hong Kong time (+08:00) |

## Incident report formats (fix 2026-12-31)

- `incidents.format` = `table_runner`: official per-runner table (名次/馬號/馬名/競賽事件), used from about October 2023.
- `incidents.format` = `narrative_race`: official race-level narrative (div.race_incident_report), used before about October 2023. One row per race, `horse_no` NULL, full narrative in `incident_report_zh` (lines separated by newline). `derived` = False.
- `incidents_narrative_derived_by_horse`: DERIVED split of each narrative into per-horse rows by matching 「馬名」 to that race's runners. A line may mention several horses. Not an official per-horse report.
- Cross-check against `racereportfull_zh.html`: `audit/<season>_incident_narrative_crosscheck.json`.
- 2023-10-08 ST (all 10 races refunded) has no incident report on localresults and racereportfull shows 「沒有相關資料」; left empty.
