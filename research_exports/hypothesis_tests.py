#!/usr/bin/env python3
"""小規模假設測試 研究only。訓練<=2022選擇,2023緩衝,測試2024-2025驗證。
正式模型0.14/0.78同暫定規則不變。win_odds疑似最終賠率非T-5(對市場有利)。
假設預先定,訓練+測試兩期一併報告,唔用測試期揀參數。"""
import pandas as pd, numpy as np, sqlite3, pathlib
ROOT=pathlib.Path.home()/"workspace/hkjc-quant-handoff/research_exports"
df=pd.read_csv(ROOT/"feature_store_v2.csv.gz",parse_dates=['date'])
con=sqlite3.connect(pathlib.Path.home()/"workspace/horse-racing-research/external/hkjc.sqlite")
extra=pd.read_sql("SELECT date,venue,race_no,horse_code,race_class,win_div FROM runners",con)
extra['date']=pd.to_datetime(extra['date'])
df=df.merge(extra,on=['date','venue','race_no','horse_code'],how='left')
df['year']=df.date.dt.year
def norm(s): return s.groupby(df.race_id).transform(lambda x:x/x.sum())
df['p_prior']=norm(np.exp(0.14*np.log(df.p_ability.clip(1e-9))+0.78*np.log(df.p_market.clip(1e-9))))
df['p_est']=norm(np.exp(-0.0652*np.log(df.p_ability.clip(1e-9))+1.0861*np.log(df.p_market.clip(1e-9))))
tr=df[df.year<=2022]; te=df[df.year.between(2024,2025)]
print('train races',tr.race_id.nunique(),'test',te.race_id.nunique())

def bet_stats(d,mask):
    b=d[np.asarray(mask)]
    if len(b)==0: return dict(n=0,hit=np.nan,roi=np.nan,pnl=0.0)
    pay=np.where(b.win.values==1,np.where(b.win_div.fillna(0).values>0,b.win_div.values,b.win_odds.values*10),0)
    return dict(n=len(b),hit=round(b.win.mean(),4),roi=round((pay.sum()-10*len(b))/(10*len(b)),4),pnl=round(pay.sum()-10*len(b),1))

rows=[]
def add(hyp,model,period,d,mask,label):
    rows.append(dict(hypothesis=hyp,model=model,period=period,filter=label,**bet_stats(d,mask)))

for pname,d in [('train<=2022',tr),('test2024-25',te)]:
    for model in ['p_prior','p_est','p_market']:
        p=d[model]; ev=p*d.win_odds-1
        # H1 冷門過濾強化 (base EV>=8%)
        base=ev>=.08
        add('H1_longshot_filter',model,pname,d,base,'EV>=8% (base)')
        add('H1_longshot_filter',model,pname,d,base&~((p<.08)&(ev>.25)),'EV>=8% excl p<0.08&EV>25%')
        add('H1_longshot_filter',model,pname,d,base&~((p<.05)&(ev>.25)),'EV>=8% excl p<0.05&EV>25%')
        add('H1_longshot_filter',model,pname,d,base&(p>=.08),'EV>=8% & p>=0.08')
        add('H1_longshot_filter',model,pname,d,base&(p>=.12),'EV>=8% & p>=0.12')
        add('H1_longshot_filter',model,pname,d,(ev>=.08)&(ev<=.25),'EV 8-25%')
        # H2 場地差異
        add('H2_venue',model,pname,d,base&(d.venue=='沙田'),'EV>=8% 沙田only')
        add('H2_venue',model,pname,d,base&(d.venue=='跑馬地'),'EV>=8% 跑馬地only')
        add('H2_venue',model,pname,d,((d.venue=='沙田')&(ev>=.08))|((d.venue=='跑馬地')&(ev>=.15)),'沙田EV>=8% + 跑馬地EV>=15%')
        add('H2_venue',model,pname,d,((d.venue=='沙田')&(ev>=.08))|((d.venue=='跑馬地')&(ev>=.20)),'沙田EV>=8% + 跑馬地EV>=20%')
        # H3 高機會率子集 (全買,固定$10)
        for t in [.15,.18,.20,.22,.25]:
            add('H3_highprob',model,pname,d,p>t,f'p>{t} all')
        # top1 per race if p>t
        top=d.groupby('race_id')[model].transform('max')==p
        for t in [.18,.22]:
            add('H3_highprob',model,pname,d,top&(p>t),f'top1 & p>{t}')
        # H5 低頻嚴格組合
        add('H5_strict_combo',model,pname,d,(ev>=.10)&(p>.12)&(ev<=.30),'EV>=10%&p>0.12&EV<=30%')
        add('H5_strict_combo',model,pname,d,(ev>=.10)&(p>.12)&(ev<=.30)&(d.venue=='沙田'),'EV>=10%&p>0.12&EV<=30%&沙田')
        add('H5_strict_combo',model,pname,d,(ev>=.08)&(p>.12)&(ev<=.25)&(d.venue=='沙田'),'EV8-25%&p>0.12&沙田')
        add('H5_strict_combo',model,pname,d,(ev>=.10)&(p>.15)&(ev<=.30),'EV>=10%&p>0.15&EV<=30%')
res=pd.DataFrame(rows); res.to_csv(ROOT/'hypothesis_filters_2026-12-23.csv',index=False)
print(res[res.period=='test2024-25'].sort_values('roi',ascending=False).head(25).to_string())

# H4 騎師近期代理: strictly before race DATE (同日唔計), last30 rides / last5 race-days
df=df.sort_values(['date','race_no']).reset_index(drop=True)
j30=np.full(len(df),np.nan); j5d=np.full(len(df),np.nan); jn=np.zeros(len(df))
for j,g in df.groupby('jockey'):
    dates=g.date.values; wins=g.win.values.astype(float); idx=g.index.values
    # group by date
    uniq,starts=np.unique(dates,return_index=True)
    hist_w=[]; hist_by_day=[]  # list of (wins,rides) per past day
    pos=0
    bounds=list(starts)+[len(g)]
    for di in range(len(uniq)):
        s,e=bounds[di],bounds[di+1]
        if hist_w:
            last30=hist_w[-30:]; j30[idx[s:e]]=np.mean(last30)
            last5=hist_by_day[-5:]; j5d[idx[s:e]]=sum(w for w,_ in last5)/sum(n for _,n in last5)
            jn[idx[s:e]]=len(hist_w)
        hist_w.extend(wins[s:e].tolist()); hist_by_day.append((wins[s:e].sum(),e-s))
df['j_recent30']=j30; df['j_recent5d']=j5d; df['j_prior_rides']=jn
# shrinkage toward train mean for small samples: (wins+ k*mu)/(n+k), k=20 for 30-ride window approx via n_eff=min(n,30)
mu_j=tr.j_winrate.mean()
n_eff=np.minimum(df.j_prior_rides,30)
df['j_recent30_shrunk']=np.where(df.j_prior_rides>0,(df.j_recent30.fillna(mu_j)*n_eff+20*mu_j)/(n_eff+20),mu_j)
df['j_recent30']=df['j_recent30'].fillna(mu_j); df['j_recent5d']=df['j_recent5d'].fillna(mu_j)
tr=df[df.year<=2022]; te=df[df.year.between(2024,2025)]
print('j_recent30 corr j_winrate test',te[['j_recent30','j_winrate']].corr().iloc[0,1].round(3))

def fit_clogit(d,feats):
    X=np.c_[np.ones(len(d)),d[feats].values]; y=d.win.values.astype(float); w=np.zeros(X.shape[1])
    for _ in range(300):
        pr=1/(1+np.exp(-X@w)); g=X.T@(pr-y)/len(y)+1e-3*np.r_[0,w[1:]]; w-=0.5*g
    return w
def predict(d,feats,w,mu,sd):
    X=np.c_[np.ones(len(d)),((d[feats]-mu)/sd).values]; z=X@w
    s=pd.Series(np.exp(z-z.max()),index=d.index); return (s/s.groupby(d.race_id).transform('sum')).values
def logloss(d,p):
    p=np.clip(p,1e-12,1-1e-12); y=d.win.values; return -(y*np.log(p)+(1-y)*np.log(1-p)).mean()
BASE=['h_winrate','h_placerate','h_last_place','h_days','h_dist_placerate','h_venue_placerate','j_winrate','t_winrate','draw_rel','wt_rel','field_size_calc']
VARIANTS={'full11_static_j':BASE,
 'replace_j_recent30':[f if f!='j_winrate' else 'j_recent30_shrunk' for f in BASE],
 'replace_j_recent5d':[f if f!='j_winrate' else 'j_recent5d' for f in BASE],
 'supplement_j_recent30':BASE+['j_recent30_shrunk'],
 'supplement_j_recent5d':BASE+['j_recent5d']}
rows4=[]
for name,feats in VARIANTS.items():
    mu,sd=tr[feats].mean(),tr[feats].std().replace(0,1)
    dtr=tr.copy(); dtr[feats]=(tr[feats]-mu)/sd
    beta=fit_clogit(dtr,feats)
    for pname,d in [('train',tr),('test',te)]:
        pa=predict(d,feats,beta,mu,sd)
        top=pd.Series(pa,index=d.index).groupby(d.race_id).idxmax()
        s=bet_stats(d.loc[top],np.ones(len(top),bool))
        rows4.append(dict(variant=name,period=pname,logloss=round(logloss(d,pa),4),top_hit=s['hit'],top_roi=s['roi']))
        for lbl,b1,b2 in [('priorStack',0.14,0.78),('estStack',-0.0652,1.0861)]:
            raw=np.exp(b1*np.log(np.clip(pa,1e-9,1))+b2*np.log(d.p_market.clip(1e-9).values))
            ss=pd.Series(raw,index=d.index); p=(ss/ss.groupby(d.race_id).transform('sum')).values
            top=pd.Series(p,index=d.index).groupby(d.race_id).idxmax()
            s=bet_stats(d.loc[top],np.ones(len(top),bool))
            rows4.append(dict(variant=f'{name}+{lbl}',period=pname,logloss=round(logloss(d,p),4),top_hit=s['hit'],top_roi=s['roi']))
h4=pd.DataFrame(rows4); h4.to_csv(ROOT/'hypothesis_jockey_recent_2026-12-23.csv',index=False)
print(h4.to_string())
