#!/usr/bin/env python3
"""有紀律backtest迭代 研究only。訓練<=2022選擇,測試2024-2025驗證,2023緩衝。
正式模型0.14/0.78同暫定規則不變。win_odds疑似最終賠率非T-5。"""
import pandas as pd, numpy as np, sqlite3, pathlib, itertools
ROOT=pathlib.Path.home()/"workspace/hkjc-quant-handoff/research_exports"
df=pd.read_csv(ROOT/"feature_store_v2.csv.gz",parse_dates=['date'])
con=sqlite3.connect(pathlib.Path.home()/"workspace/horse-racing-research/external/hkjc.sqlite")
extra=pd.read_sql("SELECT date,venue,race_no,horse_code,race_class,win_div,place_div FROM runners",con)
extra['date']=pd.to_datetime(extra['date'])
df=df.merge(extra,on=['date','venue','race_no','horse_code'],how='left')
df['year']=df.date.dt.year
def stack(pa,pm,b1,b2):
    s=np.exp(b1*np.log(pa.clip(1e-9))+b2*np.log(pm.clip(1e-9)))
    return s/df.groupby('race_id')[s.name if hasattr(s,'name') else 'x'].transform('sum') if False else s
def norm(s): return s.groupby(df.race_id).transform(lambda x:x/x.sum())
df['p_prior']=norm(np.exp(0.14*np.log(df.p_ability.clip(1e-9))+0.78*np.log(df.p_market.clip(1e-9))))
df['p_est']=norm(np.exp(-0.0652*np.log(df.p_ability.clip(1e-9))+1.0861*np.log(df.p_market.clip(1e-9))))
tr=df[df.year<=2022]; te=df[df.year.between(2024,2025)].copy()
print('train races',tr.race_id.nunique(),'test',te.race_id.nunique(),'place_div nonnull',df.place_div.notna().mean())

def bet_stats(d,mask):
    b=d[mask]
    if len(b)==0: return dict(n=0,hit=np.nan,roi=np.nan,pnl=0)
    pay=np.where(b.win.values==1,np.where(b.win_div.fillna(0).values>0,b.win_div.values,b.win_odds.values*10),0)
    return dict(n=len(b),hit=b.win.mean(),roi=(pay.sum()-10*len(b))/(10*len(b)),pnl=pay.sum()-10*len(b))

# 1 filters: selection pre-registered grid, report train+test both (no test-based selection claim)
rows=[]
for model in ['p_prior','p_est','p_market']:
    for dname,d in [('train<=2022',tr),('test2024-25',te)]:
        ev=d[model]*d.win_odds-1
        conds={'EV>=8%':ev>=.08,'EV>=12%':ev>=.12,'EV>=15%':ev>=.15,'EV>=20%':ev>=.20,
               'EV8-30%':(ev>=.08)&(ev<=.30),'EV8-50%':(ev>=.08)&(ev<=.50),
               'EV>=8%&p>0.15':(ev>=.08)&(d[model]>0.15),'EV>=8%&p>0.20':(ev>=.08)&(d[model]>0.20),
               'p>0.15 top? all':d[model]>0.15,'p>0.20 all':d[model]>0.20,
               'EV>=8% 沙田':(ev>=.08)&(d.venue=='沙田'),'EV>=8% 跑馬地':(ev>=.08)&(d.venue=='跑馬地')}
        for cname,m in conds.items():
            s=bet_stats(d,m.values); rows.append(dict(model=model,period=dname,filter=cname,**s))
        # class bands EV>=8
        for cls,g in d.groupby(d.race_class.fillna('空白')):
            m=(ev.loc[g.index]>=.08)
            if m.sum()>=20:
                s=bet_stats(g,m.values); rows.append(dict(model=model,period=dname,filter=f'EV>=8% class={cls}',**s))
filt=pd.DataFrame(rows); filt.to_csv(ROOT/'backtest_filters_2026-12-23.csv',index=False)
print(filt[filt.period=='test2024-25'].sort_values('roi',ascending=False).head(20).to_string())

# 2 feature slim conditional logit (standardize train)
def fit_clogit(d,feats):
    # same recipe as build/deep_analysis: binary logistic GD, then race softmax
    X=np.c_[np.ones(len(d)),d[feats].values]; y=d.win.values.astype(float); w=np.zeros(X.shape[1])
    for _ in range(300):
        pr=1/(1+np.exp(-X@w)); g=X.T@(pr-y)/len(y)+1e-3*np.r_[0,w[1:]]; w-=0.5*g
    return w
def predict(d,feats,w,mu,sd):
    X=np.c_[np.ones(len(d)),((d[feats]-mu)/sd).values]; z=X@w
    s=pd.Series(np.exp(z-z.max()),index=d.index); return (s/s.groupby(d.race_id).transform('sum')).values
def logloss(d,p):
    p=np.clip(p,1e-12,1-1e-12); y=d.win.values; return -(y*np.log(p)+(1-y)*np.log(1-p)).mean()
FEATS={'full11':['h_winrate','h_placerate','h_last_place','h_days','h_dist_placerate','h_venue_placerate','j_winrate','t_winrate','draw_rel','wt_rel','field_size_calc'],
 'slim2':['h_last_place','j_winrate'],'slim3':['h_last_place','j_winrate','draw_rel'],
 'slim4':['h_last_place','j_winrate','draw_rel','h_venue_placerate']}
rows2=[]
for name,feats in FEATS.items():
    mu,sd=tr[feats].mean(),tr[feats].std().replace(0,1)
    dtr=tr.copy(); dtr[feats]=(tr[feats]-mu)/sd
    beta=fit_clogit(dtr,feats)
    for dname,d in [('train',tr),('test',te)]:
        p=predict(d,feats,beta,mu,sd)
        top=pd.Series(p,index=d.index).groupby(d.race_id).idxmax()
        s=bet_stats(d.loc[top],np.ones(len(top),bool))
        rows2.append(dict(model=name,period=dname,logloss=logloss(d,p),top_hit=s['hit'],top_roi=s['roi'],beta=';'.join(f'{f}={b:.3f}' for f,b in zip(feats,beta[1:]))))
    # slim stacked with market, beta re-est on train only via grid-free: use fixed prior/est forms
    pa_tr=predict(tr,feats,beta,mu,sd); pa_te=predict(te,feats,beta,mu,sd)
    for lbl,b1,b2 in [('priorStack',0.14,0.78),('estStack',-0.0652,1.0861)]:
        for dname,d,pa in [('train',tr,pa_tr),('test',te,pa_te)]:
            raw=np.exp(b1*np.log(np.clip(pa,1e-9,1))+b2*np.log(d.p_market.clip(1e-9).values))
            s=pd.Series(raw,index=d.index); p=(s/s.groupby(d.race_id).transform('sum')).values
            top=pd.Series(p,index=d.index).groupby(d.race_id).idxmax()
            st=bet_stats(d.loc[top],np.ones(len(top),bool))
            rows2.append(dict(model=f'{name}+{lbl}',period=dname,logloss=logloss(d,p),top_hit=st['hit'],top_roi=st['roi'],beta=''))
slim=pd.DataFrame(rows2); slim.to_csv(ROOT/'backtest_slim_2026-12-23.csv',index=False)
print(slim.to_string())

# 3 place pool: no pre-race place odds; selection by model, payout place_div actual. Harville approx place prob from p_est
def harville_place(d,pcol):
    # approx: p_place = p + sum_j p_j * p/(1-p_j) ... simplified top3 via sequential approx per race (vectorized loop races ok)
    out=np.zeros(len(d))
    for _,idx in d.groupby('race_id').groups.items():
        pos=d.index.get_indexer(idx); p=d.loc[idx,pcol].values
        pp=p.copy()
        for i in range(len(p)):
            for j in range(len(p)):
                if i!=j: pp[i]+=p[j]*p[i]/max(1-p[j],1e-9)
                for k in range(len(p)):
                    if len({i,j,k})==3: pp[i]+=p[j]*(p[k]/max(1-p[j],1e-9))*(p[i]/max(1-p[j]-p[k],1e-9))
        out[pos]=np.clip(pp,0,1)
    return out
rows3=[]
for dname,d in [('train',tr),('test',te)]:
    dd=d.copy(); dd['p_place_est']=harville_place(dd,'p_est'); dd['placed']=(dd.place_num<=3).astype(int)
    for strat,mask in [('top1 place bet',dd.groupby('race_id').p_est.transform('max')==dd.p_est),
                       ('p_place>0.5',dd.p_place_est>0.5),('p_place>0.6',dd.p_place_est>0.6)]:
        b=dd[mask.values]
        pay=np.where(b.placed.values==1,b.place_div.fillna(0).values,0)
        rows3.append(dict(period=dname,strategy=strat,n=len(b),hit=b.placed.mean(),
                          roi=np.nan,  # place_div只記錄頭馬,位置ROI不可靠 NOT_COMPUTABLE
                          missing_place_div=int(((b.placed==1)&(b.place_div.isna())).sum())))
place=pd.DataFrame(rows3); place.to_csv(ROOT/'backtest_place_2026-12-23.csv',index=False)
print(place.to_string())

# 4 rolling window: estimate stacking beta each year on prior years, validate next year
def fit_beta(d):
    la=np.log(d.p_ability.clip(1e-9).values); lm=np.log(d.p_market.clip(1e-9).values)
    X=np.column_stack([la,lm]); y=d.win.values; codes=pd.factorize(d.race_id)[0]; beta=np.array([0.14,0.78])
    for it in range(50):
        z=X@beta; ez=np.exp(z-z.max()); den=np.zeros(codes.max()+1); np.add.at(den,codes,ez); p=ez/den[codes]
        g=X.T@(y-p); H=-(X.T@(X*p[:,None])); Xp=np.zeros((codes.max()+1,2)); np.add.at(Xp,codes,X*p[:,None]); H=H+Xp.T@Xp
        step=np.linalg.solve(H,g); beta-=step
        if np.max(np.abs(step))<1e-9: break
    return beta
rows4=[]
for yr in range(2019,2026):
    dtr=df[df.year<yr]; dte=df[df.year==yr]
    if len(dte)==0: continue
    b=fit_beta(dtr)
    for lbl,(b1,b2) in [('rolling_est',tuple(b)),('prior',(0.14,0.78)),('market',(0,1))]:
        raw=np.exp(b1*np.log(dte.p_ability.clip(1e-9))+b2*np.log(dte.p_market.clip(1e-9)))
        p=norm(raw).values
        top=pd.Series(p,index=dte.index).groupby(dte.race_id).idxmax()
        s=bet_stats(dte.loc[top],np.ones(len(top),bool))
        rows4.append(dict(test_year=yr,model=lbl,beta1=b1,beta2=b2,races=dte.race_id.nunique(),logloss=logloss(dte,p),top_hit=s['hit'],top_roi=s['roi']))
roll=pd.DataFrame(rows4); roll.to_csv(ROOT/'backtest_rolling_2026-12-23.csv',index=False)
print(roll.to_string())
