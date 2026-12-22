#!/usr/bin/env python3
"""第三輪小規模假設測試 研究only。正式模型0.14/0.78同暫定規則不變,唔推送。
時間分割:訓練<=2022選擇/對照,2023緩衝,測試2024-2025驗證。假設預先定,兩期一併報告。
限制:win_odds疑似最終賠率非T-5(對市場有利);ability-recon唔等同即時v2;第三方資料授權未明僅內部研究。
H1跑法只用過往場次running_pos定義(point-in-time);預計步速用賽前可知前領馬數量;
   事後步速分組用本場完成時間相對歷史中位數,明示事後、不可直接交易。
ROI口徑:固定$10,派彩用win_div(缺失用win_odds*10)。"""
import pandas as pd, numpy as np, sqlite3, pathlib, re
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
df['p_est']=norm(np.exp(-0.0652*np.log(df.p_ability.clip(1e-9))+1.0861*np.log(df.p_market.clip(1e-9))))
print('rows',len(df),'races',df.race_id.nunique(),'running_pos cov',df.running_pos.notna().mean().round(4))

# ---------- point-in-time 歷史欄位(嚴格用本場之前,按馬逐場 expanding,shift) ----------
# 早段相對位置:running_pos第一個數字 / 出賽馬數
def first_pos(s):
    if not isinstance(s,str) or not s.strip(): return np.nan
    t=s.split()
    try: return float(t[0])
    except: return np.nan
df['early_pos']=df.running_pos.map(first_pos)
df['early_rel']=df.early_pos/df.field_size_calc
# 班次數字:一級賽/第一班=1 ... 第五班=5
def class_num(s):
    if not isinstance(s,str): return np.nan
    m={'一':1,'二':2,'三':3,'四':4,'五':5}
    for k,v in m.items():
        if k in s: return v
    return np.nan
df['class_num']=df.race_class.map(class_num)
WET=('黏','軟','濕','大爛')
df['going_wet']=df.going.fillna('').map(lambda s:any(w in s for w in WET))
df['top3']=(df.place_num<=3).astype(float)
df['finish_sec']=df.finish_time.map(lambda s: (lambda p: float(p[0])*60+float(p[1]) if len(p)==2 else np.nan)(str(s).split(':')) if isinstance(s,str) and ':' in s else np.nan)

# 逐馬歷史(shift後先用)
g=df.groupby('horse_code',sort=False)
df['style_score']=g['early_rel'].transform(lambda x:x.shift().rolling(5,min_periods=2).mean())  # 近5仗早段相對位置均值
df['style_n']=g['early_rel'].transform(lambda x:x.shift().rolling(5,min_periods=1).count())
df['prev_class_num']=g['class_num'].shift()
# 同場地同距離歷史:逐馬逐(venue,distance) expanding
df['vd_key']=df.venue+'|'+df.distance_m.astype(str)
for col,new in [('win','vd_wins'),('top3','vd_top3')]:
    df[new]=df.groupby(['horse_code','vd_key'],sort=False)[col].transform(lambda x:x.shift().cumsum())
df['vd_starts']=df.groupby(['horse_code','vd_key'],sort=False)['win'].transform(lambda x:x.shift().notna().cumsum())
# 濕地歷史
df['_wet_start_ind']=(df.going_wet&(df.place_num.notna())).astype(float)
df['_wet_top3_ind']=(df.going_wet&(df.top3==1)).astype(float)
for c,new in [('_wet_start_ind','wet_starts'),('_wet_top3_ind','wet_top3')]:
    df[new]=df.groupby('horse_code',sort=False)[c].transform(lambda x:x.shift().cumsum())

# 跑法分類(預先定):style_score<=0.33 前領型,>=0.66 後上型,其餘中段;無足夠歷史=未知
df['run_style']=np.where(df['style_n']>=2,np.where(df.style_score<=0.33,'front',np.where(df.style_score>=0.66,'closer','mid')),'unknown')
# 預計步速壓力(賽前可知):場內前領型馬數量/比例
race=df.groupby('race_id')
df['n_front']=race['run_style'].transform(lambda x:(x=='front').sum())
df['front_share']=df.n_front/df.field_size_calc
df['pred_fast']=(df.n_front>=3)|(df.front_share>=0.25)
# 事後步速(不可交易):本場頭馬完成時間 vs 同場地距離歷史中位數(只用該日之前賽事)
win_t=df[df.win==1][['race_id','date','venue','distance_m','finish_sec']].drop_duplicates('race_id').sort_values('date')
win_t['hist_med']=win_t.groupby(['venue','distance_m'])['finish_sec'].transform(lambda x:x.shift().expanding(min_periods=20).median())
win_t['expost_fast']=win_t.finish_sec<win_t.hist_med  # 快過歷史中位=事後快步速/快地
df=df.merge(win_t[['race_id','expost_fast']],on='race_id',how='left')

tr=df[df.year<=2022]; te=df[df.year.between(2024,2025)]
print('train races',tr.race_id.nunique(),'test',te.race_id.nunique())
print('style test share',te['run_style'].value_counts(normalize=True).round(3).to_dict(),'pred_fast races test',te[te.pred_fast].race_id.nunique())

def bet_stats(d,mask):
    b=d[np.asarray(mask)]
    if len(b)==0: return dict(n=0,hit=np.nan,roi=np.nan,pnl=0.0,avg_odds=np.nan,exp_hit=np.nan)
    pay=np.where(b.win.values==1,np.where(b.win_div.fillna(0).values>0,b.win_div.values,b.win_odds.values*10),0)
    return dict(n=len(b),hit=round(b.win.mean(),4),roi=round((pay.sum()-10*len(b))/(10*len(b)),4),
                pnl=round(pay.sum()-10*len(b),1),avg_odds=round(b.win_odds.mean(),2),exp_hit=round(b.p_prior.mean(),4))
rows=[]
def add(hyp,period,d,mask,label):
    rows.append(dict(hypothesis=hyp,period=period,filter=label,**bet_stats(d,mask)))
def top1(d,col='p_prior'): return d.groupby('race_id')[col].transform('max')==d[col]

for pname,d in [('train<=2022',tr),('test2024-25',te)]:
    ev=d.p_prior*d.win_odds-1
    # 基線
    add('baseline',pname,d,top1(d),'top1 p_prior 每場')
    add('baseline',pname,d,top1(d,'p_market'),'top1 p_market 每場')
    # H1 步速/跑法
    for pace,pmask in [('預計快步速',d.pred_fast),('預計非快步速',~d.pred_fast),
                       ('事後快(不可交易)',d.expost_fast==True),('事後非快(不可交易)',d.expost_fast==False)]:
        for st in ['closer','front','mid']:
            add('H1_pace_style',pname,d,pmask&(d['run_style']==st),f'{pace} 買{st}全部')
            add('H1_pace_style',pname,d,pmask&(d['run_style']==st)&(ev>=.08),f'{pace} {st} EV>=8%')
        # 預計快步速場內:後上型中p_prior最高一匹
        sub=d[pmask&(d['run_style']=='closer')]
        if len(sub):
            idx=sub.groupby('race_id')['p_prior'].idxmax()
            add('H1_pace_style',pname,d,d.index.isin(idx),f'{pace} 後上型top1/場')
    # H2 同場地同距離歷史
    for lbl,m in [('同場地同距離曾勝',d.vd_wins>=1),('同場地同距離曾入前三',d.vd_top3>=1),
                  ('同場地同距離未曾入前三(有出賽)',(d.vd_starts>=1)&(d.vd_top3==0)),
                  ('同場地同距離曾勝>=2',d.vd_wins>=2)]:
        add('H2_venue_dist',pname,d,m,f'{lbl} 全部')
        add('H2_venue_dist',pname,d,m&(ev>=.08),f'{lbl} EV>=8%')
        sub=d[m]
        if len(sub):
            idx=sub.groupby('race_id')['p_prior'].idxmax()
            add('H2_venue_dist',pname,d,d.index.isin(idx),f'{lbl} top1/場')
    # H3 中等分歧比
    ratio=d.p_prior/d.p_market
    for lo,hi in [(1.0,1.15),(1.15,1.25),(1.25,1.40),(1.15,1.40),(1.40,9.9),(0.85,1.0)]:
        m=(ratio>=lo)&(ratio<hi)
        add('H3_divergence',pname,d,m,f'分歧比 {lo}-{hi} 全部')
        add('H3_divergence',pname,d,m&(ev>=.08),f'分歧比 {lo}-{hi} EV>=8%')
    ratio_e=d.p_est/d.p_market
    add('H3_divergence',pname,d,(ratio_e>=1.15)&(ratio_e<1.40),'估計版分歧比 1.15-1.40 全部')
    # H4a 濕地專家(邏輯:濕地適應可持續;今日濕地+過往濕地曾入前三)
    m=d.going_wet&(d.wet_top3>=1)
    add('H4a_wet_specialist',pname,d,m,'今日濕地+過往濕地曾入前三 全部')
    add('H4a_wet_specialist',pname,d,m&(ev>=.08),'今日濕地+過往濕地曾入前三 EV>=8%')
    add('H4a_wet_specialist',pname,d,d.going_wet&(d.wet_starts>=1)&(d.wet_top3==0),'今日濕地+過往濕地未入前三 全部')
    # H4b 降班(邏輯:降班對手較弱;上仗班次高於今仗)
    drop=d.prev_class_num<d.class_num
    add('H4b_class_drop',pname,d,drop,'降班 全部')
    add('H4b_class_drop',pname,d,drop&(ev>=.08),'降班 EV>=8%')
    sub=d[drop]
    if len(sub):
        idx=sub.groupby('race_id')['p_prior'].idxmax()
        add('H4b_class_drop',pname,d,d.index.isin(idx),'降班 top1/場')
    add('H4b_class_drop',pname,d,d.prev_class_num>d.class_num,'升班 全部(對照)')

res=pd.DataFrame(rows)
res.to_csv(ROOT/'hypothesis_round3_2026-12-23.csv',index=False)
pd.set_option('display.width',200)
print(res[res.period=='test2024-25'].sort_values('roi',ascending=False).to_string())
print('\n--- train ---')
print(res[res.period=='train<=2022'].sort_values('roi',ascending=False).head(20).to_string())

# 穩健性:預計非快步速前領型 逐年/場地/前領數量
rows_r=[]
for pname,d in [('train<=2022',tr),('test2024-25',te)]:
    base=(~d.pred_fast)&(d['run_style']=='front')
    add_r=lambda lbl,m: rows_r.append(dict(period=pname,filter=lbl,**bet_stats(d,m)))
    add_r('非快步速front全部',base)
    add_r('獨一前領 n_front=1',(d.n_front==1)&(d['run_style']=='front'))
    add_r('n_front=2 front',(d.n_front==2)&(d['run_style']=='front'))
    add_r('非快步速front 沙田',base&(d.venue=='沙田'))
    add_r('非快步速front 跑馬地',base&(d.venue=='跑馬地'))
    add_r('非快步速front 賠率<=10',base&(d.win_odds<=10))
    add_r('非快步速front 賠率>10',base&(d.win_odds>10))
for y in range(2016,2026):
    d=df[df.year==y]
    rows_r.append(dict(period=str(y),filter='非快步速front全部',**bet_stats(d,(~d.pred_fast)&(d['run_style']=='front'))))
rob=pd.DataFrame(rows_r); rob.to_csv(ROOT/'hypothesis_round3_robustness_2026-12-23.csv',index=False)
print(rob.to_string())
rows_y=[]
for y in range(2016,2026):
    d=df[df.year==y]
    rows_y.append(dict(period=str(y),filter='獨一前領 n_front=1',**bet_stats(d,(d.n_front==1)&(d['run_style']=='front'))))
    rows_y.append(dict(period=str(y),filter='獨一前領 賠率>10',**bet_stats(d,(d.n_front==1)&(d['run_style']=='front')&(d.win_odds>10))))
pd.DataFrame(rows_y).to_csv(ROOT/'hypothesis_round3_lone_front_yearly_2026-12-23.csv',index=False)
print(pd.DataFrame(rows_y).to_string())
