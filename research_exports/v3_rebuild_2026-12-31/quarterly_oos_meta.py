#!/usr/bin/env python3
"""Quarterly OOS: ability-recon (expanding logistic) -> stacking betas estimated
on prior OOS quarters only -> meta-labeling on EV>=8% candidates (final odds,
NOT T-5; ROI illustrative only). Input: local feature_store_v2.csv.gz (not pushed)."""
import numpy as np, pandas as pd, pathlib, json
SRC = pathlib.Path.home()/"workspace/hkjc-quant-handoff/research_exports/feature_store_v2.csv.gz"
OUT = pathlib.Path(__file__).parent
FEATS = ['h_winrate','h_placerate','h_last_place','h_days','h_dist_placerate',
         'h_venue_placerate','j_winrate','t_winrate','draw_rel','wt_rel','field_size_calc']
df = pd.read_csv(SRC, parse_dates=['date'])
df['quarter'] = df.date.dt.to_period('Q')
quarters = sorted(df.quarter.unique())
def softmax_race(d, col):
    e = np.exp(d[col] - d.groupby('race_id')[col].transform('max'))
    return e / e.groupby(d.race_id).transform('sum')
def fit_logistic(X, y, l2=1e-3, iters=300, lr=0.5):
    w = np.zeros(X.shape[1])
    for _ in range(iters):
        p = 1/(1+np.exp(-X@w)); g = X.T@(p-y)/len(y) + l2*np.r_[0, w[1:]]
        w -= lr*g
    return w
# Stage 1: quarterly OOS ability predictions, train expanding from 2016, first test 2019Q1
parts = []
for q in quarters:
    if q < pd.Period('2019Q1','Q'): continue
    tr, te = df[df.quarter < q], df[df.quarter == q].copy()
    mu, sd = tr[FEATS].mean(), tr[FEATS].std().replace(0,1)
    X = lambda d: np.c_[np.ones(len(d)), ((d[FEATS]-mu)/sd).fillna(0).values]
    w = fit_logistic(X(tr), tr.win.values.astype(float))
    te['score'] = X(te)@w
    te['p_ab_oos'] = softmax_race(te, 'score')
    parts.append(te)
oos = pd.concat(parts).reset_index(drop=True)
print('OOS', oos.race_id.nunique(), 'races', len(oos), 'rows', oos.quarter.min(), oos.quarter.max())
# Stage 2: stacking betas from prior OOS quarters (min 4 quarters history -> first scored 2020Q1)
def cond_logit(d):
    la, lm = np.log(d.p_ab_oos.clip(1e-9)), np.log(d.p_market.clip(1e-9))
    X = np.c_[la, lm]; y = d.win.values.astype(float)
    g = d.groupby('race_id').ngroup().values; ng = g.max()+1
    b = np.array([0.0, 1.0])
    for _ in range(50):
        s = X@b; s = s - pd.Series(s).groupby(g).transform('max').values
        e = np.exp(s); p = e / pd.Series(e).groupby(g).transform('sum').values
        grad = X.T@(y-p)
        # Hessian: sum over races of cov_p(X)
        H = np.zeros((2,2))
        for k in range(2):
            mk = pd.Series(p*X[:,k]).groupby(g).transform('sum').values
            for j in range(2):
                mj = pd.Series(p*X[:,j]).groupby(g).transform('sum').values
                H[k,j] = -np.sum(p*(X[:,k]-mk)*(X[:,j]-mj))
        step = np.linalg.solve(H - 1e-6*np.eye(2), grad)
        b = b - step
        if np.max(np.abs(step)) < 1e-8: break
    return b
rows, scored = [], []
for q in sorted(oos.quarter.unique()):
    hist = oos[oos.quarter < q]
    if hist.quarter.nunique() < 4: continue
    b = cond_logit(hist)
    te = oos[oos.quarter == q].copy()
    te['p_est'] = softmax_race(te.assign(s=b[0]*np.log(te.p_ab_oos.clip(1e-9))+b[1]*np.log(te.p_market.clip(1e-9))), 's')
    te['p_prior'] = softmax_race(te.assign(s=0.14*np.log(te.p_ab_oos.clip(1e-9))+0.78*np.log(te.p_market.clip(1e-9))), 's')
    te['beta1'], te['beta2'] = b
    scored.append(te)
    rows.append(dict(quarter=str(q), races=te.race_id.nunique(), beta1=round(b[0],4), beta2=round(b[1],4),
                     hist_races=hist.race_id.nunique()))
sc = pd.concat(scored).reset_index(drop=True)
pd.DataFrame(rows).to_csv(OUT/'quarterly_betas.csv', index=False)
def metrics(d, col):
    w = d[d.win==1]
    return dict(logloss_race=round(float(-np.log(w[col].clip(1e-9)).mean()),4),
                brier_row=round(float(((d[col]-d.win)**2).mean()),4),
                top1_hit=round(float((d.loc[d.groupby('race_id')[col].idxmax()].win==1).mean()),4))
summ = {c: metrics(sc, c) for c in ['p_market','p_ab_oos','p_prior','p_est']}
summ['_sample'] = dict(races=int(sc.race_id.nunique()), rows=int(len(sc)),
                       quarters=f"{sc.quarter.min()}..{sc.quarter.max()}")
# Stage 3: meta-labeling. Primary: p_est EV>=8% at final odds. Meta logistic on
# prior quarters' candidates predicts win; filter meta_p>=0.5 (pre-registered here).
sc['ev_est'] = sc.p_est*sc.win_odds - 1
print('est EV>=8% candidates', int((sc.ev_est>=0.08).sum()), 'max EV', float(sc.ev_est.max()))
# Primary for meta-labeling = formal prior-stack candidates (est-stack yields ~none)
sc['ev_prior'] = sc.p_prior*sc.win_odds - 1
cand = sc[sc.ev_prior >= 0.08].copy()
cand['p_est'] = cand['p_prior']  # meta feature slot = primary prob
MF = ['p_est','p_market','win_odds','draw_rel','wt_rel','field_size_calc']
cand['ratio'] = cand.p_est/cand.p_market; MF = MF+['ratio']
meta_parts = []
for q in sorted(cand.quarter.unique()):
    tr, te = cand[cand.quarter < q], cand[cand.quarter == q].copy()
    if len(tr) < 50 or te.empty: continue
    mu, sd = tr[MF].mean(), tr[MF].std().replace(0,1)
    X = lambda d: np.c_[np.ones(len(d)), ((d[MF]-mu)/sd).fillna(0).values]
    w = fit_logistic(X(tr), tr.win.values.astype(float), l2=1e-2)
    te['meta_p'] = 1/(1+np.exp(-X(te)@w))
    meta_parts.append(te)
meta = pd.concat(meta_parts)
def roi(d):
    if len(d)==0: return dict(bets=0)
    ret = (d.win*d.win_odds*10).sum(); cost = len(d)*10
    return dict(bets=int(len(d)), hit=round(float(d.win.mean()),4),
                roi_pct=round(float((ret-cost)/cost*100),2), net=round(float(ret-cost),1))
summ['meta_unfiltered'] = roi(meta)
for t in [0.02,0.05,0.10,0.5]:
    summ[f'meta_filtered_p>={t}'] = roi(meta[meta.meta_p>=t])
summ['meta_p_max'] = round(float(meta.meta_p.max()),4)
summ['meta_quarters'] = f"{meta.quarter.min()}..{meta.quarter.max()}"
# market-only EV candidates for comparison (same odds, p_market)
sc['ev_mkt'] = sc.p_market*sc.win_odds-1
summ['market_ev8_candidates'] = roi(sc[sc.ev_mkt>=0.08])
print('candidates', len(cand)); print(json.dumps(summ, indent=1))
json.dump(summ, open(OUT/'summary.json','w'), indent=1)
