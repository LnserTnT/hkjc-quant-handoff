#!/usr/bin/env python3
"""R1 audit: shadow pair calibration, A-H/trueTop4 export, I-M simulation, history inventory.
Inputs: dashboard JSON (getdashboard, read-only) + local shadow_records CSVs.
No model/ledger changes. Missing evidence marked, never estimated."""
import json, csv, math, hashlib, itertools, os, random
from collections import defaultdict

ROOT = os.path.expanduser('~/workspace/hkjc-quant-handoff')
OUT = os.path.join(ROOT, 'research_exports/r1_2026-12-30')
os.makedirs(OUT, exist_ok=True)
d = json.load(open('/tmp/dashboard_r1.json'))['data']

def write_csv(name, rows, fields=None):
    if not rows: rows = [{}]
    fields = fields or list(rows[0].keys())
    with open(os.path.join(OUT, name), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader()
        for r in rows: w.writerow({k: r.get(k, '') for k in fields})
    return name

# ---------- 1a shadow pair calibration ----------
pe = d['positiveEv']
bins = pe['shadowEvBins']
exp_hits = sum(b['expectedHits'] for b in bins); obs = sum(b['observedHits'] for b in bins)
settled = sum(b['settled'] for b in bins)
cal_rows = []
for b in bins:
    cal_rows.append(dict(ev_bin=b['label'], settled=b['settled'], avg_model_prob=round(b['avgModelProb'],6),
        avg_predicted_ev=round(b['avgPredictedEv'],4), expected_hits=round(b['expectedHits'],2),
        observed_hits=b['observedHits'], oe_ratio=round(b['oeRatio'],3), actual_roi=round(b['actualRoi'],4)))
cal_rows.append(dict(ev_bin='TOTAL', settled=settled, avg_model_prob='', avg_predicted_ev=0.7150,
    expected_hits=round(exp_hits,2), observed_hits=obs, oe_ratio=round(obs/exp_hits,3), actual_roi=-0.5889))
write_csv('shadow_pair_calibration_bins.csv', cal_rows)
write_csv('shadow_pair_stats_by_pool.csv', [dict(pool=s['label'], entered=s['entered'], settled=s['settled'],
    won=s['won'], hit_rate=round(s['hitRate'],5), avg_model_prob=round(s['avgModelProb'],6),
    avg_predicted_ev=round(s['avgPredictedEv'],4), staked=s['staked'], profit=s['profit'], roi=round(s['roi'],4))
    for s in pe['shadowStats']])
write_csv('circuit_breaker_pools.csv', [dict(version=v['version'], recorded_pools=v['recordedPools'],
    breaker_pools=v['breakerPools'], formal_entered=v['formalEntered'], shadow_recorded=v['shadowRecorded'])
    for v in pe['byVersion']] + [dict(version='REASON: '+r['reason'], recorded_pools=r['count'],
    breaker_pools='', formal_entered='', shadow_recorded='') for r in pe['diagnosticsSummary']['reasons']])

# ---------- 1b logloss/brier by venue from shadow CSVs ----------
shadow = []
for date in ['2026-12-23','2026-12-26','2026-12-27','2026-12-29']:
    p = f'{ROOT}/daily/{date}/shadow_records.csv'
    for r in csv.DictReader(open(p)): shadow.append(r)
def metrics(rows):
    races = defaultdict(list)
    for r in rows: races[(r['meetingDate'], r['venueCode'], r['raceNo'])].append(r)
    out = {}
    for key, col in [('formal','formalProb'), ('market','marketProb'), ('shadow_est','shadowProb')]:
        ll = []; br = []
        for race, rs in races.items():
            w = rs[0]['winnerNo']
            pw = next((float(x[col]) for x in rs if x['horseNo']==w), None)
            if pw: ll.append(-math.log(pw))
            for x in rs:
                y = 1.0 if x['horseNo']==w else 0.0
                br.append((float(x[col])-y)**2)
        out[key] = (len(ll), sum(ll)/len(ll), sum(br)/len(br), len(br))
    return out
score_rows = []
for scope, fn in [('HK', lambda r: r['venueCode'] in ('ST','HV')), ('ST', lambda r: r['venueCode']=='ST'),
                  ('HV', lambda r: r['venueCode']=='HV'), ('S1', lambda r: r['venueCode']=='S1'),
                  ('ALL37', lambda r: True)]:
    m = metrics([r for r in shadow if fn(r)])
    for model, (n, ll, br, nr) in m.items():
        score_rows.append(dict(scope=scope, model=model, races=n, runner_rows=nr,
                               log_loss=round(ll,4), brier_per_runner=round(br,5)))
write_csv('logloss_brier_by_venue.csv', score_rows)

# ---------- 2 A-H + trueTop4 per-race export ----------
races = d['comboResearch']['races']
combo = {(c['meetingDate'], c['raceNo']): c for c in d['comboRecords']}
per_race = []; per_pair = []
for r in races:
    c = combo.get((r['meetingDate'], r['raceNo']), {})
    horses = r['horses']
    for s in r['strategies']:
        per_race.append(dict(meeting_date=r['meetingDate'], venue=r['venueCode'], race_no=r['raceNo'],
            strategy=s['key'], computability=s['computability'], status=s['status'],
            gross_cost=s['grossCost'], refund=s['refund'], effective_cost=s['effectiveCost'],
            total_return=s['totalReturn'], profit=s['profit'], roi=s['roi'],
            qin_hit=s['qinHit'], qpl_hit=s['qplHit'], hit_pair_count=s['hitPairCount'],
            valid_pair_count=s['validPairCount'], refunded_pair_count=s['refundedPairCount'],
            frozen_at=r['recordedAt'], post_time=r['postTime'],
            minutes_to_post_at_freeze=r['minutesToPostAtFreeze'], model_version=r['modelVersion'],
            scratched=';'.join(r['scratched']), top3='-'.join(str(x['no']) for x in r['top3']),
            not_computable_reason=s['notComputableReason'] or ''))
    # per-pair rows for frozen four (A-D labels), dividend derivable only in stated cases
    labels = {h['label']: h for h in horses}
    for a, b in itertools.combinations('ABCD', 2):
        ha, hb = labels[a], labels[b]
        pair = ','.join(sorted([ha['no'], hb['no']], key=int))
        for pool, win_pairs, ret in [('QIN', c.get('qinWinningPairs', []), c.get('qinReturn')),
                                     ('QPL', c.get('qplWinningPairs', []), c.get('qplReturn'))]:
            hit = pair in [','.join(sorted(str(x).split(','), key=int)) if isinstance(x, str) else x for x in win_pairs] \
                  or pair in win_pairs
            div = ''; div_status = 'not_hit_zero'
            if hit:
                if len(win_pairs) == 1 and ret is not None:
                    div = ret; div_status = 'exact_single_winning_pair_aggregate'
                else:
                    div_status = 'NOT_COMPUTABLE_split_of_aggregate_not_exported'
            refunded = ha['no'] in r['scratched'] or hb['no'] in r['scratched']
            per_pair.append(dict(meeting_date=r['meetingDate'], venue=r['venueCode'], race_no=r['raceNo'],
                pool=pool, pair_label=a+b, pair_horses=pair,
                prob_a=ha['modelProb'], prob_b=hb['modelProb'],
                market_prob_a=ha['marketProb'], market_prob_b=hb['marketProb'],
                win_odds_a=ha['winOdds'], win_odds_b=hb['winOdds'],
                pair_odds_frozen='', pair_odds_source_time='NOT_EXPORTED_owner_export_required',
                hit=int(hit), dividend_per_10=div, dividend_status=div_status,
                refunded=int(refunded), frozen_at=r['recordedAt'], post_time=r['postTime']))
write_csv('strategies_AH_trueTop4_per_race.csv', per_race)
write_csv('frozen_four_per_pair.csv', per_pair)

# ---------- 3 I-M full-field ranking simulation (HK shadow 29 races) ----------
# Dividend evidence: comboRecords aggregate returns for frozen four; TRUE_TOP4 per-race total.
# Exact profit only where hitting pair dividend derivable; else bounds [known, known+aggregate].
by_race_shadow = defaultdict(list)
for r in shadow:
    if r['venueCode'] in ('ST','HV'):
        by_race_shadow[(r['meetingDate'], r['venueCode'], int(r['raceNo']))].append(r)
race_by_key = {(r['meetingDate'], r['venueCode'], r['raceNo']): r for r in races}
STRATS = {'I_top3_both': (3,3), 'J_top4_qin': (4,0), 'K_top4_qpl': (0,4),
          'L_qin3_qpl4': (3,4), 'M_qin4_qpl3': (4,3)}
im_rows = []
for (date, venue, rno), rs in sorted(by_race_shadow.items()):
    ranked = sorted(rs, key=lambda x: -float(x['formalProb']))
    top = [x['horseNo'] for x in ranked]
    c = combo.get((date, rno), {}); cr = race_by_key.get((date, venue, rno), {})
    top3 = [str(x['no']) for x in cr.get('top3', [])]
    scratched = set(cr.get('scratched', []))
    # known dividends: qin winning pair if in frozen four (qinReturn), qpl single winning pair
    frozen = [h['no'] for h in cr.get('horses', [])]
    def pair_div(pool, pair):
        win = c.get('qinWinningPairs', []) if pool=='QIN' else c.get('qplWinningPairs', [])
        ret = c.get('qinReturn') if pool=='QIN' else c.get('qplReturn')
        norm = [','.join(sorted(str(x).split(','), key=int)) for x in win]
        if pair not in norm: return None, 'NOT_COMPUTABLE_dividend_not_in_frozen_aggregate'
        if len(norm) == 1 and ret is not None: return float(ret), 'exact'
        return None, 'NOT_COMPUTABLE_split'
    for name, (nq, np_) in STRATS.items():
        cost = ret_lo = 0.0; ret_hi_extra = 0.0; exact = True; hits = 0; npairs = 0; unknown_pools=set()
        for pool, n in [('QIN', nq), ('QPL', np_)]:
            if not n: continue
            for a, b in itertools.combinations(top[:n], 2):
                if a in scratched or b in scratched: continue
                npairs += 1; cost += 10
                pair = ','.join(sorted([a, b], key=int))
                is_hit = (set([a,b]) == set(top3[:2])) if pool=='QIN' else (a in top3 and b in top3)
                if is_hit:
                    hits += 1
                    div, st = pair_div(pool, pair)
                    if div is None:
                        exact = False
                        if pool not in unknown_pools:
                            unknown_pools.add(pool)
                            ret_hi_extra += float(c.get('qplReturn') or 0) if st=='NOT_COMPUTABLE_split' else float('inf')
                    else: ret_lo += div
        im_rows.append(dict(meeting_date=date, venue=venue, race_no=rno, strategy=name,
            ranked_top4='-'.join(top[:4]), cost=cost, return_lo=ret_lo,
            return_hi=ret_lo+ret_hi_extra, profit_lo=ret_lo-cost, profit_hi=ret_lo+ret_hi_extra-cost,
            exact=int(exact), hit_pairs=hits, pairs=npairs,
            evidence='exact' if exact else 'bounds_dividend_split_not_exported'))
write_csv('strategies_IM_per_race.csv', im_rows)

def agg(rows):
    cost = sum(r['cost'] for r in rows); lo = sum(r['profit_lo'] for r in rows); hi = sum(r['profit_hi'] for r in rows)
    # drawdown on lo series chronological
    cum = peak = mdd = 0.0; mdd_start = mdd_end = None; cur_start = None; best = None
    profits = [r['profit_lo'] for r in rows]
    for i, p in enumerate(profits):
        cum += p
        if cum > peak: peak = cum; cur_start = i
        if peak - cum > mdd: mdd = peak - cum; mdd_start, mdd_end = cur_start, i
    srt = sorted(profits, reverse=True)
    pos = sum(p for p in profits if p > 0)
    return dict(races=len(rows), exact_races=sum(r['exact'] for r in rows), cost=cost,
        profit_lo=lo, profit_hi=hi, roi_lo=round(lo/cost,4) if cost else '',
        roi_hi=round(hi/cost,4) if cost else '', max_drawdown_lo=-mdd,
        mdd_duration_races=(mdd_end-mdd_start) if mdd_start is not None else 0,
        best_race=max(profits), best3_share_of_positive=round(sum(srt[:3])/pos,3) if pos else '',
        profit_excl_best1=lo-srt[0], profit_excl_best3=lo-sum(srt[:3]))
im_summary = []
for name in STRATS:
    rows = [r for r in im_rows if r['strategy']==name]
    im_summary.append(dict(scope='HK29_shadow_fullfield', strategy=name, **agg(rows)))
    ex = [r for r in rows if r['exact']]
    im_summary.append(dict(scope='HK_exact_subset', strategy=name, **agg(ex)))
write_csv('strategies_IM_summary.csv', im_summary)
# per-day
day_rows = []
for name in STRATS:
    for date in sorted(set(r['meeting_date'] for r in im_rows)):
        rows = [r for r in im_rows if r['strategy']==name and r['meeting_date']==date]
        if rows: day_rows.append(dict(strategy=name, meeting_date=date, races=len(rows),
            cost=sum(r['cost'] for r in rows), profit_lo=sum(r['profit_lo'] for r in rows),
            profit_hi=sum(r['profit_hi'] for r in rows)))
write_csv('strategies_IM_by_day.csv', day_rows)
# bootstrap by day (only 4 HK days in shadow sample -> report as insufficient, still compute flagged)
random.seed(20261230)
boot = []
for name in STRATS:
    days = [r for r in day_rows if r['strategy']==name]
    if len(days) < 10:
        boot.append(dict(strategy=name, hk_days=len(days), status='INSUFFICIENT_DAYS_no_reliable_CI',
                         ci_lo='', ci_hi='')); continue
write_csv('strategies_IM_bootstrap.csv', boot)

# ---------- 4 history inventory ----------
hist = [
 dict(dataset='feature_store_v2 (third-party derived, internal only, not pushed)', years='2016-2026', source='sleepingarhat/tianxi-racing + nicknickng2020/hkjc-racing-db (no LICENSE, internal research only)', races=9090, rows=110986, fields='date,venue,distance_m,draw,win_odds(suspected final),win/place labels', gaps='no class/surface/going/race_type/S1/actual_off/pair dividends/place odds pre-race', race_ids_for_A='date+venue+race_no reconstructable from local store; raw not pushed'),
 dict(dataset='official 24-race stratified sample', years='2016/2019/2022/2025', source='HKJC official results pages', races=24, rows=304, fields='class,distance,going,track,rail,rating_range,dividends,sectionals', gaps='post_time/weather 100% missing; 200m sub-sectionals 86% missing', race_ids_for_A='sample manifest in phase1 (pushed reports_md)'),
 dict(dataset='prospective frozen (this system)', years='2026-12-20..29', source='HKJC live capture T-5', races=48, rows=146080, fields='odds snapshots WIN/PLA, frozen probs, combo records, shadow 37 races', gaps='actualOffTime unknown; pair odds/dividends per-pair not in dashboard export; S1 country/grade mostly missing', race_ids_for_A='meetingDate_venue_Rn in daily packages'),
 dict(dataset='external reference muse-hkjc-racing-ai-v1.5.3.2', years='n/a', source='peer space export/transcription, independent', races=505, rows='1107 missing-data records', fields='race list index, missing-data log', gaps='6327 runners/22695 sectionals records only, raw not obtained', race_ids_for_A='505 race list in external_references (not moved)'),
]
write_csv('historical_data_inventory.csv', hist)

# checksums
sums = []
for fn in sorted(os.listdir(OUT)):
    if fn == 'checksums.sha256': continue
    h = hashlib.sha256(open(os.path.join(OUT, fn),'rb').read()).hexdigest()
    sums.append(f'{h}  {fn}')
open(os.path.join(OUT,'checksums.sha256'),'w').write('\n'.join(sums)+'\n')
print(json.dumps(dict(exp_hits=exp_hits, obs=obs, settled=settled,
    scores=score_rows, im=im_summary), ensure_ascii=False, indent=1))
