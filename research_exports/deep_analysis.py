#!/usr/bin/env python3
"""歷史深入分析: ablation / 高機會率校準 / 分組對照。研究only,唔改正式模型。
訓練<=2022,緩衝2023,測試2024-2025。ROI固定$10買最高機會率馬,派彩win_div(每$10包本金),缺失用win_odds*10。
win_odds疑似最終賠率非T-5;ability-recon唔等同即時v2。"""
import sqlite3, pathlib
import numpy as np, pandas as pd

OUT = pathlib.Path.home()/"workspace/hkjc-quant-handoff/research_exports"
df = pd.read_csv(OUT/"feature_store_v2.csv.gz", parse_dates=['date'])
con = sqlite3.connect(pathlib.Path.home()/"workspace/horse-racing-research/external/hkjc.sqlite")
extra = pd.read_sql("SELECT date,venue,race_no,horse_code,race_class,course,win_div FROM runners", con)
extra['date'] = pd.to_datetime(extra['date'])
df = df.merge(extra, on=['date','venue','race_no','horse_code'], how='left')
print('rows', len(df), 'class missing', df.race_class.isna().mean().round(4), df.race_class.value_counts(dropna=False).head(15).to_dict())

eps = 1e-9
def softmax(s):
    e = np.exp(s - s.max()); return e/e.sum()
df['stack_est_score'] = -0.0652*np.log(df.p_ability+eps) + 1.0861*np.log(df.p_market+eps)
df['p_stack_est'] = df.groupby('race_id')['stack_est_score'].transform(softmax)
MODELS = [('market','p_market'),('ability_recon','p_ability'),('stack_prior_0.14_0.78','p_stack'),('stack_est_-0.065_1.086','p_stack_est')]
FEATURES = ['h_winrate','h_placerate','h_last_place','h_days','h_dist_placerate','h_venue_placerate','j_winrate','t_winrate','draw_rel','wt_rel','field_size_calc']
year = df.date.dt.year
periods = {'train_<=2022': df[year<=2022], 'test_2024_2025': df[year.between(2024,2025)]}

def metrics(d, col):
    if len(d)==0: return dict(races=0, runners=0, logloss=np.nan, brier=np.nan, top_hit=np.nan, roi=np.nan)
    p = np.clip(d[col].values, eps, 1); y = d.win.values
    ll = -np.mean(y*np.log(p)+(1-y)*np.log(1-p)); br = np.mean((p-y)**2)
    top = d.loc[d.groupby('race_id')[col].idxmax()]
    pay = np.where(top.win.values==1, np.where(top.win_div.fillna(0).values>0, top.win_div.fillna(0).values, top.win_odds.values*10), 0)
    return dict(races=d.race_id.nunique(), runners=len(d), logloss=round(ll,4), brier=round(br,4),
                top_hit=round(top.win.mean(),4), roi=round(pay.sum()/(10*len(top))-1,4))

# ---- 1. ablation: leave-one-feature-out, retrain logistic on train only (same recipe as build script) ----
tr = periods['train_<=2022']; te = periods['test_2024_2025']
def train_ability(feats):
    mu, sd = tr[feats].mean(), tr[feats].std().replace(0,1)
    def X(d): return np.c_[np.ones(len(d)), ((d[feats]-mu)/sd).values]
    Xtr, ytr = X(tr), tr.win.values.astype(float); w = np.zeros(Xtr.shape[1])
    for _ in range(300):
        p = 1/(1+np.exp(-Xtr@w)); g = Xtr.T@(p-ytr)/len(ytr) + 1e-3*np.r_[0,w[1:]]; w -= 0.5*g
    return w, X
def ability_p(d, feats, w, X):
    s = pd.Series(X(d)@w, index=d.index)
    return s.groupby(d.race_id).transform(softmax)
w_full, X_full = train_ability(FEATURES)
base = {}
for pname, d in periods.items():
    dd = d.copy(); dd['p_tmp'] = ability_p(dd, FEATURES, w_full, X_full)
    base[pname] = metrics(dd, 'p_tmp')['logloss']
print('ability base logloss', base, 'coefs', dict(zip(['const']+FEATURES, np.round(w_full,3))))
rows = []
for f in FEATURES:
    feats = [x for x in FEATURES if x != f]
    w, X = train_ability(feats); r = {'dropped_feature': f, 'coef_full_model_std': round(w_full[FEATURES.index(f)+1],4)}
    for pname, d in periods.items():
        dd = d.copy(); dd['p_tmp'] = ability_p(dd, feats, w, X)
        ll = metrics(dd, 'p_tmp')['logloss']
        r[f'{pname}_logloss'] = ll; r[f'{pname}_delta_vs_full'] = round(ll - base[pname],4)
    rows.append(r); print(r)
pd.DataFrame(rows).sort_values('test_2024_2025_delta_vs_full', ascending=False).to_csv(OUT/'deep_ablation_2026-12-23.csv', index=False)

# single-feature-only (train coef, eval both periods) for context
rows2 = []
for f in FEATURES:
    w, X = train_ability([f]); r = {'only_feature': f}
    for pname, d in periods.items():
        dd = d.copy(); dd['p_tmp'] = ability_p(dd, [f], w, X)
        r[f'{pname}_logloss'] = metrics(dd,'p_tmp')['logloss']
    rows2.append(r)
pd.DataFrame(rows2).sort_values('test_2024_2025_logloss').to_csv(OUT/'deep_single_feature_2026-12-23.csv', index=False)
print(pd.DataFrame(rows2).sort_values('test_2024_2025_logloss').to_string(index=False))

# ---- 2. high-probability calibration ----
rows = []
for pname, d in periods.items():
    for mname, col in MODELS:
        for thr in [0.25, 0.30, 0.35]:
            s = d[d[col] > thr]
            rows.append(dict(period=pname, model=mname, threshold=f'>{thr}', n=len(s),
                             pred_mean=round(s[col].mean(),4) if len(s) else np.nan,
                             actual_rate=round(s.win.mean(),4) if len(s) else np.nan,
                             gap_pp=round((s.win.mean()-s[col].mean())*100,2) if len(s) else np.nan,
                             se_actual_pp=round(100*np.sqrt(s.win.mean()*(1-s.win.mean())/len(s)),2) if len(s) else np.nan))
        bins = pd.cut(d[col], [0,.02,.05,.1,.2,.25,.3,.35,.5,1])
        g = d.groupby(bins, observed=True).agg(n=('win','size'), pred=(col,'mean'), actual=('win','mean'))
        for b, row in g.iterrows():
            rows.append(dict(period=pname, model=mname, threshold=f'bin {b}', n=int(row.n),
                             pred_mean=round(row.pred,4), actual_rate=round(row.actual,4),
                             gap_pp=round((row.actual-row.pred)*100,2),
                             se_actual_pp=round(100*np.sqrt(row.actual*(1-row.actual)/row.n),2)))
cal = pd.DataFrame(rows); cal.to_csv(OUT/'deep_highprob_calibration_2026-12-23.csv', index=False)
print(cal[cal.threshold.str.startswith('>')].to_string(index=False))

# error source: high-prob subset by venue/class/distance (test, stack prior)
s = te[te.p_stack > 0.30].copy()
for dim in ['venue','race_class']:
    g = s.groupby(dim).agg(n=('win','size'), pred=('p_stack','mean'), actual=('win','mean'))
    g['gap_pp'] = ((g.actual-g.pred)*100).round(2); print(dim); print(g.round(4).to_string())

# ---- 3. grouped comparison ----
def dist_band(x):
    return '<=1200' if x<=1200 else '1400-1600' if x<=1600 else '1650-1800' if x<=1800 else '>1800'
df['dist_band'] = df.distance_m.map(dist_band)
def class_band(c):
    if pd.isna(c) or c=='': return 'unknown/blank'
    for k in ['第一班','第二班','第三班','第四班','第五班']:
        if k in str(c): return k
    return '級賽/其他'
df['class_band'] = df.race_class.map(class_band)
periods = {'train_<=2022': df[year<=2022], 'test_2024_2025': df[year.between(2024,2025)]}
rows = []
for pname, d in periods.items():
    for dim in ['venue','class_band','dist_band']:
        for val, sub in d.groupby(dim):
            for mname, col in MODELS:
                rows.append(dict(period=pname, dimension=dim, group=val, model=mname, **metrics(sub, col)))
grp = pd.DataFrame(rows); grp.to_csv(OUT/'deep_grouped_2026-12-23.csv', index=False)
print(grp[grp.period=='test_2024_2025'].pivot_table(index=['dimension','group','races'], columns='model', values='logloss').round(4).to_string())
print(grp[grp.period=='test_2024_2025'].pivot_table(index=['dimension','group','races'], columns='model', values='roi').round(4).to_string())
print('done')
