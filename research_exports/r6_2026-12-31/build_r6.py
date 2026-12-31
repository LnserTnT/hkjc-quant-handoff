"""R6: dead-heat settlement rules (Q = winner + any DH 2nd; DH-1st excluded from
Q scoring), denominator reconciliation, v3 multi-winner sensitivity + quarterly
recalibrated-market vs estimated stacking with raceday paired bootstrap.
Internal feature_store (not pushed). HK ST/HV only, S1 excluded (none present).
Final odds NOT T-5. No pair dividends -> no ROI. Fixed $120 cost reference only.
"""
import os, hashlib, json
import numpy as np, pandas as pd
rng = np.random.default_rng(20261231)
BASE = os.path.expanduser("~/workspace/hkjc-quant-handoff/research_exports")
OUT = os.path.join(BASE, "r6_2026-12-31"); os.makedirs(OUT, exist_ok=True)
df = pd.read_csv(f"{BASE}/feature_store_v2.csv.gz", parse_dates=["date"])
df["year"] = df.date.dt.year
df["venue_code"] = df.venue.map({"沙田": "ST", "跑馬地": "HV"})
assert df.venue_code.notna().all(), "non-HK venue present"
for c in ["p_ability", "p_market"]: df["ln_"+c] = np.log(df[c].clip(1e-9))
# R4 walk-forward model probs 2019-2026 (no refit)
coef = pd.read_csv(f"{BASE}/r4_2026-12-30/walkforward_coefficients.csv")
wf = df[df.year.between(2019, 2026)].copy(); wf["p_wf"] = np.nan
for _, r in coef.iterrows():
    m = wf.year == r.test_year
    z = r.beta_ability*wf.loc[m, "ln_p_ability"] + r.beta_market*wf.loc[m, "ln_p_market"]
    e = np.exp(z - z.groupby(wf.loc[m, "race_id"]).transform("max"))
    wf.loc[m, "p_wf"] = (e / e.groupby(wf.loc[m, "race_id"]).transform("sum")).values

# ---------- 1a two official settlement cases (A-supplied, verified 2026-12-31) ----------
cases = pd.DataFrame([
 # 2024-04-24 HV R8: 4 wins, 2 & 10 DH 2nd, next place 4
 dict(race="2024-04-24 HV R8", pool="WIN", combination="4", dividend=27.00),
 dict(race="2024-04-24 HV R8", pool="PLACE", combination="4", dividend=13.00),
 dict(race="2024-04-24 HV R8", pool="PLACE", combination="2", dividend=18.00),
 dict(race="2024-04-24 HV R8", pool="PLACE", combination="10", dividend=34.50),
 dict(race="2024-04-24 HV R8", pool="QUINELLA", combination="2,4", dividend=33.00),
 dict(race="2024-04-24 HV R8", pool="QUINELLA", combination="4,10", dividend=105.50),
 dict(race="2024-04-24 HV R8", pool="QUINELLA_PLACE", combination="2,4", dividend=30.00),
 dict(race="2024-04-24 HV R8", pool="QUINELLA_PLACE", combination="4,10", dividend=68.50),
 dict(race="2024-04-24 HV R8", pool="QUINELLA_PLACE", combination="2,10", dividend=105.00),
 # 2023-10-04 HV R5: 5 & 7 DH 1st, 1 third, no 2nd
 dict(race="2023-10-04 HV R5", pool="WIN", combination="5", dividend=83.00),
 dict(race="2023-10-04 HV R5", pool="WIN", combination="7", dividend=74.00),
 dict(race="2023-10-04 HV R5", pool="PLACE", combination="5", dividend=43.00),
 dict(race="2023-10-04 HV R5", pool="PLACE", combination="7", dividend=44.50),
 dict(race="2023-10-04 HV R5", pool="PLACE", combination="1", dividend=22.50),
 dict(race="2023-10-04 HV R5", pool="QUINELLA", combination="5,7", dividend=1294.00),
 dict(race="2023-10-04 HV R5", pool="QUINELLA_PLACE", combination="5,7", dividend=314.50),
 dict(race="2023-10-04 HV R5", pool="QUINELLA_PLACE", combination="1,5", dividend=175.00),
 dict(race="2023-10-04 HV R5", pool="QUINELLA_PLACE", combination="1,7", dividend=127.50)])
cases["source"] = "HKJC LocalResults official pages (2 races only, fetched 2026-12-31; match A values exactly)"
cases["rule"] = np.where(cases.race.str.startswith("2024"),
    "DH 2nd: Q pays winner+either DH-2nd only (2,10 NOT a Q winner, QP only); PLACE pays 1st+either DH-2nd (no 3rd place)",
    "DH 1st: WIN/PLACE pay both co-winners; Q pays co-winner pair; QP pays all pairs among {5,7,1}; no 2nd place")
cases.to_csv(f"{OUT}/settlement_cases_official.csv", index=False)
# feature-store cross-check rows for both races
chk = df[((df.date == "2024-04-24") & (df.venue_code == "HV") & (df.race_no == 8)) |
         ((df.date == "2023-10-04") & (df.venue_code == "HV") & (df.race_no == 5))]
chk[["date", "venue_code", "race_no", "horse_no", "place_num", "win", "win_odds"]] \
    .sort_values(["date", "place_num"]).to_csv(f"{OUT}/settlement_cases_feature_store.csv", index=False)

# ---------- 1b Q rule recompute, denominators ----------
def sel(g, col, n):  # stable input order = R4/R5 rule
    return g.sort_values(col, ascending=False, kind="stable").head(n)
recs = []
for rid, g in wf.groupby("race_id", sort=False):
    nw = int(g.win.sum()); n2 = int((g.place_num == 2).sum()); n3 = int((g.place_num == 3).sum())
    r = dict(race_id=rid, date=g.date.iloc[0].date(), year=int(g.year.iloc[0]),
             venue=g.venue_code.iloc[0], field=len(g), n_winners=nw, n_place2=n2, n_place3=n3,
             dh_first=nw > 1, dh_second=n2 > 1, dh_third=n3 > 1,
             has2=n2 >= 1, has3=n3 >= 1)
    for side, col in [("market", "p_market"), ("model", "p_wf")]:
        for n in (3, 4):
            t = sel(g, col, n)
            r[f"q_old_top{n}_{side}"] = int((t.place_num <= 2).sum() >= 2)          # R5 rule
            r[f"q_new_top{n}_{side}"] = int(((t.place_num == 1).sum() >= 1) and ((t.place_num == 2).sum() >= 1))
            r[f"pq_top{n}_{side}"] = int((t.place_num <= 3).sum() >= 2)
        t1 = sel(g, col, 1)
        r[f"win_top1_{side}"] = int(t1.win.iloc[0] == 1)
        r[f"place_top1_top3proxy_{side}"] = int(t1.place_num.iloc[0] <= 3)
    recs.append(r)
R = pd.DataFrame(recs)
R.to_csv(f"{OUT}/per_race_q_rule.csv", index=False)
scored_q = R[~R.dh_first]           # DH-1st excluded from Q scoring (A instruction)
print("races", len(R), "dh1", int(R.dh_first.sum()), "dh2", int(R.dh_second.sum()), "dh3", int(R.dh_third.sum()))
chg = []
for side in ["market", "model"]:
    for n in (3, 4):
        a, b = scored_q[f"q_old_top{n}_{side}"], scored_q[f"q_new_top{n}_{side}"]
        chg.append(dict(side=side, topn=n, scored_races=len(scored_q),
                        old_hits=int(a.sum()), new_hits=int(b.sum()),
                        changed_races=int((a != b).sum()),
                        old_only=int(((a == 1) & (b == 0)).sum()), new_only=int(((a == 0) & (b == 1)).sum()),
                        changed_all_dh_second=bool(scored_q.loc[a != b, "dh_second"].all()) if (a != b).any() else True))
chg = pd.DataFrame(chg); chg.to_csv(f"{OUT}/q_rule_change_summary.csv", index=False)
print(chg.to_string())
# denominator reconciliation
den = pd.DataFrame([
 dict(scope="2019-2026 all HK races in feature store", races=len(R)),
 dict(scope="DH 1st (no 2nd place)", races=int(R.dh_first.sum())),
 dict(scope="DH 2nd (no 3rd place)", races=int(R.dh_second.sum())),
 dict(scope="DH 3rd", races=int(R.dh_third.sum())),
 dict(scope="R5 yearly table Q denom (has1 & has2)", races=int((R.has2).sum())),
 dict(scope="R5 yearly table PQ denom (has1 & has2 & has3)", races=int((R.has2 & R.has3).sum())),
 dict(scope="R5 per-race table denom (win.sum()==1, both pools)", races=int((R.n_winners == 1).sum())),
 dict(scope="Officially settleable Q (incl. DH-1st co-winner pair)", races=len(R)),
 dict(scope="Officially settleable PQ (incl. DH-1st & DH-2nd placed sets)", races=len(R)),
 dict(scope="R6 Q scoring denom (DH-1st excluded per A)", races=len(scored_q)),
 dict(scope="R6 PQ scoring denom (all; placed set well-defined incl DH)", races=len(R)),
 dict(scope="R6 common scoring denom (DH-1st excluded, both pools)", races=len(scored_q))])
den.to_csv(f"{OUT}/denominator_reconciliation.csv", index=False)
# pool hits both denominators
pool_rows = []
for side in ["market", "model"]:
    for denom_name, sub in [("common_excl_dh1", scored_q), ("all_races", R)]:
        d = dict(side=side, denominator=denom_name, races=len(sub),
                 win_top1_hits=int(sub[f"win_top1_{side}"].sum()),
                 place_top1_top3proxy_hits=int(sub[f"place_top1_top3proxy_{side}"].sum()))
        for n in (3, 4):
            d[f"q_new_top{n}_hits"] = int(sub[f"q_new_top{n}_{side}"].sum())
            d[f"pq_top{n}_hits"] = int(sub[f"pq_top{n}_{side}"].sum())
        pool_rows.append(d)
pd.DataFrame(pool_rows).to_csv(f"{OUT}/pool_hits_by_denominator.csv", index=False)

# ---------- 2 v3 quarterly: multi-winner sensitivity, recal market vs est stacking ----------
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
    g = d.groupby('race_id').ngroup().values
    b = np.zeros(len(cols)); b[-1] = 1.0
    for _ in range(60):
        s = X@b; s = s - pd.Series(s).groupby(g).transform('max').values
        e = np.exp(s); p = e / pd.Series(e).groupby(g).transform('sum').values
        grad = X.T@(y-p); H = np.zeros((len(cols),)*2)
        for k in range(len(cols)):
            mk = pd.Series(p*X[:, k]).groupby(g).transform('sum').values
            for j in range(len(cols)):
                mj = pd.Series(p*X[:, j]).groupby(g).transform('sum').values
                H[k, j] = -np.sum(p*(X[:, k]-mk)*(X[:, j]-mj))
        step = np.linalg.solve(H - 1e-6*np.eye(len(cols)), grad); b = b - step
        if np.max(np.abs(step)) < 1e-8: break
    return b

def run_v3(exclude_dh1):
    d0 = df.copy()
    if exclude_dh1:
        dh = d0.groupby('race_id').win.transform('sum') > 1
        d0 = d0[~dh].copy()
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
    rows, scored = [], []
    for q in sorted(oos.quarter.unique()):
        hist = oos[oos.quarter < q]
        if hist.quarter.nunique() < 4: continue
        b = cond_logit(hist, ['p_ab_oos', 'p_market'])
        br = cond_logit(hist, ['p_market'])
        te = oos[oos.quarter == q].copy()
        te['p_est'] = softmax_race(te.assign(s=b[0]*np.log(te.p_ab_oos.clip(1e-9))+b[1]*np.log(te.p_market.clip(1e-9))), 's')
        te['p_recal'] = softmax_race(te.assign(s=br[0]*np.log(te.p_market.clip(1e-9))), 's')
        te['beta1'], te['beta2'], te['beta_recal'] = b[0], b[1], br[0]
        scored.append(te)
        rows.append(dict(quarter=str(q), races=int(te.race_id.nunique()), beta1=round(b[0], 4),
                         beta2=round(b[1], 4), beta_recal_market=round(br[0], 4)))
    return pd.concat(scored).reset_index(drop=True), pd.DataFrame(rows)

def ll_variants(sc, col):
    """per winner-row mean (v3 original), per-race mean over winners, -ln(sum winner p)."""
    w = sc[sc.win == 1]
    per_row = float(-np.log(w[col].clip(1e-9)).mean())
    per_race = float(w.groupby('race_id')[col].apply(lambda s: -np.log(s.clip(1e-9)).mean()).mean())
    sum_p = float(-np.log(w.groupby('race_id')[col].sum().clip(1e-9)).mean())
    return per_row, per_race, sum_p

summ = {}
for tag, excl in [("all_races", False), ("exclude_dh1_all_stages", True)]:
    sc, qrows = run_v3(excl)
    qrows.to_csv(f"{OUT}/quarterly_betas_{tag}.csv", index=False)
    dh_races = int((sc.groupby('race_id').win.sum() > 1).sum())
    # per-race LL (winner-mean within race) for paired diff + bootstrap by raceday
    per = {}
    for col in ['p_market', 'p_recal', 'p_est', 'p_ab_oos']:
        w = sc[sc.win == 1]
        per[col] = w.groupby('race_id')[col].apply(lambda s: -np.log(s.clip(1e-9)).mean())
    meta = sc.groupby('race_id').agg(date=('date', 'first'), quarter=('quarter', 'first'),
                                     venue=('venue_code', 'first')).copy()
    for col in per: meta['ll_'+col] = per[col]
    meta['diff_est_minus_recal'] = meta.ll_p_est - meta.ll_p_recal
    meta.to_csv(f"{OUT}/per_race_ll_{tag}.csv")
    # quarterly diff table
    qt = meta.groupby('quarter').agg(races=('diff_est_minus_recal', 'size'),
        ll_market=('ll_p_market', 'mean'), ll_recal=('ll_p_recal', 'mean'),
        ll_est=('ll_p_est', 'mean'), diff=('diff_est_minus_recal', 'mean')).reset_index()
    qt['quarter'] = qt.quarter.astype(str)
    qt.to_csv(f"{OUT}/quarterly_ll_diff_{tag}.csv", index=False)
    # raceday paired bootstrap of mean diff
    days = meta.groupby(meta.date.dt.date)['diff_est_minus_recal'].agg(['sum', 'size'])
    sums, sizes = days['sum'].values, days['size'].values
    boots = []
    for _ in range(4000):
        idx = rng.integers(0, len(days), len(days))
        boots.append(sums[idx].sum() / sizes[idx].sum())
    boots = np.array(boots)
    summ[tag] = dict(races=int(sc.race_id.nunique()), rows=int(len(sc)), dh1_races_in_scored=dh_races,
        quarters=f"{sc.quarter.min()}..{sc.quarter.max()}",
        ll={c: dict(zip(['per_winner_row', 'per_race_winner_mean', 'neg_ln_sum_winner_p'],
                        [round(x, 4) for x in ll_variants(sc, c)])) for c in ['p_market', 'p_recal', 'p_est']},
        diff_est_minus_recal_mean=round(float(meta.diff_est_minus_recal.mean()), 6),
        bootstrap_raceday_95ci=[round(float(np.percentile(boots, 2.5)), 6),
                                round(float(np.percentile(boots, 97.5)), 6)],
        bootstrap_days=int(len(days)),
        beta1_range=[float(qrows.beta1.min()), float(qrows.beta1.max())],
        beta2_range=[float(qrows.beta2.min()), float(qrows.beta2.max())],
        beta_recal_range=[float(qrows.beta_recal_market.min()), float(qrows.beta_recal_market.max())])
    # pool hits in scored sample (est vs market), Q new rule, DH1 excluded for Q
    recs2 = []
    for rid, g in sc.groupby('race_id', sort=False):
        r = dict(race_id=rid, dh_first=bool(g.win.sum() > 1))
        for side, col in [('market', 'p_market'), ('est', 'p_est')]:
            for n in (3, 4):
                t = sel(g, col, n)
                r[f'q_top{n}_{side}'] = int(((t.place_num == 1).sum() >= 1) and ((t.place_num == 2).sum() >= 1))
                r[f'pq_top{n}_{side}'] = int((t.place_num <= 3).sum() >= 2)
            t1 = sel(g, col, 1)
            r[f'win_top1_{side}'] = int(t1.win.iloc[0] == 1)
            r[f'place_top1_top3proxy_{side}'] = int(t1.place_num.iloc[0] <= 3)
        recs2.append(r)
    R2 = pd.DataFrame(recs2)
    rows2 = []
    for side in ['market', 'est']:
        sub = R2[~R2.dh_first]
        rows2.append(dict(sample=tag, side=side, races_all=len(R2), races_q_scored=len(sub),
            win_top1_hits=int(R2[f'win_top1_{side}'].sum()),
            place_top1_top3proxy_hits=int(R2[f'place_top1_top3proxy_{side}'].sum()),
            q_top3_hits=int(sub[f'q_top3_{side}'].sum()), q_top4_hits=int(sub[f'q_top4_{side}'].sum()),
            pq_top3_hits=int(R2[f'pq_top3_{side}'].sum()), pq_top4_hits=int(R2[f'pq_top4_{side}'].sum())))
    pd.DataFrame(rows2).to_csv(f"{OUT}/v3_pool_hits_{tag}.csv", index=False)
    print(tag, json.dumps(summ[tag], indent=1))
json.dump(summ, open(f"{OUT}/summary.json", "w"), indent=1)
# checksums
lines = []
for f in sorted(os.listdir(OUT)):
    if f == "checksums.sha256": continue
    h = hashlib.sha256(open(os.path.join(OUT, f), "rb").read()).hexdigest()
    lines.append(f"{h}  {f}")
open(f"{OUT}/checksums.sha256", "w").write("\n".join(lines) + "\n")
print("done", sorted(os.listdir(OUT)))
