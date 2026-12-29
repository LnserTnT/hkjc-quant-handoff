#!/usr/bin/env python3
"""Phase 1 segmentation: derive race_segments from space dashboard race master (read-only),
link ledger/shadow/snapshots. Additive only; originals untouched. Rules: classification-v1-2026-12-29."""
import json, csv, glob, os, hashlib, collections, datetime

SRC = '/tmp/jarvis-tool-output-48CXzG.json'
OUT = os.path.expanduser('~/workspace/hkjc-quant-handoff/daily/2026-12-29/segmentation-001')
HANDOFF = os.path.expanduser('~/workspace/hkjc-quant-handoff')
VER = 'classification-v1-2026-12-29'
os.makedirs(OUT, exist_ok=True)
d = json.load(open(SRC))['data']

SURF = {'草地':'TURF','全天候跑道':'AW','泥地':'DIRT'}
CLS = {'第一班':'C1','第二班':'C2','第三班':'C3','第四班':'C4','第五班':'C5'}
GOING = {'好地':'GOOD','濕快地':'WET_AND_FAST','好至快地':'GOOD_TO_FIRM','好至黏地':'GOOD_TO_YIELDING','黏地':'YIELDING','軟地':'SOFT','大爛地':'HEAVY'}
GRADE = {'一級賽':'G1','二級賽':'G2','三級賽':'G3'}

def band(m):
    if m is None: return 'UNKNOWN'
    if 1000 <= m <= 1200: return 'SPRINT_1000_1200'
    if 1400 <= m <= 1650: return 'MILE_1400_1650'
    if 1800 <= m <= 2000: return 'MIDDLE_1800_2000'
    if m >= 2200: return 'LONG_2200P'
    return 'OTHER'

def race_type(name, raw_class):
    if '新馬' in name: return 'MAIDEN'
    if '讓賽' in name: return 'HANDICAP'
    return 'UNKNOWN'

rows, audit, evidence = [], [], []
for m in d['meetings']:
    for r in m['races']:
        venue = m['venueCode']
        race_id = f"{m['date']}_{venue}_R{r['no']}"
        evidence.append({'race_id':race_id,'meeting_date':m['date'],'venue_code':venue,'venue_name':m['venueName'],
            'meeting_type':m['meetingType'],'race_no':r['no'],'name_raw':r['name'],'track_raw':r['track'],
            'course_raw':r['course'],'distance_raw':r['distance'],'going_raw':r['going'],
            'race_class_raw':r['raceClass'],'post_time':r['postTime'],'status':r['status'],'places':r['places']})
        surf = SURF.get(r['track'],'UNKNOWN')
        dist = r['distance'] if isinstance(r['distance'],(int,float)) and r['distance']>0 else None
        if venue in ('ST','HV'):
            cls = next((v for k,v in CLS.items() if r['raceClass'].startswith(k)), 'UNKNOWN')
            grade_code, grade_raw = '', ''
        else:
            cls = ''
            grade_raw = r['raceClass']
            grade_code = GRADE.get(r['raceClass'],'UNKNOWN')
        class_or_grade = cls if venue in ('ST','HV') else grade_code
        seg = f"{venue}_{surf if surf!='UNKNOWN' else 'UNK'}_{int(dist) if dist else 'UNK'}_{class_or_grade if class_or_grade!='UNKNOWN' else 'UNK'}"
        row = {
            'race_id':race_id,'meeting_date':m['date'],'venue_code':venue,'venue_name_raw':m['venueName'],
            'race_no':r['no'],'race_name_raw':r['name'],
            's1_country':'UNK' if venue=='S1' else '','s1_country_raw':'',
            's1_course':r['course'] if venue=='S1' else '','s1_course_raw':r['course'] if venue=='S1' else '',
            'course_raw':r['course'],'surface':surf,'surface_raw':r['track'],
            'distance_m':int(dist) if dist else '','distance_band':band(dist),
            'class_code_hk':cls,'race_class_raw':r['raceClass'],'rating_range_raw':'',
            's1_grade_code':grade_code,'s1_grade_raw':grade_raw,
            'going_raw':r['going'],'going_code':GOING.get(r['going'],'UNKNOWN'),
            'going_phase':'unspecified_single_value','pre_race_going':'','result_going':'',
            'race_type':race_type(r['name'],r['raceClass']),'race_type_raw':'',
            'places':r['places'],'race_status':r['status'],
            'race_segment_id':seg,
            'scheduled_off_time':r['postTime'],'actual_off_time':'','actual_off_time_status':'unknown',
            'actual_off_time_source':'','time_confidence':'scheduled_relative_only',
            'classification_version':VER,'classification_source':'space_getdashboard_race_master_readonly_2026-12-29',
            'audit_note':''}
        notes=[]
        if venue=='S1' and grade_code=='UNKNOWN': notes.append('s1_grade_not_in_master_unresolved')
        if venue=='S1': notes.append('s1_country_not_in_master_unresolved')
        if '條件限制' in r['raceClass']: notes.append('class_raw_has_conditions_restriction')
        row['audit_note']=';'.join(notes)
        rows.append(row)
        for f in ('surface','distance_m','class_code_hk','s1_grade_code','going_code','race_type','race_segment_id'):
            audit.append({'race_id':race_id,'field':f,'old_value':'','new_value':row[f],
                'source':row['classification_source'],'classification_version':VER,
                'classified_at':datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat()})

rows.sort(key=lambda x:(x['meeting_date'],x['venue_code'],x['race_no']))
def write_csv(name, data, fields=None):
    fields = fields or list(data[0].keys())
    with open(os.path.join(OUT,name),'w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(data)
    return len(data)

write_csv('race_segments.csv', rows)
write_csv('classification_audit.csv', audit)
json.dump(evidence, open(os.path.join(OUT,'race_master_source_evidence.json'),'w',encoding='utf-8'), ensure_ascii=False, indent=1)
by_id = {r['race_id']:r for r in rows}
venue_name = {'沙田':'ST','跑馬地':'HV','S1':'S1'}

# ledger links (all daily ledger_delta, dedupe by id)
bets={}
for p in sorted(glob.glob(f'{HANDOFF}/daily/*/ledger_delta.csv')):
    for r in csv.DictReader(open(p,encoding='utf-8')):
        bets[int(r['id'])]=r
links=[]
for bid in sorted(bets):
    r=bets[bid]; rid=f"{r['meetingDate']}_{venue_name.get(r['venueName'],'UNK')}_R{r['raceNo']}"
    s=by_id.get(rid)
    links.append({'bet_id':bid,'race_id':rid,'pool':r['pool'],'venue_code':venue_name.get(r['venueName'],'UNKNOWN'),
        'race_segment_id':s['race_segment_id'] if s else '','distance_band':s['distance_band'] if s else '',
        'class_or_grade':(s['class_code_hk'] or s['s1_grade_code']) if s else '',
        'link_status':'linked' if s else 'unresolved','classification_version':VER})
write_csv('ledger_segment_links.csv', links)

shadow=[]
for p in sorted(glob.glob(f'{HANDOFF}/daily/*/shadow_records.csv')):
    for r in csv.DictReader(open(p,encoding='utf-8')):
        rid=f"{r['meetingDate']}_{r['venueCode']}_R{r['raceNo']}"; s=by_id.get(rid)
        shadow.append({'record_id':r['record_id'],'race_id':rid,'horse_no':r['horseNo'],
            'race_segment_id':s['race_segment_id'] if s else '','venue_code':r['venueCode'],
            'link_status':'linked' if s else 'unresolved','classification_version':VER})
write_csv('shadow_segment_links.csv', shadow)

# snapshot coverage summary (not per-row copy: 123k rows derivable by race_id join)
snap_races=collections.Counter(); snap_rows=0; neg=0; t5=0
for p in sorted(glob.glob(f'{HANDOFF}/daily/*/odds_snapshots.csv')):
    for r in csv.DictReader(open(p,encoding='utf-8')):
        snap_rows+=1; snap_races[r['raceId']]+=1
        t=float(r['timeToOffSeconds']) if r['timeToOffSeconds'] else None
        if t is not None and t<0: neg+=1
        if t is not None and 0<=t<=300: t5+=1
snap_summary=[{'race_id':rid,'snapshot_rows':n,'race_segment_id':by_id[rid]['race_segment_id'] if rid in by_id else '',
    'link_status':'linked' if rid in by_id else 'unresolved','time_confidence':'scheduled_relative_only',
    'classification_version':VER} for rid,n in sorted(snap_races.items())]
write_csv('snapshot_segment_coverage.csv', snap_summary)

def cov(field, subset=rows):
    ok=sum(1 for r in subset if str(r[field]) not in ('','UNKNOWN','UNK'))
    return ok, len(subset)
stats={
 'races_total':len(rows),
 'by_venue':dict(collections.Counter(r['venue_code'] for r in rows)),
 'surface_known':cov('surface'),'distance_known':cov('distance_m'),'going_known':cov('going_code'),
 'race_type_known':cov('race_type'),
 'hk_class_known':cov('class_code_hk',[r for r in rows if r['venue_code'] in ('ST','HV')]),
 's1_grade_known':cov('s1_grade_code',[r for r in rows if r['venue_code']=='S1']),
 's1_country_known':cov('s1_country',[r for r in rows if r['venue_code']=='S1']),
 's1_course_known':cov('s1_course',[r for r in rows if r['venue_code']=='S1']),
 'segment_fully_known':sum(1 for r in rows if 'UNK' not in r['race_segment_id']),
 'bets_total':len(links),'bets_linked':sum(1 for x in links if x['link_status']=='linked'),
 'shadow_total':len(shadow),'shadow_linked':sum(1 for x in shadow if x['link_status']=='linked'),
 'snapshot_rows':snap_rows,'snapshot_races':len(snap_races),
 'snapshot_rows_linked':sum(n for rid,n in snap_races.items() if rid in by_id),
 'snapshot_negative_time':neg,'snapshot_t5_scheduled_window':t5,
 'unresolved_races':[r['race_id']+':'+r['audit_note'] for r in rows if r['audit_note']],
 'distance_bands':dict(collections.Counter(r['distance_band'] for r in rows)),
 'segments':dict(collections.Counter(r['race_segment_id'] for r in rows)),
}
json.dump(stats, open(os.path.join(OUT,'coverage_stats.json'),'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(stats,ensure_ascii=False,indent=1))
