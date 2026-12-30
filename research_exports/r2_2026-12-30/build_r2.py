#!/usr/bin/env python3
"""R2 reconciliation. Inputs: dashboard JSON (getdashboard read-only) + shadow CSVs.
No model/ledger/breaker changes. Missing evidence marked, bounds kept."""
import json, csv, math, hashlib, itertools, os
from collections import defaultdict
ROOT=os.path.expanduser('~/workspace/hkjc-quant-handoff')
OUT=os.path.join(ROOT,'research_exports/r2_2026-12-30'); os.makedirs(OUT,exist_ok=True)
d=json.load(open('/tmp/dashboard_r2.json'))['data']
def write(name,rows):
    fields=list(rows[0].keys())
    with open(os.path.join(OUT,name),'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)

# 1 shadow reconciliation per pool + bins
pe=d['positiveEv']; rows=[]
for s in pe['shadowStats']:
    gross=s['entered']*10; eff=s['staked']; ret=eff+s['profit']
    rows.append(dict(pool=s['label'],entered=s['entered'],settled=s['settled'],pending=s['pending'],
      not_settled=s['entered']-s['settled']-s['pending'],won=s['won'],stake_per_bet=10,
      gross_cost=gross,refund_or_excluded=gross-eff,effective_cost=eff,total_return=ret,
      profit=s['profit'],roi=round(s['profit']/eff,6),
      check_return_minus_cost=ret-eff,check_roi_from_return=round(ret/eff-1,6)))
write('shadow_reconciliation_by_pool.csv',rows)
brows=[]
for b in pe['shadowEvBins']:
    cost=b['settled']*10; ret=round(cost*(1+b['actualRoi']),2)
    brows.append(dict(ev_bin=b['label'],settled=b['settled'],won=b['observedHits'],
      effective_cost=cost,implied_return=ret,profit=round(ret-cost,2),roi=round(b['actualRoi'],6)))
brows.append(dict(ev_bin='TOTAL',settled=sum(r['settled'] for r in brows),won=sum(r['won'] for r in brows),
  effective_cost=sum(r['effective_cost'] for r in brows),implied_return=sum(r['implied_return'] for r in brows),
  profit=sum(r['profit'] for r in brows),roi=round(sum(r['profit'] for r in brows)/sum(r['effective_cost'] for r in brows),6)))
write('shadow_reconciliation_by_ev_bin.csv',brows)

# 2 log loss samples: 12-29 single day vs cumulative 37
shadow=[]
for date in ['2026-12-23','2026-12-26','2026-12-27','2026-12-29']:
    for r in csv.DictReader(open(f'{ROOT}/daily/{date}/shadow_records.csv')): shadow.append(r)
def ll(rows):
    races=defaultdict(list)
    for r in rows: races[(r['meetingDate'],r['venueCode'],r['raceNo'])].append(r)
    out={}
    for key,col in [('formal','formalProb'),('market','marketProb'),('shadow_est','shadowProb')]:
        vals=[]
        for rs in races.values():
            w=rs[0]['winnerNo']; pw=[float(x[col]) for x in rs if x['horseNo']==w]
            if pw: vals.append(-math.log(pw[0]))
        out[key]=(len(vals),round(sum(vals)/len(vals),4))
    return out
lrows=[]
for scope,fn in [('2026-12-29_single_day_HV',lambda r:r['meetingDate']=='2026-12-29'),
                 ('cumulative_37',lambda r:True),
                 ('HK29',lambda r:r['venueCode'] in('ST','HV')),('S1_8',lambda r:r['venueCode']=='S1')]:
    for model,(n,v) in ll([r for r in shadow if fn(r)]).items():
        lrows.append(dict(scope=scope,model=model,races=n,log_loss=v))
write('logloss_sample_clarification.csv',lrows)

# 3 per-pair dividends (frozen four) exact/bounds + G evidence status
races=d['comboResearch']['races']; combo={(c['meetingDate'],c['raceNo']):c for c in d['comboRecords']}
pair_rows=[]; g_rows=[]
for r in races:
    c=combo.get((r['meetingDate'],r['raceNo']),{}); labels={h['label']:h for h in r['horses']}
    for a,b in itertools.combinations('ABCD',2):
        ha,hb=labels[a],labels[b]; pair=','.join(sorted([ha['no'],hb['no']],key=int))
        for pool,win,ret in [('QIN',c.get('qinWinningPairs',[]),c.get('qinReturn')),
                             ('QPL',c.get('qplWinningPairs',[]),c.get('qplReturn'))]:
            norm=[','.join(sorted(str(x).split(','),key=int)) for x in win]
            hit=pair in norm
            if not hit: div,lo,hi,st=0,0,0,'exact_not_hit'
            elif len(norm)==1 and ret is not None: div,lo,hi,st=ret,ret,ret,'exact_single_winning_pair'
            else: div,lo,hi,st='',0,ret,'bounds_split_of_aggregate_not_exported'
            pair_rows.append(dict(meeting_date=r['meetingDate'],venue=r['venueCode'],race_no=r['raceNo'],
              pool=pool,pair_label=a+b,pair_horses=pair,hit=int(hit),dividend_per_10=div,
              dividend_lo=lo,dividend_hi=hi,dividend_status=st,
              refunded=int(ha['no'] in r['scratched'] or hb['no'] in r['scratched']),
              frozen_at=r['recordedAt'],post_time=r['postTime'],
              pair_odds_frozen='',pair_odds_time_evidence='NOT_EXPORTED_in_dashboard_owner_export_required'))
    g=[s for s in r['strategies'] if s['key']=='G'][0]
    g_rows.append(dict(meeting_date=r['meetingDate'],venue=r['venueCode'],race_no=r['raceNo'],
      g_computability=g['computability'],g_gross_cost=g['grossCost'],g_refund=g['refund'],
      g_total_return=g['totalReturn'],g_profit=g['profit'],g_valid_pairs=g['validPairCount'],
      frozen_at=r['recordedAt'],post_time=r['postTime'],
      g_pair_odds_evidence='NOT_EXPORTED_in_dashboard_owner_export_required',
      note='G selection used internally stored frozen pair odds; not in authorized export, cannot independently recompute selection'))
write('pair_dividends_exact_bounds.csv',pair_rows)
write('strategy_G_evidence.csv',g_rows)

# 4 recompute I-M (same method as R1, bounds kept)
by=defaultdict(list)
for r in shadow:
    if r['venueCode'] in('ST','HV'): by[(r['meetingDate'],r['venueCode'],int(r['raceNo']))].append(r)
race_by={(r['meetingDate'],r['venueCode'],r['raceNo']):r for r in races}
STRATS={'I_top3_both':(3,3),'J_top4_qin':(4,0),'K_top4_qpl':(0,4),'L_qin3_qpl4':(3,4),'M_qin4_qpl3':(4,3)}
im=[]
for (date,venue,rno),rs in sorted(by.items()):
    top=[x['horseNo'] for x in sorted(rs,key=lambda x:-float(x['formalProb']))]
    c=combo.get((date,rno),{}); cr=race_by.get((date,venue,rno),{})
    top3=[str(x['no']) for x in cr.get('top3',[])]; scratch=set(cr.get('scratched',[]))
    def div(pool,pair):
        win=c.get('qinWinningPairs',[]) if pool=='QIN' else c.get('qplWinningPairs',[])
        ret=c.get('qinReturn') if pool=='QIN' else c.get('qplReturn')
        norm=[','.join(sorted(str(x).split(','),key=int)) for x in win]
        if pair not in norm: return None,'dividend_not_in_frozen_aggregate'
        if len(norm)==1 and ret is not None: return float(ret),'exact'
        return None,'split'
    for name,(nq,np_) in STRATS.items():
        cost=lo=extra=0.0; exact=True; hits=0; unknown=set()
        for pool,n in [('QIN',nq),('QPL',np_)]:
            if not n: continue
            for a,b in itertools.combinations(top[:n],2):
                if a in scratch or b in scratch: continue
                cost+=10; pair=','.join(sorted([a,b],key=int))
                hit=(set([a,b])==set(top3[:2])) if pool=='QIN' else (a in top3 and b in top3)
                if hit:
                    hits+=1; dv,st=div(pool,pair)
                    if dv is None:
                        exact=False
                        if pool not in unknown:
                            unknown.add(pool); extra+=float(c.get('qplReturn') or 0) if st=='split' else float('inf')
                    else: lo+=dv
        im.append(dict(meeting_date=date,venue=venue,race_no=rno,strategy=name,ranked_top4='-'.join(top[:4]),
          cost=cost,return_lo=lo,return_hi=lo+extra,profit_lo=lo-cost,profit_hi=lo+extra-cost,
          exact=int(exact),hit_pairs=hits,evidence='exact' if exact else 'bounds_dividend_split_not_exported'))
write('strategies_IM_per_race_r2.csv',im)
summ=[]
for name in STRATS:
    for scope,rows_ in [('HK29', [r for r in im if r['strategy']==name]),
                        ('HK_exact_subset',[r for r in im if r['strategy']==name and r['exact']])]:
        cost=sum(r['cost'] for r in rows_); lo=sum(r['profit_lo'] for r in rows_); hi=sum(r['profit_hi'] for r in rows_)
        summ.append(dict(scope=scope,strategy=name,races=len(rows_),exact_races=sum(r['exact'] for r in rows_),
          cost=cost,profit_lo=lo,profit_hi=hi,roi_lo=round(lo/cost,4),roi_hi=round(hi/cost,4)))
write('strategies_IM_summary_r2.csv',summ)

sums=[]
for fn in sorted(os.listdir(OUT)):
    if fn=='checksums.sha256': continue
    sums.append(f"{hashlib.sha256(open(os.path.join(OUT,fn),'rb').read()).hexdigest()}  {fn}")
open(os.path.join(OUT,'checksums.sha256'),'w').write('\n'.join(sums)+'\n')
print(json.dumps(dict(pool=rows,bins=brows,ll=lrows,im=summ),ensure_ascii=False,indent=1))
