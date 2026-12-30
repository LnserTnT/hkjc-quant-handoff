"""Offline audit. Run from the directory containing the two licensed ZIPs.
Python 3.11+, pandas, pyarrow. Only aggregate counts and exception keys are printed.
"""
import gzip, json, hashlib, sys
from zipfile import ZipFile
from itertools import combinations
from datetime import datetime
from collections import Counter
import pandas as pd
import pyarrow.parquet as pq

main = ZipFile('2026-27.zip')
extra = ZipFile('2026-27-extra.zip')
for z in (main,extra):
    with open(z.filename,'rb') as f:
        print(z.filename,hashlib.file_digest(f,'sha256').hexdigest())
    bad = z.testzip()
    if bad: raise ValueError(bad)
    for name in z.namelist():
        if name.endswith('.csv'):
            rows = pq.ParquetFile(z.open(name[:-3]+'parquet')).metadata.num_rows
            with z.open(name) as f:
                n = sum(len(chunk) for chunk in pd.read_csv(f,usecols=[0],chunksize=200000))
            if n != rows: raise ValueError((name,n,rows))
print('CRC and table row counts passed')
K = ['meeting_date','venue','race_no']
H = K+['horse_no']
def read(name, z=main):
    df = pd.read_csv(z.open(name+'.csv'))
    return df[df.venue.isin(['ST','HV'])]
r = read('races').set_index(K,verify_integrity=True)
print(r.groupby(['venue','status']).size(),r.index.get_level_values(0).nunique(),'days')
r = r[r.status=='RESULT']
cut = pd.to_datetime(r.post_time,utc=True)-pd.Timedelta(minutes=5)
a = read('runners').set_index(H,verify_integrity=True)
ids = read('race_runner_ids')
print('quarantine nonpositive numbers',sum(ids.horse_no<=0))
ids = ids[ids.horse_no>0].set_index(H,verify_integrity=True)
finish = a[a.final_position.notna()].copy()
print('ranked by status',finish.status.value_counts().to_dict(),
      'missing horse ID',ids.horse_id.reindex(finish.index).isna().sum())
dv = read('dividends')
dv = dv[dv.pool_ch.isin(['獨贏','連贏','位置Q'])]
if dv.duplicated(K+['pool_ch','combination']).any() or not dv.dividend.gt(0).all():
    raise ValueError('Duplicate or invalid payout')
groups = dv.groupby(K)
ok=set()
for key in r.index:
    ranks=finish.loc[key].final_position.to_dict()
    payouts=groups.get_group(key)
    valid=True
    for pool,limit in [('獨贏',1),('連贏',2),('位置Q',3)]:
        top=sorted(h for h,pos in ranks.items() if pos<=limit)
        expected=set(combinations(top,1 if limit==1 else 2))
        if limit==2:
            expected={pair for pair in expected if min(ranks[h] for h in pair)==1}
        actual={tuple(sorted(map(int,s.split(',')))) for s in payouts[payouts.pool_ch==pool].combination}
        if not expected or expected!=actual:
            print('review',key,pool,'field',r.loc[key,'field_size'],len(actual))
            valid=False
    if valid: ok.add(key)
print('payout sets matched',len(ok))
cv=read('coverage_report',extra).set_index(K,verify_integrity=True).reindex(r.index)
for name,col in [('odds_ticks','captures'),('pool_ticks','pool_captures')]:
    cols=K+['captured_at']+(['horse_no','win_odds'] if name=='odds_ticks' else [])
    df=pd.read_parquet(main.open(name+'.parquet'),columns=cols)
    df=df[df.venue.isin(['ST','HV'])].copy()
    df.meeting_date=df.meeting_date.astype(str)
    print(name,'capture count discrepancies',(df.groupby(K).captured_at.nunique().reindex(r.index)!=cv[col]).sum())
    if name=='odds_ticks':
        df=df.join(cut.rename('cut'),on=K)
        df=df[(df.cut-df.captured_at).dt.total_seconds().between(0,90)]
        last=df[df.captured_at==df.groupby(K).captured_at.transform('max')].copy()
        last['valid']=last.win_odds.gt(1)&last.win_odds.lt(999)
        print('latest T-5',len(last),'invalid WIN',sum(~last.valid),'duplicate',last.duplicated(H).sum())
        win=set(last[last.valid].groupby(K).horse_no.nunique().loc[lambda s:s>=4].index)
    del df
for name in extra.namelist():
    if name.startswith('raw/') and name.endswith('.gz'):
        with gzip.open(extra.open(name)) as f: json.load(f)
with gzip.open(extra.open('racecard_snapshots.jsonl.gz')) as f:
    print('cards',sum(1 for line in f if json.loads(line)))
counts=Counter()
boards={}
times={k:v.timestamp() for k,v in cut.items()}
with gzip.open(main.open('comb_odds_ticks.jsonl.gz')) as f:
    for line in f:
        # Read metadata first to avoid decoding millions of irrelevant quotes.
        prefix,sep,_=line.partition(b', "odds": [')
        x=json.loads(prefix+b'}' if sep and prefix.endswith((b'"',b'null')) else line)
        k=x['meeting_date'],x['venue'],x['race_no']
        if k not in times: continue
        counts[k]+=1
        t=x['pool_type']
        age=times[k]-datetime.fromisoformat(x['captured_at']).timestamp()
        if t in ('QIN','QPL') and 0<=age<=90 and age<boards.get((k,t),(999,))[0]:
            y=json.loads(line)
            boards[k,t]=age,y['sell_status']=='START_SELL' and bool(y['odds'])
print('comb count discrepancies',sum(counts[k]!=cv.loc[k,'comb_boards'] for k in times))
both={k for k in times if all(boards.get((k,t),(None,False))[1] for t in ('QIN','QPL'))}
print('WIN >=4',len(win),'both boards',len(both),'joint preliminary',len(win & both & ok))
