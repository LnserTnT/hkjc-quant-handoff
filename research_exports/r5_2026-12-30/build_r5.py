"""R5: tie/leakage audit, divergence flags, dividend settlement check.
Internal feature_store (not pushed). HK ST/HV only; final odds NOT T-5.
No pair dividends in history -> no ROI. Fixed $120 shown as cost reference only.
"""
import os, itertools, hashlib
import numpy as np, pandas as pd
SRC=os.path.expanduser("~/workspace/hkjc-quant-handoff/research_exports/feature_store_v2.csv.gz")
BASE=os.path.expanduser("~/workspace/hkjc-quant-handoff/research_exports")
OUT=os.path.join(BASE,"r5_2026-12-30"); os.makedirs(OUT,exist_ok=True)
df=pd.read_csv(SRC,parse_dates=["date"]); df["year"]=df.date.dt.year
df["venue_code"]=df.venue.map({"沙田":"ST","跑馬地":"HV"})
assert df.venue_code.notna().all()
df["row_in_race"]=df.groupby("race_id").cumcount()
for c in ["p_ability","p_market"]: df["ln_"+c]=np.log(df[c].clip(1e-9))
# walk-forward probs using R4 coefficients (no refit)
coef=pd.read_csv(f"{BASE}/r4_2026-12-30/walkforward_coefficients.csv")
wf=df[df.year.between(2019,2026)].copy()
wf["p_wf"]=np.nan
for _,r in coef.iterrows():
    m=wf.year==r.test_year
    z=r.beta_ability*wf.loc[m,"ln_p_ability"]+r.beta_market*wf.loc[m,"ln_p_market"]
    e=np.exp(z-z.groupby(wf.loc[m,"race_id"]).transform("max"))
    wf.loc[m,"p_wf"]=(e/e.groupby(wf.loc[m,"race_id"]).transform("sum")).values

# ---- 1a row order leakage check ----
rows=[]
for rid,g in df.groupby("race_id",sort=False):
    fin=g[g.place_num.notna()]
    rows.append(dict(race_id=rid,year=int(g.year.iloc[0]),venue=g.venue_code.iloc[0],
      field=len(g),order_is_place_asc=bool((fin.place_num.values==np.sort(fin.place_num.values)).all()),
      order_is_horse_no_asc=bool((g.horse_no.values==np.sort(g.horse_no.values)).all()),
      first_row_is_winner=bool(g.win.iloc[0]==1),winner_row=int(np.argmax(g.win.values)) if g.win.sum()>=1 else -1,
      n_winners=int(g.win.sum())))
ord_df=pd.DataFrame(rows)
ord_sum=pd.DataFrame([dict(scope="all_2016_2026",races=len(ord_df),
  place_asc_races=int(ord_df.order_is_place_asc.sum()),horse_no_asc_races=int(ord_df.order_is_horse_no_asc.sum()),
  first_row_winner_races=int(ord_df.first_row_is_winner.sum()),
  mean_winner_row=ord_df[ord_df.winner_row>=0].winner_row.mean())])
ord_sum.to_csv(f"{OUT}/row_order_check.csv",index=False)

# ---- helpers: selections under 3 tie rules ----
def sel(g,col,n,rule):
    if rule=="stable_input": o=g.sort_values(col,ascending=False,kind="stable")
    elif rule=="horse_no_asc": o=g.sort_values([col,"horse_no"],ascending=[False,True],kind="stable")
    elif rule=="r3_default": o=g.sort_values(col,ascending=False)  # R3: default quicksort
    return o.head(n)
def hits(t):
    return dict(win_top1=int(t.head(1).win.iloc[0]==1),place_top1_top3=int(t.head(1).place_num.iloc[0]<=3),
      q=int((t.place_num<=2).sum()>=2),pq=int((t.place_num<=3).sum()>=2))
def expected_hits(g,col,n):
    """average hit over all equally-likely tie-breaks at the n-boundary (and top1 boundary for n=1 handled separately)."""
    vals=sorted(g[col].unique(),reverse=True)
    # threshold value at rank n
    s=g.sort_values(col,ascending=False,kind="stable")
    if len(s)<=n: t=s; return {k:float(v) for k,v in hits(t).items()}
    thr=s[col].iloc[n-1]
    above=g[g[col]>thr]; tied=g[g[col]==thr]; need=n-len(above)
    if need>=len(tied): t=pd.concat([above,tied]); return {k:float(v) for k,v in hits(t).items()}
    acc=dict(win_top1=0.,place_top1_top3=0.,q=0.,pq=0.); cnt=0
    for combo in itertools.combinations(tied.index,need):
        t=pd.concat([above,g.loc[list(combo)]])
        # top1: if above empty, top1 is uniform among tied chosen set ordered by prob equal -> average over combo members
        h=hits(t)
        if len(above)==0:
            h["win_top1"]=float(t.win.mean()); h["place_top1_top3"]=float((t.place_num<=3).mean())
        for k in acc: acc[k]+=h[k]
        cnt+=1
    return {k:v/cnt for k,v in acc.items()}

# per-race metrics both sides, all rules, n=3,4 (+top1 from n=3 selection head)
recs=[]
for rid,g in wf.groupby("race_id",sort=False):
    if g.win.sum()!=1: continue
    r=dict(race_id=rid,date=g.date.iloc[0].date(),year=int(g.year.iloc[0]),venue=g.venue_code.iloc[0],field=len(g))
    for side,col in [("market","p_market"),("model","p_wf")]:
        for rule in ["r3_default","stable_input","horse_no_asc"]:
            for n in (3,4):
                h=hits(sel(g,col,n,rule))
                r[f"q_top{n}_{side}_{rule}"]=h["q"]; r[f"pq_top{n}_{side}_{rule}"]=h["pq"]
                if n==3:
                    r[f"win_top1_{side}_{rule}"]=h["win_top1"]; r[f"place_top1_{side}_{rule}"]=h["place_top1_top3"]
        for n in (3,4):
            e=expected_hits(g,col,n)
            r[f"q_top{n}_{side}_tie_expected"]=e["q"]; r[f"pq_top{n}_{side}_tie_expected"]=e["pq"]
        tied_top=g[g[col]==g[col].max()]
        r[f"win_top1_{side}_tie_expected"]=float(tied_top.win.mean())
        r[f"place_top1_{side}_tie_expected"]=float((tied_top.place_num<=3).mean())
        # tie at top4 boundary?
        s=g.sort_values(col,ascending=False,kind="stable")
        r[f"tie_at_top4_boundary_{side}"]=bool(len(s)>4 and s[col].iloc[3]==s[col].iloc[4])
        r[f"tie_at_top3_boundary_{side}"]=bool(len(s)>3 and s[col].iloc[2]==s[col].iloc[3])
        r[f"tie_at_top1_{side}"]=bool(len(s)>1 and s[col].iloc[0]==s[col].iloc[1])
    recs.append(r)
R=pd.DataFrame(recs); R.to_csv(f"{OUT}/per_race_tie_rules.csv",index=False)

# changed races R3 vs R4 (market top4) + tie attribution
chg=[]
for pool in ["q","pq"]:
    a=R[f"{pool}_top4_market_r3_default"]; b=R[f"{pool}_top4_market_stable_input"]
    sub=R[a!=b]
    chg.append(dict(pool=pool.upper(),changed_races=len(sub),
      changed_with_top4_tie=int(sub.tie_at_top4_boundary_market.sum()),
      changed_without_tie=int((~sub.tie_at_top4_boundary_market).sum()),
      r3_hits=int(a.sum()),r4_hits=int(b.sum()),races=len(R)))
    sub.assign(pool=pool.upper()).to_csv(f"{OUT}/changed_races_market_top4_{pool}.csv",index=False)
pd.DataFrame(chg).to_csv(f"{OUT}/r3_r4_changed_summary.csv",index=False)

# aggregate table all metrics/rules/sides
agg=[]
for side in ["market","model"]:
  for rule in ["r3_default","stable_input","horse_no_asc","tie_expected"]:
    d=dict(side=side,tie_rule=rule,races=len(R))
    for k in ["win_top1","place_top1","q_top3","pq_top3","q_top4","pq_top4"]:
        d[k+"_hits"]=float(R[f"{k}_{side}_{rule}"].sum()); d[k+"_rate"]=float(R[f"{k}_{side}_{rule}"].mean())
    agg.append(d)
pd.DataFrame(agg).to_csv(f"{OUT}/tie_rule_aggregate.csv",index=False)

# ---- 1b yearly denominators / missing / dead heat / withdrawal ----
# feature store: place_num present for finishers; win sum>1 = dead heat for 1st (approx), win sum=0 missing winner
yrows=[]
for y,g in df.groupby("year"):
    races=g.groupby("race_id")
    info=[]
    for rid,gg in races:
        info.append(dict(n=len(gg),winners=int(gg.win.sum()),
          has1=bool((gg.place_num==1).any()),has2=bool((gg.place_num==2).any()),has3=bool((gg.place_num==3).any()),
          n_place1=int((gg.place_num==1).sum()),n_place2=int((gg.place_num==2).sum()),n_place3=int((gg.place_num==3).sum()),
          missing_place=int(gg.place_num.isna().sum())))
    I=pd.DataFrame(info)
    yrows.append(dict(year=int(y),races=len(I),runners=len(g),
      missing_winner_races=int((I.winners==0).sum()),dead_heat_first_races=int((I.winners>1).sum()),
      missing_1st=int((~I.has1).sum()),missing_2nd=int((~I.has2).sum()),missing_3rd=int((~I.has3).sum()),
      tie_place2_races=int((I.n_place2>1).sum()),tie_place3_races=int((I.n_place3>1).sum()),
      runners_missing_place_num=int(I.missing_place.sum()),
      win_pool_denom=int((I.winners>=1).sum()),q_pool_denom=int((I.has1&I.has2).sum()),
      pq_pool_denom=int((I.has1&I.has2&I.has3).sum()),
      note="withdrawal not a field in feature store; missing place_num may include non-finishers/withdrawals, not separable"))
pd.DataFrame(yrows).to_csv(f"{OUT}/yearly_denominators.csv",index=False)

# ---- 2 divergence flags ----
div=pd.read_csv(f"{BASE}/r4_2026-12-30/divergence_per_race.csv")
div["selection_differs"]=div.overlap<4
div["hit_differs"]=(div.q_model!=div.q_market)|(div.pq_model!=div.pq_market)
div["flag_hit_difference"]=div.selection_differs&div.hit_differs
div["flag_same_hit_possible_dividend_diff"]=div.selection_differs&~div.hit_differs
div.to_csv(f"{OUT}/divergence_flags.csv",index=False)
flag_sum=pd.DataFrame([dict(races=len(div),selection_differs=int(div.selection_differs.sum()),
  flag_hit_difference=int(div.flag_hit_difference.sum()),
  flag_same_hit_possible_dividend_diff=int(div.flag_same_hit_possible_dividend_diff.sum()),
  identical_selection=int((~div.selection_differs).sum()))])
flag_sum.to_csv(f"{OUT}/divergence_flag_summary.csv",index=False)
# complete race-day comparison defined by pre-race knowable condition: days with >=1 selection-differs race;
# include ALL races those days (no outcome-based picking), report hits only (no dividends -> no ROI)
diff_days=set(div.loc[div.selection_differs,"date"])
day=div[div.date.isin(diff_days)].copy()
day_rows=[]
for d,g in day.groupby("date"):
    day_rows.append(dict(date=d,races=len(g),selection_differs=int(g.selection_differs.sum()),
      q_model_hits=int(g.q_model.sum()),q_market_hits=int(g.q_market.sum()),
      pq_model_hits=int(g.pq_model.sum()),pq_market_hits=int(g.pq_market.sum()),
      fixed120_cost_reference=len(g)*120,roi="NOT_COMPUTABLE_no_pair_dividends"))
pd.DataFrame(day_rows).to_csv(f"{OUT}/complete_raceday_comparison.csv",index=False)

# ---- 3a single race check (A-provided, verified on official page 2026-12-30) ----
single=pd.DataFrame([
 dict(pool="WIN",combination="1",dividend_hkd_per_10=37.50,win_odds_display=3.7,odds_x10_approx=37.0),
 dict(pool="PLACE",combination="1",dividend_hkd_per_10=15.00,win_odds_display=np.nan,odds_x10_approx=np.nan),
 dict(pool="PLACE",combination="11",dividend_hkd_per_10=25.50,win_odds_display=np.nan,odds_x10_approx=np.nan),
 dict(pool="PLACE",combination="9",dividend_hkd_per_10=16.50,win_odds_display=np.nan,odds_x10_approx=np.nan),
 dict(pool="QUINELLA",combination="1,11",dividend_hkd_per_10=157.00,win_odds_display=np.nan,odds_x10_approx=np.nan),
 dict(pool="QUINELLA_PLACE",combination="1,11",dividend_hkd_per_10=52.00,win_odds_display=np.nan,odds_x10_approx=np.nan),
 dict(pool="QUINELLA_PLACE",combination="1,9",dividend_hkd_per_10=38.00,win_odds_display=np.nan,odds_x10_approx=np.nan),
 dict(pool="QUINELLA_PLACE",combination="9,11",dividend_hkd_per_10=61.50,win_odds_display=np.nan,odds_x10_approx=np.nan)])
single["race"]="2019-01-01 ST R3"; single["first3"]="1/11/9"
single["source"]="HKJC LocalResults page (single race, fetched 2026-12-30; matches A values exactly)"
single.to_csv(f"{OUT}/single_race_2019-01-01_ST_R3.csv",index=False)
# feature-store cross-check same race
g=df[(df.date=="2019-01-01")&(df.venue_code=="ST")&(df.race_no==3)].sort_values("place_num")
g[["horse_no","place_num","win_odds","win"]].to_csv(f"{OUT}/single_race_feature_store_rows.csv",index=False)

# ---- 3b 24-race official sample settlement verification ----
SAMP=os.path.expanduser("~/workspace/horse-racing-research/phase1/sample")
races=pd.read_csv(f"{SAMP}/races.csv"); runners=pd.read_csv(f"{SAMP}/runners.csv"); divs=pd.read_csv(f"{SAMP}/dividends.csv")
srows=[]
for _,rc in races.iterrows():
    rid=rc.race_id; rr=runners[runners.race_id==rid]; dd=divs[divs.race_id==rid]
    fin=rr[rr.finish_position.notna()].sort_values("finish_position")
    top3=fin.head(3).horse_no.astype(int).tolist()
    def pool(name): 
        x=dd[dd.pool==name]; return ";".join(f"{a}={b}" for a,b in zip(x.winning_combination,x.dividend_hkd))
    srows.append(dict(race_id=rid,date=rc.race_date,venue=rc.racecourse_code,race_no=rc.race_no,
      field=len(rr),statuses=";".join(sorted(rr.status.dropna().unique().astype(str))),
      first3=",".join(map(str,top3)),dead_heat_first=int((rr.finish_position==1).sum())>1,
      win_div=pool("WIN"),place_div=pool("PLACE"),quinella_div=pool("QUINELLA"),qp_div=pool("QUINELLA PLACE"),
      refund_rows=int(dd.winning_combination.astype(str).str.contains("REFUND|refund",case=False).sum()),
      source="official HKJC results pages, 24-race stratified sample collected 2026-12-21 (raw HTML retained locally)",
      prediction_overlap="none - settlement verification only"))
S=pd.DataFrame(srows); S.to_csv(f"{OUT}/sample24_settlement_check.csv",index=False)
samp_sum=pd.DataFrame([dict(races=len(S),win_pool_present=int((S.win_div!="").sum()),
  place_pool_present=int((S.place_div!="").sum()),quinella_present=int((S.quinella_div!="").sum()),
  qp_present=int((S.qp_div!="").sum()),dead_heat_first_races=int(S.dead_heat_first.sum()),
  refund_rows_total=int(S.refund_rows.sum()))])
samp_sum.to_csv(f"{OUT}/sample24_summary.csv",index=False)
print(ord_sum.to_string()); print(pd.DataFrame(chg).to_string()); print(flag_sum.to_string()); print(samp_sum.to_string())
print("R races",len(R),"diff days",len(diff_days),"day races",len(day))
print(pd.DataFrame(agg)[["side","tie_rule","win_top1_hits","q_top4_hits","pq_top4_hits"]].to_string())
