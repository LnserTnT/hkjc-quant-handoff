#!/usr/bin/env python3
"""下一階段研究 only:1獨一前領嚴格驗證 2保守下限EV 4基本面重建。
正式模型0.14/0.78、暫定規則、帳本絕對不變,唔推送。
限制:win_odds疑似最終賠率非T-5;ability-recon!=即時v2;第三方授權未明僅內部;
資料庫無分段時間欄位(2025 200米子分段不在此庫),跑法只用running_pos全年份同一定義;
獨一前領係事後子集,bootstrap CI唔修正多重比較/挑選偏差。"""
import pandas as pd, numpy as np, sqlite3, pathlib
from scipy.optimize import minimize
rng=np.random.default_rng(20261223)
ROOT=pathlib.Path.home()/"workspace/hkjc-quant-handoff/research_exports"
df=pd.read_csv(ROOT/"feature_store_v2.csv.gz",parse_dates=['date'])
con=sqlite3.connect(pathlib.Path.home()/"workspace/horse-racing-research/external/hkjc.sqlite")
extra=pd.read_sql("SELECT date,venue,race_no,horse_code,race_class,going,course,running_pos,finish_time,win_div,started FROM runners",con)
extra['date']=pd.to_datetime(extra['date'])
df=df.merge(extra,on=['date','venue','race_no','horse_code'],how='left')
df=df.sort_values(['date','venue','race_no','horse_no']).reset_index(drop=True)
df['year']=df.date.dt.year
def norm(s): return s.groupby(df.race_id).transform(lambda x:x/x.sum())
df['p_prior']=norm(np.exp(0.14*np.log(df.p_ability.clip(1e-9))+0.78*np.log(df.p_market.clip(1e-9))))
df['pay']=np.where(df.win==1,np.where(df.win_div.fillna(0)>0,df.win_div,df.win_odds*10),0)
df['pnl']=df.pay-10
def pos(s,idx):
    if not isinstance(s,str) or not s.strip(): return np.nan
    t=s.split()
    try: return float(t[idx])
    except: return np.nan
df['early_rel']=df.running_pos.map(lambda s:pos(s,0))/df.field_size_calc
df['late_rel']=df.running_pos.map(lambda s:pos(s,-1))/df.field_size_calc
g=df.groupby('horse_code',sort=False)
df['style_score']=g['early_rel'].transform(lambda x:x.shift().rolling(5,min_periods=2).mean())
df['style_n']=g['early_rel'].transform(lambda x:x.shift().rolling(5,min_periods=1).count())
df['late_score']=g['late_rel'].transform(lambda x:x.shift().rolling(5,min_periods=2).mean())
# 完成速度代理:上仗每米秒數 vs 同場地距離歷史中位(只用之前賽事)
df['finish_sec']=df.finish_time.map(lambda s:(lambda p:float(p[0])*60+float(p[1]) if len(p)==2 else np.nan)(str(s).split(':')) if isinstance(s,str) and ':' in s else np.nan)
df['sec_per_m']=df.finish_sec/df.distance_m
win_t=df[df.win==1][['race_id','date','venue','distance_m','sec_per_m']].drop_duplicates('race_id').sort_values('date')
win_t['hist_med']=win_t.groupby(['venue','distance_m'])['sec_per_m'].transform(lambda x:x.shift().expanding(min_periods=20).median())
df=df.merge(win_t[['race_id','hist_med']],on='race_id',how='left')
df['speed_rel']=df.hist_med-df.sec_per_m  # 正=快過歷史中位(本場賽後,只作下仗歷史)
df['h_speed']=df.groupby('horse_code',sort=False)['speed_rel'].transform(lambda x:x.shift().rolling(3,min_periods=1).mean())
df['h_early']=df.style_score; df['h_late']=df.late_score
# 騎練近30/90日勝率 Bayesian shrinkage (prior 0.08, strength 50),只用之前賽日
for who in ['jockey','trainer']:
    for days in [30,90]:
        # 按日彙總再 rolling 時間窗,shift一日避免同日洩漏
        daily=df.groupby([who,'date']).agg(w=('win','sum'),n=('win','size')).reset_index().sort_values('date')
        out=[]
        for _,sub in daily.groupby(who,sort=False):
            sub=sub.set_index('date').sort_index()
            w=sub['w'].rolling(f'{days}D').sum().shift(1); n=sub['n'].rolling(f'{days}D').sum().shift(1)
            # shift(1)後窗口含至前一日;近似可接受並註明
            out.append(pd.DataFrame({who:sub.index.name and sub.reset_index()[who].values,'date':sub.index,
                                     f'{who[0]}{days}':((w.fillna(0)+0.08*50)/(n.fillna(0)+50)).values}))
        m=pd.concat(out)
        df=df.merge(m,on=[who,'date'],how='left')
# 檔位x場地x距離歷史勝率 shrinkage (expanding,shift)
df['draw_bucket']=pd.cut(df.draw_rel,[0,.25,.5,.75,1.01],labels=[0,1,2,3]).astype(float)
key=['venue','distance_m','draw_bucket']
gg=df.groupby(key,sort=False)['win']
df['draw_hist']= (gg.transform(lambda x:x.shift().cumsum()).fillna(0)+0.08*100)/(gg.transform(lambda x:x.shift().notna().cumsum()).fillna(0)+100)

def roi_stats(b):
    if len(b)==0: return dict(n=0,hit=np.nan,roi=np.nan)
    return dict(n=len(b),hit=round(b.win.mean(),4),roi=round(b.pnl.sum()/(10*len(b)),4))

# ===== 1 獨一前領嚴格驗證 =====
rows=[]
for thr,minn in [(0.33,2),(0.25,2),(0.40,2),(0.33,3)]:
    style=np.where(df.style_n>=minn,np.where(df.style_score<=thr,'front','other'),'unknown')
    nfront=pd.Series(style=='front').groupby(df.race_id).transform('sum')
    lone=df[(style=='front')&(nfront==1)]
    for yr in sorted(lone.year.unique()):
        rows.append(dict(definition=f'thr{thr}_min{minn}',year=int(yr),**roi_stats(lone[lone.year==yr])))
    for label,sub in [('train<=2022',lone[lone.year<=2022]),('2023_buffer',lone[lone.year==2023]),
                      ('test2024-25',lone[lone.year.between(2024,2025)]),('2026',lone[lone.year==2026])]:
        rows.append(dict(definition=f'thr{thr}_min{minn}',year=label,**roi_stats(sub)))
pd.DataFrame(rows).to_csv(ROOT/'next_stage_lone_front_yearly.csv',index=False)
# bootstrap by race day,主定義
style=np.where(df.style_n>=2,np.where(df.style_score<=0.33,'front','other'),'unknown')
nfront=pd.Series(style=='front').groupby(df.race_id).transform('sum')
lone=df[(style=='front')&(nfront==1)].copy(); lone['day']=lone.date.astype(str)+'|'+lone.venue
boot=[]
for label,sub in [('train<=2022',lone[lone.year<=2022]),('2023_buffer',lone[lone.year==2023]),
                  ('test2024-25',lone[lone.year.between(2024,2025)]),('2026',lone[lone.year==2026]),
                  ('2023+2026_independent',lone[lone.year.isin([2023,2026])])]:
    days=sub.groupby('day').agg(pnl=('pnl','sum'),n=('pnl','size'))
    if len(days)<10: continue
    idx=rng.integers(0,len(days),size=(2000,len(days)))
    rois=days.pnl.values[idx].sum(1)/(10*days.n.values[idx].sum(1))
    boot.append(dict(period=label,n_bets=len(sub),n_days=len(days),roi=round(sub.pnl.sum()/(10*len(sub)),4),
                     ci_lo=round(np.percentile(rois,2.5),4),ci_hi=round(np.percentile(rois,97.5),4),
                     p_roi_le_0=round((rois<=0).mean(),4)))
pd.DataFrame(boot).to_csv(ROOT/'next_stage_lone_front_bootstrap.csv',index=False)
print('lone front bootstrap'); print(pd.DataFrame(boot).to_string(index=False))
print(pd.DataFrame(rows).query("definition=='thr0.33_min2'").to_string(index=False))

# ===== 2 保守下限EV =====
rows2=[]
for pname,d in [('train<=2022',df[df.year<=2022]),('test2024-25',df[df.year.between(2024,2025)])]:
    ev=d.p_prior*d.win_odds-1
    for label,mask in [('EV>=8%',ev>=.08),('EV>=20%',ev>=.20)]:
        rows2.append(dict(period=pname,filter=label,**roi_stats(d[mask])))
    for z,neff in [(1.0,50),(1.0,100),(1.64,100),(1.0,25)]:
        p_lo=(d.p_prior-z*np.sqrt(d.p_prior*(1-d.p_prior)/neff)).clip(lower=0)
        ev_lo=p_lo*d.win_odds-1
        for thr in [0,.08]:
            rows2.append(dict(period=pname,filter=f'EVlower z{z} Neff{neff} >={thr:.0%}',**roi_stats(d[ev_lo>=thr])))
    for hair in [0.1,0.2,0.3,0.5]:
        ev_lo=d.p_prior*(1-hair)*d.win_odds-1
        for thr in [0,.08]:
            rows2.append(dict(period=pname,filter=f'EVlower haircut{hair:.0%} >={thr:.0%}',**roi_stats(d[ev_lo>=thr])))
pd.DataFrame(rows2).to_csv(ROOT/'next_stage_conservative_ev.csv',index=False)
print(pd.DataFrame(rows2).to_string(index=False))

# ===== 4 基本面重建 softmax條件logit =====
feats=['h_winrate','h_placerate','h_last_place','h_days','h_dist_placerate','h_venue_placerate',
       'draw_rel','wt_rel','h_early','h_late','h_speed','j30','j90','t30','t90','draw_hist']
X=df[feats].copy()
X['h_last_place']=-X['h_last_place']; X['h_days']=-np.log1p(X['h_days'].clip(lower=0))
X['h_early']=-X['h_early']
tr_mask=df.year<=2022; te_mask=df.year.between(2024,2025)
mu,sd=X[tr_mask].mean(),X[tr_mask].std().replace(0,1)
Z=((X-mu)/sd).fillna(0).values
y=df.win.values; race=df.race_id.values
# race index groups
uniq,inv=np.unique(race,return_inverse=True)
def nll(beta,mask,lam=1.0):
    s=Z[mask]@beta; r=inv[mask]; yy=y[mask]
    mx=pd.Series(s).groupby(r).transform('max').values
    e=np.exp(s-mx); denom=pd.Series(e).groupby(r).transform('sum').values
    ll=(yy*(s-mx-np.log(denom))).sum()
    return -ll+lam*np.sum(beta**2)
res=minimize(nll,np.zeros(len(feats)),args=(tr_mask.values,),method='BFGS')
beta=res.x
s_all=Z@beta
e=np.exp(s_all-pd.Series(s_all).groupby(race).transform('max').values)
df['p_fund']=e/pd.Series(e).groupby(race).transform('sum').values
# stack fund+market係數訓練期估計
def nll2(b,mask):
    s=b[0]*np.log(df.p_fund.clip(1e-9).values[mask])+b[1]*np.log(df.p_market.clip(1e-9).values[mask])
    r=inv[mask]; yy=y[mask]; mx=pd.Series(s).groupby(r).transform('max').values
    ee=np.exp(s-mx); den=pd.Series(ee).groupby(r).transform('sum').values
    return -(yy*(s-mx-np.log(den))).sum()
res2=minimize(nll2,np.array([0.14,0.78]),args=(tr_mask.values,),method='BFGS')
s2=res2.x[0]*np.log(df.p_fund.clip(1e-9))+res2.x[1]*np.log(df.p_market.clip(1e-9))
df['p_fund_stack']=norm(np.exp(s2))
def metrics(d,col):
    p=d[col].clip(1e-9); ll=-(d.win*np.log(p)+(1-d.win)*np.log(1-p)).mean()  # binary per-runner,同oos v2口徑
    top=d.loc[d.groupby('race_id')[col].idxmax()]
    return dict(logloss=round(ll,4),brier=round(((p-d.win)**2).mean(),4),
                top1_hit=round(top.win.mean(),4),top1_roi=round(top.pnl.sum()/(10*len(top)),4),races=d.race_id.nunique())
rows4=[]
for pname,mask in [('train<=2022',tr_mask),('test2024-25',te_mask)]:
    for col in ['p_market','p_ability','p_prior','p_fund','p_fund_stack']:
        rows4.append(dict(period=pname,model=col,**metrics(df[mask],col)))
pd.DataFrame(rows4).to_csv(ROOT/'next_stage_fundamental_rebuild.csv',index=False)
pd.DataFrame(dict(feature=feats,beta=beta.round(4))).to_csv(ROOT/'next_stage_fundamental_coefs.csv',index=False)
print(pd.DataFrame(rows4).to_string(index=False))
print('stack coefs fund/market',res2.x.round(4))
print(pd.DataFrame(dict(feature=feats,beta=beta.round(3))).sort_values('beta',ascending=False).to_string(index=False))
