"""R4 HK history research. Input: internal feature_store_v2.csv.gz (not pushed).
HK ST/HV only. Final win_odds is NOT T-5. No pair/place dividends -> ROI NOT_COMPUTABLE.
"""
import os, json
import numpy as np, pandas as pd
from scipy.optimize import minimize
from scipy import stats

SRC = os.path.expanduser("~/workspace/hkjc-quant-handoff/research_exports/feature_store_v2.csv.gz")
OUT = os.path.expanduser("~/workspace/hkjc-quant-handoff/research_exports/r4_2026-12-30")
os.makedirs(OUT, exist_ok=True)
df = pd.read_csv(SRC, parse_dates=["date"])
df["year"] = df.date.dt.year
df["venue_code"] = df.venue.map({"沙田": "ST", "跑馬地": "HV"})
assert df.venue_code.notna().all(), "non-HK rows present"
FEATS = ["h_winrate","h_placerate","h_last_place","h_days","h_dist_placerate",
         "h_venue_placerate","j_winrate","t_winrate","draw_rel","wt_rel","field_size_calc"]
for c in ["p_ability","p_market","p_stack"]:
    df["ln_"+c] = np.log(df[c].clip(1e-9))

def groups(d, cols):
    """single-winner races -> list of (X, winner_idx)"""
    out = []
    for _, g in d.groupby("race_id", sort=False):
        if g.win.sum() != 1: continue
        out.append((g[cols].values.astype(float), int(np.argmax(g.win.values))))
    return out

def fit(d, cols, x0=None):
    G = groups(d, cols); k = len(cols)
    def nll(b):
        s = 0.0
        for X, i in G:
            z = X @ b; z = z - z.max()
            s += -(z[i] - np.log(np.exp(z).sum()))
        return s
    # analytic gradient for speed
    def grad(b):
        g = np.zeros(k)
        for X, i in G:
            z = X @ b; z = z - z.max(); e = np.exp(z); p = e/e.sum()
            g += p @ X - X[i]
        return g
    r = minimize(nll, x0 if x0 is not None else np.zeros(k), jac=grad, method="BFGS")
    try: se = np.sqrt(np.abs(np.diag(r.hess_inv)))  # BFGS approx inverse Hessian
    except Exception: se = np.full(k, np.nan)
    return r.x, se, -r.fun, len(G)  # beta, se, loglik, races

def predict(d, cols, beta):
    z = d[cols].values @ beta
    e = np.exp(z - pd.Series(z, index=d.index).groupby(d.race_id).transform("max").values)
    s = pd.Series(e, index=d.index)
    return (s / s.groupby(d.race_id).transform("sum")).values

def race_metrics(d, pcols):
    """per single-winner race metrics for dict name->prob column"""
    rows = []
    for rid, g in d.groupby("race_id", sort=False):
        if g.win.sum() != 1: continue
        r = dict(race_id=rid, date=g.date.iloc[0].date(), year=int(g.year.iloc[0]),
                 venue=g.venue_code.iloc[0], distance_m=g.distance_m.iloc[0],
                 field=len(g))
        wi = int(np.argmax(g.win.values))
        for name, col in pcols.items():
            p = g[col].clip(1e-12).values; p = p/p.sum()
            r[f"ll_{name}"] = -np.log(p[wi])
            r[f"brier_{name}"] = np.mean((p-g.win.values)**2)
            o = g.assign(_p=p).sort_values("_p", ascending=False, kind="stable")
            for n in (3, 4):
                t = o.head(n)
                r[f"q_top{n}_{name}"] = int((t.place_num <= 2).sum() >= 2)
                r[f"pq_top{n}_{name}"] = int((t.place_num <= 3).sum() >= 2)
            r[f"win_top1_{name}"] = int(o.iloc[0].win == 1)
        rows.append(r)
    return pd.DataFrame(rows)

def agg(R, names, label):
    d = dict(sample=label, races=len(R))
    for n in names:
        d[f"ll_{n}"] = R[f"ll_{n}"].mean(); d[f"brier_{n}"] = R[f"brier_{n}"].mean()
        for k in ("win_top1","q_top3","pq_top3","q_top4","pq_top4"):
            d[f"{k}_{n}_hits"] = int(R[f"{k}_{n}"].sum())
            d[f"{k}_{n}_rate"] = R[f"{k}_{n}"].mean()
    return d

# ---------- 1. fixed split ----------
train = df[df.year.between(2016, 2022)]; valid = df[df.year.between(2023, 2024)]
test = df[df.year.between(2025, 2026)].copy()
beta_tr, se_tr, ll_tr, n_tr = fit(train, ["ln_p_ability","ln_p_market"], [0.14,0.78])
beta_tv, se_tv, ll_tv, n_tv = fit(df[df.year.between(2016,2024)], ["ln_p_ability","ln_p_market"], [0.14,0.78])
beta_mkt, se_mkt, _, _ = fit(train, ["ln_p_market"], [1.0])          # market recalibration only
beta_abl, se_abl, _, _ = fit(train, ["ln_p_ability"], [1.0])
for d, tag in [(valid, "valid"), (test, "test")]:
    pass
def add_probs(d):
    d = d.copy()
    d["p_fixed"] = predict(d, ["ln_p_ability","ln_p_market"], beta_tr)      # frozen train-only
    d["p_fixed_tv"] = predict(d, ["ln_p_ability","ln_p_market"], beta_tv)  # frozen train+valid
    d["p_mkt_recal"] = predict(d, ["ln_p_market"], beta_mkt)
    d["p_abl_recal"] = predict(d, ["ln_p_ability"], beta_abl)
    return d
valid2, test2 = add_probs(valid), add_probs(test)
NAMES = ["market","ability","stack_prior","fixed","fixed_tv","mkt_recal","abl_recal"]
PC = dict(market="p_market", ability="p_ability", stack_prior="p_stack",
          fixed="p_fixed", fixed_tv="p_fixed_tv", mkt_recal="p_mkt_recal", abl_recal="p_abl_recal")
Rv = race_metrics(valid2, PC); Rt = race_metrics(test2, PC)
fixed_rows = [agg(Rv, NAMES, "validation_2023_2024"), agg(Rt, NAMES, "test_2025_2026")]
for (y, v), g in Rt.groupby(["year","venue"]):
    fixed_rows.append(agg(g, NAMES, f"test_{y}_{v}"))
pd.DataFrame(fixed_rows).to_csv(f"{OUT}/fixed_split_results.csv", index=False)
Rt.to_csv(f"{OUT}/fixed_split_test_per_race.csv", index=False)
coef_rows = [
 dict(model="fixed_train_2016_2022", train_races=n_tr, beta_ability=beta_tr[0], se_ability=se_tr[0],
      beta_market=beta_tr[1], se_market=se_tr[1], train_loglik=ll_tr),
 dict(model="fixed_train_valid_2016_2024", train_races=n_tv, beta_ability=beta_tv[0], se_ability=se_tv[0],
      beta_market=beta_tv[1], se_market=se_tv[1], train_loglik=ll_tv),
 dict(model="market_recal_train", train_races=n_tr, beta_ability=np.nan, se_ability=np.nan,
      beta_market=beta_mkt[0], se_market=se_mkt[0], train_loglik=np.nan),
 dict(model="ability_recal_train", train_races=n_tr, beta_ability=beta_abl[0], se_ability=se_abl[0],
      beta_market=np.nan, se_market=np.nan, train_loglik=np.nan)]
pd.DataFrame(coef_rows).to_csv(f"{OUT}/fixed_split_coefficients.csv", index=False)

# ---------- walk-forward (R3 reproduction) + common sample ----------
wf_parts, wf_coefs = [], []
for y in range(2019, 2027):
    tr, te = df[df.year < y], df[df.year == y].copy()
    b, se, llk, n = fit(tr, ["ln_p_ability","ln_p_market"], [0.14,0.78])
    wf_coefs.append(dict(test_year=y, train_years=f"2016-{y-1}", train_races=n,
                         beta_ability=b[0], se_ability=se[0], beta_market=b[1], se_market=se[1]))
    te["p_wf"] = predict(te, ["ln_p_ability","ln_p_market"], b)
    wf_parts.append(te)
wf = pd.concat(wf_parts)
pd.DataFrame(wf_coefs).to_csv(f"{OUT}/walkforward_coefficients.csv", index=False)
Rwf = race_metrics(wf, dict(market="p_market", ability="p_ability",
                            stack_prior="p_stack", wf="p_wf"))
Rwf.to_csv(f"{OUT}/walkforward_per_race.csv", index=False)
# common sample = 2025-2026 single-winner races, WF vs fixed frozen
common_ids = set(Rt.race_id) & set(Rwf.race_id)
Rc_wf = Rwf[Rwf.race_id.isin(common_ids)]; Rc_fx = Rt[Rt.race_id.isin(common_ids)]
common = pd.DataFrame([
    agg(Rc_wf, ["market","stack_prior","wf"], "common_2025_2026_walkforward"),
    agg(Rc_fx, ["market","stack_prior","fixed","fixed_tv","mkt_recal"], "common_2025_2026_fixed")])
common.to_csv(f"{OUT}/common_sample_comparison.csv", index=False)
# paired LL diff tests
def paired(R, a, b, label):
    d = R[f"ll_{a}"] - R[f"ll_{b}"]; n = len(d)
    return dict(sample=label, races=n, mean_ll_diff_a_minus_b=d.mean(),
                se=d.std(ddof=1)/np.sqrt(n), t=d.mean()/(d.std(ddof=1)/np.sqrt(n)))
paired_rows = [paired(Rwf, "wf", "market", "wf_2019_2026_vs_market"),
               paired(Rt, "fixed", "market", "fixed_test_2025_2026_vs_market"),
               paired(Rt, "fixed", "mkt_recal", "fixed_test_vs_market_recal"),
               paired(Rv, "fixed", "mkt_recal", "fixed_valid_vs_market_recal")]
pd.DataFrame(paired_rows).to_csv(f"{OUT}/paired_ll_tests.csv", index=False)

# ---------- 2. divergence model(WF) vs market Top4 ----------
div_rows, uniq = [], dict(model=dict(n=0, win=0, top2=0, top3=0),
                          market=dict(n=0, win=0, top2=0, top3=0))
for rid, g in wf.groupby("race_id", sort=False):
    if g.win.sum() != 1: continue
    m4 = g.sort_values("p_wf", ascending=False, kind="stable").head(4); k4 = g.sort_values("p_market", ascending=False, kind="stable").head(4)
    ms, ks = set(m4.horse_no), set(k4.horse_no)
    r = dict(race_id=rid, date=g.date.iloc[0].date(), year=int(g.year.iloc[0]),
             venue=g.venue_code.iloc[0], distance_m=g.distance_m.iloc[0], field=len(g),
             overlap=len(ms & ks), model_top4=",".join(map(str, sorted(ms))),
             market_top4=",".join(map(str, sorted(ks))))
    for tag, t in [("model", m4), ("market", k4)]:
        r[f"q_{tag}"] = int((t.place_num <= 2).sum() >= 2)
        r[f"pq_{tag}"] = int((t.place_num <= 3).sum() >= 2)
    div_rows.append(r)
    for tag, only in [("model", ms-ks), ("market", ks-ms)]:
        sub = g[g.horse_no.isin(only)]
        uniq[tag]["n"] += len(sub); uniq[tag]["win"] += int(sub.win.sum())
        uniq[tag]["top2"] += int((sub.place_num <= 2).sum())
        uniq[tag]["top3"] += int((sub.place_num <= 3).sum())
D = pd.DataFrame(div_rows); D.to_csv(f"{OUT}/divergence_per_race.csv", index=False)
summ = []
for pool in ("q", "pq"):
    summ.append(dict(pool=pool, races=len(D),
        model_hits=int(D[f"{pool}_model"].sum()), market_hits=int(D[f"{pool}_market"].sum()),
        both=int(((D[f"{pool}_model"]==1)&(D[f"{pool}_market"]==1)).sum()),
        model_only=int(((D[f"{pool}_model"]==1)&(D[f"{pool}_market"]==0)).sum()),
        market_only=int(((D[f"{pool}_model"]==0)&(D[f"{pool}_market"]==1)).sum()),
        neither=int(((D[f"{pool}_model"]==0)&(D[f"{pool}_market"]==0)).sum()),
        dividend_diff="NOT_COMPUTABLE_no_pair_dividends"))
pd.DataFrame(summ).to_csv(f"{OUT}/divergence_summary.csv", index=False)
ov = D.overlap.value_counts().sort_index()
pd.DataFrame([dict(overlap_top4=int(k), races=int(v), share=v/len(D)) for k, v in ov.items()]
             ).to_csv(f"{OUT}/divergence_overlap.csv", index=False)
pd.DataFrame([dict(side=k, unique_horses=v["n"], win_rate=v["win"]/max(v["n"],1),
                   top2_rate=v["top2"]/max(v["n"],1), top3_rate=v["top3"]/max(v["n"],1),
                   wins=v["win"], top3=v["top3"]) for k, v in uniq.items()]
             ).to_csv(f"{OUT}/divergence_unique_horses.csv", index=False)
D["dist_band"] = pd.cut(D.distance_m, [0,1200,1650,2000,9999],
                        labels=["1000-1200","1400-1650","1800-2000","2200+"])
D["field_band"] = pd.cut(D.field, [0,10,12,14,99], labels=["<=10","11-12","13-14","15+"])
grp = []
for col in ["venue","year","dist_band","field_band"]:
    for k, g in D.groupby(col, observed=True):
        grp.append(dict(dimension=col, group=str(k), races=len(g),
            q_model_only=int(((g.q_model==1)&(g.q_market==0)).sum()),
            q_market_only=int(((g.q_model==0)&(g.q_market==1)).sum()),
            pq_model_only=int(((g.pq_model==1)&(g.pq_market==0)).sum()),
            pq_market_only=int(((g.pq_model==0)&(g.pq_market==1)).sum()),
            mean_overlap=g.overlap.mean()))
pd.DataFrame(grp).to_csv(f"{OUT}/divergence_by_group.csv", index=False)

# ---------- 4. diagnostics ----------
# correlation ability vs market (within-race rank corr averaged, sampled years all)
rc = []
for _, g in df.groupby("race_id"):
    if len(g) >= 4:
        rc.append(stats.spearmanr(g.p_ability, g.p_market).statistic)
diag = [dict(item="mean_within_race_spearman_p_ability_vs_p_market", value=np.nanmean(rc)),
        dict(item="pearson_ln_p_ability_ln_p_market_all_rows",
             value=df[["ln_p_ability","ln_p_market"]].corr().iloc[0,1])]
# feature-level conditional logit: standardise on train
mu, sd = train[FEATS].mean(), train[FEATS].std().replace(0, 1)
for d in (train, valid, test): pass
dfz = df.copy()
for f in FEATS: dfz["z_"+f] = (df[f]-mu[f])/sd[f]
zcols = ["z_"+f for f in FEATS]
tr_z = dfz[dfz.year.between(2016,2022)]; va_z = dfz[dfz.year.between(2023,2024)]
te_z = dfz[dfz.year.between(2025,2026)]
b_feat, se_feat, ll_feat, _ = fit(tr_z, zcols)
b_feat_m, se_feat_m, ll_feat_m, _ = fit(tr_z, zcols+["ln_p_market"])
b_m_only, se_m_only, ll_m_only, _ = fit(tr_z, ["ln_p_market"], [1.0])
feat_rows = [dict(feature=f, coef_features_only=b_feat[i], se=se_feat[i],
                  coef_with_market=b_feat_m[i], se_with_market=se_feat_m[i])
             for i, f in enumerate(FEATS)]
feat_rows.append(dict(feature="ln_p_market", coef_features_only=np.nan, se=np.nan,
                      coef_with_market=b_feat_m[-1], se_with_market=se_feat_m[-1]))
pd.DataFrame(feat_rows).to_csv(f"{OUT}/feature_coefficients.csv", index=False)
def eval_ll(d, cols, beta):
    dd = d.copy(); dd["p_tmp"] = predict(dd, cols, beta)
    R = race_metrics(dd, dict(tmp="p_tmp")); return R.ll_tmp.mean(), len(R)
for label, d in [("valid_2023_2024", va_z), ("test_2025_2026", te_z)]:
    for name, cols, b in [("features_only", zcols, b_feat),
                          ("features_plus_market", zcols+["ln_p_market"], b_feat_m),
                          ("market_recal_only", ["ln_p_market"], b_m_only)]:
        m, n = eval_ll(d, cols, b)
        diag.append(dict(item=f"{label}_{name}_ll_races{n}", value=m))
diag.append(dict(item="train_loglik_market_only", value=ll_m_only))
diag.append(dict(item="train_loglik_features_plus_market", value=ll_feat_m))
diag.append(dict(item="lr_stat_features_given_market_train", value=2*(ll_feat_m-ll_m_only)))
pd.DataFrame(diag).to_csv(f"{OUT}/diagnostics.csv", index=False)

# ---------- 5. strategies (hits only; ROI NOT_COMPUTABLE) ----------
def strategies(d, pcol, label):
    rows = []
    specs = [("top3_q_pq",3,3),("top4_q_pq",4,4),("top4_q_only",4,0),
             ("top4_pq_only",0,4),("top3q_top4pq",3,4),("top4q_top3pq",4,3)]
    per = {s[0]: [] for s in specs}
    for rid, g in d.groupby("race_id", sort=False):
        if g.win.sum() != 1: continue
        o = g.sort_values(pcol, ascending=False, kind="stable")
        for name, nq, npq in specs:
            hit_q = int((o.head(nq).place_num <= 2).sum() >= 2) if nq else 0
            hit_pq = int((o.head(npq).place_num <= 3).sum() >= 2) if npq else 0
            cost = (nq*(nq-1)//2 + npq*(npq-1)//2) * 10
            per[name].append((hit_q, hit_pq, cost))
    for name, vals in per.items():
        a = np.array(vals, dtype=float)
        rows.append(dict(sample=label, selection=pcol, strategy=name, races=len(a),
            q_hits=int(a[:,0].sum()), pq_hits=int(a[:,1].sum()),
            theoretical_cost_per_race=a[0,2], roi="NOT_COMPUTABLE_no_official_pair_dividends"))
    return rows
strat = (strategies(wf, "p_wf", "wf_2019_2026_model") + strategies(wf, "p_market", "wf_2019_2026_market")
         + strategies(test2, "p_fixed", "fixed_test_2025_2026_model")
         + strategies(test2, "p_market", "fixed_test_2025_2026_market"))
pd.DataFrame(strat).to_csv(f"{OUT}/strategies_hits.csv", index=False)

# ---------- win Top1 ROI recompute (final odds, NOT T-5) ----------
roi_rows = []
for label, d, cols in [("wf", wf, dict(market="p_market", wf="p_wf", stack_prior="p_stack")),
                       ("fixed_test", test2, dict(market="p_market", fixed="p_fixed"))]:
    for name, col in cols.items():
        for y, g in d.groupby("year"):
            top = g.loc[g.groupby("race_id")[col].idxmax()]
            top = top[top.groupby("race_id").win.transform("sum") >= 0]
            stake = 10*len(top); ret = float((top.win*10*top.win_odds).sum())
            roi_rows.append(dict(sample=label, model=name, year=int(y), races=len(top),
                                 stake=stake, ret=ret, roi=ret/stake-1,
                                 note="final_win_odds_not_T5"))
pd.DataFrame(roi_rows).to_csv(f"{OUT}/win_top1_roi_recompute.csv", index=False)

# ---------- 3. dividend gap inventory ----------
gap = []
div_ids = set(D[(D.q_model!=D.q_market)|(D.pq_model!=D.pq_market)].race_id)
for rid, g in df.groupby("race_id", sort=False):
    gap.append(dict(date=g.date.iloc[0].date(), venue=g.venue_code.iloc[0],
        race_no=int(g.race_no.iloc[0]), race_id=rid, runners=len(g),
        divergence_priority=int(rid in div_ids),
        missing_fields="quinella_div;quinella_place_div;place_div;refunds_withdrawals;deadheat_dividend_treatment",
        known_fields="place_num;win;win_odds_final_unverified",
        source_needed="official HKJC results/dividends (authorised) or licensed vendor",
        reason="not in internal feature store; bulk collection not authorised"))
G = pd.DataFrame(gap).sort_values(["divergence_priority","date"], ascending=[False, True])
G.to_csv(f"{OUT}/dividend_gap_race_ids.csv", index=False)
print(json.dumps(dict(
  beta_train=beta_tr.tolist(), beta_tv=beta_tv.tolist(), beta_mkt=float(beta_mkt[0]),
  valid_races=len(Rv), test_races=len(Rt), wf_races=len(Rwf), common_races=len(common_ids),
  divergence=summ, overlap={str(k): int(v) for k, v in ov.items()}, uniq=uniq,
  fixed_valid_ll={n: float(Rv[f'll_{n}'].mean()) for n in NAMES},
  fixed_test_ll={n: float(Rt[f'll_{n}'].mean()) for n in NAMES},
  paired=paired_rows, spearman=float(np.nanmean(rc))), indent=1, default=str))
