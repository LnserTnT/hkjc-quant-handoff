#!/usr/bin/env python3
"""歷史特徵底庫 + P0 樣本外驗證 v2。
來源: nicknickng2020/hkjc-racing-db hkjc.sqlite (整理版, 已去重), 原始 tianxi-racing 已下載存檔對照。
Point-in-time: 特徵只用該賽日之前數據 (expanding, 按日更新, 同日賽事互不洩漏)。
賽後欄位 (place/finish_time/lbw/running_pos/div/commentary) 只作標籤, 不入特徵。
win_odds 作市場輸入, 非 T-5, 定義未核實 (疑似最終賠率)。
ability-recon: 歷史重構版, logistic 係數只用訓練期 <=2022 估計, 測試期 2024-2025, 2023 緩衝。
Stacking 固定 0.14/0.78 logit, 不調整。禁止測試集調參。
"""
import sqlite3, pathlib, math
import numpy as np, pandas as pd
from collections import defaultdict

DB = pathlib.Path.home()/"workspace/horse-racing-research/external/hkjc.sqlite"
OUT = pathlib.Path.home()/"workspace/hkjc-quant-handoff/research_exports"
OUT.mkdir(parents=True, exist_ok=True)

con = sqlite3.connect(DB)
df = pd.read_sql("SELECT * FROM runners WHERE started=1 AND win_odds>0 AND win_odds<999", con)
df['date'] = pd.to_datetime(df['date'])
df = df.sort_values(['date','venue','race_no','horse_no']).reset_index(drop=True)
df['race_id'] = df['date'].dt.strftime('%Y-%m-%d')+'|'+df['venue']+'|'+df['race_no'].astype(str)
df['win'] = (df['place_num']==1).astype(int)
df['placed'] = (df['place_num']<=3).astype(int)
print('runners', len(df), 'races', df.race_id.nunique(), df.date.min(), df.date.max())

# ---- expanding point-in-time features, update after each race day ----
horse = defaultdict(lambda: dict(n=0,w=0,p=0,last=None,last_place=np.nan,dist=defaultdict(lambda:[0,0]),venue=defaultdict(lambda:[0,0])))
jock = defaultdict(lambda: [0,0]); train_ = defaultdict(lambda: [0,0])
rows = []
for day, daydf in df.groupby('date', sort=True):
    for r in daydf.itertuples():
        h = horse[r.horse_code]
        dn, dp = h['dist'][int(r.distance_m) if r.distance_m==r.distance_m else 0]; vn, vp = h['venue'][r.venue]
        jn, jw = jock[r.jockey]; tn, tw = train_[r.trainer]
        rows.append(dict(
            idx=r.Index,
            h_starts=h['n'],
            h_winrate=(h['w']+1)/(h['n']+12),          # shrink to ~field avg
            h_placerate=(h['p']+3)/(h['n']+12),
            h_last_place=h['last_place'] if h['n'] else 7.0,
            h_days=(day-h['last']).days if h['last'] is not None else 60,
            h_dist_placerate=(dp+1)/(dn+4),
            h_venue_placerate=(vp+1)/(vn+4),
            j_winrate=(jw+2)/(jn+25),
            t_winrate=(tw+2)/(tn+25),
        ))
    for r in daydf.itertuples():  # update AFTER whole day
        h = horse[r.horse_code]; h['n']+=1; h['w']+=r.win; h['p']+=r.placed
        h['last']=day; h['last_place']=r.place_num if pd.notna(r.place_num) else 14
        d=h['dist'][int(r.distance_m) if r.distance_m==r.distance_m else 0]; d[0]+=1; d[1]+=r.placed
        v=h['venue'][r.venue]; v[0]+=1; v[1]+=r.placed
        j=jock[r.jockey]; j[0]+=1; j[1]+=r.win
        t=train_[r.trainer]; t[0]+=1; t[1]+=r.win
feat = pd.DataFrame(rows).set_index('idx')
df = df.join(feat)
# race-relative pre-race known fields
df['draw_rel'] = df.groupby('race_id')['draw'].transform(lambda s: s/s.max())
df['wt_rel'] = df['actual_wt_lbs'] - df.groupby('race_id')['actual_wt_lbs'].transform('mean')
df['field_size_calc'] = df.groupby('race_id')['horse_code'].transform('count')
FEATURES = ['h_winrate','h_placerate','h_last_place','h_days','h_dist_placerate',
            'h_venue_placerate','j_winrate','t_winrate','draw_rel','wt_rel','field_size_calc']
df[FEATURES] = df[FEATURES].fillna(df[FEATURES].median())

# ---- ability-recon: logistic (numpy GD, L2) trained ONLY <=2022 ----
tr = df[df.date.dt.year<=2022]; va = df[df.date.dt.year==2023]; te = df[df.date.dt.year.between(2024,2025)]
mu, sd = tr[FEATURES].mean(), tr[FEATURES].std().replace(0,1)
def X(d): return np.c_[np.ones(len(d)), ((d[FEATURES]-mu)/sd).values]
Xtr, ytr = X(tr), tr['win'].values.astype(float)
w = np.zeros(Xtr.shape[1])
for it in range(300):
    p = 1/(1+np.exp(-Xtr@w)); g = Xtr.T@(p-ytr)/len(ytr) + 1e-3*np.r_[0,w[1:]]
    w -= 0.5*g
print('ability-recon coefs', dict(zip(['const']+FEATURES, np.round(w,3))))
df['ability_score'] = X(df)@w

# ---- per-race probabilities ----
def softmax(s):
    e = np.exp(s-s.max()); return e/e.sum()
df['p_market_raw'] = 1/df['win_odds']
df['p_market'] = df.groupby('race_id')['p_market_raw'].transform(lambda s: s/s.sum())
df['p_ability'] = df.groupby('race_id')['ability_score'].transform(softmax)
eps=1e-9
df['stack_score'] = 0.14*np.log(df['p_ability']+eps)+0.78*np.log(df['p_market']+eps)
df['p_stack'] = df.groupby('race_id')['stack_score'].transform(softmax)

def metrics(d, col):
    p = np.clip(d[col].values, eps, 1); y = d['win'].values
    ll = -np.mean(y*np.log(p)+(1-y)*np.log(1-p))
    brier = np.mean((p-y)**2)
    # top-pick ROI fixed $10, payout win_div (per $10, incl stake); fallback odds*10
    top = d.loc[d.groupby('race_id')[col].idxmax()]
    pay = np.where(top['win'].values==1, np.where(top['win_div'].values>0, top['win_div'].values, top['win_odds'].values*10), 0)
    roi = pay.sum()/(10*len(top))-1
    hit = top['win'].mean()
    return dict(races=d.race_id.nunique(), runners=len(d), logloss=round(ll,4), brier=round(brier,4),
                top_pick_hit_rate=round(hit,4), roi_fixed10=round(roi,4))

res=[]
for name, d in [('train_<=2022',tr),('buffer_2023',va),('test_2024_2025',te)]:
    dd = df.loc[d.index]
    for model,col in [('market','p_market'),('ability_recon','p_ability'),('stack_0.14_0.78','p_stack')]:
        res.append(dict(period=name, model=model, **metrics(dd,col)))
res=pd.DataFrame(res); print(res.to_string(index=False))
res.to_csv(OUT/'oos_results_v2_2026-12-23.csv', index=False)

# calibration bins on test
cal=[]
tedf=df.loc[te.index]
for model,col in [('market','p_market'),('ability_recon','p_ability'),('stack_0.14_0.78','p_stack')]:
    bins=pd.cut(tedf[col],[0,.02,.05,.1,.2,.35,1])
    g=tedf.groupby(bins,observed=True).agg(n=('win','size'),pred=(col,'mean'),actual=('win','mean'))
    for b,row in g.iterrows():
        cal.append(dict(model=model,bin=str(b),n=int(row.n),pred_mean=round(row.pred,4),actual_rate=round(row.actual,4)))
pd.DataFrame(cal).to_csv(OUT/'oos_calibration_v2_2026-12-23.csv',index=False)

# feature store sample + dictionary
keep=['date','venue','race_no','race_id','horse_no','horse_code','jockey','trainer','distance_m','draw','actual_wt_lbs','win_odds','win','place_num']+FEATURES+['p_market','p_ability','p_stack']
df[keep].to_parquet(OUT/'feature_store_v2.parquet') if False else df[keep].to_csv(OUT/'feature_store_v2.csv.gz',index=False,compression='gzip')
pd.DataFrame({'feature':FEATURES,'point_in_time':'expanding, strictly before race day (draw/wt/field pre-race known)'}).to_csv(OUT/'feature_dictionary_v2.csv',index=False)
print('done')
