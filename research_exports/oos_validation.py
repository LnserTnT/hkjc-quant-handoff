#!/usr/bin/env python3
"""
HKJC 賽馬樣本外（OOS）驗證框架 v1 — 2026-12-23
比較三模型：純市場 / 純 ability-v2 / Stacking 0.14-0.78 logit 收縮。
原則（硬性）：
- 時間分割：較早年份作訓練/估計，較後年份作測試；禁止用測試集調參，
  禁止睇完測試結果改係數再報同一測試集。
- 0.14/0.78 係文獻先驗，本程式唔估計、唔調整。
- 無歷史特徵就如實標示未能計算，唔虛構 ability 機會率。
- 歷史 Win Odds 係 final_win_odds_unverified_definition，唔係 T-5 價格；
  ROI 只係最終賠率口徑模擬，唔代表可執行回報。
"""
import csv, math, pathlib, collections, json

SAMPLE = pathlib.Path.home()/"workspace/horse-racing-research/phase1/sample"
OUT = pathlib.Path(__file__).resolve().parent
TRAIN_MAX_YEAR = 2022   # 訓練/估計期：<=2022
# 測試期：>2022（本樣本即 2025）

def load():
    races = {r['race_id']: r for r in csv.DictReader(open(SAMPLE/'races.csv'))}
    runners = list(csv.DictReader(open(SAMPLE/'runners.csv')))
    odds = {(o['race_id'], o['horse_no']): o for o in csv.DictReader(open(SAMPLE/'odds.csv'))}
    divs = {}
    for d in csv.DictReader(open(SAMPLE/'dividends.csv')):
        if d['pool'] == 'WIN':
            divs[d['race_id']] = d
    by_race = collections.defaultdict(list)
    for r in runners:
        o = odds.get((r['race_id'], r['horse_no']))
        try:
            ov = float(o['odds_value']) if o and o['odds_value'] else None
        except ValueError:
            ov = None
        if ov is not None and (ov >= 999 or ov <= 0):
            ov = None  # odds guard
        by_race[r['race_id']].append({
            'horse_no': r['horse_no'], 'horse': r['horse_name'],
            'won': 1 if r['finish_position'] == '1' else 0,
            'odds': ov, 'date': races[r['race_id']]['race_date']})
    return by_race, divs

def market_probs(field):
    inv = {h['horse_no']: (1.0/h['odds'] if h['odds'] else 0.0) for h in field}
    s = sum(inv.values())
    return {k: (v/s if s > 0 else None) for k, v in inv.items()}

def ability_probs(field):
    """ability-v2 需要歷史特徵（往績/評分/騎練/距離適性等 point-in-time）。
    24場樣本無此等賽前特徵欄位 -> 回傳 None，如實標示未能計算。"""
    return None

def stacking_probs(p_ability, p_market, a=0.14, b=0.78):
    """P_i ∝ exp(a·ln P_ability + b·ln P_market)，同場歸一化。係數固定，唔調參。"""
    if p_ability is None:
        return None
    raw = {k: math.exp(a*math.log(max(p_ability[k], 1e-12)) + b*math.log(max(p_market[k], 1e-12)))
           for k in p_market if p_market[k]}
    s = sum(raw.values())
    return {k: v/s for k, v in raw.items()}

def metrics(rows):
    """rows: (prob, won). Log Loss / Brier 越低越準。"""
    n = len(rows)
    ll = -sum(w*math.log(max(p,1e-12)) + (1-w)*math.log(max(1-p,1e-12)) for p, w in rows)/n
    br = sum((p-w)**2 for p, w in rows)/n
    return n, ll, br

def calibration(rows, bins=[0,0.05,0.10,0.20,0.35,1.01]):
    out = []
    for lo, hi in zip(bins, bins[1:]):
        sel = [(p,w) for p,w in rows if lo <= p < hi]
        if sel:
            out.append((f"{lo:.0%}-{hi:.0%}", len(sel), sum(p for p,_ in sel)/len(sel),
                        sum(w for _,w in sel)/len(sel)))
    return out

def estimate_harville_gamma_delta(*args, **kwargs):
    """預留接口：歷史數據足夠時以訓練期（唔用測試期）最大似然重新估計
    gamma/delta。暫不執行，避免資料洩漏同小樣本過擬合。現行先驗 gamma=0.81, delta=0.65。"""
    raise NotImplementedError("Harville re-estimation reserved; not executed in v1")

def main():
    by_race, divs = load()
    splits = {'train_<=2022': [], 'test_2025': [], 'all': []}
    roi = {'train_<=2022': [0,0.0], 'test_2025': [0,0.0], 'all': [0,0.0]}  # bets, profit $10 top pick
    race_rows = []
    for race_id, field in sorted(by_race.items()):
        year = int(field[0]['date'][:4])
        split = 'train_<=2022' if year <= TRAIN_MAX_YEAR else 'test_2025'
        pm = market_probs(field)
        pa = ability_probs(field)
        ps = stacking_probs(pa, pm)
        for h in field:
            if pm[h['horse_no']] is not None:
                splits[split].append((pm[h['horse_no']], h['won']))
                splits['all'].append((pm[h['horse_no']], h['won']))
        # 模擬 ROI：每場 $10 買市場最高機會率馬，按官方 WIN 派彩（每$10單位假設，明示）
        top = max(field, key=lambda h: pm[h['horse_no']] or 0)
        d = divs.get(race_id)
        profit = -10.0
        if top['won'] and d and d['dividend_hkd']:
            profit = float(d['dividend_hkd']) - 10.0
        for key in (split, 'all'):
            roi[key][0] += 1; roi[key][1] += profit
        race_rows.append({'race_id': race_id, 'date': field[0]['date'], 'split': split,
                          'runners': len(field), 'top_pick': top['horse'], 'top_won': top['won'],
                          'profit_hkd': profit})
    results = []
    for split, rows in splits.items():
        n, ll, br = metrics(rows)
        bets, profit = roi[split]
        results.append({'model':'market_normalized_final_odds','split':split,'runners':n,
                        'log_loss':round(ll,4),'brier':round(br,4),
                        'roi_bets':bets,'roi_profit_hkd':profit,
                        'roi_pct':round(100*profit/(10*bets),1) if bets else None})
    for model, reason in [('ability_v2','no historical point-in-time features in 24-race sample'),
                          ('stacking_0.14_0.78','requires ability-v2 input; not computable on this sample')]:
        results.append({'model':model,'split':'test_2025','runners':0,'log_loss':'NOT_COMPUTABLE',
                        'brier':'NOT_COMPUTABLE','roi_bets':0,'roi_profit_hkd':'','roi_pct':'',
                        'note':reason})
    with open(OUT/'oos_results_2026-12-23.csv','w',newline='') as f:
        w = csv.DictWriter(f, fieldnames=['model','split','runners','log_loss','brier','roi_bets','roi_profit_hkd','roi_pct','note'], extrasaction='ignore')
        w.writeheader(); w.writerows(results)
    with open(OUT/'oos_race_detail_2026-12-23.csv','w',newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(race_rows[0].keys())); w.writeheader(); w.writerows(race_rows)
    cal = calibration(splits['test_2025'])
    print(json.dumps(results, ensure_ascii=False, indent=1))
    print('test calibration bins (range,n,avg_pred,actual):', cal)
    print('races:', len(race_rows))

if __name__ == '__main__':
    main()
