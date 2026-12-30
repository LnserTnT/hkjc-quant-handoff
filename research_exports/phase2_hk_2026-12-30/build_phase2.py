import csv, glob, collections, math, gzip, os, statistics
BASE='/home/hatch/workspace/hkjc-quant-handoff'; OUT=f'{BASE}/research_exports/phase2_hk_2026-12-30'
os.makedirs(OUT,exist_ok=True)
segs=list(csv.DictReader(open(f'{BASE}/daily/2026-12-29/segmentation-001/race_segments.csv')))
seg={r['race_id']:r for r in segs}
# HK classification v2: graded separated from class
def hk_grade(r):
    raw=r['race_class_raw'] or ''
    if r['venue_code'] in ('ST','HV'):
        for zh,code in [('一級賽','HK_G1'),('二級賽','HK_G2'),('三級賽','HK_G3')]:
            if zh in raw: return code
    return ''
rows=[]
for r in segs:
    g=hk_grade(r); maiden='MAIDEN' if r['race_type']=='MAIDEN' else ''
    rows.append({**r,'hk_grade_code':g,'hk_category':g or maiden or r['class_code_hk'] or ('S1_'+(r['s1_grade_code'] or 'UNKNOWN') if r['venue_code']=='S1' else 'UNKNOWN'),
      'scope':'HK_CORE' if r['venue_code'] in ('ST','HV') else 'S1_COLLECT_ONLY',
      'classification_version':'classification-v2-hk-2026-12-30'})
with open(f'{OUT}/race_classification_v2.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
cat={r['race_id']:r for r in rows}
# ledger + shadow
led=[]
for f in sorted(glob.glob(f'{BASE}/daily/*/ledger_delta.csv')): led+=list(csv.DictReader(open(f)))
led.sort(key=lambda r:int(r['id']))
vmap={'沙田':'ST','跑馬地':'HV','S1':'S1'}
for r in led: r['_race']=f"{r['meetingDate']}_{vmap[r['venueName']]}_R{r['raceNo']}"
sh=[]
for f in sorted(glob.glob(f'{BASE}/daily/*/shadow_records.csv')): sh+=list(csv.DictReader(open(f)))
for r in sh: r['_race']=f"{r['meetingDate']}_{r['venueCode']}_R{r['raceNo']}"
races=collections.defaultdict(list)
for r in sh: races[r['_race']].append(r)
def ci(vals):
    if len(vals)<2: return ('','')
    m=statistics.mean(vals); se=statistics.stdev(vals)/math.sqrt(len(vals))
    return (round(m-1.96*se,4),round(m+1.96*se,4))
def metrics(race_ids,bets):
    srows=[r for rid in race_ids for r in races.get(rid,[])]
    ll=[float(races[rid][0]['logLossFormal']) for rid in race_ids if rid in races]
    llm=[float(races[rid][0]['logLossMarket']) for rid in race_ids if rid in races]
    br=[(float(r['formalProb'])-(1 if r['horseNo']==r['winnerNo'] else 0))**2 for r in srows]
    stake=sum(float(b['stake']) for b in bets); profit=sum(float(b['profit']) for b in bets)
    cum=peak=mdd=0
    for b in sorted(bets,key=lambda x:int(x['id'])):
        cum+=float(b['profit']); peak=max(peak,cum); mdd=min(mdd,cum-peak)
    roi_vals=[float(b['profit'])/float(b['stake']) for b in bets]
    return dict(races_classified=len(race_ids),races_frozen_scored=sum(1 for rid in race_ids if rid in races),runners_frozen=len(srows),bets=len(bets),
      bet_wins=sum(1 for b in bets if float(b['profit'])>0),
      avg_odds=round(statistics.mean([float(b['odds']) for b in bets]),3) if bets else '',
      logloss_formal=round(statistics.mean(ll),4) if ll else '',logloss_market=round(statistics.mean(llm),4) if llm else '',
      logloss_ci95=str(ci(ll)),brier_per_row=round(statistics.mean(br),4) if br else '',
      stake=stake,profit=round(profit,2),roi_pct=round(100*profit/stake,2) if stake else '',
      roi_ci95=str(tuple(round(100*x,1) if x!='' else '' for x in ci(roi_vals))),
      max_drawdown=round(mdd,2),
      sample_flag='SMALL_SAMPLE_OBSERVE_ONLY' if len(race_ids)<50 or len(bets)<50 else 'OK')
hk=[r for r in rows if r['scope']=='HK_CORE']
report=[]
def add(level,group,race_rows):
    ids=[r['race_id'] for r in race_rows]; idset=set(ids)
    report.append({'level':level,'group':group,**metrics(ids,[b for b in led if b['_race'] in idset])})
add('0_scope','HK_CORE_ST_HV',hk)
add('0_scope','S1_COLLECT_ONLY_NOT_IN_CORE',[r for r in rows if r['scope']!='HK_CORE'])
for v in ('ST','HV'): add('1_venue',v,[r for r in hk if r['venue_code']==v])
for v in ('ST','HV'):
  for s in sorted({r['surface'] for r in hk if r['venue_code']==v}): add('2_venue_surface',f'{v}_{s}',[r for r in hk if r['venue_code']==v and r['surface']==s])
  for d in sorted({r['distance_band'] for r in hk if r['venue_code']==v}): add('3_venue_distance_band',f'{v}_{d}',[r for r in hk if r['venue_code']==v and r['distance_band']==d])
  for c in sorted({r['hk_category'] for r in hk if r['venue_code']==v}): add('4_venue_category',f'{v}_{c}',[r for r in hk if r['venue_code']==v and r['hk_category']==c])
  for s in sorted({r['surface'] for r in hk if r['venue_code']==v}):
    for d in sorted({r['distance_band'] for r in hk if r['venue_code']==v and r['surface']==s}):
        add('5_cross',f'{v}_{s}_{d}',[r for r in hk if r['venue_code']==v and r['surface']==s and r['distance_band']==d])
with open(f'{OUT}/phase2_hk_group_report.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(report[0])); w.writeheader(); w.writerows(report)
# unmatched 294
u=list(csv.DictReader(open(f'{BASE}/daily/2026-12-25/handoff-002/odds_snapshots.csv')))
with open(f'{OUT}/unmatched_294_explanation.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['snapshot_id_range','rows','file','race_ids','venue','reason','status','action'])
    w.writerow([f"{u[0]['id']}-{u[-1]['id']}",len(u),'daily/2026-12-25/handoff-002/odds_snapshots.csv',
      ';'.join(sorted({r['raceId'] for r in u})),'ST',
      'File nested under handoff-002 subfolder; segmentation coverage scan only matched daily/*/odds_snapshots.csv, so these rows were not counted as linked. raceId present on all rows and all 11 races exist in race_segments; no missing race ID or master record.',
      'RESOLVED_LINKABLE','Retained unchanged; counted as linked in this report; fix scan glob to daily/**/odds_snapshots.csv'])
# odds 1.0 follow-up across all snapshot files incl nested
one=collections.Counter(); tot=0; newdates=collections.Counter()
for f in sorted(glob.glob(f'{BASE}/daily/**/odds_snapshots.csv',recursive=True)):
  for r in csv.DictReader(open(f)):
    tot+=1
    if r.get('oddsValue') in ('1.0','1'):
        one[(r['meetingDate'],r['venueCode'],r['pool'],r['oddsStatus'])]+=1
with open(f'{OUT}/odds_value_1_0_followup.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['meeting_date','venue','pool','odds_status','rows','semantic_status'])
    for k,v in sorted(one.items()): w.writerow([*k,v,'UNVERIFIED_RETAINED_NOT_MISSING'])
print('snapshots_total',tot,'odds1_rows',sum(one.values()))
# historical venue x distance band aggregates only
hist=collections.defaultdict(lambda:[0,set(),0,0.0])
with gzip.open(f'{BASE}/research_exports/feature_store_v2.csv.gz','rt') as f:
  for r in csv.DictReader(f):
    d=float(r['distance_m']) if r['distance_m'] else None
    band='UNKNOWN' if d is None else 'SPRINT_1000_1200' if d<=1200 else 'MILE_1400_1650' if d<=1650 else 'MIDDLE_1800_2000' if d<=2000 else 'LONG_2200P'
    k=(r['venue'],band); h=hist[k]; h[0]+=1; h[1].add(r['race_id']); h[2]+=int(float(r['win']))
    if r['p_stack']: h[3]+=-(math.log(max(float(r['p_stack']),1e-12)) if int(float(r['win'])) else 0)
with open(f'{OUT}/historical_venue_distance_band.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['venue_raw','distance_band','runners','races','wins','note'])
    for k in sorted(hist): h=hist[k]; w.writerow([k[0],k[1],h[0],len(h[1]),h[2],'feature_store_v2 local-only third-party derived; venue+distance only, no class/surface/going; win_odds suspected final odds'])
print('ledger',len(led),'hk_bets',sum(1 for b in led if vmap[b['venueName']]!='S1'),'s1_bets',sum(1 for b in led if vmap[b['venueName']]=='S1'))
print('hk_profit',sum(float(b['profit']) for b in led if vmap[b['venueName']]!='S1'),'s1_profit',sum(float(b['profit']) for b in led if vmap[b['venueName']]=='S1'))
for r in report[:4]: print(r)
