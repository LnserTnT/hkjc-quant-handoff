#!/usr/bin/env python3
"""Top4 QIN/QPL parallel backtest from frozen comboRecords (dashboard export JSON in /tmp).
Exact where per-pool aggregate return is attributable; bounds where QPL multi-pair
dividend split is not stored. No post-race reselection."""
import json, itertools, collections, csv, os, glob, sys
SRC = sys.argv[1] if len(sys.argv) > 1 else '/tmp/jarvis-tool-output-rNrGYw.json'
OUT = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(SRC))['data']
recs = sorted([r for r in d['comboRecords'] if r['venueName'] in ('沙田','跑馬地')],
              key=lambda x:(x['meetingDate'], x['postTime'], x['raceNo']))
meet = {(m['date'], m['venueName'], r['no']): r for m in d['meetings'] for r in m['races']}
def pairs(h): return [tuple(sorted(p, key=int)) for p in itertools.combinations(h,2)]
def wpairs(r,k): return [tuple(sorted(p.split(','),key=int)) for p in r[k]]
for r in recs:
    r['_ranked'] = [h['no'] for h in sorted(r['horses'], key=lambda h:-h['modelWinProb'])]
    r['_meta'] = meet.get((r['meetingDate'], r['venueName'], r['raceNo']), {})
def strat(r,s):
    A,B,C,D = r['_ranked']
    ps = {'A':pairs([A,B,C,D]),'B':pairs([A,B,C,D]),'C':pairs([A,B,C,D]),
          'D':pairs([A,B,C]),'E':[tuple(sorted((A,x),key=int)) for x in (B,C,D)],
          'F':[p for p in pairs([A,B,C,D]) if p != tuple(sorted((C,D),key=int))]}[s]
    pools = {'A':('qin','qpl'),'B':('qin',),'C':('qpl',),'D':('qin','qpl'),
             'E':('qin','qpl'),'F':('qin','qpl')}[s]
    return ps, pools
def race_eval(r,s):
    ps,pools = strat(r,s); cost=lo=hi=0; qh=ph=unk=0; hit_pairs=0
    for pool in pools:
        for p in ps:
            if not any(x in r['scratched'] for x in p): cost += 10
        win = wpairs(r,pool+'WinningPairs'); inc=[p for p in win if p in ps]
        hit_pairs += len(inc)
        if pool=='qin': qh = int(bool(inc))
        else: ph = int(bool(inc))
        if inc and len(inc)==len(win): lo += r[pool+'Return']; hi += r[pool+'Return']
        elif inc: unk += 1; hi += r[pool+'Return']
    return dict(cost=cost, ret_lo=lo, ret_hi=hi, qin_hit=qh, qpl_hit=ph,
                either_hit=int(bool(qh or ph)), hit_pairs=hit_pairs, unknown_split=unk)
def agg(rs,s):
    ev=[race_eval(r,s) for r in rs]; cost=sum(e['cost'] for e in ev)
    lo=sum(e['ret_lo'] for e in ev); hi=sum(e['ret_hi'] for e in ev)
    cum=peak=mdd=0; streak=maxstreak=0
    for e in ev:
        p=e['ret_lo']-e['cost']; cum+=p; peak=max(peak,cum); mdd=min(mdd,cum-peak)
        streak = streak+1 if p<0 else 0; maxstreak=max(maxstreak,streak)
    return dict(strategy=s, races=len(rs), cost=cost, return_lo=lo, return_hi=hi,
        profit_lo=lo-cost, profit_hi=hi-cost, roi_lo=(lo-cost)/cost, roi_hi=(hi-cost)/cost,
        qin_hits=sum(e['qin_hit'] for e in ev), qpl_hits=sum(e['qpl_hit'] for e in ev),
        either_hits=sum(e['either_hit'] for e in ev), unknown_split_races=sum(e['unknown_split'] for e in ev),
        max_drawdown_known=mdd, max_losing_streak=maxstreak, exact=int(lo==hi))
scopes = {'HK40':recs,'HK37_excl_2026-12-20_R1-R3':[r for r in recs if not(r['meetingDate']=='2026-12-20' and r['raceNo']<=3)]}
with open(f'{OUT}/strategy_comparison.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['scope']+list(agg(recs,'A').keys()))
    for scope,rs in scopes.items():
        for s in 'ABCDEF': w.writerow([scope]+list(agg(rs,s).values()))
with open(f'{OUT}/per_race_detail.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['date','venue','race_no','track','distance','race_class','going','field_size','ranked_ABCD','scratched','recorded_at','post_time','strategy','cost','return_lo','return_hi','profit_lo','profit_hi','qin_hit','qpl_hit','hit_pairs','unknown_split'])
    for r in recs:
        m=r['_meta']
        for s in 'ABCDEF':
            e=race_eval(r,s)
            w.writerow([r['meetingDate'],r['venueName'],r['raceNo'],m.get('track'),m.get('distance'),m.get('raceClass'),m.get('going'),len(m.get('runners',[])),'-'.join(r['_ranked']),'-'.join(r['scratched']),r['recordedAt'],r['postTime'],s,e['cost'],e['ret_lo'],e['ret_hi'],e['ret_lo']-e['cost'],e['ret_hi']-e['cost'],e['qin_hit'],e['qpl_hit'],e['hit_pairs'],e['unknown_split']])
# pair label contribution
with open(f'{OUT}/pair_label_contribution.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['pool','label','hits','races','cost','known_return','unknown_split_hits','note'])
    for pool in ('qin','qpl'):
        for lab in ['AB','AC','AD','BC','BD','CD']:
            hits=cost=ret=unk=0
            for r in recs:
                mp=dict(zip(['AB','AC','AD','BC','BD','CD'],pairs(r['_ranked']))); p=mp[lab]
                if any(x in r['scratched'] for x in p): continue
                cost+=10; win=wpairs(r,pool+'WinningPairs')
                if p in win:
                    hits+=1
                    if len(win)==1: ret+=r[pool+'Return']
                    else: unk+=1
            w.writerow([pool,lab,hits,len(recs),cost,ret,unk,'QPL multi-pair dividend split not stored' if unk else 'exact'])
# group stats strategy A
def groups(name,keyfn):
    g=collections.defaultdict(list)
    for r in recs: g[keyfn(r)].append(r)
    return [(name,k,agg(v,'A')) for k,v in sorted(g.items(),key=lambda x:str(x[0]))]
rows=[]
rows+=groups('venue',lambda r:r['venueName']); rows+=groups('track',lambda r:r['_meta'].get('track'))
rows+=groups('race_class',lambda r:r['_meta'].get('raceClass')); rows+=groups('distance',lambda r:r['_meta'].get('distance'))
rows+=groups('going',lambda r:r['_meta'].get('going')); rows+=groups('field_size',lambda r:len(r['_meta'].get('runners',[])))
rows+=groups('date_model_era',lambda r:'2026-12-20_R1-R3_old' if r['meetingDate']=='2026-12-20' and r['raceNo']<=3 else r['meetingDate'])
with open(f'{OUT}/group_stats_strategyA.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['dimension','group','races','cost','return','profit','roi','qin_hits','qpl_hits','small_sample'])
    for dim,k,e in rows: w.writerow([dim,k,e['races'],e['cost'],e['return_lo'],e['profit_lo'],round(e['roi_lo'],4),e['qin_hits'],e['qpl_hits'],int(e['races']<20)])
print('done', len(recs))
for scope,rs in scopes.items():
    for s in 'ABCDEF': print(scope, agg(rs,s))
