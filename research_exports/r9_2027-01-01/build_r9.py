#!/usr/bin/env python3
"""R9: dividend attribution audit. Internal approved sqlite + feature_store only;
one HKJC official page (2019-06-02 resultsall) transcribed below, no bulk fetch.
Raw restricted data not pushed; outputs are aggregates + that official page's
four-pool dividends. No formal system change, no ROI (dividends incomplete)."""
import os, hashlib, json, sqlite3
import pandas as pd

OUT = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.expanduser('~/workspace/hkjc-quant-handoff/research_exports')
con = sqlite3.connect(f"file:{os.path.expanduser('~/workspace/horse-racing-research/external/hkjc.sqlite')}?mode=ro", uri=True)
d = pd.read_sql("select rowid,* from dividends order by rowid", con)
r = pd.read_sql("select date,venue,race_no,horse_no,place_num,started,win_odds from runners", con)
POOLS = {'獨贏':'WIN','位置':'PLACE','連贏':'Q','位置Q':'QP'}
d['year'] = d.date.str[:4].astype(int)

# ---- 1. exact-duplicate structure ----
d['is_exact_dup'] = d.duplicated(subset=['date','venue','race_no','pool','combination','dividend_hkd'], keep=False)
dup_races = (d[d.is_exact_dup].groupby(['date','venue','race_no']).size().rename('dup_rows').reset_index())
win_rows = d[d.pool=='獨贏'].groupby(['date','venue','race_no']).size().rename('win_rows').reset_index()
dup_races = dup_races.merge(win_rows, on=['date','venue','race_no'])
dup_races['year'] = dup_races.date.str[:4].astype(int)
per_day = dup_races.groupby(['date','venue']).agg(
    dup_race_nos=('race_no', lambda s: ','.join(map(str, sorted(s)))),
    n_dup_races=('race_no','size'), factors=('win_rows', lambda s: ','.join(map(str, sorted(set(s)))))).reset_index()
per_day['first_k_contiguous'] = [nos == ','.join(map(str, range(1, n+1)))
                                 for nos, n in zip(per_day.dup_race_nos, per_day.n_dup_races)]
per_day.to_csv(f'{OUT}/duplicate_days.csv', index=False)
dup_by_year = dup_races.groupby('year').agg(dup_races=('race_no','size'), dup_days=('date','nunique'),
    factor2=('win_rows', lambda s: (s==2).sum()), factor3=('win_rows', lambda s: (s==3).sum()),
    factor4=('win_rows', lambda s: (s==4).sum())).reset_index()
dup_by_year.to_csv(f'{OUT}/duplicate_races_by_year.csv', index=False)

# copies appended after the day block: rowid gap between copies vs day size
gaps = []
for (dt,v,rn,pool,comb), x in d[d.is_exact_dup].groupby(['date','venue','race_no','pool','combination']):
    ids = sorted(x.rowid); gaps += [b-a for a,b in zip(ids, ids[1:])]
day_sizes = d.groupby('date').size()
gap_summary = dict(n_copy_pairs=len(gaps), gap_min=int(min(gaps)), gap_median=float(pd.Series(gaps).median()),
                   gap_max=int(max(gaps)), day_rows_median=float(day_sizes.median()))

# ---- 2. per year x pool: rows / distinct / missing / conflict / unique attribution ----
started = r[r.started==1]
places, field = {}, {}
for (dt,v,rn), x in started.groupby(['date','venue','race_no']):
    places[(dt,v,rn)] = {p:set(x[x.place_num==p].horse_no) for p in [1,2,3]}
    field[(dt,v,rn)] = len(x)
all_races = pd.DataFrame(sorted(places.keys()), columns=['date','venue','race_no'])
all_races['year'] = all_races.date.str[:4].astype(int)
all_races['field'] = [field[t] for t in zip(all_races.date, all_races.venue, all_races.race_no)]
all_races['n_winners'] = [len(places[t][1]) for t in zip(all_races.date, all_races.venue, all_races.race_no)]
all_races['n_second'] = [len(places[t][2]) for t in zip(all_races.date, all_races.venue, all_races.race_no)]

def consistent(pool_en, comb, pl):
    cs = set(comb.split(','))
    if pool_en=='WIN': return cs <= pl[1]
    if pool_en=='PLACE': return cs <= (pl[1]|pl[2]|pl[3])
    if pool_en=='Q': return cs <= (pl[1]|pl[2]) and len(cs & pl[1]) >= 1
    return cs <= (pl[1]|pl[2]|pl[3])

rows = []
conflicts = []
for pool_cn, pool_en in POOLS.items():
    sub = d[d.pool==pool_cn]
    agg = sub.groupby(['date','venue','race_no']).agg(
        rows=('combination','size'), distinct=('combination','nunique'),
        first_comb=('combination','first')).reset_index()
    m = all_races.merge(agg, on=['date','venue','race_no'], how='left')
    m['rows'] = m.rows.fillna(0).astype(int); m['distinct'] = m.distinct.fillna(0).astype(int)
    m['exact_dup_only'] = (m.rows > 1) & (m.distinct == 1)
    m['genuine_multi'] = m.distinct > 1
    # expected distinct combos (proxy from placings/field; PLACE/QP paid places by field)
    if pool_en=='WIN': m['expected'] = m.n_winners
    elif pool_en=='Q': m['expected'] = [1 if (w>1 or s==1) else s for w,s in zip(m.n_winners, m.n_second)]
    elif pool_en=='PLACE': m['expected'] = [3 if f>=7 else 2 for f in m.field]
    else: m['expected'] = [3 if f>=7 else 0 for f in m.field]
    m['complete_distinct'] = m.distinct >= m.expected
    m['truncated'] = (m.rows>0) & (m.distinct < m.expected)
    cons = []
    for _, row in m.iterrows():
        if row.rows==0: cons.append(None); continue
        ok = consistent(pool_en, row.first_comb, places[(row.date,row.venue,row.race_no)])
        cons.append(ok)
        if not ok: conflicts.append(dict(date=row.date, venue=row.venue, race_no=row.race_no,
                                         pool=pool_en, first_comb=row.first_comb))
    m['first_consistent'] = cons
    m['pool'] = pool_en
    rows.append(m)
per = pd.concat(rows)
year_pool = per.groupby(['year','pool']).agg(
    races=('race_no','size'), present=('rows', lambda s:(s>0).sum()), missing=('rows', lambda s:(s==0).sum()),
    exact_dup_only=('exact_dup_only','sum'), genuine_multi=('genuine_multi','sum'),
    truncated_vs_expected=('truncated','sum'), complete_distinct=('complete_distinct','sum'),
    first_inconsistent=('first_consistent', lambda s:(s==False).sum())).reset_index()
year_pool.to_csv(f'{OUT}/pool_attribution_by_year.csv', index=False)
pd.DataFrame(conflicts).to_csv(f'{OUT}/first_combo_conflicts.csv', index=False)

# dead-heat truncation: WIN/Q distinct in DH races
dh = per[(per.n_winners>1) | (per.n_second>1)].pivot_table(
    index=['date','venue','race_no','n_winners','n_second'], columns='pool',
    values=['rows','distinct'], aggfunc='first').reset_index()
dh.columns = ['_'.join(c).strip('_') for c in dh.columns]
dh.to_csv(f'{OUT}/dead_heat_dividend_rows.csv', index=False)

# ---- 3. impact: dedup changes row counts, not presence; runners/feature unaffected ----
dedup = d.drop_duplicates(subset=['date','venue','race_no','pool','combination','dividend_hkd'])
pres_before = set(map(tuple, d[d.pool.isin(POOLS)][['date','venue','race_no','pool']].drop_duplicates().values))
pres_after = set(map(tuple, dedup[dedup.pool.isin(POOLS)][['date','venue','race_no','pool']].drop_duplicates().values))
fs = pd.read_csv(f'{BASE}/feature_store_v2.csv.gz')
impact = dict(
    dividend_rows_total=len(d), exact_dup_extra_rows=int(len(d)-len(dedup)),
    dup_races_all_period=int(len(dup_races)), dup_days_all_period=int(per_day.date.nunique()),
    dup_races_2019plus=int((dup_races.year>=2019).sum()),
    dup_days_2019plus=int(dup_races[dup_races.year>=2019].date.nunique()),
    all_dup_days_first_k_contiguous=bool(per_day.first_k_contiguous.all()),
    venues_in_dividends=sorted(d.venue.unique().tolist()),
    presence_unchanged_by_dedup=pres_before==pres_after,
    runners_key_dup_started=int(started.duplicated(subset=['date','venue','race_no','horse_no']).sum()),
    feature_store_rows=len(fs),
    feature_store_key_dup=int(fs.duplicated(subset=['date','venue','race_no','horse_no']).sum()),
    win_distinct_gt1_races=int((per[(per.pool=='WIN')].distinct>1).sum()),
    dh1_races_all_period=int((all_races.n_winners>1).sum()),
    dh1_win_rows_all_one=bool((per[(per.pool=='WIN')&(per.n_winners>1)].rows==1).all()),
    first_combo_conflict_races=sorted(set(c['date']+' R'+str(c['race_no']) for c in conflicts)),
    gap_summary=gap_summary)
json.dump(impact, open(f'{OUT}/impact_summary.json','w'), indent=1, ensure_ascii=False)

# ---- 4. official 2019-06-02 page (transcribed 2027-01-01, per $10) ----
# ST R1-R11 four pools complete; S2 R1/R2 WIN only for exclusion check.
OFFICIAL = {
 1:[('WIN','6',17.5),('PLACE','6',10.1),('PLACE','2',39.5),('PLACE','9',58.5),('Q','2,6',140.5),('QP','2,6',48.5),('QP','6,9',84.5),('QP','2,9',479.0)],
 2:[('WIN','4',16.0),('PLACE','4',12.0),('PLACE','10',24.0),('PLACE','2',20.0),('Q','4,10',102.5),('QP','4,10',37.0),('QP','2,4',29.0),('QP','2,10',87.5)],
 3:[('WIN','1',20.5),('PLACE','1',12.5),('PLACE','12',42.5),('PLACE','4',14.0),('Q','1,12',162.0),('QP','1,12',57.5),('QP','1,4',21.5),('QP','4,12',91.0)],
 4:[('WIN','7',69.5),('PLACE','7',19.0),('PLACE','3',25.5),('PLACE','8',11.5),('Q','3,7',293.5),('QP','3,7',76.5),('QP','7,8',29.0),('QP','3,8',39.5)],
 5:[('WIN','5',636.5),('PLACE','5',121.0),('PLACE','1',15.0),('PLACE','10',13.0),('Q','1,5',1866.0),('QP','1,5',452.5),('QP','5,10',240.5),('QP','1,10',33.0)],
 6:[('WIN','13',126.5),('PLACE','13',30.0),('PLACE','12',76.0),('PLACE','6',15.5),('Q','12,13',1889.5),('QP','12,13',442.5),('QP','6,13',72.5),('QP','6,12',195.5)],
 7:[('WIN','2',16.5),('PLACE','2',10.1),('PLACE','1',15.0),('PLACE','10',37.5),('Q','1,2',38.5),('QP','1,2',19.0),('QP','2,10',51.5),('QP','1,10',104.0)],
 8:[('WIN','7',19.0),('PLACE','7',12.0),('PLACE','2',29.5),('PLACE','3',22.0),('Q','2,7',123.0),('QP','2,7',52.0),('QP','3,7',38.5),('QP','2,3',142.0)],
 9:[('WIN','9',18.0),('PLACE','9',11.5),('PLACE','7',14.0),('PLACE','6',93.5),('Q','7,9',37.5),('QP','7,9',17.5),('QP','6,9',135.0),('QP','6,7',300.0)],
 10:[('WIN','13',667.5),('PLACE','13',125.5),('PLACE','5',29.5),('PLACE','11',31.0),('Q','5,13',3518.5),('QP','5,13',840.0),('QP','11,13',925.0),('QP','5,11',134.5)],
 11:[('WIN','7',51.0),('PLACE','7',18.5),('PLACE','1',53.5),('PLACE','5',20.5),('Q','1,7',439.0),('QP','1,7',140.0),('QP','5,7',64.5),('QP','1,5',161.0)],
}
URL = 'https://racing.hkjc.com/en-us/local/information/archive/resultsall?racedate=2019/06/02'
day = d[(d.date=='2019-06-02')]
inv = {v:k for k,v in POOLS.items()}
cmp_rows = []
for rn, entries in OFFICIAL.items():
    for pool_en, comb, div in entries:
        sub = day[(day.race_no==rn) & (day.pool==inv[pool_en])]
        match = sub[(sub.combination==comb) & (sub.dividend_hkd==div)]
        cmp_rows.append(dict(date='2019-06-02', venue='ST', race_no=rn, pool=pool_en,
            official_combination=comb, official_dividend_per10=div,
            sqlite_rows_for_pool=len(sub), sqlite_copies_of_this_row=len(match),
            status='stored' if len(match)==1 else ('stored_duplicated' if len(match)>1 else 'missing_continuation'),
            source_url=URL))
cmp_df = pd.DataFrame(cmp_rows)
cmp_df.to_csv(f'{OUT}/official_2019-06-02_four_pools_vs_sqlite.csv', index=False)
s2 = [dict(venue='S2', race_no=1, pool='WIN', combination='5', dividend_per10=317.5),
      dict(venue='S2', race_no=2, pool='WIN', combination='14', dividend_per10=188.5)]
for s in s2:
    s['in_sqlite_that_day'] = bool(((day.combination==s['combination']) & (day.dividend_hkd==s['dividend_per10'])).any())
    s['source_url'] = URL
pd.DataFrame(s2).to_csv(f'{OUT}/official_2019-06-02_s2_exclusion_check.csv', index=False)
print(json.dumps(impact, ensure_ascii=False, indent=1))
print(cmp_df.groupby(['race_no','status']).size())
print(year_pool.groupby('pool')[['races','present','missing','exact_dup_only','genuine_multi','truncated_vs_expected','complete_distinct','first_inconsistent']].sum())
