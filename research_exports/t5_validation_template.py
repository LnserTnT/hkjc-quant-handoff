#!/usr/bin/env python3
"""T-5 前瞻凍結快照驗證模板（研究only，唔改正式模型/入帳規則）。

輸入 CSV（每行一匹馬、賽前凍結、不可事後修改）必填欄位:
  race_id, horse_no, win (0/1 官方結果), win_odds (T-5 HKJC賠率,包本金),
  p_market, p_ability, p_stack_prior, p_stack_est  (各模型賽前凍結概率,每場總和≈1)
可選: venue, race_class, distance_m, win_div (每$10派彩包本金), snapshot_time, off_time
輸出: 校準分組表、四模型 LogLoss/Brier/首選命中/固定$10 ROI、EV門檻分組(EV=p_stack_prior*win_odds-1)。
用法: python3 t5_validation_template.py snapshots.csv [out_prefix]
限制: 樣本<50場只作描述唔下結論;賠率必須係真T-5凍結值,最終賠率會令市場佔便宜;
     ability必須係即時v2凍結輸出,歷史重構版結果唔可直接比較;ROI全負接近抽水屬正常基線。"""
import sys, pathlib
import numpy as np, pandas as pd

REQUIRED = ['race_id','horse_no','win','win_odds','p_market','p_ability','p_stack_prior','p_stack_est']
MODELS = [('market','p_market'),('ability','p_ability'),('stack_prior','p_stack_prior'),('stack_est_shadow','p_stack_est')]
EPS = 1e-9

def validate(df):
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing: raise ValueError(f'缺必填欄位: {missing}')
    sums = df.groupby('race_id')[[c for _,c in MODELS]].sum()
    bad = sums[(sums.sub(1).abs() > 0.02).any(axis=1)]
    if len(bad): print(f'警告: {len(bad)} 場概率總和偏離1超過0.02,請檢查凍結快照')
    if (df.win_odds >= 999).any() or (df.win_odds <= 0).any():
        raise ValueError('win_odds 含 >=999 或 <=0 佔位/無效值,須先經 odds guard 清洗')
    return df

def metrics(df, col):
    p = np.clip(df[col].values, EPS, 1); y = df.win.values
    ll = -np.mean(y*np.log(p)+(1-y)*np.log(1-p)); br = np.mean((p-y)**2)
    top = df.loc[df.groupby('race_id')[col].idxmax()]
    if 'win_div' in df.columns:
        pay = np.where(top.win.values==1, np.where(top.win_div.fillna(0).values>0, top.win_div.fillna(0).values, top.win_odds.values*10), 0)
    else:
        pay = np.where(top.win.values==1, top.win_odds.values*10, 0)
    return dict(races=df.race_id.nunique(), runners=len(df), logloss=round(ll,4), brier=round(br,4),
                top_hit=round(top.win.mean(),4), roi_fixed10=round(pay.sum()/(10*len(top))-1,4))

def calibration(df, col):
    bins = pd.cut(df[col], [0,.02,.05,.1,.2,.25,.3,.35,.5,1])
    g = df.groupby(bins, observed=True).agg(n=('win','size'), pred=(col,'mean'), actual=('win','mean')).reset_index().rename(columns={col:'bin'})
    g['gap_pp'] = ((g.actual-g.pred)*100).round(2)
    g['se_pp'] = (100*np.sqrt(g.actual*(1-g.actual)/g.n)).round(2)
    g.insert(0, 'model', col); return g.round(4)

def ev_groups(df):
    d = df.copy(); d['ev_prior'] = d.p_stack_prior*d.win_odds - 1
    bins = pd.cut(d.ev_prior, [-1,0,.05,.08,.15,.3,10])
    g = d.groupby(bins, observed=True).agg(n=('win','size'), ev_mean=('ev_prior','mean'),
          pred=('p_stack_prior','mean'), actual=('win','mean')).reset_index().rename(columns={'ev_prior':'ev_bin'})
    # ROI per bin: fixed $10 each runner in bin, payout win_div or odds*10
    rois = []
    for b, sub in d.groupby(bins, observed=True):
        pay = np.where(sub.win.values==1, sub.win_odds.values*10, 0)
        rois.append(round(pay.sum()/(10*len(sub))-1,4) if len(sub) else np.nan)
    g['roi'] = rois; return g.round(4)

def main(path, prefix='t5_validation'):
    df = validate(pd.read_csv(path))
    n = df.race_id.nunique()
    print(f'場數 {n} / 出賽 {len(df)}' + ('  [樣本<50場:只作描述,唔下結論]' if n < 50 else ''))
    res = pd.DataFrame([dict(model=m, **metrics(df,c)) for m,c in MODELS])
    cal = pd.concat([calibration(df,c) for _,c in MODELS], ignore_index=True)
    ev = ev_groups(df)
    print(res.to_string(index=False)); print(cal.to_string(index=False)); print(ev.to_string(index=False))
    res.to_csv(f'{prefix}_metrics.csv', index=False)
    cal.to_csv(f'{prefix}_calibration.csv', index=False)
    ev.to_csv(f'{prefix}_ev_groups.csv', index=False)
    print(f'已輸出 {prefix}_metrics/calibration/ev_groups.csv')

if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 't5_validation')
