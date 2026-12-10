"""Validate a completed checklist against immutable GIS references. No source rows overwritten."""
import csv,datetime,json,math,statistics,sys
from pathlib import Path
def ingest(path,out):
    with open('results/stage6/field_verification_checklist.csv') as f:
        rows={r['sample_id']:r for r in csv.DictReader(f)}
    seen=set()
    errors=[]
    matches=[]
    for r in rows.values():r.update(absolute_error_m='',agreement='')
    with open(path,encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            key=r['sample_id']
            if key in seen or key not in rows:raise ValueError('Duplicate or unknown ID '+key)
            seen.add(key)
            base=rows[key]
            if r['outcome'].strip().upper() in ('','NOT VERIFIED'):continue
            if r['outcome'].upper() not in ('VERIFIED','INCONCLUSIVE'):raise ValueError(key+' outcome')
            if not r['observer'].strip() or not r['observed'].strip():raise ValueError(key+' observer/condition')
            datetime.date.fromisoformat(r['date'])
            for k in list(base)[11:-2]:base[k]=r[k]
            if r['outcome'].upper()!='VERIFIED' or not base['model_m']:continue
            access=r['observed_access'].strip().lower()
            if access not in ('yes','no'):raise ValueError(key+' observed_access must be yes or no')
            agree=int((access=='yes')==(float(base['model_m'])<=float(base['limit_m'])))
            base['agreement']=agree
            matches.append(agree)
            if r['distance_m']:
                d=float(r['distance_m'])
                if not math.isfinite(d) or d<0 or r['distance_method'] not in ('measured','estimated'):raise ValueError(key+' distance')
                base['absolute_error_m']=abs(d-float(base['model_m']))
                if r['distance_method']=='measured':errors.append(base['absolute_error_m'])
    out.mkdir(exist_ok=True,parents=True)
    with open(out/'field_results.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=next(iter(rows.values())).keys(),lineterminator='\n')
        w.writeheader()
        w.writerows(rows.values())
    metrics=dict(verified=sum(r['outcome'].upper()=='VERIFIED' for r in rows.values()),total=len(rows),measured_pairs=len(errors),mae_m=statistics.mean(errors) if errors else None,classification_pairs=len(matches),agreement=statistics.mean(matches) if matches else None)
    (out/'field_metrics.json').write_text(json.dumps(metrics,indent=2)+'\n')
    return metrics
if __name__=='__main__':print(ingest(sys.argv[1],Path(sys.argv[2]) if len(sys.argv)>2 else Path('results/stage6/field')))
