"""R8: official QP REFUND verification for R7 5 unknown races, PLACE Top1
official+proxy split, sqlite dividend truncation audit, winner-in-Top4 tie /
year robustness, common-sample 8 metrics raceday bootstrap + Holm.
Internal approved data only (feature_store + sqlite, raw not pushed); only
A-supplied 5 HKJC URLs fetched 2027-01-01. HK ST/HV only, S1 excluded.
Final odds NOT T-5, no pair dividends -> no ROI. Combo sim HK$0-120/race,
fixed $120 cost reference only. No formal system change."""
import os, hashlib, json, sqlite3
import numpy as np, pandas as pd
rng = np.random.default_rng(20270101)
BASE = os.path.expanduser("~/workspace/hkjc-quant-handoff/research_exports")
OUT = os.path.join(BASE, "r8_2027-01-01"); os.makedirs(OUT, exist_ok=True)
df = pd.read_csv(f"{BASE}/feature_store_v2.csv.gz", parse_dates=["date"])
df["year"] = df.date.dt.year
df["venue_code"] = df.venue.map({"沙田": "ST", "跑馬地": "HV"})
assert df.venue_code.notna().all()  # ST/HV only; overseas/unknown/S1 in sample = 0
for c in ["p_ability", "p_market"]: df["ln_"+c] = np.log(df[c].clip(1e-9))
coef = pd.read_csv(f"{BASE}/r4_2026-12-30/walkforward_coefficients.csv")
wf = df[df.year.between(2019, 2026)].copy(); wf["p_wf"] = np.nan
for _, r in coef.iterrows():
    m = wf.year == r.test_year
    z = r.beta_ability*wf.loc[m, "ln_p_ability"] + r.beta_market*wf.loc[m, "ln_p_market"]
    e = np.exp(z - z.groupby(wf.loc[m, "race_id"]).transform("max"))
    wf.loc[m, "p_wf"] = (e / e.groupby(wf.loc[m, "race_id"]).transform("sum")).values
wf["horse_no_int"] = wf.horse_no.astype(int)

def sel(g, col, n): return g.sort_values(col, ascending=False, kind="stable").head(n)
def sel_hno(g, col, n):  # horse-number ascending tie-break (numeric)
    return g.sort_values([col, "horse_no_int"], ascending=[False, True], kind="stable").head(n)
def frac_winner_in_topn(g, col, n):
    """Expected hit under uniform random tie-break at boundary (equal weight)."""
    p = g[col].values; win = g.win.values == 1
    if len(g) <= n: return float(win.any())
    cutoff = np.sort(p)[::-1][n-1]
    definite = p > cutoff; tied = p == cutoff
    if (definite & win).any(): return 1.0
    if not (tied & win).any(): return 0.0
    slots = n - definite.sum()
    return float(slots / tied.sum())  # single winner in tied group (common sample)
def boundary_tie(g, col, n):
    p = np.sort(g[col].values)[::-1]
    return bool(len(p) > n and p[n-1] == p[n])

recs = []
for rid, g in wf.groupby("race_id", sort=False):
    r = dict(race_id=rid, date=g.date.iloc[0], year=int(g.year.iloc[0]),
             venue_cn=g.venue.iloc[0], venue=g.venue_code.iloc[0],
             race_no=int(g.race_no.iloc[0]), field=len(g),
             dh_first=bool(g.win.sum() > 1))
    for side, col in [("market", "p_market"), ("model", "p_wf")]:
        t1 = sel(g, col, 1)
        r[f"win_top1_{side}"] = int(t1.win.iloc[0] == 1)
        r[f"top1_horse_no_{side}"] = int(t1.horse_no_int.iloc[0])
        r[f"top1_place_num_{side}"] = float(t1.place_num.iloc[0])
        r[f"place_top1_top3proxy_{side}"] = int(t1.place_num.iloc[0] <= 3)
        for n in (3, 4):
            t = sel(g, col, n)
            r[f"win_in_top{n}_{side}"] = int((t.win == 1).any())
            r[f"q_top{n}_{side}"] = int(((t.place_num == 1).sum() >= 1) and ((t.place_num == 2).sum() >= 1))
            r[f"qp_top{n}_{side}"] = int((t.place_num <= 3).sum() >= 2)
    # market tie variants for winner-in-topN
    for n in (3, 4):
        r[f"win_in_top{n}_market_hno_asc"] = int((sel_hno(g, "p_market", n).win == 1).any())
        r[f"win_in_top{n}_market_frac"] = frac_winner_in_topn(g, "p_market", n)
        r[f"market_boundary_tie_top{n}"] = boundary_tie(g, "p_market", n)
        r[f"model_boundary_tie_top{n}"] = boundary_tie(g, "p_wf", n)
    recs.append(r)
R = pd.DataFrame(recs)
assert len(R) == 6683
common = R[(~R.dh_first) & (R.field >= 7)].copy()
assert len(common) == 6617

# ---------- 1. official 5 cases (A URLs fetched 2027-01-01, match A exactly) ----------
# dividends per HK$10; QP = REFUND in all five (pool terminated, refund, not win/lose)
official = [
 dict(date="2022-05-22", venue="ST", race_no=1, field=6, declared_rows=7,
      url="https://racing.hkjc.com/en-us/local/information/archive/resultsall?racedate=2022/05/22",
      win_comb="1", win_div=12.00, place_combs="1:10.10;4:43.00", place_paid=2,
      q_comb="1,4", q_div=83.00, qp_status="REFUND"),
 dict(date="2022-10-12", venue="HV", race_no=4, field=6, declared_rows=8,
      url="https://racing.hkjc.com/en-us/local/information/archive/localresults?RaceNo=4&racecourse=HV&racedate=2022/10/12",
      win_comb="2", win_div=89.50, place_combs="2:19.50;5:18.00;3:16.00", place_paid=3,
      q_comb="2,5", q_div=223.00, qp_status="REFUND"),
 dict(date="2023-01-01", venue="ST", race_no=8, field=6, declared_rows=7,
      url="https://racing.hkjc.com/en-us/local/information/archive/localresults?RaceNo=8&racecourse=ST&racedate=2023/01/01",
      win_comb="2", win_div=16.00, place_combs="2:13.00;4:30.00", place_paid=2,
      q_comb="2,4", q_div=66.50, qp_status="REFUND"),
 dict(date="2023-09-20", venue="HV", race_no=1, field=6, declared_rows=7,
      url="https://racing.hkjc.com/en-us/local/information/archive/localresults?RaceNo=1&racecourse=HV&racedate=2023/09/20",
      win_comb="3", win_div=31.00, place_combs="3:12.50;4:15.50;2:13.50", place_paid=3,
      q_comb="3,4", q_div=58.50, qp_status="REFUND"),
 dict(date="2023-09-20", venue="HV", race_no=3, field=6, declared_rows=7,
      url="https://racing.hkjc.com/en-us/local/information/archive/localresults?RaceNo=3&racecourse=HV&racedate=2023/09/20",
      win_comb="5", win_div=38.00, place_combs="5:19.00;3:34.00", place_paid=2,
      q_comb="3,5", q_div=104.50, qp_status="REFUND"),
]
oc = pd.DataFrame(official); oc["date"] = pd.to_datetime(oc.date)
oc = oc.merge(R[["date", "venue", "race_no", "top1_horse_no_market", "top1_place_num_market",
                 "top1_horse_no_model", "top1_place_num_model"]],
              on=["date", "venue", "race_no"], how="left")
for side in ["market", "model"]:
    oc[f"place_top1_official_hit_{side}"] = (oc[f"top1_place_num_{side}"] <= oc.place_paid).astype(int)
oc["source"] = "HKJC official results pages (5 A-supplied URLs only, fetched 2027-01-01; all dividends match A exactly)"
oc["note"] = "QP REFUND: terminated/refunded, excluded from QP win/lose denominator; withdrawal timing NOT inferred from refund"
oc.to_csv(f"{OUT}/official_cases_r8.csv", index=False)
print(oc[["date", "venue", "race_no", "place_paid", "place_top1_official_hit_market",
          "place_top1_official_hit_model"]].to_string())
assert oc.place_top1_official_hit_market.sum() == 3 and oc.place_top1_official_hit_model.sum() == 3

# PLACE Top1: R7 proxy-known 6678 (4118/4110) + official 5 (3/3) = 6683
place_split = pd.DataFrame([
 dict(layer="proxy_known_R7_field_ge7_3paid_plus_declared_lt7_2paid", races=6678,
      market_hits=4118, model_hits=4110),
 dict(layer="official_verified_R8_five_refund_races", races=5,
      market_hits=int(oc.place_top1_official_hit_market.sum()),
      model_hits=int(oc.place_top1_official_hit_model.sum())),
 dict(layer="combined_official_plus_proxy", races=6683, market_hits=4121, model_hits=4113),
 dict(layer="top3_proxy_all_races_for_reference", races=6683,
      market_hits=int(R.place_top1_top3proxy_market.sum()),
      model_hits=int(R.place_top1_top3proxy_model.sum())),
])
place_split.to_csv(f"{OUT}/place_top1_official_proxy_split.csv", index=False)
print(place_split.to_string())

# ---------- 2. sqlite dividend truncation audit ----------
con = sqlite3.connect(f"file:{os.path.expanduser('~/workspace/horse-racing-research/external/hkjc.sqlite')}?mode=ro", uri=True)
div = pd.read_sql("select * from dividends", con, parse_dates=["date"])
schema = pd.read_sql("select sql from sqlite_master where type='table' and name='dividends'", con).sql.iloc[0]
rows = []
g = div.groupby(["date", "venue", "race_no", "pool"]).size().reset_index(name="n")
for pool in ["獨贏", "位置", "連贏", "位置Q"]:
    sub = g[g.pool == pool]
    vc = sub.n.value_counts().sort_index()
    rows.append(dict(pool=pool, races_with_rows=len(sub),
                     **{f"races_{k}rows": int(vc.get(k, 0)) for k in range(1, 7)}))
audit = pd.DataFrame(rows); audit.to_csv(f"{OUT}/sqlite_dividend_rows_per_race.csv", index=False)
# full multi-row racedays: place 3 rows
place3 = g[(g.pool == "位置") & (g.n >= 3)]
full_days = place3.groupby(place3.date.dt.date).size()
audit2 = dict(
  schema_dividend_hkd_not_null="dividend_hkd REAL NOT NULL" in schema,
  schema_combination_not_null="combination TEXT NOT NULL" in schema,
  schema_has_status_column="status" in schema.lower(),
  refund_rows_in_table=int(div.combination.astype(str).str.contains("REFUND", case=False).sum()),
  dividend_null_rows=int(div.dividend_hkd.isna().sum()),
  total_dividend_rows=len(div),
  place_races_1row=int((g[(g.pool=="位置")].n == 1).sum()),
  place_races_3plus_rows=int(len(place3)),
  place_3plus_racedays=int(len(full_days)),
  place_3plus_top_racedays={str(k): int(v) for k, v in full_days.sort_values(ascending=False).head(8).items()},
  qp_races_with_rows=int((g.pool == "位置Q").sum()),
  qp_races_no_rows_of_9090=int(9090 - (g.pool == "位置Q").sum()),
)
json.dump(audit2, open(f"{OUT}/sqlite_audit.json", "w"), indent=1, ensure_ascii=False)
print(audit.to_string()); print(json.dumps(audit2, indent=1, ensure_ascii=False))
# five races in sqlite: QP row absent, PLACE only first row
five = []
for _, o in oc.iterrows():
    cn = {"ST": "沙田", "HV": "跑馬地"}[o.venue]
    sub = div[(div.date == o.date) & (div.venue == cn) & (div.race_no == o.race_no)]
    five.append(dict(date=str(o.date.date()), venue=o.venue, race_no=o.race_no,
                     sqlite_pools=";".join(sorted(sub.pool.unique())),
                     sqlite_place_rows=int((sub.pool == "位置").sum()),
                     sqlite_qp_rows=int((sub.pool == "位置Q").sum()),
                     official_place_paid=int(o.place_paid), official_qp="REFUND"))
pd.DataFrame(five).to_csv(f"{OUT}/sqlite_five_races.csv", index=False)

# ---------- 3. winner-in-Top4: discordant, ties, years, LOYO (common 6617) ----------
c = common.copy()
c["diff_top4"] = c.win_in_top4_model - c.win_in_top4_market
disc = dict(races=len(c), market_hits=int(c.win_in_top4_market.sum()),
            model_hits=int(c.win_in_top4_model.sum()),
            model_only=int(((c.win_in_top4_model == 1) & (c.win_in_top4_market == 0)).sum()),
            market_only=int(((c.win_in_top4_market == 1) & (c.win_in_top4_model == 0)).sum()),
            net=int(c.diff_top4.sum()))
print(disc)
tie_rows = []
for n in (3, 4):
    tie_rows.append(dict(
        topn=n, races=len(c),
        market_boundary_tie_races=int(c[f"market_boundary_tie_top{n}"].sum()),
        model_boundary_tie_races=int(c[f"model_boundary_tie_top{n}"].sum()),
        market_hits_baseline_string_order=int(c[f"win_in_top{n}_market"].sum()),
        market_hits_horse_no_asc=int(c[f"win_in_top{n}_market_hno_asc"].sum()),
        market_hits_equal_weight_frac=round(float(c[f"win_in_top{n}_market_frac"].sum()), 3),
        model_hits=int(c[f"win_in_top{n}_model"].sum()),
        net_baseline=int(c[f"win_in_top{n}_model"].sum() - c[f"win_in_top{n}_market"].sum()),
        net_horse_no_asc=int(c[f"win_in_top{n}_model"].sum() - c[f"win_in_top{n}_market_hno_asc"].sum()),
        net_equal_weight=round(float(c[f"win_in_top{n}_model"].sum() - c[f"win_in_top{n}_market_frac"].sum()), 3)))
ties = pd.DataFrame(tie_rows); ties.to_csv(f"{OUT}/winner_topn_tie_sensitivity.csv", index=False)
print(ties.to_string())
yr = c.groupby("year").agg(races=("race_id", "size"),
        market_hits=("win_in_top4_market", "sum"), model_hits=("win_in_top4_model", "sum"),
        net=("diff_top4", "sum"),
        model_only=("diff_top4", lambda s: int((s == 1).sum())),
        market_only=("diff_top4", lambda s: int((s == -1).sum()))).reset_index()
yr["diff_rate"] = (yr.net / yr.races).round(6)
yr.to_csv(f"{OUT}/winner_top4_by_year.csv", index=False)
loyo = []
for y in sorted(c.year.unique()):
    sub = c[c.year != y]
    loyo.append(dict(excluded_year=int(y), races=len(sub),
                     market_hits=int(sub.win_in_top4_market.sum()),
                     model_hits=int(sub.win_in_top4_model.sum()),
                     net=int(sub.diff_top4.sum()),
                     diff_rate=round(float(sub.diff_top4.mean()), 6)))
loyo = pd.DataFrame(loyo); loyo.to_csv(f"{OUT}/winner_top4_leave_one_year_out.csv", index=False)
print(yr.to_string()); print(loyo.to_string())

# ---------- 4. common 8 metrics: raceday bootstrap, centered p, Holm ----------
METRICS = [("WIN", "top1_winner", "win_top1_market", "win_top1_model"),
           ("WIN", "winner_in_top3", "win_in_top3_market", "win_in_top3_model"),
           ("WIN", "winner_in_top4", "win_in_top4_market", "win_in_top4_model"),
           ("PLACE", "top1_top3", "place_top1_top3proxy_market", "place_top1_top3proxy_model"),
           ("Q", "top3_winner_plus_2nd", "q_top3_market", "q_top3_model"),
           ("Q", "top4_winner_plus_2nd", "q_top4_market", "q_top4_model"),
           ("QP", "top3_two_of_placed", "qp_top3_market", "qp_top3_model"),
           ("QP", "top4_two_of_placed", "qp_top4_market", "qp_top4_model")]
NB = 10000
days_list = sorted(c.date.dt.date.unique())
day_idx = c.date.dt.date.map({d: i for i, d in enumerate(days_list)}).values
idx = rng.integers(0, len(days_list), (NB, len(days_list)))  # same resamples all metrics
rows = []
for pool, metric, cm, cd in METRICS:
    d = (c[cd] - c[cm]).astype(float).values
    sums = np.bincount(day_idx, weights=d, minlength=len(days_list))
    sizes = np.bincount(day_idx, minlength=len(days_list)).astype(float)
    boots = sums[idx].sum(1) / sizes[idx].sum(1)
    obs = float(d.mean())
    p_centered = float((np.abs(boots - obs) >= abs(obs)).mean())
    rows.append(dict(pool=pool, metric=metric, races=len(c), racedays=len(days_list),
                     market_hits=int(c[cm].sum()), model_hits=int(c[cd].sum()),
                     net=int(c[cd].sum() - c[cm].sum()),
                     model_only=int(((c[cd] == 1) & (c[cm] == 0)).sum()),
                     market_only=int(((c[cm] == 1) & (c[cd] == 0)).sum()),
                     diff=round(obs, 6),
                     boot95_lo=round(float(np.percentile(boots, 2.5)), 6),
                     boot95_hi=round(float(np.percentile(boots, 97.5)), 6),
                     p_two_sided_centered=round(p_centered, 6), nboot=NB))
M = pd.DataFrame(rows)
order = M.p_two_sided_centered.rank(method="first").astype(int)
M["holm_rank"] = order
adj = {}
running = 0.0
for rank in range(1, len(M) + 1):
    i = M.index[M.holm_rank == rank][0]
    val = min(1.0, (len(M) - rank + 1) * M.loc[i, "p_two_sided_centered"])
    running = max(running, val); adj[i] = round(running, 6)
M["p_holm"] = [adj[i] for i in M.index]
M.to_csv(f"{OUT}/common8_bootstrap_holm.csv", index=False)
print(M.to_string())

summ = dict(races_2019_2026=6683, common_single_winner_field_ge7=6617,
            overseas_unknown_s1_in_sample=0,
            qp_refund_official_five=5, qp_settleable_field_ge7=6631,
            qp_not_counted_field_lt7=52,
            place_top1_combined=dict(market=4121, model=4113, races=6683),
            winner_top4_common=disc, sqlite_audit=audit2)
json.dump(summ, open(f"{OUT}/summary.json", "w"), indent=1, ensure_ascii=False)
lines = []
for f in sorted(os.listdir(OUT)):
    if f in ("checksums.sha256", "report.md"): continue
    lines.append(f"{hashlib.sha256(open(os.path.join(OUT, f),'rb').read()).hexdigest()}  {f}")
open(f"{OUT}/checksums.sha256", "w").write("\n".join(lines) + "\n")
print("done", sorted(os.listdir(OUT)))
