"""R7: pool-offering denominators (field<7 QP not offered/terminated), official
cases, corrected WIN/PLACE/Q/QP hits with raceday paired bootstrap, DH1 gradient
check, v3 exclude-DH1 main comparison. Internal feature_store + local sqlite
(approved internal data, raw not pushed). HK ST/HV only; S1/overseas/unknown
excluded (none in sample). Final odds NOT T-5. No pair dividends -> no ROI.
Fixed $120 cost reference only; simulated combo stake HK$0-120/race.
"""
import os, hashlib, json, sqlite3
import numpy as np, pandas as pd
rng = np.random.default_rng(20261231)
BASE = os.path.expanduser("~/workspace/hkjc-quant-handoff/research_exports")
OUT = os.path.join(BASE, "r7_2026-12-31"); os.makedirs(OUT, exist_ok=True)
df = pd.read_csv(f"{BASE}/feature_store_v2.csv.gz", parse_dates=["date"])
df["year"] = df.date.dt.year
df["venue_code"] = df.venue.map({"沙田": "ST", "跑馬地": "HV"})
assert df.venue_code.notna().all()
for c in ["p_ability", "p_market"]: df["ln_"+c] = np.log(df[c].clip(1e-9))
coef = pd.read_csv(f"{BASE}/r4_2026-12-30/walkforward_coefficients.csv")
wf = df[df.year.between(2019, 2026)].copy(); wf["p_wf"] = np.nan
for _, r in coef.iterrows():
    m = wf.year == r.test_year
    z = r.beta_ability*wf.loc[m, "ln_p_ability"] + r.beta_market*wf.loc[m, "ln_p_market"]
    e = np.exp(z - z.groupby(wf.loc[m, "race_id"]).transform("max"))
    wf.loc[m, "p_wf"] = (e / e.groupby(wf.loc[m, "race_id"]).transform("sum")).values

# local approved sqlite: declared-list proxy (all rows incl WV/WX) + dividend presence
con = sqlite3.connect(f"file:{os.path.expanduser('~/workspace/horse-racing-research/external/hkjc.sqlite')}?mode=ro", uri=True)
run = pd.read_sql("select date,venue,race_no,place_raw,started,horse_no from runners", con, parse_dates=["date"])
div = pd.read_sql("select date,venue,race_no,pool,combination,dividend_hkd from dividends", con, parse_dates=["date"])
POOL = {"WIN": "獨贏", "PLACE": "位置", "Q": "連贏", "QP": "位置Q"}

def sel(g, col, n): return g.sort_values(col, ascending=False, kind="stable").head(n)

# ---------- per-race records (wf model vs market) ----------
recs = []
for rid, g in wf.groupby("race_id", sort=False):
    r = dict(race_id=rid, date=g.date.iloc[0], year=int(g.year.iloc[0]),
             venue_cn=g.venue.iloc[0], venue=g.venue_code.iloc[0],
             race_no=int(g.race_no.iloc[0]), field=len(g),
             n_winners=int(g.win.sum()), dh_first=bool(g.win.sum() > 1),
             dh_second=bool((g.place_num == 2).sum() > 1),
             dh_third=bool((g.place_num == 3).sum() > 1))
    for side, col in [("market", "p_market"), ("model", "p_wf")]:
        t1 = sel(g, col, 1)
        r[f"win_top1_{side}"] = int(t1.win.iloc[0] == 1)
        r[f"top1_place_num_{side}"] = float(t1.place_num.iloc[0])
        r[f"place_top1_top3proxy_{side}"] = int(t1.place_num.iloc[0] <= 3)
        r[f"place_top1_top2_{side}"] = int(t1.place_num.iloc[0] <= 2)
        for n in (3, 4):
            t = sel(g, col, n)
            r[f"win_in_top{n}_{side}"] = int((t.win == 1).any())
            r[f"q_top{n}_{side}"] = int(((t.place_num == 1).sum() >= 1) and ((t.place_num == 2).sum() >= 1))
            r[f"qp_proxy_top{n}_{side}"] = int((t.place_num <= 3).sum() >= 2)
    recs.append(r)
R = pd.DataFrame(recs)
# declared proxy + withdrawals + dividend presence
gmeta = run.groupby(["date", "venue", "race_no"]).agg(
    declared_proxy_rows=("horse_no", "size"), started=("started", "sum")).reset_index()
gmeta["withdrawn_rows"] = gmeta.declared_proxy_rows - gmeta.started
R = R.merge(gmeta, left_on=["date", "venue_cn", "race_no"],
            right_on=["date", "venue", "race_no"], how="left", suffixes=("", "_sq")).drop(columns=["venue_sq"])
assert (R.started == R.field).all()
for en, cn in POOL.items():
    pres = div[div.pool == cn].groupby(["date", "venue", "race_no"]).size().rename("n").reset_index()
    R = R.merge(pres, left_on=["date", "venue_cn", "race_no"], right_on=["date", "venue", "race_no"],
                how="left", suffixes=("", "_sq")).drop(columns=["venue_sq"])
    R[f"div_rows_{en}"] = R.pop("n").fillna(0).astype(int)
    R[f"div_present_{en}"] = R[f"div_rows_{en}"] > 0
# pool status classification
R["qp_status"] = np.where(R.field >= 7, "evidence_settleable_dividend_present",
                   np.where(R.declared_proxy_rows >= 7,
                            "not_settleable_withdrawal_crossing_lt7_terminated_refund_or_never_offered_timing_unknown",
                            "not_offered_declared_proxy_lt7_no_dividend"))
R["place_paid_places"] = np.where(R.field >= 7, "3_certain",
                           np.where(R.declared_proxy_rows >= 7, "unknown_timing_2_or_3", "2_declared_proxy_lt7"))
for side in ["market", "model"]:
    R[f"place_top1_paid_{side}"] = np.where(
        R.place_paid_places == "3_certain", R[f"place_top1_top3proxy_{side}"],
        np.where(R.place_paid_places.str.startswith("2_"), R[f"place_top1_top2_{side}"], np.nan))
R.to_csv(f"{OUT}/per_race_pool_status.csv", index=False)
print("races", len(R), "field<7", int((R.field < 7).sum()),
      "crossing", int(((R.field < 7) & (R.declared_proxy_rows >= 7)).sum()),
      "dh1", int(R.dh_first.sum()))
for en in POOL:
    print(en, "div present field>=7", int(R.loc[R.field >= 7, f"div_present_{en}"].sum()), "/", int((R.field >= 7).sum()),
          "field<7", int(R.loc[R.field < 7, f"div_present_{en}"].sum()), "/", int((R.field < 7).sum()))

# coverage by year x pool (field<7) + all
cov = []
for (yr, small), sub in R.groupby([R.year, R.field < 7]):
    row = dict(year=int(yr), field_lt7=bool(small), races=len(sub),
               field4=int((sub.field == 4).sum()), field5=int((sub.field == 5).sum()),
               field6=int((sub.field == 6).sum()), field_ge7=int((sub.field >= 7).sum()),
               declared_proxy_ge7=int((sub.declared_proxy_rows >= 7).sum()),
               withdrawal_crossing_lt7=int(((sub.field < 7) & (sub.declared_proxy_rows >= 7)).sum()),
               races_with_withdrawals=int((sub.withdrawn_rows > 0).sum()),
               withdrawn_rows=int(sub.withdrawn_rows.sum()))
    for en in POOL: row[f"div_present_{en}"] = int(sub[f"div_present_{en}"].sum())
    cov.append(row)
pd.DataFrame(cov).sort_values(["field_lt7", "year"]).to_csv(f"{OUT}/coverage_by_year_pool.csv", index=False)

# ---------- official cases (A-supplied URLs, fetched 2026-12-31) ----------
cases = pd.DataFrame([
 dict(race="2025-02-26 HV R1", field=5, pool="WIN", combination="4", dividend=74.00),
 dict(race="2025-02-26 HV R1", field=5, pool="PLACE", combination="4", dividend=25.00),
 dict(race="2025-02-26 HV R1", field=5, pool="PLACE", combination="3", dividend=13.00),
 dict(race="2025-02-26 HV R1", field=5, pool="QUINELLA", combination="3,4", dividend=68.50),
 dict(race="2025-02-26 HV R1", field=5, pool="QUINELLA_PLACE", combination="ABSENT_NO_DIVIDEND_ROW", dividend=np.nan),
 dict(race="2025-05-04 ST R8", field=6, pool="WIN", combination="4", dividend=18.50),
 dict(race="2025-05-04 ST R8", field=6, pool="PLACE", combination="4", dividend=14.00),
 dict(race="2025-05-04 ST R8", field=6, pool="PLACE", combination="5", dividend=27.50),
 dict(race="2025-05-04 ST R8", field=6, pool="QUINELLA", combination="4,5", dividend=50.00),
 dict(race="2025-05-04 ST R8", field=6, pool="QUINELLA_PLACE", combination="ABSENT_NO_DIVIDEND_ROW", dividend=np.nan),
 dict(race="2024-01-21 ST R8", field=14, pool="WIN", combination="10", dividend=557.50),
 dict(race="2024-01-21 ST R8", field=14, pool="PLACE", combination="10", dividend=108.50),
 dict(race="2024-01-21 ST R8", field=14, pool="PLACE", combination="5", dividend=14.50),
 dict(race="2024-01-21 ST R8", field=14, pool="PLACE", combination="4", dividend=10.10),
 dict(race="2024-01-21 ST R8", field=14, pool="PLACE", combination="11", dividend=10.10),
 dict(race="2024-01-21 ST R8", field=14, pool="QUINELLA", combination="5,10", dividend=684.00),
 *[dict(race="2024-01-21 ST R8", field=14, pool="QUINELLA_PLACE", combination=c, dividend=d)
   for c, d in [("5,10", 163.50), ("4,10", 90.50), ("10,11", 130.00), ("4,5", 10.50), ("5,11", 14.00), ("4,11", 16.00)]],
 dict(race="2023-09-10 ST R7", field=10, pool="WIN", combination="8", dividend=18.50),
 dict(race="2023-09-10 ST R7", field=10, pool="PLACE", combination="8", dividend=12.00),
 dict(race="2023-09-10 ST R7", field=10, pool="PLACE", combination="9", dividend=49.50),
 dict(race="2023-09-10 ST R7", field=10, pool="PLACE", combination="5", dividend=17.50),
 dict(race="2023-09-10 ST R7", field=10, pool="PLACE", combination="7", dividend=10.10),
 dict(race="2023-09-10 ST R7", field=10, pool="QUINELLA", combination="8,9", dividend=221.50),
 *[dict(race="2023-09-10 ST R7", field=10, pool="QUINELLA_PLACE", combination=c, dividend=d)
   for c, d in [("8,9", 87.50), ("5,8", 25.50), ("7,8", 10.50), ("5,9", 111.00), ("7,9", 43.00), ("5,7", 29.50)]]])
cases["source"] = "HKJC LocalResults official pages (4 A-supplied races only, fetched 2026-12-31; match A values exactly)"
cases["note"] = np.where(cases.race.str.startswith("2025"),
    "field<7: PLACE pays 1st+2nd only (2 dividends), Q pays, QP no dividend row (pool not offered/terminated)",
    "DH 3rd: PLACE pays 4 horses (1st,2nd,both DH-3rd); QP pays all 6 pairs among placed set incl DH-3rd pair")
cases.to_csv(f"{OUT}/official_cases.csv", index=False)

# ---------- pool hits: each-pool + common denominators, paired bootstrap ----------
def boot_diff(sub, col_mkt, col_mod, nboot=10000):
    d = (sub[col_mod] - sub[col_mkt]).astype(float)
    days = d.groupby(sub.date.dt.date).agg(["sum", "size"])
    sums, sizes = days["sum"].values, days["size"].values
    idx = rng.integers(0, len(days), (nboot, len(days)))
    boots = sums[idx].sum(1) / sizes[idx].sum(1)
    return float(d.mean()), float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5)), int(len(days))

DENOMS = {
 "each_pool_WIN_all": R,
 "each_pool_PLACE_paid_known": R[R.place_paid_places != "unknown_timing_2_or_3"],
 "each_pool_Q_excl_dh1": R[~R.dh_first],
 "each_pool_QP_field_ge7": R[R.field >= 7],
 "common_single_winner_field_ge7": R[(~R.dh_first) & (R.field >= 7)],
 "proxy_QP_all_races_R6": R,
 "proxy_PLACE_top3_all_races": R,
}
METRICS = [  # (pool, metric, market col, model col, denominators)
 ("WIN", "top1_winner", "win_top1_market", "win_top1_model", ["each_pool_WIN_all", "common_single_winner_field_ge7"]),
 ("WIN", "winner_in_top3", "win_in_top3_market", "win_in_top3_model", ["each_pool_WIN_all", "common_single_winner_field_ge7"]),
 ("WIN", "winner_in_top4", "win_in_top4_market", "win_in_top4_model", ["each_pool_WIN_all", "common_single_winner_field_ge7"]),
 ("PLACE", "top1_paid_place", "place_top1_paid_market", "place_top1_paid_model", ["each_pool_PLACE_paid_known"]),
 ("PLACE", "top1_top3_proxy", "place_top1_top3proxy_market", "place_top1_top3proxy_model", ["proxy_PLACE_top3_all_races", "common_single_winner_field_ge7"]),
 ("Q", "top3_winner_plus_2nd", "q_top3_market", "q_top3_model", ["each_pool_Q_excl_dh1", "common_single_winner_field_ge7"]),
 ("Q", "top4_winner_plus_2nd", "q_top4_market", "q_top4_model", ["each_pool_Q_excl_dh1", "common_single_winner_field_ge7"]),
 ("QP", "top3_two_of_placed", "qp_proxy_top3_market", "qp_proxy_top3_model", ["each_pool_QP_field_ge7", "common_single_winner_field_ge7", "proxy_QP_all_races_R6"]),
 ("QP", "top4_two_of_placed", "qp_proxy_top4_market", "qp_proxy_top4_model", ["each_pool_QP_field_ge7", "common_single_winner_field_ge7", "proxy_QP_all_races_R6"]),
]
rows = []
for pool, metric, cm, cd, denoms in METRICS:
    for dn in denoms:
        sub = DENOMS[dn].dropna(subset=[cm, cd])
        diff, lo, hi, nd = boot_diff(sub, cm, cd)
        rows.append(dict(pool=pool, metric=metric, denominator=dn, races=len(sub), racedays=nd,
                         market_hits=int(sub[cm].sum()), model_hits=int(sub[cd].sum()),
                         market_rate=round(float(sub[cm].mean()), 6), model_rate=round(float(sub[cd].mean()), 6),
                         paired_diff_model_minus_market=round(diff, 6),
                         boot95_lo=round(lo, 6), boot95_hi=round(hi, 6), nboot=10000))
hits = pd.DataFrame(rows); hits.to_csv(f"{OUT}/pool_hits_paired_bootstrap.csv", index=False)
print(hits.to_string())

# ---------- DH1 gradient check ----------
# cond-logit score gradient per race: sum_i x_i (y_i - p_i); sum(y-p)=n_winners-1
grad = []
for rid, g in wf.groupby("race_id", sort=False):
    grad.append(dict(race_id=rid, dh_first=bool(g.win.sum() > 1), n_winners=int(g.win.sum()),
                     sum_y_minus_p_market=float((g.win - g.p_market).sum()),
                     sum_y_minus_p_model=float((g.win - g.p_wf).sum()),
                     grad_ln_ability_at_wf=float((g.ln_p_ability * (g.win - g.p_wf)).sum()),
                     grad_ln_market_at_wf=float((g.ln_p_market * (g.win - g.p_wf)).sum())))
G = pd.DataFrame(grad)
gsum = G.groupby("dh_first").agg(races=("race_id", "size"),
    sum_y_minus_p_market_mean=("sum_y_minus_p_market", "mean"),
    sum_y_minus_p_model_mean=("sum_y_minus_p_model", "mean"),
    grad_ln_ability_mean=("grad_ln_ability_at_wf", "mean"),
    grad_ln_market_mean=("grad_ln_market_at_wf", "mean")).reset_index()
gsum.to_csv(f"{OUT}/dh1_gradient_summary.csv", index=False)
print(gsum.to_string())

# ---------- v3 exclude-DH1 main comparison (rerun, optimised cond logit) ----------
FEATS = ['h_winrate','h_placerate','h_last_place','h_days','h_dist_placerate',
         'h_venue_placerate','j_winrate','t_winrate','draw_rel','wt_rel','field_size_calc']
def softmax_race(d, col):
    e = np.exp(d[col] - d.groupby('race_id')[col].transform('max'))
    return e / e.groupby(d.race_id).transform('sum')
def fit_logistic(X, y, l2=1e-3, iters=300, lr=0.5):
    w = np.zeros(X.shape[1])
    for _ in range(iters):
        p = 1/(1+np.exp(-X@w)); g = X.T@(p-y)/len(y) + l2*np.r_[0, w[1:]]; w -= lr*g
    return w
def cond_logit(d, cols):
    X = np.c_[tuple(np.log(d[c].clip(1e-9)) for c in cols)]; y = d.win.values.astype(float)
    g = d.groupby('race_id').ngroup().values; ng = g.max() + 1
    b = np.zeros(len(cols)); b[-1] = 1.0
    for _ in range(60):
        s = X@b; s = s - pd.Series(s).groupby(g).transform('max').values
        e = np.exp(s); p = e / pd.Series(e).groupby(g).transform('sum').values
        grad = X.T@(y-p)
        M = np.zeros((ng, len(cols)))
        for k in range(len(cols)): M[:, k] = np.bincount(g, weights=p*X[:, k], minlength=ng)
        H = -(X.T@(X*p[:, None]) - M.T@M)
        step = np.linalg.solve(H - 1e-6*np.eye(len(cols)), grad); b = b - step
        if np.max(np.abs(step)) < 1e-8: break
    return b

d0 = df[df.groupby('race_id').win.transform('sum') == 1].copy()  # exclude DH1 all stages
d0['quarter'] = d0.date.dt.to_period('Q')
parts = []
for q in sorted(d0.quarter.unique()):
    if q < pd.Period('2019Q1', 'Q'): continue
    tr, te = d0[d0.quarter < q], d0[d0.quarter == q].copy()
    mu, sd = tr[FEATS].mean(), tr[FEATS].std().replace(0, 1)
    X = lambda d: np.c_[np.ones(len(d)), ((d[FEATS]-mu)/sd).fillna(0).values]
    w = fit_logistic(X(tr), tr.win.values.astype(float))
    te['score'] = X(te)@w; te['p_ab_oos'] = softmax_race(te, 'score'); parts.append(te)
oos = pd.concat(parts).reset_index(drop=True)
scored, qrows = [], []
for q in sorted(oos.quarter.unique()):
    hist = oos[oos.quarter < q]
    if hist.quarter.nunique() < 4: continue
    b = cond_logit(hist, ['p_ab_oos', 'p_market']); br = cond_logit(hist, ['p_market'])
    te = oos[oos.quarter == q].copy()
    te['p_est'] = softmax_race(te.assign(s=b[0]*np.log(te.p_ab_oos.clip(1e-9))+b[1]*np.log(te.p_market.clip(1e-9))), 's')
    te['p_recal'] = softmax_race(te.assign(s=br[0]*np.log(te.p_market.clip(1e-9))), 's')
    scored.append(te)
    qrows.append(dict(quarter=str(q), races=int(te.race_id.nunique()),
                      beta1=round(b[0], 4), beta2=round(b[1], 4), beta_recal_market=round(br[0], 4)))
sc = pd.concat(scored).reset_index(drop=True)
pd.DataFrame(qrows).to_csv(f"{OUT}/v3_quarterly_betas_exclude_dh1.csv", index=False)
w = sc[sc.win == 1]
meta = sc.groupby('race_id').agg(date=('date', 'first'), quarter=('quarter', 'first'),
                                 field=('horse_no', 'size')).copy()
for col in ['p_market', 'p_recal', 'p_est']:
    meta['ll_'+col] = w.groupby('race_id')[col].apply(lambda s: -np.log(s.clip(1e-9)).mean())
meta['diff_est_minus_recal'] = meta.ll_p_est - meta.ll_p_recal
meta.to_csv(f"{OUT}/v3_per_race_ll_exclude_dh1.csv")
qt = meta.groupby('quarter').agg(races=('diff_est_minus_recal', 'size'),
    ll_market=('ll_p_market', 'mean'), ll_recal=('ll_p_recal', 'mean'),
    ll_est=('ll_p_est', 'mean'), diff=('diff_est_minus_recal', 'mean')).reset_index()
qt['quarter'] = qt.quarter.astype(str); qt.to_csv(f"{OUT}/v3_quarterly_ll_diff_exclude_dh1.csv", index=False)
days = meta.groupby(meta.date.dt.date)['diff_est_minus_recal'].agg(['sum', 'size'])
idx = rng.integers(0, len(days), (10000, len(days)))
boots = days['sum'].values[idx].sum(1) / days['size'].values[idx].sum(1)
# v3 pool hits (est vs market ranking; recal ranking identical to market, beta_r>0)
recs3 = []
for rid, g in sc.groupby('race_id', sort=False):
    r = dict(race_id=rid, date=g.date.iloc[0], field=len(g))
    for side, col in [('market', 'p_market'), ('est', 'p_est')]:
        t1 = sel(g, col, 1)
        r[f'win_top1_{side}'] = int(t1.win.iloc[0] == 1)
        r[f'place_top1_top3proxy_{side}'] = int(t1.place_num.iloc[0] <= 3)
        r[f'place_top1_top2_{side}'] = int(t1.place_num.iloc[0] <= 2)
        for n in (3, 4):
            t = sel(g, col, n)
            r[f'q_top{n}_{side}'] = int(((t.place_num == 1).sum() >= 1) and ((t.place_num == 2).sum() >= 1))
            r[f'qp_top{n}_{side}'] = int((t.place_num <= 3).sum() >= 2)
    recs3.append(r)
R3 = pd.DataFrame(recs3)
rows3 = []
for dn, sub in [("v3_all_scored_excl_dh1", R3), ("v3_field_ge7", R3[R3.field >= 7])]:
    for metric, cm, cd in [("win_top1", "win_top1_market", "win_top1_est"),
                           ("place_top1_top3proxy", "place_top1_top3proxy_market", "place_top1_top3proxy_est"),
                           ("place_top1_top2", "place_top1_top2_market", "place_top1_top2_est"),
                           ("q_top3", "q_top3_market", "q_top3_est"), ("q_top4", "q_top4_market", "q_top4_est"),
                           ("qp_top3", "qp_top3_market", "qp_top3_est"), ("qp_top4", "qp_top4_market", "qp_top4_est")]:
        diff, lo, hi, nd = boot_diff(sub, cm, cd)
        rows3.append(dict(denominator=dn, metric=metric, races=len(sub), racedays=nd,
                          market_hits=int(sub[cm].sum()), est_hits=int(sub[cd].sum()),
                          paired_diff=round(diff, 6), boot95_lo=round(lo, 6), boot95_hi=round(hi, 6)))
pd.DataFrame(rows3).to_csv(f"{OUT}/v3_pool_hits_exclude_dh1.csv", index=False)
summ = dict(
  races_2019_2026=int(len(R)), field_lt7=int((R.field < 7).sum()),
  field_lt7_by_field={str(k): int(v) for k, v in R[R.field < 7].field.value_counts().sort_index().items()},
  withdrawal_crossing_lt7=int(((R.field < 7) & (R.declared_proxy_rows >= 7)).sum()),
  dh1=int(R.dh_first.sum()), dh2=int(R.dh_second.sum()), dh3=int(R.dh_third.sum()),
  qp_div_present_field_ge7=int(R.loc[R.field >= 7, "div_present_QP"].sum()),
  qp_div_present_field_lt7=int(R.loc[R.field < 7, "div_present_QP"].sum()),
  common_single_winner_field_ge7=int(((~R.dh_first) & (R.field >= 7)).sum()),
  v3_exclude_dh1=dict(races=int(sc.race_id.nunique()), racedays=int(len(days)),
    ll_market=round(float(meta.ll_p_market.mean()), 6), ll_recal=round(float(meta.ll_p_recal.mean()), 6),
    ll_est=round(float(meta.ll_p_est.mean()), 6),
    diff_est_minus_recal=round(float(meta.diff_est_minus_recal.mean()), 6),
    boot10000_95ci=[round(float(np.percentile(boots, 2.5)), 6), round(float(np.percentile(boots, 97.5)), 6)],
    beta1_all_negative=bool((pd.DataFrame(qrows).beta1 < 0).all()),
    beta1_range=[float(pd.DataFrame(qrows).beta1.min()), float(pd.DataFrame(qrows).beta1.max())]))
json.dump(summ, open(f"{OUT}/summary.json", "w"), indent=1)
print(json.dumps(summ, indent=1))
lines = []
for f in sorted(os.listdir(OUT)):
    if f in ("checksums.sha256", "report.md"): continue
    lines.append(f"{hashlib.sha256(open(os.path.join(OUT, f),'rb').read()).hexdigest()}  {f}")
open(f"{OUT}/checksums.sha256", "w").write("\n".join(lines) + "\n")
print("done", sorted(os.listdir(OUT)))
