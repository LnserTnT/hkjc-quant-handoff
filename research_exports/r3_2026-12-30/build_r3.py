import pandas as pd, numpy as np, os
from scipy.optimize import minimize
src=os.path.expanduser("~/workspace/hkjc-quant-handoff/research_exports/feature_store_v2.csv.gz")
out=os.path.expanduser("~/workspace/hkjc-quant-handoff/research_exports/r3_2026-12-30")
df=pd.read_csv(src, parse_dates=["date"])
df["year"]=df.date.dt.year
df["venue_code"]=df.venue.map({"沙田":"ST","跑馬地":"HV"})
print("rows",len(df),"races",df.race_id.nunique(),"venues",df.venue.unique(),"years",df.year.min(),df.year.max())
print("dup race-horse",df.duplicated(["race_id","horse_no"]).sum(),"unknown venue rows",df.venue_code.isna().sum())
print("missing win_odds",df.win_odds.isna().sum(),"place_num",df.place_num.isna().sum(),"distance",df.distance_m.isna().sum())
print("winners per race dist:\n",df.groupby("race_id").win.sum().value_counts())
print("place_num<=3 per race:\n",df.assign(t3=df.place_num<=3).groupby("race_id").t3.sum().value_counts().head())
# yearly inventory
inv=[]
for (y,v),g in df.groupby(["year","venue_code"]):
    inv.append(dict(year=y,venue=v,races=g.race_id.nunique(),runners=len(g),
      missing_distance_races=g[g.distance_m.isna()].race_id.nunique(),
      missing_place_num_rows=int(g.place_num.isna().sum()),
      races_no_winner=int((g.groupby("race_id").win.sum()==0).sum()),
      races_multi_winner=int((g.groupby("race_id").win.sum()>1).sum())))
pd.DataFrame(inv).to_csv(f"{out}/yearly_inventory.csv",index=False)

def fit_stack(train):
    # conditional logit beta on ln p_ability, ln p_market; group by race
    groups=[g for _,g in train.groupby("race_id") if g.win.sum()==1]
    la=[np.log(g.p_ability.clip(1e-9).values) for g in groups]
    lm=[np.log(g.p_market.clip(1e-9).values) for g in groups]
    w=[int(np.argmax(g.win.values)) for g in groups]
    def nll(b):
        s=0.0
        for a,m,i in zip(la,lm,w):
            z=b[0]*a+b[1]*m; z=z-z.max()
            s+=-(z[i]-np.log(np.exp(z).sum()))
        return s
    r=minimize(nll,[0.14,0.78],method="Nelder-Mead")
    return r.x

def metrics(g):
    # g one race
    res={}
    win_idx=g.win.values.argmax() if g.win.sum()>=1 else None
    for name,col in [("market","p_market"),("ability","p_ability"),("stack_prior","p_stack"),("stack_wf","p_wf")]:
        p=g[col].clip(1e-12).values; p=p/p.sum()
        res[f"ll_{name}"]=-np.log(p[win_idx]) if win_idx is not None else np.nan
        res[f"brier_{name}"]=np.mean((p-g.win.values)**2)
    for label,col in [("stack","p_stack"),("market","p_market"),("wf","p_wf")]:
        order=g.sort_values(col,ascending=False)
        top=order.head(4); top3=order.head(3)
        res[f"win_top1_{label}"]=int(order.iloc[0].win==1)
        res[f"place_top1_{label}"]=int(order.iloc[0].place_num<=3)
        res[f"q_top4_{label}"]=int((top.place_num<=2).sum()>=2)
        res[f"pq_top4_{label}"]=int((top.place_num<=3).sum()>=2)
        res[f"q_top3_{label}"]=int((top3.place_num<=2).sum()>=2)
        res[f"pq_top3_{label}"]=int((top3.place_num<=3).sum()>=2)
    return res

rows=[]; coefs=[]
for y in range(2019,2027):
    train=df[df.year<y]; test=df[df.year==y].copy()
    if len(test)==0: continue
    beta=fit_stack(train)
    coefs.append(dict(test_year=y,train_races=train.race_id.nunique(),beta_ability=beta[0],beta_market=beta[1]))
    test["p_wf"]=np.exp(beta[0]*np.log(test.p_ability.clip(1e-9))+beta[1]*np.log(test.p_market.clip(1e-9)))
    test["p_wf"]=test.groupby("race_id").p_wf.transform(lambda s:s/s.sum())
    for rid,g in test.groupby("race_id"):
        if g.win.sum()!=1: continue
        r=metrics(g); r.update(year=y,venue=g.venue_code.iloc[0],race_id=rid,field=len(g))
        rows.append(r)
    print(y,"beta",beta,"test races",test.race_id.nunique())
pd.DataFrame(coefs).to_csv(f"{out}/walkforward_coefficients.csv",index=False)
R=pd.DataFrame(rows); R.to_csv(f"{out}/per_race_metrics.csv",index=False)
agg=[]
for (y,v),g in list(R.groupby(["year","venue"]))+[(("ALL","HK"),R)]:
    d=dict(year=y,venue=v,races=len(g))
    for c in R.columns:
        if c.startswith(("ll_","brier_")): d[c]=g[c].mean()
        if any(c.startswith(p) for p in ("win_top1","place_top1","q_top","pq_top")):
            d[c+"_hits"]=int(g[c].sum()); d[c+"_rate"]=g[c].mean()
    agg.append(d)
pd.DataFrame(agg).to_csv(f"{out}/yearly_metrics.csv",index=False)
print(pd.DataFrame(agg).to_string())
