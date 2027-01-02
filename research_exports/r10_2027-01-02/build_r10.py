#!/usr/bin/env python3
"""R10: DISQ revised placings vs paid combos; QP/all-pool combo-set coverage;
2027-01-01 snapshot id gaps read-only check. Internal sqlite+feature_store;
3 A-supplied HKJC pages only. No formal change, no ROI, final odds not T-5."""
import os, json, sqlite3, hashlib
from itertools import combinations
import numpy as np, pandas as pd
OUT=os.path.dirname(os.path.abspath(__file__)); BASE=os.path.expanduser('~/workspace/hkjc-quant-handoff/research_exports')
con=sqlite3.connect(f"file:{os.path.expanduser('~/workspace/horse-racing-research/external/hkjc.sqlite')}?mode=ro",uri=True)
run=pd.read_sql("select * from runners",con); div=pd.read_sql("select rowid,* from dividends",con)
fs=pd.read_csv(f"{BASE}/feature_store_v2.csv.gz",parse_dates=['date'])
POOLS={'WIN':'獨贏','PLACE':'位置','Q':'連贏','QP':'位置Q'}

# ---------- 1. official DISQ cases (A URLs fetched 2027-01-02) ----------
CASES=[
 dict(date='2017-06-21',venue='跑馬地',venue_code='HV',race_no=3,disq='6',crossing='6,8,5,2',revised='8,5,2,9',
      decision='2017-09-19',url='https://racing.hkjc.com/racing/information/English/Racing/LocalResults.aspx?RaceDate=2017/06/21&Racecourse=HV&RaceNo=3',
      official={('WIN','6'):22.5,('PLACE','6'):11.5,('PLACE','8'):27.5,('PLACE','5'):21.5,('Q','6,8'):124.0,
                ('QP','6,8'):53.0,('QP','5,6'):34.0,('QP','5,8'):111.5},
      page_note='page text confirms DISQ + revised placings 8/5/2/9/7; dividend table not in fetched text, dividends as supplied by A, cross-checked vs sqlite first rows'),
 dict(date='2025-02-12',venue='沙田',venue_code='ST',race_no=8,disq='12',crossing='10,12,9,1',revised='10,9,1,5',
      decision='2025-04-14',url='https://racing.hkjc.com/racing/information/English/Racing/LocalResults.aspx?RaceDate=2025/02/12&Racecourse=ST&RaceNo=8',
      official={('WIN','10'):51.0,('PLACE','10'):17.0,('PLACE','12'):17.5,('PLACE','9'):14.5,('Q','10,12'):134.0,
                ('QP','10,12'):49.0,('QP','9,10'):38.0,('QP','9,12'):30.0},
      page_note='page confirms DISQ 12 (placed 2nd crossing), revised 10/9/1, all dividends match A'),
 dict(date='2026-01-11',venue='沙田',venue_code='ST',race_no=11,disq='6',crossing='13,6,7,14',revised='13,7,14,2',
      decision='2026-03-10',url='https://racing.hkjc.com/en-us/local/information/archive/localresults?RaceNo=11&racecourse=ST&racedate=2026/01/11',
      official={('WIN','13'):57.0,('PLACE','13'):23.0,('PLACE','6'):28.5,('PLACE','7'):202.0,('Q','6,13'):343.0,
                ('QP','6,13'):109.0,('QP','7,13'):866.5,('QP','6,7'):1345.0},
      page_note='page confirms DISQ 6 (placed 2nd crossing), revised 13/7/14, all dividends match A'),
]
rows=[]
for c in CASES:
    sub=div[(div.date==c['date'])&(div.venue==c['venue'])&(div.race_no==c['race_no'])]
    for (pool,comb),dvd in c['official'].items():
        m=sub[(sub.pool==POOLS[pool])&(sub.combination==comb)&(sub.dividend_hkd==dvd)]
        rows.append(dict(date=c['date'],venue=c['venue_code'],race_no=c['race_no'],disq_horse=c['disq'],
            crossing_order=c['crossing'],revised_placings=c['revised'],disq_decision_date=c['decision'],
            pool=pool,official_combination=comb,official_dividend_per10=dvd,
            sqlite_copies=len(m),status='stored' if len(m)==1 else ('stored_duplicated' if len(m)>1 else 'missing_continuation'),
            source_url=c['url'],page_note=c['page_note']))
official=pd.DataFrame(rows); official.to_csv(f'{OUT}/official_disq_cases.csv',index=False)

# all DISQ + non-normal place_raw census
run['year']=run.date.str[:4].astype(int)
census=run.groupby(['place_raw','started']).size().rename('rows').reset_index()
census['races']=[run[(run.place_raw==a)&(run.started==b)].groupby(['date','venue','race_no']).ngroups for a,b in zip(census.place_raw,census.started)]
census.to_csv(f'{OUT}/place_raw_census.csv',index=False)
disq=run[run.place_raw=='DISQ'][['date','venue','race_no','horse_no','horse_code','started','field_size','win_odds','win_div','place_div']]
# feature_store presence: DISQ retained in prediction field?
fs['horse_no']=fs.horse_no.astype(str)
chk=[]
for _,r in disq.iterrows():
    g=fs[(fs.date==r.date)&(fs.venue==r.venue)&(fs.race_no==r.race_no)]
    h=g[g.horse_no==str(r.horse_no)]
    chk.append(dict(date=r.date,venue=r.venue,race_no=r.race_no,disq_horse=r.horse_no,
        fs_rows=len(g),fs_field_size_calc=int(g.field_size_calc.iloc[0]) if len(g) else None,
        disq_in_fs=len(h)>0,disq_win_label=int(h.win.iloc[0]) if len(h) else None,
        disq_place_num=(None if len(h)==0 or pd.isna(h.place_num.iloc[0]) else h.place_num.iloc[0]),
        race_win_label_sum=int(g.win.sum()),p_market_sum=round(float(g.p_market.sum()),6),
        disq_p_market=round(float(h.p_market.iloc[0]),6) if len(h) else None))
chk=pd.DataFrame(chk); chk.to_csv(f'{OUT}/disq_feature_store_presence.csv',index=False)

# subsequent-feature leakage: rows after race, before decision, whose horse/jockey/trainer
# history includes the DISQ race with revised labels (builder: win/placed from revised
# place_num, last_place=14 for DISQ). Count affected feature rows in window.
leak=[]
for c in CASES:
    g=run[(run.date==c['date'])&(run.venue==c['venue'])&(run.race_no==c['race_no'])&(run.started==1)]
    horses=set(g.horse_code); jocks=set(g.jockey); trains=set(g.trainer)
    win=fs[(fs.date>c['date'])&(fs.date<c['decision'])]
    leak.append(dict(date=c['date'],venue=c['venue_code'],race_no=c['race_no'],decision=c['decision'],
        window_days=(pd.Timestamp(c['decision'])-pd.Timestamp(c['date'])).days,
        subsequent_rows_same_horses=int(win.horse_code.isin(horses).sum()),
        subsequent_rows_same_jockeys=int(win.jockey.isin(jocks).sum()),
        subsequent_rows_same_trainers=int(win.trainer.isin(trains).sum()),
        disq_horse_next_start=str(fs[(fs.horse_code==g[g.horse_no==c['disq']].horse_code.iloc[0])&(fs.date>c['date'])].date.min())[:10]))
leak=pd.DataFrame(leak); leak.to_csv(f'{OUT}/disq_subsequent_feature_window.csv',index=False)

# frozen predictions vs revised placings and paid combos (wf model 2019-26; p_ability earlier)
coef=pd.read_csv(f"{BASE}/r4_2026-12-30/walkforward_coefficients.csv")
fs['year']=fs.date.dt.year; fs['p_wf']=np.nan
for _,r in coef.iterrows():
    m=fs.year==r.test_year
    z=r.beta_ability*np.log(fs.loc[m,'p_ability'].clip(1e-9))+r.beta_market*np.log(fs.loc[m,'p_market'].clip(1e-9))
    e=np.exp(z-z.groupby(fs.loc[m,'race_id']).transform('max'))
    fs.loc[m,'p_wf']=(e/e.groupby(fs.loc[m,'race_id']).transform('sum')).values
def hits(g,col,placed_set,winner,second):
    out={}
    for n in (3,4):
        t=set(g.sort_values(col,ascending=False,kind='stable').head(n).horse_no)
        out[f'win_in_top{n}']=int(winner in t)
        out[f'place_two_in_top{n}']=int(len(t&placed_set)>=2)
        out[f'q_in_top{n}']=int(winner in t and second in t) if second else None
    t1=g.sort_values(col,ascending=False,kind='stable').iloc[0].horse_no
    out['win_top1']=int(t1==winner); out['place_top1']=int(t1 in placed_set)
    return out
hrows=[]
for c in CASES:
    g=fs[(fs.date==c['date'])&(fs.venue==c['venue'])&(fs.race_no==c['race_no'])]
    rev=c['revised'].split(','); cross=c['crossing'].split(',')
    for basis,order in [('revised_placings',rev),('paid_crossing',cross)]:
        for side,col in [('market','p_market'),('model_wf' if g.p_wf.notna().all() else 'ability_recon','p_wf' if g.p_wf.notna().all() else 'p_ability')]:
            h=hits(g,col,set(order[:3]),order[0],order[1])
            hrows.append(dict(date=c['date'],venue=c['venue_code'],race_no=c['race_no'],basis=basis,side=side,**h))
pd.DataFrame(hrows).to_csv(f'{OUT}/disq_frozen_prediction_hits.csv',index=False)

# sensitivity: wf hits 2019-26 excluding DISQ races; v3 quarterly excluding DISQ races
disq_ids=set(fs[fs.set_index(['date','venue','race_no']).index.isin(
    [(pd.Timestamp(d),v,n) for d,v,n in zip(disq.date,disq.venue,disq.race_no)])].race_id)
wf=fs[fs.year.between(2019,2026)]
def wf_hits(d):
    rec=[]
    for rid,g in d.groupby('race_id'):
        if g.win.sum()!=1: continue
        placed=set(g[g.place_num<=3].horse_no); winner=g[g.win==1].horse_no.iloc[0]
        sec=g[g.place_num==2].horse_no; second=sec.iloc[0] if len(sec)==1 else None
        r=dict(race_id=rid,field=len(g))
        for side,col in [('market','p_market'),('model','p_wf')]:
            h=hits(g,col,placed,winner,second)
            for k,v in h.items(): r[f'{k}_{side}']=v
        rec.append(r)
    return pd.DataFrame(rec)
H=wf_hits(wf); Hx=H[~H.race_id.isin(disq_ids)]
sens=[]
for label,d in [('all_single_winner',H),('exclude_disq_races',Hx)]:
    for pool,metric in [('WIN','win_top1'),('WIN','win_in_top4'),('PLACE','place_top1'),('Q','q_in_top4'),('QP','place_two_in_top4')]:
        dd=d.dropna(subset=[f'{metric}_market'])
        if pool=='QP': dd=dd[dd.field>=7]
        sens.append(dict(sample=label,pool=pool,metric=metric,races=len(dd),
            market_hits=int(dd[f'{metric}_market'].sum()),model_hits=int(dd[f'{metric}_model'].sum())))
pd.DataFrame(sens).to_csv(f'{OUT}/disq_sensitivity_wf_hits.csv',index=False)

# v3 quarterly rerun with/without DISQ races (exclude DH1 both, as R7 main)
FEATS=['h_winrate','h_placerate','h_last_place','h_days','h_dist_placerate','h_venue_placerate','j_winrate','t_winrate','draw_rel','wt_rel','field_size_calc']
def softmax_race(d,col):
    e=np.exp(d[col]-d.groupby('race_id')[col].transform('max')); return e/e.groupby(d.race_id).transform('sum')
def fit_logistic(X,y,l2=1e-3,iters=300,lr=0.5):
    w=np.zeros(X.shape[1])
    for _ in range(iters):
        p=1/(1+np.exp(-X@w)); w-=lr*(X.T@(p-y)/len(y)+l2*np.r_[0,w[1:]])
    return w
def cond_logit(d,cols=('p_ab_oos','p_market')):
    X=np.c_[tuple(np.log(d[c].clip(1e-9)) for c in cols)]; y=d.win.values.astype(float)
    g=d.groupby('race_id').ngroup().values; b=np.zeros(len(cols)); b[-1]=1.
    for _ in range(50):
        s=X@b; s=s-pd.Series(s).groupby(g).transform('max').values
        e=np.exp(s); p=e/pd.Series(e).groupby(g).transform('sum').values
        grad=X.T@(y-p); Hm=np.zeros((len(cols),len(cols)))
        for k in range(len(cols)):
            mk=pd.Series(p*X[:,k]).groupby(g).transform('sum').values
            for j in range(len(cols)):
                mj=pd.Series(p*X[:,j]).groupby(g).transform('sum').values
                Hm[k,j]=-np.sum(p*(X[:,k]-mk)*(X[:,j]-mj))
        step=np.linalg.solve(Hm-1e-6*np.eye(len(cols)),grad); b=b-step
        if np.max(np.abs(step))<1e-8: break
    return b
def v3(df):
    df=df.copy(); df['quarter']=df.date.dt.to_period('Q')
    dh=set(df.groupby('race_id').win.sum().loc[lambda s:s>1].index); df=df[~df.race_id.isin(dh)]
    parts=[]
    for q in sorted(df.quarter.unique()):
        if q<pd.Period('2019Q1','Q'): continue
        tr,te=df[df.quarter<q],df[df.quarter==q].copy()
        mu,sd=tr[FEATS].mean(),tr[FEATS].std().replace(0,1)
        X=lambda d:np.c_[np.ones(len(d)),((d[FEATS]-mu)/sd).fillna(0).values]
        te['score']=X(te)@fit_logistic(X(tr),tr.win.values.astype(float))
        te['p_ab_oos']=softmax_race(te,'score'); parts.append(te)
    oos=pd.concat(parts); scored=[]; betas=[]
    for q in sorted(oos.quarter.unique()):
        hist=oos[oos.quarter<q]
        if hist.quarter.nunique()<4: continue
        b=cond_logit(hist); bm=cond_logit(hist,('p_market',))
        te=oos[oos.quarter==q].copy()
        te['p_est']=softmax_race(te.assign(s=b[0]*np.log(te.p_ab_oos.clip(1e-9))+b[1]*np.log(te.p_market.clip(1e-9))),'s')
        te['p_recal']=softmax_race(te.assign(s=bm[0]*np.log(te.p_market.clip(1e-9))),'s')
        scored.append(te); betas.append((str(q),b[0],b[1]))
    sc=pd.concat(scored); w=sc[sc.win==1]
    return dict(races=int(sc.race_id.nunique()),
        ll_market=round(float(-np.log(w.p_market.clip(1e-9)).mean()),6),
        ll_recal=round(float(-np.log(w.p_recal.clip(1e-9)).mean()),6),
        ll_est=round(float(-np.log(w.p_est.clip(1e-9)).mean()),6),
        delta_est_minus_recal=round(float((-np.log(w.p_est.clip(1e-9))+np.log(w.p_recal.clip(1e-9))).mean()),6),
        beta1_min=round(min(b[1] for b in betas),4),beta1_max=round(max(b[1] for b in betas),4),
        beta1_all_negative=all(b[1]<0 for b in betas))
v3_all=v3(fs); v3_ex=v3(fs[~fs.race_id.isin(disq_ids)])
pd.DataFrame([dict(sample='exclude_dh1_only_R7_main',**v3_all),dict(sample='exclude_dh1_and_disq',**v3_ex)]).to_csv(f'{OUT}/disq_sensitivity_v3.csv',index=False)

# ---------- 2. combo-set coverage all pools,逐組核對 ----------
started=run[run.started==1]
places={}; field={}
for (dt,v,rn),x in started.groupby(['date','venue','race_no']):
    places[(dt,v,rn)]={p:set(x[x.place_num==p].horse_no.astype(str)) for p in (1,2,3)}
    field[(dt,v,rn)]=len(x)
def expected(pool,pl,f):
    if pool=='WIN': return {x for x in pl[1]}
    if pool=='PLACE':
        s=pl[1]|pl[2]|(pl[3] if f>=7 else set()); return s
    if pool=='Q':
        if len(pl[1])>1: return {','.join(sorted(pl[1],key=int))}
        return {','.join(sorted([w,s],key=int)) for w in pl[1] for s in pl[2]}
    if f<7: return set()
    placed=pl[1]|pl[2]|pl[3]
    return {','.join(sorted(c,key=int)) for c in combinations(sorted(placed,key=int),2)}
cov=[]
for pool,cn in POOLS.items():
    sub=div[div.pool==cn]
    stored={k:set(x.combination) for k,x in sub.groupby(['date','venue','race_no'])}
    rowcount={k:len(x) for k,x in sub.groupby(['date','venue','race_no'])}
    for key,pl in places.items():
        exp=expected(pool,pl,field[key]); st=stored.get(key,set())
        # normalise stored combo order
        st={','.join(sorted(s.split(','),key=int)) if ',' in s else s for s in st}
        if not exp and not st: status='expected0_no_rows'
        elif not exp and st: status='rows_but_expected0'
        elif not st: status='missing_no_rows_expected_positive'
        elif st==exp: status='complete_exact_set'
        elif st<exp: status='truncated_subset'
        elif exp<st: status='superset_extra_combos'
        else: status='partial_overlap_inconsistent'
        cov.append(dict(year=int(key[0][:4]),pool=pool,date=key[0],venue=key[1],race_no=key[2],
            field=field[key],expected_n=len(exp),stored_distinct_n=len(st),stored_rows=rowcount.get(key,0),
            dh_third=len(pl[3])>1,status=status))
cov=pd.DataFrame(cov)
cov.groupby(['year','pool','status']).size().rename('races').reset_index().to_csv(f'{OUT}/pool_combo_coverage_by_year.csv',index=False)
cov[cov.status.isin(['partial_overlap_inconsistent','superset_extra_combos','rows_but_expected0'])].to_csv(f'{OUT}/pool_combo_inconsistent_races.csv',index=False)
qp=cov[cov.pool=='QP']
qp_summary=qp.status.value_counts().to_dict()

# ---------- 3. snapshot gaps ----------
snap=pd.read_csv(os.path.expanduser('~/workspace/hkjc-quant-handoff/daily/2027-01-01/odds_snapshots.csv'))
ids=sorted(snap.id); gaps=[]; prev=ids[0]-1
for i in ids:
    if i>prev+1: gaps.append((prev+1,i-1))
    prev=i
grows=[]
for a,b in gaps:
    before=snap[snap.id==a-1].iloc[0]; after=snap[snap.id==b+1].iloc[0]
    grows.append(dict(gap_start=a,gap_end=b,gap_n=b-a+1,before_race=before.raceId,after_race=after.raceId,
        before_ts=before.oddsTimestamp,after_ts=after.oddsTimestamp,same_timestamp=before.oddsTimestamp==after.oddsTimestamp))
gdf=pd.DataFrame(grows); gdf.to_csv(f'{OUT}/snapshot_gap_segments.csv',index=False)

summary=dict(round='R10',date='2027-01-02',base_commit='c049d41',
 disq_total_races=int(len(disq)),disq_in_fs_all=bool(chk.disq_in_fs.all()),
 qp_status_counts={k:int(v) for k,v in qp_summary.items()},
 qp_complete_exact=int((qp.status=='complete_exact_set').sum()),
 qp_expected0_no_rows=int((qp.status=='expected0_no_rows').sum()),
 snapshot_gaps=dict(segments=len(gdf),ids=int(gdf.gap_n.sum()),
   export_recheck='attempted once read-only 2027-01-02, refused owner-only; existence unknown'),
 v3_exclude_dh1=v3_all,v3_exclude_dh1_disq=v3_ex,
 formal_system_changed=False,schedule_or_watermark_changed=False,real_bets=False,roi_reported=False)
json.dump(summary,open(f'{OUT}/summary.json','w'),indent=1,ensure_ascii=False)
print(json.dumps(summary,ensure_ascii=False,indent=1))
print(official.groupby('status').size()); print(chk.to_string(index=False)); print(leak.to_string(index=False))
print(cov.groupby(['pool','status']).size()); print(gdf.to_string(index=False))
