#!/usr/bin/env python3
"""重新估計 Stacking 係數 (研究 only, 唔改正式模型 0.14/0.78)。
條件 logit: P_i ∝ exp(beta1*ln P_ability_recon + beta2*ln P_market)
beta 只用訓練期 <=2022 最大似然估計; 2023 緩衝; 測試 2024-2025 固定唔調參。
資料: feature_store_v2.csv.gz (p_ability/p_market 已 point-in-time 計算)。
ROI: 固定 $10 買最高機會率馬, 派彩用 win_odds*10 包本金 (feature store 無 win_div,
與 oos v2 用官方 win_div 口徑略有差異; 三模型同口徑比較)。
"""
import pathlib
import numpy as np, pandas as pd

OUT = pathlib.Path.home()/"workspace/hkjc-quant-handoff/research_exports"
df = pd.read_csv(OUT/'feature_store_v2.csv.gz', parse_dates=['date'])
df = df[df.date.dt.year <= 2025].copy()
eps = 1e-12
df['la'] = np.log(np.clip(df.p_ability, eps, 1))
df['lm'] = np.log(np.clip(df.p_market, eps, 1))
print('runners', len(df), 'races', df.race_id.nunique())

# group indices per race
groups = {rid: idx.values for rid, idx in df.groupby('race_id').groups.items()}

def nll_grad_hess(beta, d):
    """Conditional logit NLL (per race), gradient, Hessian."""
    X = d[['la','lm']].values; y = d['win'].values.astype(float)
    score = X @ beta
    nll = 0.0; grad = np.zeros(2); hess = np.zeros((2,2))
    pos = {idx:i for i, idx in enumerate(d.index)}
    for rid, idx in d.groupby('race_id').groups.items():
        ii = np.array([pos[i] for i in idx])
        s = score[ii]; s = s - s.max()
        e = np.exp(s); p = e/e.sum()
        nll -= np.log(np.clip(p[y[ii]==1], eps, 1)).sum()
        mu = p @ X[ii]
        grad += mu - (y[ii] @ X[ii])
        Xc = X[ii] - mu
        hess += (Xc * p[:,None]).T @ Xc
    return nll, grad, hess

tr = df[df.date.dt.year <= 2022]
beta = np.array([0.14, 0.78])
for it in range(50):
    nll, g, H = nll_grad_hess(beta, tr)
    step = np.linalg.solve(H, g)
    beta = beta - step
    if np.max(np.abs(step)) < 1e-10:
        break
nll, g, H = nll_grad_hess(beta, tr)
cov = np.linalg.inv(H); se = np.sqrt(np.diag(cov))
print(f'iterations {it}, train races {tr.race_id.nunique()}, NLL {nll:.2f}, grad {g}')
for i, name in enumerate(['beta1_ability','beta2_market']):
    print(f'{name} = {beta[i]:.4f} (SE {se[i]:.4f}, 95% CI [{beta[i]-1.96*se[i]:.4f}, {beta[i]+1.96*se[i]:.4f}])')
print('corr', cov[0,1]/(se[0]*se[1]))

def probs(d, b):
    s = b[0]*d.la + b[1]*d.lm
    e = np.exp(s - s.groupby(d.race_id).transform('max'))
    return e / e.groupby(d.race_id).transform('sum')

df['p_stack_est'] = probs(df, beta)
df['p_stack_prior'] = probs(df, np.array([0.14, 0.78]))

def metrics(d, col):
    p = np.clip(d[col].values, 1e-9, 1); y = d['win'].values
    ll = -np.mean(y*np.log(p) + (1-y)*np.log(1-p))          # 同 oos v2 口徑 (per runner)
    race_nll = -np.mean(np.log(np.clip(d.loc[d.win==1, col].values, 1e-9, 1)))  # per race
    brier = np.mean((p-y)**2)
    top = d.loc[d.groupby('race_id')[col].idxmax()]
    pay = np.where(top.win.values==1, top.win_odds.values*10, 0)
    return dict(races=d.race_id.nunique(), runners=len(d), logloss=round(ll,4),
                race_nll=round(race_nll,4), brier=round(brier,4),
                top_pick_hit_rate=round(top.win.mean(),4),
                roi_fixed10=round(pay.sum()/(10*len(top))-1,4))

periods = [('train_<=2022', df[df.date.dt.year<=2022]),
           ('buffer_2023', df[df.date.dt.year==2023]),
           ('test_2024_2025', df[df.date.dt.year.between(2024,2025)])]
models = [('market','p_market'), ('ability_recon','p_ability'),
          ('stack_prior_0.14_0.78','p_stack_prior'), ('stack_estimated','p_stack_est')]
res = []
for pname, d in periods:
    for mname, col in models:
        res.append(dict(period=pname, model=mname, **metrics(d, col)))
res = pd.DataFrame(res); print(res.to_string(index=False))

cal = []
te = periods[2][1]
for mname, col in models:
    bins = pd.cut(te[col], [0,.02,.05,.1,.2,.35,1])
    g = te.groupby(bins, observed=True).agg(n=('win','size'), pred=(col,'mean'), actual=('win','mean'))
    for b, row in g.iterrows():
        cal.append(dict(model=mname, bin=str(b), n=int(row.n),
                        pred_mean=round(row.pred,4), actual_rate=round(row.actual,4),
                        gap=round(row.pred-row.actual,4)))
cal = pd.DataFrame(cal); print(cal.to_string(index=False))

coef = pd.DataFrame([dict(coefficient=n, estimate=round(beta[i],4), std_error=round(se[i],4),
                          ci95_low=round(beta[i]-1.96*se[i],4), ci95_high=round(beta[i]+1.96*se[i],4),
                          prior_value=[0.14,0.78][i],
                          z_vs_prior=round((beta[i]-[0.14,0.78][i])/se[i],2))
                     for i,n in enumerate(['beta1_ability','beta2_market'])])
coef.to_csv(OUT/'coefficient_estimates_2026-12-23.csv', index=False)
res.to_csv(OUT/'coefficient_estimation_results_2026-12-23.csv', index=False)
cal.to_csv(OUT/'coefficient_estimation_calibration_2026-12-23.csv', index=False)
print(coef.to_string(index=False))
print('done')
