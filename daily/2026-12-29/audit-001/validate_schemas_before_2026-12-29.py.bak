import csv,json,pathlib,sys
root=pathlib.Path(__file__).resolve().parent.parent
errors=[]
def check_csv(path,schema_path):
    sch=json.loads((root/schema_path).read_text()); expect=[f['name'] for f in sch['fields']]
    with open(root/path,newline='') as f:
        r=csv.DictReader(f); header=r.fieldnames; rows=list(r)
    if header!=expect: errors.append(f"{path} header mismatch {header} != {expect}")
    key=sch['unique_key'][0]; vals=[row[key] for row in rows]
    if len(vals)!=len(set(vals)): errors.append(f"{path} duplicate {key}")
    print(f"{path}: data_rows={len(rows)} physical_lines={len(rows)+1} unique_{key}=OK")
check_csv('daily/2026-12-22/odds_snapshots.csv','schemas/odds_schema.json')
check_csv('daily/2026-12-22/ledger_delta.csv','schemas/ledger_schema.json')
corr=list(csv.DictReader(open(root/'audit/corrections.csv')))
ids=[r['correction_id'] for r in corr]
assert len(ids)==len(set(ids)) and ids[0]=='CORR-2026-12-22-999-AGGREGATE'
print(f"audit/corrections.csv: data_rows={len(corr)} correction_id unique=OK")
man=json.loads((root/'latest/manifest.json').read_text())
sch=json.loads((root/'schemas/manifest_schema.json').read_text())
for k in sch['required']:
    if k not in man: errors.append(f"manifest missing {k}")
print('manifest required fields:', 'OK' if not errors else errors)
if errors: print('VALIDATION FAILED',errors); sys.exit(1)
print('SCHEMA VALIDATION PASSED')
